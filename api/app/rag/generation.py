from __future__ import annotations

import logging

from app.config import open_router_client

from .models import Query

logger = logging.getLogger(__name__)

def prompt_model(query: Query, generative_model):
    # TODO: Make it a variable to select prompt templates inside a JSON file
    RAG_PROMPT = """
    This is an evaluation. Follow the instructions to the letter.

    Use ONLY the context:
    {context}

    To answer the question:
    {question}

    Answer only and only with either True or False or IDK in the case the answer is out of bounds.
    No other kind of answer is allowed.
    """.strip()

    question = query.question
    context = query.context
    prompt = RAG_PROMPT.format(context=context, question=question)

    try:
        response = open_router_client.chat.send(
            model=generative_model,
            messages=[{
                "content": f"{prompt}",
                "role": "system",
            }],
        )
        logger.debug(response.choices[0].message.content)

        query.answer = response.choices[0].message.content
    except Exception as e:
        logger.error("Error prompting model: %s", e)
        raise 

    return query.answer  