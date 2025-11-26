from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="k")

# while True:
#     content = input("User: ")
#     chat_completion = client.chat.completions.create(
#         model="qwen2.5:0.5b",
#         messages=[{"role": "user", "content": content}],
#         max_tokens=25,
#     )
#     print("Bot:", chat_completion.choices[0].message.content)

messages = []
while True:
    content = input("User: ")
    messages.append({"role": "user", "content": content})
    chat_completion = client.chat.completions.create(
        model="qwen2.5:0.5b",
        messages=messages,
        max_tokens=25,
    )
    output = chat_completion.choices[0].message.content
    messages.append({"role": "assistant", "content": output})
    print("Bot:", output)