"""FastAPI entry point — webhooks + health. Spec §9.1. Linear: VLT-28, VLT-22."""

from fastapi import FastAPI

from app.config import settings

app = FastAPI(title="VaultOS / KarkhanaBrain", version="0.1.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "env": settings.app_env}


# TODO(VLT-22): GET /webhooks/whatsapp (verify token) + POST /webhooks/whatsapp
#   -> hand events to buffer_inbound_whatsapp_event() in app/ingestion/whatsapp_debouncer.py
# TODO(VLT-39): IMAP email poller ingress endpoint/job
