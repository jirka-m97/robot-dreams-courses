import io
import os
import wave

SAMPLE_RATE = 16_000  
CHANNELS = 1
SAMPLE_WIDTH = 2  
MIN_SECONDS = 0.4  


# Recording

def list_devices() -> None:
    """Print the available audio input devices (microphones)."""
    import sounddevice as sd

    print("\nAvailable microphones:")
    for i, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] > 0:
            default_mark = " ← default" if i == sd.default.device[0] else ""
            print(f"  [{i}] {dev['name']}{default_mark}")
    print(
        "\nTo pick a different microphone, add its number to .env:\n"
        "    VOICE_DEVICE=2\n"
    )


def record_until_enter() -> bytes:
    """Record from the microphone until the user presses Enter. Returns WAV data.

    sounddevice pulls the audio on a background thread and calls `callback`,
    which only appends chunks of audio to a list. Meanwhile the main thread
    waits for Enter - that is what makes it stoppable at any moment.
    """
    import numpy as np
    import sounddevice as sd

    device = os.getenv("VOICE_DEVICE")
    chunks = []

    def callback(indata, _frames, _time, status):
        if status:  # buffer overflow etc. - just warn
            print(f"{status}")
        chunks.append(indata.copy())

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16",
        device=int(device) if device else None,
        callback=callback,
    ):
        input()  

    if not chunks:
        return b""

    audio = np.concatenate(chunks)

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(CHANNELS)
        wav.setsampwidth(SAMPLE_WIDTH)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(audio.tobytes())
    return buffer.getvalue()


def _duration_seconds(wav_data: bytes) -> float:
    """Compute the length of the recording in seconds."""
    samples = len(wav_data) / (SAMPLE_WIDTH * CHANNELS)
    return samples / SAMPLE_RATE


# Speech to text


def transcribe(wav_data: bytes) -> str:
    """Send the recording to OpenAI and return the transcribed text."""
    from openai import OpenAI

    model = os.getenv("VOICE_MODEL", "gpt-4o-transcribe")

    if model.startswith("gpt-transcribe"):
        language = {"languages": ["cs"]}
    else:
        language = {"language": "cs"}

    client = OpenAI()
    result = client.audio.transcriptions.create(
        model=model,
        file=("recording.wav", wav_data, "audio/wav"),
        **language,
    )
    return (result.text or "").strip()

# What main.py uses


def listen() -> str:
    """One round: record → transcribe → return text. Empty text = nothing said."""
    print("\nEnter = start speaking …", end="", flush=True)
    input()
    print("\nRecording… (Enter = stop)", end="", flush=True)

    wav_data = record_until_enter()

    if not wav_data or _duration_seconds(wav_data) < MIN_SECONDS:
        print("\nThe recording is too short, try again.")
        return ""

    print(f"⏳ Transcribing ({_duration_seconds(wav_data):.1f} s)…", end="", flush=True)
    try:
        text = transcribe(wav_data)
    except Exception as e:
        print(f"\nTranscription failed: {e}")
        return ""

    if not text:
        print("\nI did not catch anything, try again.")
        return ""

    print(f"\r I heard: {text}")
    return text


def check_available() -> bool:
    """Verify that the recording libraries are installed and a microphone exists."""
    try:
        import numpy  # noqa: F401
        import sounddevice as sd
    except ImportError:
        print("\nVoice input needs extra libraries. Install them with:")
        print("\npip install sounddevice numpy")
        return False

    if not any(d["max_input_channels"] > 0 for d in sd.query_devices()):
        print("\nNo microphone found.")
        return False

    return True

# Standalone test


if __name__ == "__main__":
    import sys

    from dotenv import load_dotenv

    load_dotenv()

    if not check_available():
        sys.exit(1)

    list_devices()

    if "--devices" in sys.argv:
        sys.exit(0)

    if not os.getenv("OPENAI_API_KEY"):
        print("\nOPENAI_API_KEY is missing from .env, transcription will not work.")
        sys.exit(1)

    print("Test recording — say something in Czech, e.g.: „dej mi do košíku mléko a chleba“")
    text = listen()
    print(f"\nResult: {text!r}")
    print("\nIf that looks right, run the agent in voice mode:  python main.py --voice")
