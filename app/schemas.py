from pydantic import BaseModel
from typing import List

class ChunkCitation(BaseModel):
    id: str
    text: str
    page_number: int
    score: float

class AskRequest(BaseModel):
    question: str
    top_k: int = 5

class AnswerResponse(BaseModel):
    question: str
    answer: str
    citations: List[ChunkCitation]

class UploadResponse(BaseModel):
    message: str
    document_id: str
    chunks_processed: int
