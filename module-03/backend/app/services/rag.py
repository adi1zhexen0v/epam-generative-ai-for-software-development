import re

from app.clients.llm import ask
from app.consts.prompts import SYSTEM_PROMPT, USER_PROMPT
from app.services.search import search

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

def answer(question: str) -> dict:
    response = generate(question)
    sources = []
    for number in response["cited"]:
        result = response["results"][number - 1]
        sources.append({
            "number": number,
            "title": result["title"],
            "type": result["type"],
            "section": result["section"],
            "season": result["season"],
            "episode": result["episode"],
            "url": result["url"],
            "chunk_id": result["id"],
            "content": result["content"].partition("\n\n")[2],
        })
    return {
        "answer": response["text"],
        "sources": sources,
    }
