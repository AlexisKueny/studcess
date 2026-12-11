"""Conversion (Docling) -> chunking (HybridChunker) -> embedding + storage (Supabase)."""
from __future__ import annotations

import logging
from typing import Any
from uuid import UUID

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    HeadingHierarchyOptions,
    OcrAutoOptions,
    OcrMode,
    PdfPipelineOptions,
)
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.transforms.chunker.doc_chunk import DocChunk
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
from docling_core.transforms.chunker.tokenizer.openai import OpenAITokenizer
from docling_core.transforms.chunker.tokenizer.base import BaseTokenizer

from config import open_router_client, supabase_client

from .models import Chunk, Document

from io import BytesIO
from docling.datamodel.base_models import DocumentStream,InputFormat

logger = logging.getLogger(__name__)

def convert(sample: Document) -> None:
    pdf_pipeline_options = PdfPipelineOptions(
        do_ocr=True,
        do_table_structure=True,
        #generate_page_images=True,
        #do_picture_description=True,
        #do_formula_enrichment=True,
        heading_hierarchy_options=HeadingHierarchyOptions(enabled=True),
        # ocr_options=OcrAutoOptions(
        #     lang=[sample.language],
        #     replace_broken_text_layer=True,
        #     mode=OcrMode.FULL_PAGE
        # ),
    )

    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_pipeline_options),
        },
        show_progress=True,
    )
    
    if sample.content:
        source = DocumentStream(name=sample.path.name, stream=BytesIO(sample.content))
    else:
        source = sample.path

    result = converter.convert(source)
    docling_doc = result.document
    sample.docling_doc = docling_doc
    sample.page_count = docling_doc.num_pages()
    
class CharTokenizer(BaseTokenizer):
    max_chars: int
    
    def count_tokens(self, text: str) -> int:
        return len(text)
    
    def get_max_tokens(self) -> int:
        return self.max_chars
    
    def get_tokenizer(self) -> Any:
        return len

def chunk(sample: Document) -> None:
    chunker = HybridChunker(
        tokenizer=CharTokenizer(max_chars=2000),
        merge_peers=True
    )

    assert sample.docling_doc is not None
    
    sample.chunks = []
    
    for i, chunk in enumerate(chunker.chunk(sample.docling_doc)):
        assert isinstance(chunk, DocChunk)

        # Get the heading path
        if chunk.meta.headings:
            headings = chunk.meta.headings
        else:
            headings = []    

        # Get the page range
        pages = []
        for item in chunk.meta.doc_items:
            for p in item.prov:
                pages.append(p.page_no)

        pages = list(set(pages))

        logger.debug("CHUNK %s | headings=%s | pages=%s", i, headings, pages)

        # Register chunk objects
        sample.chunks.append(
            Chunk(
                document=sample,
                chunk_index=i,
                content=chunk.text,
                heading_path=" > ".join(headings),
                pages=pages,
            )
        )

    assert sample.chunks is not None
    logger.info("Sample chunks length: %d", len(sample.chunks))


def embed_chunks(sample: Document, embedding_model: str) -> None:
    assert sample.chunks is not None

    # Insert the document into the database and get its ID
    doc_response = (
        supabase_client.table("documents")
        .upsert(sample.row, on_conflict="file_hash")
        .execute()
    )
    row: dict[str, Any] = doc_response.data[0] # type: ignore
    sample.id = UUID(row["id"])
    logger.info("Stored document %s", sample.title)

    response = open_router_client.embeddings.generate(
        input=[c.embedded_text for c in sample.chunks],
        model=embedding_model,
    )
    if isinstance(response, str):
        raise RuntimeError(f"Unexpected embeddings response: {response[:200]}")
    embeddings = sorted(response.data, key=lambda item: item.index) # type: ignore

    # Insert chunk in DB
    chunks = supabase_client.table("chunks")
    chunks.delete().eq("document_id", str(sample.id)).eq("embedding_model", embedding_model).execute()
    chunks.insert([
        {**c.row, "embedding": r.embedding, "embedding_model": embedding_model}
        for c, r in zip(sample.chunks, embeddings)
    ]).execute()
    
    
    
    logger.info("Embedded %d chunks for %s", len(sample.chunks), sample.title)