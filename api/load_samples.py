import sys
from pathlib import Path

from app.config import EMBEDDING_MODEL, supabase_client
from app.rag.ingestion import chunk, convert, embed_chunks
from app.rag.models import ContentType, Course, Document, Language

RESET = True
samples_path = Path(__file__).resolve().parent / "sample-data"

samples = [
    Document(path=samples_path / "cours_ana1.pdf", title="Analyse 1",
             course=Course.CALCULUS, content_type=ContentType.THEORY, language=Language.FRENCH),
    Document(path=samples_path / "02_structure_fr.pdf", title="Structure d'un programme",
             course=Course.PROGRAMMING, content_type=ContentType.THEORY, language=Language.FRENCH),
    Document(path=samples_path / "exam1-2022-sol-1.pdf", title="Programming midterm",
             course=Course.PROGRAMMING, content_type=ContentType.EXAM, language=Language.FRENCH),
]

if __name__ == "__main__":
    if RESET:  # clear everything
        supabase_client.rpc("reset_eval_tables").execute()
    for sample in samples:
        convert(sample)
        chunk(sample, EMBEDDING_MODEL)
        embed_chunks(sample, EMBEDDING_MODEL)