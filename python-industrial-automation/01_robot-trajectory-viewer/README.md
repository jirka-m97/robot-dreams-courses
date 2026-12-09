# 01 – Robot arm 3D trajectory viewer

Visualises the 3D trajectory of a robotic arm recorded by a tracking system.

The input is a binary stream of 48-byte records (`<iQHHffffffff`: frame id,
timestamp, rigid-body index, flags, mean error, position x/y/z and orientation
quaternion). The script reads the positions and draws them as a 3D line.

Two modes (switch with `True`/`False` at the bottom of the script):

1. **Plotly viewer** – a quick static preview that opens in the browser.
2. **Dash web app** – an interactive app at <http://127.0.0.1:8050> that keeps
   reading the file and updates the trajectory every 100 ms.

## Run

```bash
pip install dash plotly
python robot-tracker.py
```

The path to the data file is set in `FILE_TO_READ`; by default it points to the
sample stream in `raw_tracking/`.
