"""Conversion (Docling) -> chunking (HybridChunker) -> embedding + storage (Supabase)."""
from __future__ import annotations

import logging
from typing import Any, cast
from uuid import UUID

import tiktoken
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    HeadingHierarchyOptions,
    OcrAutoOptions,
    PdfPipelineOptions,
)
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.transforms.chunker.hierarchical_chunker import DocChunk
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
from docling_core.transforms.chunker.tokenizer.openai import OpenAITokenizer

from config import open_router_client, supabase_client

from .models import Chunk, Document

logger = logging.getLogger(__name__)


def convert(sample: Document) -> None:
    pdf_pipeline_options = PdfPipelineOptions(
        do_ocr=True,
        do_table_structure=True,
        # generate_page_images=True,
        # do_picture_description=True,
        # do_formula_enrichment=True,
        heading_hierarchy_options=HeadingHierarchyOptions(enabled=True),
        ocr_options=OcrAutoOptions(
            # lang=[sample.language],
            # replace_broken_text_layer=True,
            # mode=OcrMode.FULL_PAGE
        ),
    )

    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_pipeline_options),
        },
        show_progress=True,
    )

    result = converter.convert(sample.path)
    docling_doc = result.document
    sample.docling_doc = docling_doc
    sample.page_count = docling_doc.num_pages()


def chunk(sample: Document) -> None:
    tokenizer = OpenAITokenizer(
        tokenizer=tiktoken.get_encoding("cl100k_base"),
        max_tokens=500,
    )

    chunker = HybridChunker(
        tokenizer=tokenizer,
        merge_peers=True,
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
    if not doc_response.data:
        raise RuntimeError(f"Document upsert returned no row: {sample.title}")
    doc_rows = cast(list[dict[str, Any]], doc_response.data)
    sample.id = UUID(doc_rows[0]["id"])
    logger.info("Stored document %s", sample.title)

    # Check which chunks are already in the database for this document and embedding model
    hashes = list({c.content_hash for c in sample.chunks})
    existing = (
        supabase_client.table("chunks")
        .select("content_hash")
        .eq("document_id", str(sample.id))
        .eq("embedding_model", embedding_model)
        .in_("content_hash", hashes)
        .execute()
    )
    seen = {
        row["content_hash"]
        for row in cast(list[dict[str, Any]], existing.data or [])
    }

    # Identify chunks that are missing embeddings and generate embeddings for them
    missing = []
    for c in sample.chunks:
        if c.content_hash not in seen:
            missing.append(c)
            seen.add(c.content_hash)

    if not missing:
        logger.info("All chunks already embedded for %s", sample.title)
        return

    # Generate embeddings for the missing chunks
    response = open_router_client.embeddings.generate(
        input=[c.embedded_text for c in missing],
        model=embedding_model,
    )
    if isinstance(response, str):
        raise RuntimeError(f"Unexpected embeddings response: {response[:200]}")

    embeddings = sorted(response.data, key=lambda item: item.index)
    if len(embeddings) != len(missing):
        raise RuntimeError("Embedding response count did not match chunk count")

    for c, result in zip(missing, embeddings):
        c.embedding = result.embedding
        c.embedding_model = embedding_model

    supabase_client.table("chunks").upsert(
        [c.row for c in missing],
        on_conflict="document_id,embedding_model,content_hash",
    ).execute()
    logger.info("Embedded %d new chunks for %s", len(missing), sample.title)