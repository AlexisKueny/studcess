from __future__ import annotations

import logging

from config import open_router_client, supabase_client

from .models import Query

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

        query.context = res.data
    except Exception as e:
        logger.error("Error retrieving context: %s", e)
        raise 

    return query.context 