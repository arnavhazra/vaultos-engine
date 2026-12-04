from typing import ClassVar

"""ARQ ingestion worker. Spec §8.1 — max_jobs=25 recycling kills C-extension leaks.
"""
from arq.connections import RedisSettings

from app.config import settings


async def flush_whatsapp_buffer_job(ctx: dict, org_id: str, sender_phone: str) -> None:
    """Drain the Redis 8s buffer into one atomic ingestion job. TODO."""
    raise NotImplementedError


async def ingest_document_job(ctx: dict, document_id: str) -> None:
    """normalize -> legibility gate -> triage -> dual extraction -> embed -> supersede.
    TODO."""
    raise NotImplementedError


class WorkerSettings:
    functions: ClassVar = [flush_whatsapp_buffer_job, ingest_document_job]
    redis_settings = RedisSettings.from_dsn(settings.redis_url)
    max_jobs = 25  # spec §8.1: recycle worker process every 25 jobs
    job_timeout = 120
    max_tries = 3
