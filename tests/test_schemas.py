import pytest
from pydantic import ValidationError

from app.schemas.extraction import (
    ExtractedLineItem,
    UniversalDocumentExtraction,
    VisualChunkBlock,
)
from app.schemas.query import QueryPlan


def valid_extraction() -> UniversalDocumentExtraction:
    return UniversalDocumentExtraction(
        doc_archetype="TRANSACTIONAL",
        doc_subtype="TAX_INVOICE",
        summary_tldr="Invoice with one line item.",
        line_items=[ExtractedLineItem(item_description="Steel bolts")],
        chunks=[
            VisualChunkBlock(
                page_number=1,
                chunk_modality="PROSE",
                content_markdown="Steel bolts, quantity 10.",
            )
        ],
    )


def test_document_extraction_round_trips_through_json() -> None:
    extraction = valid_extraction()

    restored = UniversalDocumentExtraction.model_validate_json(extraction.model_dump_json())

    assert restored == extraction


def test_invalid_document_subtype_raises_validation_error() -> None:
    with pytest.raises(ValidationError):
        UniversalDocumentExtraction(
            doc_archetype="TRANSACTIONAL",
            doc_subtype="NOT_A_SUBTYPE",
            summary_tldr="Invalid document.",
        )


def test_query_plan_accepts_parallel_sql_and_rag_mode() -> None:
    query_plan = QueryPlan(
        normalized_english_query="Compare invoices",
        execution_mode="PARALLEL_SQL_AND_RAG",
    )

    assert query_plan.execution_mode == "PARALLEL_SQL_AND_RAG"


def test_query_plan_rejects_unknown_execution_mode() -> None:
    with pytest.raises(ValidationError):
        QueryPlan(
            normalized_english_query="Compare invoices",
            execution_mode="UNKNOWN",
        )
