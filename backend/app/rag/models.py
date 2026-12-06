from enum import Enum

import hashlib
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from docling_core.types.doc.document import DoclingDocument
from postgrest.types import JSON

# --------- Enums ------------
class ContentType(str, Enum):
    THEORY = "theory"
    EXERCISES = "exercises"
    EXAM = "exam"

class Course(str, Enum):
    CALCULUS = "calculus"
    PROGRAMMING = "programming"

class Language(str, Enum):
    FRENCH = "fr"
    ENGLISH = "en"
    
# --------- Classes ------------
@dataclass
class Document:
    # Base information
    path: Path
    title: str
    course: Course
    content_type: ContentType
    language: Language
    page_count: int | None = None
    file_hash: str | None = None
    chunks: list[Chunk] | None = None

    # Set after docling document has been generated
    docling_doc: DoclingDocument | None = None

    # Returned by DB insert
    id: UUID | None = None

    def __post_init__(self):
        self.file_hash = hashlib.sha256(self.path.read_bytes()).hexdigest()

    @property
    def row(self) -> dict:
        return {
            "title": self.title,
            "source_path": self.path.as_posix(),
            "file_hash": self.file_hash,
            "course": self.course.value,
            "content_type": self.content_type.value,
            "language": self.language.value,
            "page_count": self.page_count,
        }

@dataclass
class Chunk:
    # 1. Fill out when the chunk gets chunks
    document: Document
    chunk_index: int
    content: str
    pages: list[int] | None = None  # Set converted to list
    heading_path: str | None = None  # Path of md headings: Chapter 4 > Lists > List comprehensions
    topic: str | None = None

    # 2. Fill out when we apply the embedding model
    embedding: list[float] | None = None
    embedding_model: str | None = None  # The embedding model used to generate the embedding

    @property
    def embedded_text(self) -> str:
        header = [self.document.title]

        if self.heading_path:
            header.append(self.heading_path)

        return "\n".join(header) + "\n\n" + self.content

    @property
    def content_hash(self) -> str:
        return hashlib.sha256(self.content.encode("utf-8")).hexdigest()

    @property
    def row(self) -> dict:
        return {
            "document_id": str(self.document.id),
            "chunk_index": self.chunk_index,
            "content": self.content,
            "embedded_text": self.embedded_text,
            "heading_path": self.heading_path,
            "topic": self.topic,
            "pages": self.pages,
            "content_hash": self.content_hash,
            "embedding": self.embedding,
            "embedding_model": self.embedding_model,
        }

@dataclass
class Query:
    question: str
    course: Course
    content_type: ContentType
    language: Language
    expected: str | None = None  # CHANGED: was required; a live user question has no expected answer
    context: JSON | None = None
    answer: str | None = None  # CHANGED: was `answer = None` (a class attribute, not a field)

    # Evaluation models
    embedding_model: str | None = None
    generation_model: str | None = None

    # Eval
    correct: bool | None = None


@dataclass
class Result:
    expected: str
    answer: str
    embedding_model: str
    generation_model: str
    correct: bool
    
