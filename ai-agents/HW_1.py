import os
import json
from openai import OpenAI
from pprint import pprint
from dotenv import load_dotenv

# Load environment variables (OpenAI API key)
load_dotenv()

# Initialize OpenAI client
client = OpenAI(
    api_key=os.environ.get("OPENAI_API_KEY"),
)


# Function Implementations
def convert_weight(kilograms: float, unit: str):
    conversions = {
        "pounds": kilograms * 2.20462,
        "ounces": kilograms * 35.274,
        "stones": kilograms * 0.157473,
    }
    result = conversions.get(unit)
    return {"kilograms": kilograms, "unit": unit, "result": result}

def convert_length(meters: float, unit: str):
    conversions = {
        "feet": meters * 3.28084,
        "inches": meters * 39.3701,
        "yards": meters * 1.09361,
        "miles": meters * 0.000621371,
    }
    result = conversions.get(unit)
    return {"meters": meters, "unit": unit, "result": result}

def convert_temperature(celsius: float, unit: str):
    conversions = {
        "fahrenheit": celsius * 9 / 5 + 32,
        "kelvin": celsius + 273.15,
    }
    result = conversions.get(unit)
    return {"celsius": celsius, "unit": unit, "result": result}

def convert_volume(liters: float, unit: str):
    conversions = {
        "gallons": liters * 0.264172,
        "quarts": liters * 1.05669,
        "pints": liters * 2.11338,
        "fluid_ounces": liters * 33.814,
    }
    result = conversions.get(unit)
    return {"liters": liters, "unit": unit, "result": result}

def convert_speed(kmh: float, unit: str):
    conversions = {
        "mph": kmh * 0.621371,
        "knots": kmh * 0.539957,
        "meters_per_second": kmh * 0.277778,
    }
    result = conversions.get(unit)
    return {"kmh": kmh, "unit": unit, "result": result}

def convert_area(square_meters: float, unit: str):
    conversions = {
        "square_feet": square_meters * 10.7639,
        "square_yards": square_meters * 1.19599,
        "acres": square_meters * 0.000247105,
    }
    result = conversions.get(unit)
    return {"square_meters": square_meters, "unit": unit, "result": result}


# Define custom tools
tools = [
    {
        "type": "function",
        "function": {
            "name": "convert_weight",
            "description": "Use this function to convert a weight in kilograms to an imperial unit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "kilograms": {
                        "type": "number",
                        "description": "The weight in kilograms, e.g. 80",
                    },
                    "unit": {
                        "type": "string",
                        "description": "The imperial unit to convert to.",
                        "enum": ["pounds", "ounces", "stones"],
                    },
                },
                "required": ["kilograms", "unit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_length",
            "description": "Use this function to convert a length in meters to an imperial unit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "meters": {
                        "type": "number",
                        "description": "The length in meters, e.g. 100",
                    },
                    "unit": {
                        "type": "string",
                        "description": "The imperial unit to convert to.",
                        "enum": ["feet", "inches", "yards", "miles"],
                    },
                },
                "required": ["meters", "unit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_temperature",
            "description": "Use this function to convert a temperature in Celsius to another unit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "celsius": {
                        "type": "number",
                        "description": "The temperature in Celsius, e.g. 20",
                    },
                    "unit": {
                        "type": "string",
                        "description": "The unit to convert to.",
                        "enum": ["fahrenheit", "kelvin"],
                    },
                },
                "required": ["celsius", "unit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_volume",
            "description": "Use this function to convert a volume in liters to an imperial unit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "liters": {
                        "type": "number",
                        "description": "The volume in liters, e.g. 5",
                    },
                    "unit": {
                        "type": "string",
                        "description": "The imperial unit to convert to.",
                        "enum": ["gallons", "quarts", "pints", "fluid_ounces"],
                    },
                },
                "required": ["liters", "unit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_speed",
            "description": "Use this function to convert a speed in km/h to another unit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "kmh": {
                        "type": "number",
                        "description": "The speed in kilometers per hour, e.g. 100",
                    },
                    "unit": {
                        "type": "string",
                        "description": "The unit to convert to.",
                        "enum": ["mph", "knots", "meters_per_second"],
                    },
                },
                "required": ["kmh", "unit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "convert_area",
            "description": "Use this function to convert an area in square meters to an imperial unit.",
            "parameters": {
                "type": "object",
                "properties": {
                    "square_meters": {
                        "type": "number",
                        "description": "The area in square meters, e.g. 50",
                    },
                    "unit": {
                        "type": "string",
                        "description": "The imperial unit to convert to.",
                        "enum": ["square_feet", "square_yards", "acres"],
                    },
                },
                "required": ["square_meters", "unit"],
            },
        },
    },
]

available_functions = {
    "convert_weight": convert_weight,
    "convert_length": convert_length,
    "convert_temperature": convert_temperature,
    "convert_volume": convert_volume,
    "convert_speed": convert_speed,
    "convert_area": convert_area,
}


# Function to process messages and handle function calls
def get_completion_from_messages(messages, model="gpt-5.4-nano"):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=tools,  # Custom tools
        tool_choice="auto",  # Allow AI to decide if a tool should be called
    )

    response_message = response.choices[0].message

    print("First response:", response_message)

    if response_message.tool_calls:
        # Find the tool call content
        tool_call = response_message.tool_calls[0]

        # Extract tool name and arguments
        function_name = tool_call.function.name
        function_args = json.loads(tool_call.function.arguments)
        tool_id = tool_call.id

        messages.append(
            {
                "role": "assistant",
                "tool_calls": [
                    {
                        "id": tool_id,
                        "type": "function",
                        "function": {
                            "name": function_name,
                            "arguments": json.dumps(function_args),
                        },
                    }
                ],
            }
        )

        # Call the function
        function_to_call = available_functions[function_name]
        function_response = function_to_call(**function_args)

        print(function_response)

        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_id,
                "name": function_name,
                "content": json.dumps(function_response),
            }
        )

        # Second call to get final response based on function output
        second_response = client.chat.completions.create(
            model=model, messages=messages, tools=tools, tool_choice="auto"
        )
        final_answer = second_response.choices[0].message

        print("Second response:", final_answer)
        return final_answer

    return "No relevant function call found."


# Example usage
messages = [
    {"role": "system", "content": "You are a helpful AI assistant. Reply in plain text, do not use Markdown formatting."},
    {"role": "user", "content": "What is 20 degrees Celsius in Fahrenheit?"},
]

response = get_completion_from_messages(messages)
print("--- Full response: ---")
pprint(response)
print("--- Response text: ---")
print(response.content)