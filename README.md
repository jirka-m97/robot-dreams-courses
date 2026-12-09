# robot_dreams course projects

Homework from two robot_dreams courses. Every project has its own folder with a README.

## AI agents (2026)

- [01_llm-unit-converter](ai-agents/01_llm-unit-converter/): unit conversion through
  tool calling with the OpenAI API.
- [02_scada-agent](ai-agents/02_scada-agent/): a LangFlow agent that answers questions
  about time series from a building monitoring system.
- [03_rohlik-shopping-assistant](ai-agents/03_rohlik-shopping-assistant/): a ReAct agent
  in LangChain/LangGraph that fills a Rohlik.cz shopping cart and asks before every change.

## Python for industrial automation (Sep-Nov 2025)

- [01_robot-trajectory-viewer](python-industrial-automation/01_robot-trajectory-viewer/):
  3D trajectory of a robotic arm from a binary tracking stream (Plotly, Dash).
- [02_weather-forecast](python-industrial-automation/02_weather-forecast/): forecast from
  the Tomorrow.io API, saved to CSV and plotted.
- [03_etl-pipeline-docker](python-industrial-automation/03_etl-pipeline-docker/): a Python
  ETL script that loads a CSV into MongoDB, each running in its own Docker container.

API keys go into a local `.env` file, which is not part of the repository. Where there is
a `.env.example`, copy it to `.env` and fill in your own keys.
