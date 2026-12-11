
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)

response = client.chat.completions.create(
    model = "llama-3.2-3b-instruct",
    messages=[
        {
            "role": "user",
            "content": "Capital de España ?"
        }
    ]
)

print(
    response.choices[0].message.content
)