from __future__ import annotations

from dataclasses import dataclass, field

from app.config import EMBEDDING_MODEL, GENERATION_MODEL

from .generation import NOT_COVERED, generate_answer
from .models import ContentType, Course, Language, Query
from .retrieval import retrieve_context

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
    query = Query(
        question=question,
        course=course,
        content_type=content_type,
        language=language,
    )
    
    retrieve_context(query, EMBEDDING_MODEL)
    
    if not query.context:
        return ChatResult(answer=NOT_COVERED, in_scope=False)
    
    answer = generate_answer(query, GENERATION_MODEL)
    if answer.strip().upper().startswith("IDK"):
        return ChatResult(answer=NOT_COVERED, in_scope=False)
    
    return ChatResult(answer=answer, in_scope=True)