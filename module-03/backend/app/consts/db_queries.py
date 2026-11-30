CREATE_SCHEMA = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS documents (
    id text PRIMARY KEY,
    type text NOT NULL,
    title text NOT NULL,
    url text NOT NULL,
    season integer,
    episode integer,
    entities text[] NOT NULL,
    appearances jsonb NOT NULL,
    revision_id integer NOT NULL
);

CREATE TABLE IF NOT EXISTS chunks (
    id text PRIMARY KEY,
    document_id text NOT NULL REFERENCES documents(id),
    section text NOT NULL,
    content text NOT NULL,
    embedding vector(384) NOT NULL
);

CREATE INDEX IF NOT EXISTS chunks_embedding_idx ON chunks USING hnsw (embedding vector_cosine_ops);
"""

TRUNCATE_TABLES = "TRUNCATE chunks, documents"

INSERT_DOCUMENT = """
INSERT INTO documents (id, type, title, url, season, episode, entities, appearances, revision_id)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

INSERT_CHUNK = """
INSERT INTO chunks (id, document_id, section, content, embedding)
VALUES (%s, %s, %s, %s, %s::vector)
"""

SEARCH_CHUNKS = """
SELECT
    chunks.id,
    chunks.section,
    chunks.content,
    chunks.embedding <=> %(vector)s::vector AS distance,
    documents.id AS document_id,
    documents.type,
    documents.title,
    documents.url,
    documents.season,
    documents.episode
FROM chunks
JOIN documents ON documents.id = chunks.document_id
ORDER BY chunks.embedding <=> %(vector)s::vector
LIMIT %(limit)s
"""
