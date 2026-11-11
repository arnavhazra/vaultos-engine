"""4-Node LangGraph orchestrator. Spec §7. Linear: VLT-14 (QueryPlan router).

Flow: Node 1 normalize (Sarvam STT) -> Node 2 QueryPlan ->
parallel {SQL analytics, hybrid RRF} -> Node 3 visual context -> Node 4 synthesis.
"""

from app.schemas.query import QueryPlan


async def build_query_plan(raw_query: str, custom_vocabulary: dict) -> QueryPlan:
    """Fast LLM router call. TODO(VLT-14)."""
    raise NotImplementedError
