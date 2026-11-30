import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parents[3]
DATA_DIR = PROJECT_DIR / "data"

load_dotenv(PROJECT_DIR / ".env")

POSTGRES_HOST = os.environ["POSTGRES_HOST"]
POSTGRES_PORT = os.environ["POSTGRES_PORT"]
POSTGRES_USER = os.environ["POSTGRES_USER"]
POSTGRES_PASSWORD = os.environ["POSTGRES_PASSWORD"]
POSTGRES_DB = os.environ["POSTGRES_DB"]
EMBEDDINGS_URL = os.environ["EMBEDDINGS_URL"]
EMBEDDING_DIMENSION = int(os.environ["EMBEDDING_DIMENSION"])
RERANKER_URL = os.environ["RERANKER_URL"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
CORS_ORIGINS = os.environ["CORS_ORIGINS"].split(",")
