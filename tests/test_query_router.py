import pytest

from app.query.router_graph import (
    build_query_plan,
    choose_execution_mode,
    extract_identifier_tokens,
)


@pytest.mark.asyncio
async def test_price_question_routes_to_parallel_sql_and_rag():
    plan = await build_query_plan("What rate did Shree Steel quote for 304L pipe in January?", {})
    assert plan.execution_mode == "PARALLEL_SQL_AND_RAG"
    assert "304L" in plan.extracted_identifier_tokens
    assert plan.sql_filter_params == {"sort_by": "doc_date_desc"}


@pytest.mark.asyncio
async def test_document_meaning_question_uses_hybrid_path():
    plan = await build_query_plan("Show the drawing note about bearing tolerance", {})
    assert plan.execution_mode == "HYBRID_RAG_ONLY"


@pytest.mark.asyncio
async def test_history_question_includes_superseded_revisions():
    plan = await build_query_plan("Show the old revision history for drawing SKF-6205", {})
    assert plan.include_superseded_revisions is True
    assert "SKF-6205" in plan.extracted_identifier_tokens


@pytest.mark.asyncio
async def test_custom_vocabulary_adds_canonical_identifier():
    plan = await build_query_plan("latest price for bearing 6205", {"bearing 6205": "SKF-6205"})
    assert "SKF-6205" in plan.extracted_identifier_tokens


def test_identifier_extraction_preserves_order_and_deduplicates():
    assert extract_identifier_tokens("INV-2048 304L INV-2048 HSN9988")[:3] == ["INV-2048", "304L", "HSN9988"]


def test_plain_semantic_question_does_not_use_sql_analytics():
    assert choose_execution_mode("Summarize the warranty clause") == "HYBRID_RAG_ONLY"
