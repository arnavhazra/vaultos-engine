from app.ingestion.vlm_extractor import format_chunk_for_embedding, normalized_identifiers
from app.schemas.extraction import UniversalDocumentExtraction, VisualChunkBlock


def make_document(**fields: object) -> UniversalDocumentExtraction:
    return UniversalDocumentExtraction(
        doc_archetype="TRANSACTIONAL",
        doc_subtype="TAX_INVOICE",
        summary_tldr="Invoice summary.",
        **fields,
    )


def make_chunk() -> VisualChunkBlock:
    return VisualChunkBlock(
        page_number=3,
        chunk_modality="PROSE",
        content_markdown="Chunk body.",
    )


def test_format_chunk_uses_defaults_for_missing_document_context() -> None:
    formatted = format_chunk_for_embedding(make_document(), "invoice.pdf", "", make_chunk())

    assert "DATE: UNKNOWN" in formatted
    assert "COUNTERPARTY: INTERNAL" in formatted
    assert "REF_NO: N/A" in formatted
    assert "REV: LATEST" in formatted
    assert "PAGE: 3" in formatted
    assert "UPLOADER_NOTE" not in formatted
    assert formatted.endswith("Chunk body.")


def test_format_chunk_includes_sender_note() -> None:
    formatted = format_chunk_for_embedding(
        make_document(), "invoice.pdf", "Please prioritize this.", make_chunk()
    )

    assert "[UPLOADER_NOTE: Please prioritize this.]" in formatted


def test_normalized_identifiers_strip_punctuation_and_uppercase() -> None:
    assert normalized_identifiers(["INV-2024/001", "ab.12"]) == "INV2024001 AB12"
