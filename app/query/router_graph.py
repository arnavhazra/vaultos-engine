"""Query-plan routing for deterministic SQL and hybrid retrieval."""
import re

from app.schemas.query import QueryPlan

ANALYTICS_TERMS = re.compile(
    r"\b(rate|price|cost|total|sum|count|average|compare|comparison|cheapest|highest|lowest|margin|qty|quantity|date|month|year)\b",
    re.IGNORECASE,
)
IDENTIFIER = re.compile(r"\b(?:[A-Z0-9]+(?:-[A-Z0-9]+)+|[A-Z]{1,5}\d[A-Z0-9]*|\d{3,}[A-Z]?)\b")
HISTORY_TERMS = re.compile(r"\b(history|historical|old revision|previous|superseded|past changes)\b", re.IGNORECASE)


def extract_identifier_tokens(text: str) -> list[str]:
    return list(dict.fromkeys(IDENTIFIER.findall(text)))


def choose_execution_mode(text: str) -> str:
    if ANALYTICS_TERMS.search(text):
        return "PARALLEL_SQL_AND_RAG"
    return "HYBRID_RAG_ONLY"


async def build_query_plan(raw_query: str, custom_vocabulary: dict) -> QueryPlan:
    """Build a deterministic query plan until the LLM router is introduced.

    The router is intentionally conservative: price, rate, total, count,
    comparison, and date questions always include the SQL path, while document
    meaning remains available through hybrid retrieval.
    """
    normalized = " ".join(raw_query.split())
    tokens = extract_identifier_tokens(normalized)
    for token, canonical in custom_vocabulary.items():
        if token.lower() in normalized.lower() and canonical not in tokens:
            tokens.append(canonical)
    return QueryPlan(
        normalized_english_query=normalized,
        extracted_identifier_tokens=tokens,
        execution_mode=choose_execution_mode(normalized),
        include_superseded_revisions=bool(HISTORY_TERMS.search(normalized)),
        sql_filter_params={"sort_by": "doc_date_desc"},
    )
