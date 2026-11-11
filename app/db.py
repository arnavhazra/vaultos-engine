"""Async SQLAlchemy session + RLS tenant-context middleware.

Every request/job must set `app.current_org_id` before touching the DB —
the RLS policies in migrations/001_init_schema.sql enforce tenant isolation.
Spec §4 (RLS policies), §8.3. Linear: VLT-28, VLT-40.
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings

engine = create_async_engine(settings.database_url, pool_size=10, max_overflow=20)
SessionFactory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def session_for_org(org_id: str) -> AsyncSession:
    """Return a session whose RLS context is pinned to one tenant."""
    session = SessionFactory()
    await session.execute(
        text("SELECT set_config('app.current_org_id', :org_id, true)"),
        {"org_id": org_id},
    )
    return session
