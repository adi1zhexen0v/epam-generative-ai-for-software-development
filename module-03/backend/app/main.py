from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import CORS_ORIGINS
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag import answer

app = FastAPI(title="Mystery Archives API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
    }

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> dict:
    return answer(request.question)
