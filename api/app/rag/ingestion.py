"""Conversion (Docling) -> chunking (HybridChunker) -> embedding + storage (Supabase)."""
from __future__ import annotations

import logging

import tiktoken
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    HeadingHierarchyOptions,
    OcrAutoOptions,
    PdfPipelineOptions,
)
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
from docling_core.transforms.chunker.tokenizer.huggingface import HuggingFaceTokenizer
from docling_core.transforms.chunker.tokenizer.openai import OpenAITokenizer

from app.config import open_router_client, supabase_client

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


def chunk(sample: Document, embedding_model: str) -> None:
    # Different tokenizers for each family
    if "openai" in embedding_model.lower():
        tokenizer = OpenAITokenizer(
            # CHANGED: tiktoken knows "text-embedding-3-small", not "openai/text-embedding-3-small"
            tokenizer=tiktoken.encoding_for_model(embedding_model.split("/", 1)[-1]),
            max_tokens=500,
        )
    elif "gemini" in embedding_model.lower() or "pplx" in embedding_model.lower():
        tokenizer = OpenAITokenizer(
            tokenizer=tiktoken.get_encoding("o200k_base"),
            max_tokens=500,
        )
    else:
        tokenizer = HuggingFaceTokenizer.from_pretrained(
            model_name=embedding_model,
            max_tokens=500,
        )

    chunker = HybridChunker(
        tokenizer=tokenizer,
        merge_peers=True,
    )

    assert sample.docling_doc is not None

    sample.chunks = []
    for i, chunk in enumerate(chunker.chunk(sample.docling_doc)):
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


def embed_chunks(sample: Document, embedding_model) -> None:
    assert sample.chunks is not None

    for chunk in sample.chunks:
        try:
            res = open_router_client.embeddings.generate(
                input=chunk.embedded_text,
                model=embedding_model,
            )
            logger.debug("Chunk successfully embedded")
        except Exception as e:
            logger.error("Error embedding chunk: %s", e)
            raise

        embedding = res.data[0].embedding  # list of lists of floats
        chunk.embedding = embedding

    # Store the document
    try:
        response = supabase_client.table("documents").upsert(sample.row, on_conflict="file_hash").execute()
        logger.info("Successfully inserted %s", sample.title)

        # Set document id field in the document class
        assert response.data[0] is not None
        sample.id = response.data[0]["id"]
    except Exception:
        logger.error("Error inserting document: %s", sample.title)
        raise

    # Store the chunks
    for chunk in sample.chunks:
        try:
            # Only insert new row if the content is unique, otherwise update
            response = supabase_client.table("chunks").upsert(chunk.row, on_conflict="content_hash").execute()
            logger.debug("Successfully inserted %d chunks.", len(response.data))
        except Exception as e:
            logger.error("Error inserting data: %s", e)
            raise