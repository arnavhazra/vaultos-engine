"""3-Way Hybrid RRF caller + Cloudflare R2 visual page loader. Spec §7.3.

Calls migrations/002_hybrid_rrf_function.sql's search_hybrid_chunks() and
attaches top-3 WebP page images to the synthesis prompt. Linear: VLT-19.
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def search_hybrid_chunks(
    session: AsyncSession,
    org_id: str,
    query_embedding: list[float],
    query_text: str,
    identifier_token: str,
    allowed_archetypes: list[str],
    include_superseded: bool = False,
    limit: int = 12,
) -> list[dict]:
    result = await session.execute(
        text(
            "SELECT * FROM search_hybrid_chunks("
            "  :org_id, :emb::halfvec, :qtext, :token,"
            "  :archetypes, :include_superseded, :limit)"
        ),
        {
            "org_id": org_id,
            "emb": str(query_embedding),
            "qtext": query_text,
            "token": identifier_token,
            "archetypes": allowed_archetypes,
            "include_superseded": include_superseded,
            "limit": limit,
        },
    )
    return [dict(r._mapping) for r in result]
