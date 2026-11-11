"""Sarvam AI saaras:v3 STT — Hinglish/Marathi/Gujarati/Tamil factory audio.

Spec §7.1 Node 1. Target <400ms per voice note. Linear: VLT-24.
"""
import httpx

from app.config import settings

SARVAM_STT_URL = "https://api.sarvam.ai/speech-to-text"
MODEL = "saaras:v3"


async def transcribe_audio(ogg_bytes: bytes, language: str = "unknown") -> str:
    """audio/ogg opus -> transcript. TODO(VLT-24)."""
    raise NotImplementedError
