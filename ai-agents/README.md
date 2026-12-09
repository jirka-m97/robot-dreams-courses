# AI agents

Homework from the robot_dreams course on building agents with large language models.
The three projects go step by step from the simplest case, where a model calls one
Python function, to an agent that plans several steps, uses an external MCP server and
waits for a human to approve what it does.

Each project has a detailed README in its folder with the architecture, the tools the
agent can use and instructions for running it.

## 01_llm-unit-converter

[01_llm-unit-converter](01_llm-unit-converter/) shows the basic principle of tool calling
with the OpenAI API. The model gets a question such as "how many pounds is 5 kg" and a
list of conversion functions for weight, length, temperature, volume, speed and area. It
decides which one to call, the script runs it in Python, sends the result back and the
model writes the final answer.

## 02_scada-agent

[02_scada-agent](02_scada-agent/) is a read-only agent built in LangFlow over the
monitoring system of a building with blue-green infrastructure: a green roof, a green
facade and rainwater and greywater reuse. The user asks in plain Czech or English, for
example how much rain fell in a given week. The agent finds the matching measurement
point in its tag catalogue, queries the SCADA history API backed by InfluxDB and answers
with one sentence containing the value and its unit. The flow runs in Docker.

## 03_rohlik-shopping-assistant

[03_rohlik-shopping-assistant](03_rohlik-shopping-assistant/) is a ReAct agent in
LangChain and LangGraph that fills a shopping cart on Rohlik.cz from a plain sentence.
It works with the shop's official MCP server, searches for products, picks specific
items and adds them to the cart. Before it adds or removes anything, it stops and asks
the user to approve or reject the step, and items it wants to add can also be edited.
The MCP server has no tool for placing an order, so the agent cannot finish a purchase.
Voice input is optional.

## Running

Each project reads its API keys from a `.env` file. Copy `.env.example` to `.env` in the
project folder and fill in your own keys. The requirements and exact commands are in the
README of each project.
