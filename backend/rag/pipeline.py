"""
This file works with generation.py to serve generated content to the user on demand
"""
from dataclasses import dataclass
from pathlib import Path

from config import EMBEDDING_MODEL, GENERATION_MODEL
from rag.categorization import categorize
from rag.ingestion import chunk, convert, embed_chunks

from .generation import NOT_COVERED, build_instructions, generate_answer, generate_structured
from .models import ContentType, Course, Document, Language, Query
from .retrieval import retrieve_context, retrieve_topic_chunks

@dataclass
class ChatResult:
    answer: str
    in_scope: bool
    
def answer_question(
    question: str,
    course: Course,
    content_type: ContentType | None = None,
    language: Language | None = None,
) -> ChatResult:
    """Pipeline function for chatbot interface"""
    
    query = Query(
        question=question,
        course=course,
        content_type=content_type, # type: ignore
        language=language, # type: ignore
    )
    
    retrieve_context(query, EMBEDDING_MODEL)
    
    if not query.context:
        return ChatResult(answer=NOT_COVERED, in_scope=False)
    
    answer = generate_answer(query, GENERATION_MODEL)
    
    assert answer is not None
    
    if answer.strip().upper().startswith("IDK"): # type: ignore
        return ChatResult(answer=NOT_COVERED, in_scope=False)
    
    return ChatResult(answer=answer, in_scope=True) # type: ignore

def generate_study_content(schema, topics: list[str], course: Course, language: Language, exam_description: str, count: int | None = None):
    """Pipeline function for advanced content generation"""
    
    chunks = retrieve_topic_chunks(topics, course, schema, EMBEDDING_MODEL)

    if not chunks:
        return None

    messages = build_instructions(schema, ",".join(topics), course, language, exam_description, count or schema.batch_size, chunks)
    return generate_structured(schema, messages)

def ingest_uploads(files, course: Course, language: Language, content_type: ContentType) -> None:
    for f in files:
        doc = Document(
            path=Path(f.name),
            title=Path(f.name).stem,
            course=course,
            content_type=content_type,
            language=language,
            content=f.getvalue(),
        )
        
        convert(doc)
        chunk(doc)
        categorize(doc)
        embed_chunks(doc, EMBEDDING_MODEL)