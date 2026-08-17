import asyncio
import os
import shutil
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command

from human_input import get_human_decisions

load_dotenv()


# ============================================================================
# 1) SYSTEM PROMPT - the agent's "job description"
# ============================================================================

SYSTEM_PROMPT = """\
Jsi nákupní asistent pro české online potraviny Rohlik.cz.
Tvým jediným úkolem je pomoci uživateli NAPLNIT NÁKUPNÍ KOŠÍK. Odpovídej česky.

Jak pracuj:
1. Nikdy si nevymýšlej produkty ani ceny. Vždy nejdřív zavolej `search_products`.
2. `add_to_cart` potřebuje číselné `product_id`. To získáš jedině z výsledků
   hledání - nikdy ID nehádej.
3. Když uživatel řekne obecnou věc ("mléko", "něco na snídani"), vyhledej
   varianty, vyber rozumnou (dobrý poměr cena/hodnocení) a řekni, kterou jsi
   vybral a proč. Nezahlcuj uživatele dvaceti možnostmi.
4. Pokud uživatel neřekne množství, předpokládej 1 kus.
5. Můžeš vložit víc produktů najednou - `add_to_cart` bere pole produktů.
6. Po vložení do košíku stručně shrň, co v košíku je a kolik to stojí
   (`get_cart_content`).
7. Užitečné zkratky: `get_frequent_items` (co uživatel kupuje často),
   `get_order_history` (minulé objednávky), `get_discounted_items` (slevy).

Hranice, které nesmíš překročit:
- NIKDY nedokončuj ani neplatíš objednávku. Nákup vždy dokončí uživatel sám.
- Vložení a odebrání položky z košíku musí uživatel odsouhlasit v terminálu.
  To se děje automaticky, ty jen navrhni volání nástroje.
- Pokud uživatel chce objednávku odeslat, vysvětli, že to musí udělat sám
  na webu Rohlíku.
"""

# 2) ROHLIK MCP SERVER SETUP

# 2) ROHLIK MCP SERVER SETUP (Oficiální remote bridge přes npx)

ROHLIK_MCP = {
    "rohlik": {
        "transport": "stdio",
        "command": "npx",
        "args": [
            "-y",
            "mcp-remote",
            "https://mcp.rohlik.cz/mcp",
            "--header",
            f"rhl-email: {os.getenv('ROHLIK_USERNAME', '')}",
            "--header",
            f"rhl-pass: {os.getenv('ROHLIK_PASSWORD', '')}",
        ],
        "env": {
            **os.environ,
        },
    }
}

# 3) HUMAN IN THE LOOP - which tools require my approval (human middleware)

INTERRUPT_ON = {
    "add_to_cart": {
        "allowed_decisions": ["approve", "edit", "reject"],
        "description": "The agent wants to add items to the cart",
    },
    "remove_from_cart": {
        "allowed_decisions": ["approve", "reject"],
        "description": "The agent wants to remove items from the cart",
    },
}

# 4) RUNNING THE AGENT

async def run_turn(agent, user_input: str, config: dict) -> str:
    """Handle a single user input, including any approval steps.

    The agent can pause several times in a row (e.g. it adds to the cart
    twice), which is why this is a `while True` loop and not a single `if`.
    """
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": user_input}]},
        config=config,
    )

    while "__interrupt__" in result:
        interrupt_data = result["__interrupt__"][0].value
        decisions = get_human_decisions(interrupt_data)
        result = await agent.ainvoke(
            Command(resume={"decisions": decisions}),
            config=config,
        )

    return result["messages"][-1].content


def get_user_input(voice_mode: bool) -> str:
    """Read the user's input - either from the keyboard or from the microphone.

    Even in voice mode you can switch to typing at any time ('t'), which is
    handy when it is noisy around you or the transcription keeps mangling
    a particular word.
    """
    if not voice_mode:
        return input("\n You: ").strip()

    from voice_input import listen

    choice = input("\n [Enter = speak | t = type | quit] ").strip().lower()
    if choice == "t":
        return input(" You: ").strip()
    if choice:
        return choice
    return listen()


def check_prerequisites() -> bool:
    """Check Node.js and .env before we try to start anything.

    Without this check you would get fifty lines of traceback ending in
    `FileNotFoundError: [WinError 2]` instead of a readable message.
    """
    # 1) Node.js / npx - the Rohlik MCP server is a Node program.
    #    On Windows npx is called npx.cmd, so we try several variants.
    if not any(shutil.which(n) for n in ("npx", "npx.cmd", "npx.exe", "npx.bat")):
        print("   Could not find `npx` (part of Node.js).")
        print("   The Rohlik MCP server is a Node program; without Node.js it cannot start.")
        print()
        print("   1. Install Node.js LTS from https://nodejs.org")
        print("   2. CLOSE this terminal and open a new one (otherwise PATH is not refreshed)")
        print("   3. Verify with:  node --version")
        return False

    # 2) Credentials in .env
    missing = [
        name
        for name in ("OPENAI_API_KEY", "ROHLIK_USERNAME", "ROHLIK_PASSWORD")
        if not os.getenv(name)
    ]
    if missing:
        print(f"  Missing in the .env file: {', '.join(missing)}")
        print("   Copy .env.example to .env and fill in the values.")
        return False

    return True


async def main():
    if not check_prerequisites():
        return

    # Voice mode is enabled with a flag:  python main.py --voice
    voice_mode = "--voice" in sys.argv
    if voice_mode:
        from voice_input import check_available

        if not check_available():
            print("   Falling back to text mode.\n")
            voice_mode = False

    # --- Model ----------------------------------------------------------
    llm = ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-5.4-mini"))

    # --- MCP tools ------------------------------------------------------
    client = MultiServerMCPClient(ROHLIK_MCP)

    print("Connecting to the Rohlik MCP server (the first npx download may take a while)...")

    async with client.session("rohlik") as session:
        tools = await load_mcp_tools(session)
        print(f"✅ Loaded {len(tools)} tools from the Rohlik MCP server.\n")

        # --- Agent ------------------------------------------------------
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=SYSTEM_PROMPT,
            middleware=[
                HumanInTheLoopMiddleware(
                    interrupt_on=INTERRUPT_ON,
                    description_prefix="Requires your approval",
                )
            ],
            checkpointer=MemorySaver(),
        )

        # The same thread_id for the whole run = one continuous conversation.
        config = {
            "configurable": {"thread_id": "nakup-1"},
            "recursion_limit": 40, 
        }

        # --- Terminal chat ----------------------------------------------
        print("=" * 70)
        if voice_mode:
            print("Rohlik shopping assistant — VOICE MODE")
            print("Enter → speak → Enter. Approvals stay on the keyboard.")
        else:
            print("Rohlik shopping assistant — type what you want in the cart.")
        print("    The assistant speaks Czech, so talk to it in Czech. Examples:")
        print("      • dej mi do košíku mléko, 6 vajec a chleba")
        print("      • co mám v košíku?")
        print("      • chci uvařit svíčkovou pro 4 lidi, nakup suroviny")
        print("      • přidej moje nejčastěji kupované věci")
        print("    Exit: 'quit' or Ctrl+C")
        print("=" * 70)

        while True:
            user_input = get_user_input(voice_mode)

            if user_input.lower() in ("quit", "exit", "q", "konec"):
                print("\n The cart is ready, finish the purchase on rohlik.cz. Bye!")
                break
            if not user_input:
                continue  

            try:
                answer = await run_turn(agent, user_input, config)
                print(f"\n Assistant: {answer}")
            except Exception as e:
                print(f"\n Error: {e}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Stopped by the user.")
