from typing import Any, Literal

from pydantic import BaseModel, Field


class QueryPlan(BaseModel):
    normalized_english_query: str = Field(
        ..., description="Translated/normalized query preserving all technical codes."
    )
    extracted_identifier_tokens: list[str] = Field(
        default_factory=list,
        description=(
            "Exact alphanumeric part codes, drawing IDs, HSNs, or invoice numbers mentioned "
            "(e.g. ['304L', 'SKF-6205'])."
        ),
    )
    execution_mode: Literal["SQL_ANALYTICS_ONLY", "HYBRID_RAG_ONLY", "PARALLEL_SQL_AND_RAG"] = (
        Field(
            ...,
            description=(
                "Use PARALLEL_SQL_AND_RAG for any query involving rates, prices, totals, "
                "comparisons, counts, or date ranges."
            ),
        )
    )
    include_superseded_revisions: bool = Field(
        False,
        description=(
            "Set True ONLY if user explicitly asks for history, old revisions, or past changes."
        ),
    )
    sql_filter_params: dict[str, Any] | None = Field(
        None,
        description=(
            "Structured filters for parameterized SQL: counterparty_like, item_code_like, "
            "item_desc_keywords, date_from, date_to, sort_by ('unit_rate_asc', 'doc_date_desc')."
        ),
    )


class GroundedAnswer(BaseModel):
    answer_text: str = Field(..., description="WhatsApp-formatted reply in the user's language.")
    confidence_level: Literal["HIGH", "MEDIUM", "ABSTAIN_ILLEGIBLE"]
    primary_citation: dict[str, Any] | None = None
