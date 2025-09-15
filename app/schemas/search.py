from pydantic import BaseModel
from typing import List

class SearchRequest(BaseModel):
    question: str
    top_k: int = 5

class SimilarDocument(BaseModel):
    id: int
    text: str
    score: float

class SearchResponse(BaseModel):
    status: str
    results: List[SimilarDocument]