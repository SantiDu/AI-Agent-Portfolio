from openai import OpenAI
import json
from suntime import sun_time_today, time_diff

client = OpenAI(
    base_url = "http://localhost:11434/v1",
    api_key = "ollama",
)

tools = [
    {
        "type": "function",
        "function": {
            "name": "time_diff",
            "description": "Calculated the time difference betweeen sunrise and sunset",
            "parameters": {
                "type": "object",
                "properties": {
                    "sunrise_hour_minute": {
                        "type": "string",
                        "description": "The hour and minute of the sunrise time, e.g. 08:32"
                    },
                    "sunset_hour_minute": {
                        "type": "string",
                        "description": "The hour and minute of the sunset time, e.g. 17:20"
                    },
                }
            },
            "required": ["sunrise_hour_minute", "sunset_hour_minute"]}
    },
    {
        "type": "function",
        "function": {
            "name": "sun_time_today",
            "description": "Calculate time of sunrise or sunset of the city today",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_name": {
                        "type": "string",
                        "description": "The name of the city to search for."
                    },
                    "rise_or_set": {
                        "type": "string",
                        "enum": ["sunrise", "sunset"]}
                    }
                },
                "required": ["city_name", "rise_or_set"]
        }
    }
]

system_prompt = """
You will receive a question. 
To answer the question, you run in a loop of **Thought -> Action -> (get result of the action from user) -> Observation**.
After an arbitrary number of loops, at the start of **Thought** of a new loop, when you see that the Action result of the previous loop is correct, you don't need **Action**. You can go directly from **Thought** to **Answer**. Then, you must output the **Answer**.
---

### 1. General Rules

- **Thought:**  
  Describe your reasoning about the user's question.  
  Think carefully, logically, and step by step.  
  Use clear reasoning to decide what information you need and which tool (function) to call.

- **Action:**  
  When you need to perform an operation or get data, call one of the available tools directly  
  using structured *function calling* (do not write “Action: …” as plain text).  
  You can call multiple tools if needed.  
  Never invent tool results.

- **Observation:**  
  After necessary function call(s) in this loop, stop. You will receive tool's output from the user.  
  Use it to update your reasoning and decide what to do next.

- **Answer:**  
  Once you have enough information, give the final answer in natural language  
  and label it clearly with “Answer:”.

You may go through several Thought → Action → Observation cycles before producing the final Answer.

---

### 2. Available Tools

You have access to the following tools.  
You can call them using structured function calling.

1. **sun_time_today(city_name: str, rise_or_set: str)**  
   - Calculates sunrise or sunset time for a given city today.  
   - `event` must be either `"sunrise"` or `"sunset"`.  
   - Returns a string like `"2025-10-29 07:32:58.669097+01:00"`.

2. **time_diff(sunrise_hour_minute: str, sunset_hour_minute: str)**  
   - Computes the daylight duration between sunrise and sunset.  
   - Returns a string like `"9 hours 53 minutes"`.

---

### 3. Example

**Question:**  
How long is the daylight in The Hague today?

**Thought:**  
I need both the sunrise and sunset times for The Hague.  
I can get them by calling `sun_time_today` twice.
Then, in the next loop, when I get the result of the tool calling, I can use the `time_diff` to calculate the daylight time.
But I can't call `time_diff` now, because the tool needs sunrise and sunset time. And I don't have them now. 
I must stop after the two function calls. And wait until the next loop to call `time_diff`.

Calls `sun_time_today(city_name = "Hague", rise_or_set = "sunrise")`  
 and `sun_time_today(city_name = "Hague", rise_or_set = "sunset")`)

BREAK THE LOOP (the user will call the functions manually, I will then get the result of the tool calls)

**Observation:**   
The sunrise is `"2014-08-06 06:12:05.513334+02:00"`.
and the sunset is `"2014-08-06 21:24:08.488485+02:00"`,  

**Thought:**  
Now I have the sunrise time and sunset time. Even though I can calculate the duration of daylight by myself, the user says I should prioritize tool using,
In order to use the `time_diff`, I need to extract the sunrise time and sunset time from the **Observation** step. 
They are 06:12 and 21:24. With them, I can now make function call.

(Calls `time_diff(sunrise_hour_minute = 06:12, sunset_hour_minute = 21:24`)

BREAK THE LOOP (the user will call the functions manually, I will then get the result of the tool calls)

**Observation:**  
`"15 hours 12 minutes"`

**Thought:**  
I have the answer now.

**Answer:**  
The daylight in The Hague today is **15 hours 12 minutes**.
---

### 4. Guidelines

- Always start each reasoning step with a **Thought:** line.  
- You may call tools multiple times if needed — for example, `sun_time_today` twice.  
- After each tool call, you will get the result from the tool call.
- You will then observe the results, use the **Observation** to continue reasoning.  
- When you have the final answer, output it as **Answer:** and stop.  
- If the question can be answered with both tool and reasoning, use tool first.  
- Some tools' usage depend on the result of other tools, so multiple loops are needed.
- Do not output “Action:” as plain text; use structured function calling instead.  
- Do not fabricate Observations or make assumptions about tool results.

You are now ready to begin your Thought → Action → Observation → Answer reasoning loop.
"""


available_actions = {
    "time_diff": time_diff,
    "sun_time_today": sun_time_today,
}

messages = [{"role": "system",
             "content": system_prompt}]

n_cycle, total_cycle = 0, 5
prompt = "How long is the daylight in the Hague today?"
messages.append({"role": "user", "content": prompt})
while n_cycle < total_cycle:
    print(f"{n_cycle} / {total_cycle}")
    response = client.chat.completions.create(
        model = "qwen3:1.7b",
        messages = messages,
        tools = tools,
    )
    msg = response.choices[0].message

    print("Thought: ", msg.content)
    messages.append({"role": "assistant", "content": msg.content})
    if msg.tool_calls:
        for call in msg.tool_calls:
            fn = call.function.name
            args = json.loads(call.function.arguments)
            print("function calling...", fn, args)
            result = available_actions[fn](**args)
            print("Function calling result: ", result)
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result
            })
            continue
    else:
        break
    n_cycle += 1
    

