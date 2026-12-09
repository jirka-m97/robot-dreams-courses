# robot_dreams course projects

Homework from two robot_dreams courses I took. One is about building agents on top of
large language models, the other about using Python in industrial automation and
process control. Each course has its own folder, and every project in it has a README
that explains what it does and how to run it.

## AI agents (2026)

The course went from calling a model with tools, through low-code agents, to a full
ReAct agent with human approval. Details are in [ai-agents](ai-agents/).

- [01_llm-unit-converter](ai-agents/01_llm-unit-converter/): a script that lets an
  OpenAI model call Python functions for unit conversion. The model picks the function,
  the script runs it and the model turns the result into a normal answer.
- [02_scada-agent](ai-agents/02_scada-agent/): an agent built in LangFlow that answers
  questions about the measurement history of a building with blue-green infrastructure.
  It finds the right sensor in its catalogue, queries the SCADA history API and answers
  with the value and unit, in Czech or English. Runs in Docker.
- [03_rohlik-shopping-assistant](ai-agents/03_rohlik-shopping-assistant/): a ReAct agent
  in LangChain and LangGraph that turns a sentence like "milk, six eggs and some bread"
  into a shopping cart on Rohlik.cz through the shop's MCP server. Every change to the
  cart has to be approved, and the agent never pays.

## Python for industrial automation (Sep-Nov 2025)

The course covered reading data from devices, working with APIs and moving data into
databases with Docker. Details are in
[python-industrial-automation](python-industrial-automation/).

- [01_robot-trajectory-viewer](python-industrial-automation/01_robot-trajectory-viewer/):
  decodes a binary tracking stream from a robotic arm and draws its 3D trajectory, either
  as a static chart or as a Dash app that updates while the file grows.
- [02_weather-forecast](python-industrial-automation/02_weather-forecast/): downloads an
  hourly forecast for Kladno from the Tomorrow.io API, saves it to CSV and plots
  temperature, humidity, wind and precipitation.
- [03_etl-pipeline-docker](python-industrial-automation/03_etl-pipeline-docker/): a small
  ETL pipeline in two Docker containers. A Python script cleans a CSV dataset of concrete
  mixtures and loads it into a MongoDB time-series collection.

## API keys

Projects that use an external API read the keys from a local `.env` file, which is not
part of the repository. Where a project has a `.env.example`, copy it to `.env` and fill
in your own keys.
