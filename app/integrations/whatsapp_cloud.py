"""Meta WhatsApp Cloud API client: sender + media downloader. Spec §9.1.

Linear: VLT-22 (webhook), VLT-25 (outbound sender).
"""
import httpx

from app.config import settings

GRAPH_API = "https://graph.facebook.com/v21.0"


async def download_media(media_id: str) -> bytes:
    """GET /{media_id} -> url -> authed download. TODO(VLT-22)."""
    raise NotImplementedError


async def send_text(to_phone: str, body: str) -> None:
    """POST /{phone_number_id}/messages. TODO(VLT-25)."""
    raise NotImplementedError


async def send_image_with_caption(to_phone: str, image_bytes: bytes, caption: str) -> None:
    """Upload media then send image+caption (citation crop header + answer).
    TODO(VLT-25)."""
    raise NotImplementedError
