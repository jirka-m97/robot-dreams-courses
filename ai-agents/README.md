# AI agents

Homework projects on building LLM agents: tool calling, a low-code agent in
LangFlow and a ReAct agent in LangChain/LangGraph. Each project has its own
folder with a detailed README.

| # | Project | Tech | Description |
|---|---------|------|-------------|
| HW1 | [LLM Unit Converter](HW1/) | Python, OpenAI API | Tool/function calling: the model chooses a unit-conversion function, gets its result back and answers in natural language. |
| HW2 | [SCADA Agent](HW2/) | LangFlow, Docker, InfluxDB API | Read-only conversational agent over the time-series history of a building monitoring system (blue-green infrastructure). Answers in Czech or English. |
| HW3 | [Rohlik shopping assistant](HW3/) | Python, LangChain, LangGraph | ReAct agent that fills a Rohlik.cz shopping cart from a plain sentence, asking for human approval before it changes the cart. It never completes the purchase. |

## Repository structure

```
AI_agents/
├── HW1/   # HW_1.py, pyproject.toml, .env.example
├── HW2/   # LangFlow flow (flows/scada_agent.json), Dockerfile, docker-compose.yml
└── HW3/   # main.py, human_input.py, voice_input.py, pyproject.toml
```

Every project reads its API keys from a local `.env` file. Copy `.env.example`
to `.env` and fill in your own keys.
