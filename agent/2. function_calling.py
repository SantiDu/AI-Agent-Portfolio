from suntime import sun_time_today
from openai import OpenAI
import json

client = OpenAI(
    base_url = "http://localhost:11434/v1",
    api_key = "ollama",
)

tools = [
    {
        "type": "function",
        "function": {
            "name": "sun_time_today",
            "description": "Calculate time of sunrise or sunset of the city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_name": {
                        "type": "string",
                        "description": "The name of the city to search for."
                    },
                    "rise_or_set": {
                        "type": "string",
                        "enum": ["sunrise", "sunset"]
                    }
                },
                "required": ["city_name", "rise_or_set"]
            }
        }
    }
]

response = client.chat.completions.create(
    model="qwen3:0.6b",
    messages=[{"role": "user", 
			   "content": "What is the sunrise time in the Hague?"}],
    tools=tools,
)

args = response.choices[0].message.tool_calls[0].function.arguments
params = json.loads(args)
print(sun_time_today(**params))
