import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

EMBEDDINGS_URL = os.environ["EMBEDDINGS_URL"]
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
BATCH_SIZE = 32

def embed(texts: list[str], text_type: str = "document") -> list[list[float]]:
    if text_type == "query":
        texts = [QUERY_PREFIX + text for text in texts]
    vectors = []
    for start in range(0, len(texts), BATCH_SIZE):
        response = requests.post(
            f"{EMBEDDINGS_URL}/embed",
            json={
                "inputs": texts[start:start + BATCH_SIZE],
            },
            timeout=60,
        )
        response.raise_for_status()
        vectors.extend(response.json())
    return vectors

if __name__ == "__main__":
    vector = embed(["Hello, world!"])[0]
    print(f"Vector size: {len(vector)}")
    print(vector[:10])
