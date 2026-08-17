# Rohlik shopping assistant — a ReAct agent in LangChain/LangGraph

An agent that fills your shopping cart on **Rohlik.cz** from a plain sentence.
It does **not** complete the purchase — it only prepares the cart, you pay
yourself.

> The assistant itself talks Czech (Rohlik is a Czech grocery store and the
> whole product catalogue is in Czech), so the example conversations below are
> in Czech. The code, comments and terminal output are English.

```
You: dej mi do košíku mléko, 6 vajec a nějaký chleba

The agent searches (search_products) → picks concrete products → wants to add them
    APPROVAL 1/1
    Tool:       add_to_cart
    Arguments: { "products": [ {"product_id": 1294139, "quantity": 1}, ... ] }
    [a] Approve   [e] Edit   [r] Reject
Your choice: a

Assistant: Vložil jsem Mléko Kunín 1,5% (24,90 Kč), 6 vajec z podestýlky
   (59,90 Kč) a chléb Šumava (39,90 Kč). Košík má 124,70 Kč.
```

---

## 1. How this meets the assignment

| Requirement | How it is met |
|---|---|
| **Framework** | LangChain 1.x + LangGraph (`create_agent`, `MemorySaver`, `interrupt`) |
| **Agent type** | **ReAct** — `create_agent()` builds the classic ReAct loop: the model reasons → picks a tool → reads the result → repeats until it has an answer |
| **Tools** | **Dynamic MCP tools from official Rohlik endpoint** — not a single hand-written tool |
| **"Consider MCP instead of framework-specific tools"** | Met literally: the tools are loaded at runtime through `langchain-mcp-adapters` via the official Rohlik MCP bridge. There is not one `@tool` in the codebase |
| **Answers questions through an LLM** | OpenAI `gpt-5.4-mini` via `ChatOpenAI` |
| **Extra** | Human-in-the-loop approval (`HumanInTheLoopMiddleware`) before anything touches the cart |

---

## 2. Architecture

```mermaid
flowchart TD
    U["Terminal (chat loop)"] --> A

    subgraph A["create_agent() — ReAct loop"]
        M["model<br/>gpt-5.4-mini"] -->|"tool call"| H{{"🚦 HumanInTheLoop<br/>middleware"}}
        H -->|"add_to_cart /<br/>remove_from_cart"| P["pause →<br/>approval in the terminal"]
        H -->|"read-only tools"| T["🔧 tools node"]
        P -->|"approve / edit"| T
        P -->|"reject"| M
        T -->|"result"| M
    end

    A --> ANS["answer"]
    T <-->|"MCP protocol (stdio)"| S["mcp-remote bridge<br/>npx -y mcp-remote"]
    S <-->|"HTTPS headers"| R["Official Rohlik MCP<br/>https://mcp.rohlik.cz/mcp"]
    CP[("MemorySaver<br/>history + paused state")] -.-> A
```

### Three key ideas in the code

**a) The tools come from the official MCP server, not from the code**

```python
client = MultiServerMCPClient(ROHLIK_MCP)
async with client.session("rohlik") as session:
    tools = await load_mcp_tools(session)   # ← tools loaded dynamically, zero lines of our own
```

**b) One MCP session for the whole run — because the cart is state**

If we used `client.get_tools()`, every tool call would open a new MCP session and authenticate again. Keeping a single session open via `async with client.session(...)` ensures the remote cart state remains consistent across sequential calls.

**c) The checkpointer does two things at once**

`MemorySaver()` plus a stable `thread_id`:

- lets the agent be **paused and resumed** (human-in-the-loop)
- keeps the **conversation history** → the agent remembers what you talked about (you say "and add two more of those" and it knows what "those" means)

---

## 3. Tools from the official MCP server

| Group | Tools |
|---|---|
| **Shopping** | `search_products`, `add_to_cart`, `get_cart_content`, `remove_from_cart`, `get_shopping_list` |
| **Smart suggestions** | `get_frequent_items`, `get_meal_suggestions`, `get_discounted_items`, `get_shopping_scenarios` |
| **Orders** | `get_order_history`, `get_order_detail`, `get_upcoming_orders` |
| **Delivery and account** | `get_delivery_info`, `get_delivery_slots`, `get_account_data`, `get_premium_info`, `get_announcements`, `get_reusable_bags_info` |

**There is no tool for submitting or paying for an order** — the agent technically *cannot* complete a purchase even if it wanted to. That is the main safety guarantee, while the terminal approval step acts as the human safeguard.

---

## 4. Running it

```bash
# 0) prerequisites: Python 3.12+, Node.js (for npx mcp-remote), a Rohlik.cz account
uv venv
uv sync

# 1) fill in your credentials
cp .env.example .env
#    → open .env and fill in OPENAI_API_KEY, ROHLIK_USERNAME, ROHLIK_PASSWORD

# 2) run
uv run python main.py
```

On the first run `npx` downloads `mcp-remote` to bridge stdio to the official HTTPS endpoint.

### Things to try (in Czech — that is what the assistant speaks)

```
dej mi do košíku mléko, 6 vajec a chleba
co mám v košíku?
chci uvařit svíčkovou pro 4 lidi, nakup suroviny
přidej moje nejčastěji kupované věci
jsou dneska nějaké dobré slevy na maso?
kdy mi můžou doručit?
```

---

## 5. Files

| File | What is in it |
|---|---|
| `main.py` | System prompt, official MCP configuration via `mcp-remote`, agent assembly, chat loop |
| `human_input.py` | Rendering the approval dialog in the terminal |
| `voice_input.py` | Voice input (optional) — microphone → transcription → text |
| `inspect_mcp.py` | Helper script: prints the tools and info about the MCP server |
| `pyproject.toml` | Dependencies |
| `.env.example` | Configuration template (**never** hand in your `.env`) |

---

## 6. Voice input (optional)

The control scheme is "push to talk": **Enter** starts recording, **Enter** stops it and sends the audio for transcription. You can press `t` at any time and type the input by hand.

```
microphone → WAV in memory → OpenAI transcription (gpt-4o-transcribe) → text → agent
```

It uses the **same OpenAI key** as the agent, so there is nothing else to set up. The recording is never stored — it goes straight from memory to the API. Transcription is pinned to Czech, since that is what you dictate to the assistant.

**Approvals stay on the keyboard on purpose.** That is a safety decision: a misheard "yes" would mean the wrong goods in your cart. Voice is for dictating the shopping list, not for confirming actions.

---

## 7. ⚠️ Limitations and operational notes

1. **Official MCP server integration:**
   We connect to Rohlik's official endpoint (`https://mcp.rohlik.cz/mcp`) using `mcp-remote` bridge over stdio, passing credentials via custom HTTP headers (`rhl-email` and `rhl-pass`).

2. **Your Rohlik password sits in `.env` in plain text.**
   Do not put `.env` into git (it is in `.gitignore`) and do not hand it in.

3. **The agent may pick a different product than you expected.**
   That is what the approval step is for — check the `product_id` and the quantity before confirming. With `[e]` you can rewrite the arguments in the terminal.

4. **Model capability:**
   `gpt-5.4-mini` is recommended (set in `.env` via `OPENAI_MODEL`) to balance speed, cost, and tool-calling precision.

5. **Order minimums:**
   The minimum order value on Rohlik is 749 CZK for home delivery and 500 CZK for a Rohlik Point.

---

## 8. Sources

- [Official Rohlik MCP documentation](https://www.rohlik.cz/stranka/mcp-server)
- [Official Rohlik MCP endpoint](https://mcp.rohlik.cz/mcp)
- [LangChain — Agents](https://docs.langchain.com/oss/python/langchain/agents)
- [LangChain — Middleware / Human-in-the-loop](https://docs.langchain.com/oss/python/langchain/middleware)
- [langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters)
