# AI agents

Homework from the robot_dreams course on LLM agents. Each project has a more detailed
README in its folder.

- [01_llm-unit-converter](01_llm-unit-converter/): the model picks a unit conversion
  function, gets the result back and answers in plain language (OpenAI API).
- [02_scada-agent](02_scada-agent/): a read-only agent built in LangFlow on top of the
  monitoring history of a building with blue-green infrastructure. It answers in Czech
  or English.
- [03_rohlik-shopping-assistant](03_rohlik-shopping-assistant/): a ReAct agent in
  LangChain/LangGraph that turns a sentence into a Rohlik.cz shopping cart. It asks for
  approval before changing the cart and never pays for the order.

Each project reads its API keys from a `.env` file. Copy `.env.example` to `.env` and
fill in your own keys.
