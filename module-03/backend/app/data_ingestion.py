import json
from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb

from app.db import connect, create_schema
from app.embeddings_client import embed

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CHUNK_SIZE = 1500

def load_documents() -> list[dict]:
    sources = json.loads((DATA_DIR / "sources.json").read_text(encoding="utf-8"))
    return [
        json.loads((DATA_DIR / "processed" / f"{source['type']}s" / f"{source['id']}.json").read_text(encoding="utf-8"))
        for source in sources
    ]

def split_section(text: str) -> list[str]:
    chunks = []
    current = []
    for line in text.split("\n"):
        if not line.strip():
            continue
        if current and len("\n".join(current + [line])) > CHUNK_SIZE:
            chunks.append("\n".join(current))
            current = []
        current.append(line)
    if current:
        chunks.append("\n".join(current))
    return chunks

def make_header(document: dict, section_title: str) -> str:
    if document["type"] == "episode":
        return f"{document['title']} (S{document['season']}E{document['episode']:02d}) — {section_title}"
    return f"{document['title']} ({document['type']}) — {section_title}"

def build_chunks(document: dict) -> list[dict]:
    chunks = []
    for section_number, section in enumerate(document["sections"]):
        header = make_header(document, section["title"])
        for chunk_number, text in enumerate(split_section(section["text"])):
            chunks.append({
                "id": f"{document['id']}:{section_number:02d}:{chunk_number}",
                "document_id": document["id"],
                "section": section["title"],
                "content": f"{header}\n\n{text}",
            })
    return chunks

def insert_data(connection: psycopg.Connection, documents: list[dict], chunks: list[dict], vectors: list[list[float]]) -> None:
    connection.execute("TRUNCATE chunks, documents")
    with connection.cursor() as cursor:
        cursor.executemany(
            """
            INSERT INTO documents (id, type, title, url, season, episode, entities, appearances, revision_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            [
                (
                    document["id"],
                    document["type"],
                    document["title"],
                    document["url"],
                    document.get("season"),
                    document.get("episode"),
                    document.get("entities", []),
                    Jsonb(document.get("appearances", [])),
                    document["revision_id"],
                )
                for document in documents
            ],
        )
        cursor.executemany(
            """
            INSERT INTO chunks (id, document_id, section, content, embedding)
            VALUES (%s, %s, %s, %s, %s::vector)
            """,
            [
                (
                    chunk["id"],
                    chunk["document_id"],
                    chunk["section"],
                    chunk["content"],
                    str(vector),
                )
                for chunk, vector in zip(chunks, vectors)
            ],
        )

def main() -> None:
    documents = load_documents()
    chunks = []
    for number, document in enumerate(documents, start=1):
        chunks.extend(build_chunks(document))
        print(f"[{number}/{len(documents)}] {document['id']} CHUNKED")

    print(f"EMBEDDING {len(chunks)} chunks...")
    vectors = embed([chunk["content"] for chunk in chunks], "document")
    print("EMBEDDED")

    with connect() as connection:
        create_schema(connection)
        insert_data(connection, documents, chunks, vectors)
    print(f"Done: {len(documents)} documents, {len(chunks)} chunks inserted.")

if __name__ == "__main__":
    main()
