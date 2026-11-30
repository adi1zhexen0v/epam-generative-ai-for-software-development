import requests

from app.core.config import RERANKER_URL

def rerank(query: str, texts: list[str]) -> list[int]:
    response = requests.post(
        f"{RERANKER_URL}/rerank",
        json={
            "query": query,
            "texts": texts,
        },
        timeout=60,
    )
    response.raise_for_status()
    ranks = sorted(response.json(), key=lambda rank: rank["score"], reverse=True)
    return [rank["index"] for rank in ranks]
