from dataclasses import dataclass, field

from app.rag.entities import Query
from app.rag.enums import ContentType, Course, Language
from app.rag.generation import NOT_COVERED, generate_answer
from app.rag.retrieval import retrieve_context
from app.config import EMBEDDING_MODEL, GENERATION_MODEL

class RetrievalError(Exception): ...
class GenerationError(Exception): ...

def answer_question (
    question: str,
    course: Course,
    content_type: ContentType,
    language: Language
) -> str:
    query = Query(
        question,
        course,
        content_type,
        language
    )
    
    try: 
        retrieve_context(query,EMBEDDING_MODEL)
    except Exception as e:
        raise RetrievalError from e
    
    if not query.context:
        return "Sorry, this query is out of scope"

    try:
        answer = generate_answer(query,GENERATION_MODEL)
    except Exception as e:
        raise GenerationError from e
    
    return answer