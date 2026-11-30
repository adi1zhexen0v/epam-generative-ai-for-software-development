from pydantic import BaseModel, ConfigDict, Field

class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(min_length=1, max_length=500)

class Source(BaseModel):
    number: int
    title: str
    type: str
    section: str
    season: int | None
    episode: int | None
    url: str
    chunk_id: str
    content: str

class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
