from psycopg.rows import dict_row

from app.clients.embeddings import embed
from app.clients.reranker import rerank
from app.consts.db_queries import SEARCH_CHUNKS
from app.db.connection import connect

CANDIDATES = 10

def search(question: str, limit: int = 5) -> list[dict]:
    vector = embed([question], "query")[0]
    with connect() as connection:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                SEARCH_CHUNKS,
                {
                    "vector": str(vector),
                    "limit": CANDIDATES,
                },
            )
            candidates = cursor.fetchall()
    order = rerank(question, [candidate["content"] for candidate in candidates])
    return [candidates[index] for index in order[:limit]]
