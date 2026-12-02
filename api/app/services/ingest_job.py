import logging
from datetime import datetime, timezone
from uuid import UUID

from app.config import supabase_client
from app.rag.models import Document
from app.rag.ingestion import chunk, convert, embed_chunks

logger = logging.getLogger(__name__)

def run_ingestion_job(doc: Document, embedding_model: str) -> None:
    logger.info("Starting ingestion job")
    
    try:
        convert(doc)
        chunk(doc,embedding_model)
        embed_chunks(doc,embedding_model)
    except Exception:
        logger.exception("Ingestion failed")

