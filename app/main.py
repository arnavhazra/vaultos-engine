"""FastAPI entry point — webhooks + health. Spec §9.1."""
from fastapi import FastAPI

from app.config import settings

app = FastAPI(title="VaultOS", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "env": settings.app_env}


# TODO: GET /webhooks/whatsapp (verify token) + POST /webhooks/whatsapp
#   -> hand events to buffer_inbound_whatsapp_event() in app/ingestion/whatsapp_debouncer.py
# TODO: IMAP email poller ingress endpoint/job
