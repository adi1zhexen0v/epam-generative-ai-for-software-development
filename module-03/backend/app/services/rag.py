import re

from app.clients.llm import ask
from app.consts.prompts import SYSTEM_PROMPT, USER_PROMPT
from app.services.search import search

def format_source(result: dict) -> str:
    if result["type"] == "episode":
        return f"S{result['season']}E{result['episode']:02d} {result['title']} — {result['section']}"
    return f"{result['title']} ({result['type']}) — {result['section']}"

def generate(question: str) -> dict:
    results = search(question)
    sources = "\n\n".join(f"[{number}] {result['content']}" for number, result in enumerate(results, start=1))
    text = ask([
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "user",
            "content": USER_PROMPT.format(sources=sources, question=question),
        },
    ])
    cited = sorted({int(number) for number in re.findall(r"\[(\d+)\]", text) if 1 <= int(number) <= len(results)})
    return {
        "text": text,
        "results": results,
        "cited": cited,
    }

def answer(question: str) -> str:
    response = generate(question)
    if not response["cited"]:
        return response["text"]

    lines = [response["text"], "", "Sources:"]
    for number in response["cited"]:
        result = response["results"][number - 1]
        lines.append(f"[{number}] {format_source(result)}")
        lines.append(f"    {result['url']}")
    return "\n".join(lines)
