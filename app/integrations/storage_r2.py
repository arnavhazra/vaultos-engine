"""Cloudflare R2 async client (boto3). Spec §3/§9. Linear: VLT-6.

Stores raw files + 150-DPI WebP page images referenced by
document_chunks.page_webp_storage_key.
"""
import aioboto3

from app.config import settings


def _endpoint() -> str:
    return f"https://{settings.r2_account_id}.r2.cloudflarestorage.com"


async def upload(key: str, data: bytes, content_type: str) -> str:
    """TODO(VLT-6)."""
    raise NotImplementedError


async def fetch(key: str) -> bytes:
    """Internal/presigned read for query-time visual attachment. TODO(VLT-6)."""
    raise NotImplementedError
