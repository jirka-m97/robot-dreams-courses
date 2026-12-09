# robot_dreams – course projects

Homework and projects from my robot_dreams courses.
Each course has its own folder and every project has its own README.
The full commit history of the original repositories is preserved.

## Courses

### [AI agents](ai-agents/) (2026)

| # | Project | Tech |
|---|---------|------|
| 01 | [LLM Unit Converter](ai-agents/01_llm-unit-converter/): tool/function calling with an LLM | Python, OpenAI API |
| 02 | [SCADA Agent](ai-agents/02_scada-agent/): conversational agent over building-monitoring time series | LangFlow, Docker, InfluxDB API |
| 03 | [Rohlik shopping assistant](ai-agents/03_rohlik-shopping-assistant/): ReAct agent that fills a shopping cart, with human approval | Python, LangChain, LangGraph |

### [Python for industrial automation](python-industrial-automation/) (Sep–Nov 2025)

| # | Project | Tech |
|---|---------|------|
| 01 | [Robot arm 3D trajectory viewer](python-industrial-automation/01_robot-trajectory-viewer/): live 3D view of a binary tracking stream | Python, Plotly, Dash |
| 02 | [Weather forecast viewer](python-industrial-automation/02_weather-forecast/): API fetch, CSV export and charts | Python, Tomorrow.io API, pandas, Seaborn |
| 03 | [Industrial ETL pipeline](python-industrial-automation/03_etl-pipeline-docker/): CSV → MongoDB in two Docker containers | Python, Docker, MongoDB |

## Repository structure

```
robot-dreams-courses/
├── ai-agents/
│   ├── 01_llm-unit-converter/
│   ├── 02_scada-agent/
│   └── 03_rohlik-shopping-assistant/
└── python-industrial-automation/
    ├── 01_robot-trajectory-viewer/
    ├── 02_weather-forecast/
    └── 03_etl-pipeline-docker/
```

Projects that call external APIs read their keys from a local `.env` file, which is
never committed. Where a project has a `.env.example`, copy it to `.env` and fill in
your own values.

## Origin

This repository merges the former repositories `AI_agents` and
`rd_python_industry_auto`. Code was only moved into folders, not changed.
