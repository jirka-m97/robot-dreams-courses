# AI agents

Homework from the robot_dreams course on building LLM agents: tool calling, a
low-code agent in LangFlow and a ReAct agent in LangChain/LangGraph. Each project
has its own folder with a detailed README.

| # | Project | Tech | Description |
|---|---------|------|-------------|
| 01 | [LLM Unit Converter](01_llm-unit-converter/) | Python, OpenAI API | Tool/function calling: the model chooses a unit-conversion function, gets its result back and answers in natural language. |
| 02 | [SCADA Agent](02_scada-agent/) | LangFlow, Docker, InfluxDB API | Read-only conversational agent over the time-series history of a building monitoring system (blue-green infrastructure). Answers in Czech or English. |
| 03 | [Rohlik shopping assistant](03_rohlik-shopping-assistant/) | Python, LangChain, LangGraph | ReAct agent that fills a Rohlik.cz shopping cart from a plain sentence, asking for human approval before it changes the cart. It never completes the purchase. |

```
ai-agents/
├── 01_llm-unit-converter/          # HW_1.py, pyproject.toml, .env.example
├── 02_scada-agent/                 # LangFlow flow (flows/scada_agent.json), Dockerfile, docker-compose.yml
└── 03_rohlik-shopping-assistant/   # main.py, human_input.py, voice_input.py, pyproject.toml
```

Every project reads its API keys from a local `.env` file: copy `.env.example`
to `.env` and fill in your own keys.
