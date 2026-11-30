from fastapi import FastAPI

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.rag import answer

app = FastAPI(title="Mystery Archives API")

@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
    }

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> dict:
    return answer(request.question)
