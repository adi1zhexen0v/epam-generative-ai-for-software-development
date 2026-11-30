import psycopg

from app.core.config import EMBEDDING_DIMENSION, POSTGRES_DB, POSTGRES_HOST, POSTGRES_PASSWORD, POSTGRES_PORT, POSTGRES_USER
from app.consts.db_queries import CREATE_SCHEMA

def connect() -> psycopg.Connection:
    return psycopg.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        dbname=POSTGRES_DB,
    )

def create_schema(connection: psycopg.Connection) -> None:
    connection.execute(CREATE_SCHEMA.format(dimension=EMBEDDING_DIMENSION))
