from pydantic import BaseModel

class UploadResponse(BaseModel):
    status: str
    inserted_count: int

class ErrorResponse(BaseModel):
    status: str
    error: str