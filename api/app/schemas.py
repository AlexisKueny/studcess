from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from app.rag.models import ContentType, Course, Language

class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    course: Course
    content_type: ContentType = ContentType.THEORY
    language: Language

class SourceOut(BaseModel):
    content: str | None = None
    heading_path: str | None = None
    pages: list[int] | None = None
    similarity: float | None = None

class ChatResponse(BaseModel):
    answer: str
    in_scope: bool
    sources: list[SourceOut] = []

class UploadResponse(BaseModel):
    job_id: UUID
    file_hash: str
    status: Literal["queued"] = "queued"

class JobStatus(BaseModel):
    id: UUID
    status: Literal["queued", "processing", "ready", "failed"]
    error: str | None = None

class DocumentOut(BaseModel):
    id: UUID
    title: str
    course: Course
    content_type: ContentType
    language: Language
    page_count: int | None = None