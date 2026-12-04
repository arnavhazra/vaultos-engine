# app/ingestion/whatsapp_debouncer.py
import json

import redis.asyncio as redis
from arq import create_pool

DEBOUNCE_SECONDS = 8

async def buffer_inbound_whatsapp_event(redis_client: redis.Redis, org_id: str, sender_phone: str, event_payload: dict):
    """
    Buffers consecutive WhatsApp messages/files from the same sender within an 8-second sliding window.
    """
    buffer_key = f"wa_buffer:{org_id}:{sender_phone}"
    lock_key = f"wa_timer:{org_id}:{sender_phone}"
    
    await redis_client.rpush(buffer_key, json.dumps(event_payload))
    await redis_client.expire(buffer_key, 300)
    
    # Reset the 8-second countdown timer on every new message from this user
    already_scheduled = await redis_client.set(lock_key, "1", ex=DEBOUNCE_SECONDS, nx=True)
    if already_scheduled:
        arq_pool = await create_pool()
        await arq_pool.enqueue_job(
            "flush_whatsapp_buffer_job",
            org_id=org_id,
            sender_phone=sender_phone,
            _defer_by=DEBOUNCE_SECONDS
        )
