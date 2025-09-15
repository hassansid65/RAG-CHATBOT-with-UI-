from pydantic import BaseModel

class RagRequest(BaseModel):
    question: str
    top_k: int = 5

class RagResponse(BaseModel):
    answer: str
    sources: list[dict]  # List of similar documents