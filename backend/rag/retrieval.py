""""
File containing all the different retrieval methods for the RAG
"""

from __future__ import annotations

import logging
from typing import cast

from config import open_router_client, supabase_client

from .models import Course, Query

logger = logging.getLogger(__name__)


def retrieve_context(query: Query, embedding_model, K: int = 5, match_threshold: float = 0.5):
    # Embed the question
    try:
        res = open_router_client.embeddings.generate(
            input=query.question,
            model=embedding_model,
        )
        logger.debug("Question successfully embedded")
    except Exception as e:
        logger.error("Error embedding chunk: %s", e)
        raise

    if isinstance(res, str):
        raise RuntimeError(f"Unexpected embeddings response: {res[:200]}")
    question_embedding = res.data[0].embedding  # list of lists of floats

    # Call the retrieval database function
    try:
        res = supabase_client.rpc(
            "match_chunks",
            {
                "query_embedding": question_embedding,
                "match_threshold": match_threshold,
                "match_count": K,
                "course_filter": query.course,
                "embedding_model_filter": embedding_model,
                "content_type_filter": query.content_type,
                "language_filter": query.language,
            },
        ).execute()

        logger.debug("Retrieval success: %s", res.data)

        query.context = cast(list[dict], res.data)
    except Exception as e:
        logger.error("Error retrieving context: %s", e)
        raise 

    return query.context 

def retrieve_topic_chunks(topics: list[str], course: Course, schema, embedding_model: str) -> list[dict]:
    """Function for chunk retrieval by topic, takes the first chunk budget chunks at the start"""
    
    chunks = []
    
    for content_type, chunk_budget in schema.chunk_budget.items():
        res = (
            supabase_client.table("chunks")
            .select("content, heading_path, chunk_index, documents!inner(course, content_type)")
            .in_("topic",topics)
            .eq("embedding_model", embedding_model)
            .eq("documents.course", course.value)
            .eq("documents.content_type", content_type.value)
            .order("document_id")
            .order("chunk_index")
            .limit(chunk_budget)
            .execute()
        )
        for c in res.data:
            c["content_type"] = content_type.value # type: ignore
        chunks += res.data
    return chunks
