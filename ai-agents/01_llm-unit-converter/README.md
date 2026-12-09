# LLM Unit Converter

A Python script that calls an LLM API (OpenAI) and uses tool calling (function calling)
to convert units. The model decides which function to call, the result is returned to
the LLM, and it produces the final answer in natural language.

## How it works

1. The user query is sent to the model along with the list of available tools.
2. The model decides whether and which tool to call (`tool_choice="auto"`).
3. The script runs the corresponding Python function and sends the result back to the model.
4. The model returns a final answer based on the function output.

## Available tools

- `convert_weight` – kilograms → pounds, ounces, stones
- `convert_length` – meters → feet, inches, yards, miles
- `convert_temperature` – Celsius → Fahrenheit, Kelvin
- `convert_volume` – liters → gallons, quarts, pints, fluid ounces
- `convert_speed` – km/h → mph, knots
- `convert_area` – m² → square feet, square yards, acres

## Setup

Install dependencies (using uv):

\`\`\`bash
uv sync
\`\`\`

Create a `.env` file in the root directory and add your OpenAI API key:

\`\`\`
OPENAI_API_KEY=sk-...
\`\`\`

## Usage

\`\`\`bash
uv run HW_1.py
\`\`\`

Edit the query in the `messages` section at the bottom of the script, for example:

\`\`\`python
{"role": "user", "content": "How many feet is 100 meters?"}
\`\`\`

## Technologies used

- Python 3.12+
- OpenAI Python SDK
- python-dotenv
- uv (package manager)