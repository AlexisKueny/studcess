from pathlib import Path

from config import EMBEDDING_MODEL, supabase_client
from app.rag.ingestion import chunk, convert, embed_chunks
from app.rag.models import ContentType, Course, Document, Language
from app.rag.categorization import categorize

RESET = True
samples_path = Path(__file__).resolve().parent / "sample-data"

samples = [
]

folders = {
    "Theory": ContentType.THEORY,
    "Lab": ContentType.EXERCISES,
    "Exercises": ContentType.EXERCISES,
    "Exam": ContentType.EXAM,
}

for folder, content_type in folders.items():
    for pdf in sorted((samples_path / "Programmation_imperative" / folder).glob("*.pdf")):
        samples.append(Document(path=pdf, title=pdf.stem,
                                course=Course.PROGRAMMING, content_type=content_type, language=Language.FRENCH))
    for pdf in sorted((samples_path / "Analyse1" / folder).glob("*.pdf")):
        samples.append(Document(path=pdf, title=pdf.stem,
                                course=Course.CALCULUS, content_type=content_type, language=Language.FRENCH))
    for pdf in sorted((samples_path / "Computer_Architecture" / folder).glob("*.pdf")):
        samples.append(Document(path=pdf, title=pdf.stem,
                                course=Course.COMPUTER_ARCHITECTURE, content_type=content_type, language=Language.ENGLISH))

if __name__ == "__main__":
    if RESET:
        supabase_client.rpc("reset_eval_tables").execute()
    for sample in samples:
        convert(sample)
        chunk(sample)
        categorize(sample)
        embed_chunks(sample, EMBEDDING_MODEL)