from openai import OpenAI

from app.core.config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

def ask(messages: list[dict]) -> str:
    response = client.chat.completions.create(
        model="gpt-6-luna",
        messages=messages,
        reasoning_effort="none",
    )
    return response.choices[0].message.content
