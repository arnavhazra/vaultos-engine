"""Dual-extraction worker: one VLM call -> SQL ledger + RAG chunks.

Spec §6. Linear: VLT-15 (dual extraction), VLT-16 (revision superseding),
VLT-17 (context preamble), VLT-18 (embeddings).
"""

import re

from app.schemas.extraction import UniversalDocumentExtraction, VisualChunkBlock


def format_chunk_for_embedding(
    doc: UniversalDocumentExtraction,
    filename: str,
    sender_note: str,
    chunk: VisualChunkBlock,
) -> str:
    """Mandatory context preamble before embedding (spec §6)."""
    header = (
        f"[DOC_TYPE: {doc.doc_subtype} | FILE: {filename} | DATE: {doc.doc_date or 'UNKNOWN'} "
        f"| COUNTERPARTY: {doc.counterparty_name or 'INTERNAL'} "
        f"| REF_NO: {doc.primary_reference_number or 'N/A'} "
        f"| REV: {doc.revision_label or 'LATEST'} | PAGE: {chunk.page_number}]\n"
    )
    if sender_note:
        header += f"[UPLOADER_NOTE: {sender_note}]\n"
    return f"{header}{chunk.content_markdown}"


def normalized_identifiers(identifiers: list[str]) -> str:
    """Strip punctuation for trigram part/invoice matching."""
    return " ".join(re.sub(r"[^a-zA-Z0-9]", "", i).upper() for i in identifiers)


async def extract_document(page_images: list[bytes]) -> UniversalDocumentExtraction:
    """Gemini 2.5 Flash structured-output call -> UniversalDocumentExtraction.
    TODO(VLT-15): litellm call + tier ladder fallback (VLT-34)."""
    raise NotImplementedError
