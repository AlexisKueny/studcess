from enum import Enum

import hashlib
from dataclasses import dataclass
from pathlib import Path
from uuid import UUID

from docling_core.types.doc.document import DoclingDocument
from ftfy.fixes import remove_control_chars
from pydantic import ConfigDict, Field, field_validator, with_config

from .prompts import MCQ_PAGE_PROMPT, MOCK_EXAM_PROMPT, OPEN_QUESTION_PAGE_PROMPT, THEORY_PAGE_PROMPT, TRUE_FALSE_PAGE_PROMPT

# --------- Enums ------------
class ContentType(str, Enum):
    THEORY = "theory"
    EXERCISES = "exercises"
    EXAM = "exam"

class Course(str, Enum):
    CALCULUS = "calculus"
    PROGRAMMING = "programming"
    COMPUTER_ARCHITECTURE = "computer_architecture"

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
    content: bytes | None = None

    # Set after docling document has been generated
    docling_doc: DoclingDocument | None = None

    # Returned by DB insert
    id: UUID | None = None

    def __post_init__(self):
        data = self.content if self.content is not None else self.path.read_bytes()
        self.file_hash = hashlib.sha256(data).hexdigest()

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
    embedding_model: str | None = None  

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
    content_type: ContentType | None
    language: Language | None
    expected: str | None = None 
    context: list[dict] | None = None
    answer: str | None = None  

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
    
# -------- Content generation -----------------
STRICT = ConfigDict(extra="forbid", str_strip_whitespace=True, str_min_length=1)

@dataclass
class GeneratedContent:
    @field_validator("*", mode="before")
    @classmethod
    def clean_text(cls, value):
        if isinstance(value, str):
            return remove_control_chars(value)
        if isinstance(value, list):
            return [remove_control_chars(v) if isinstance(v, str) else v for v in value]
        return value

# Exercises
@with_config(STRICT)
@dataclass
class MCQ(GeneratedContent):
    question: str = Field()
    options: list[str] = Field(min_length=4, max_length=4)
    answer: str = Field()
    explanation: str = Field()

    def __post_init__(self):
        if self.answer not in self.options:
            raise ValueError("answer must be in one of the options")

@with_config(STRICT)
@dataclass
class OpenQuestion(GeneratedContent):
    question: str
    answer: str
    explanation: str

# Theory
@with_config(STRICT)
@dataclass
class Section(GeneratedContent):
    title: str
    content: str
    diagrams: list[str] | None

@with_config(STRICT)
@dataclass
class TheoryPage(GeneratedContent):
    template = THEORY_PAGE_PROMPT
    chunk_budget = {ContentType.THEORY: 10}
    batch_size = 1

    title: str
    sections: list[Section] = Field(min_length=1)

@with_config(STRICT)
@dataclass
class MCQBatch(GeneratedContent):
    template = MCQ_PAGE_PROMPT
    chunk_budget = {ContentType.EXERCISES: 10, ContentType.THEORY: 5}
    batch_size = 5

    questions: list[MCQ]
    
@with_config(STRICT)
@dataclass
class TrueFalse(GeneratedContent):
    statement: str
    answer: bool
    explanation: str
    
@with_config(STRICT)
@dataclass
class TrueFalseBatch(GeneratedContent):
    template = TRUE_FALSE_PAGE_PROMPT
    chunk_budget = {ContentType.EXERCISES: 10, ContentType.THEORY: 5}
    batch_size = 5

    questions: list[TrueFalse]

@with_config(STRICT)
@dataclass
class OpenQuestionBatch(GeneratedContent):
    template = OPEN_QUESTION_PAGE_PROMPT
    chunk_budget = {ContentType.EXERCISES: 10, ContentType.THEORY: 5}
    batch_size = 2

    questions: list[OpenQuestion]
    
@with_config(STRICT)
@dataclass
class ExamQuestion(GeneratedContent):
    title: str
    points: float | None
    content: MCQ | OpenQuestion | TrueFalseBatch

@with_config(STRICT)
@dataclass
class MockExam(GeneratedContent):
    title: str
    duration_minutes: int | None
    instructions: str
    questions: list[ExamQuestion] = Field(min_length=1)
    
    template = MOCK_EXAM_PROMPT
    chunk_budget = {ContentType.EXAM: 30}
    batch_size = 1
    
SCHEMAS = {
    "mcq": MCQBatch,
    "open": OpenQuestionBatch,
    "theory": TheoryPage,
}