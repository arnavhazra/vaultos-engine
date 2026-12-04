"""FastAPI entry point — webhooks + health. Spec §9.1."""
from base64 import b64encode
from html import escape
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.config import settings

app = FastAPI(title="VaultOS", version="0.1.0")


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "env": settings.app_env}


@app.get("/readyz")
def readyz() -> dict:
    fixture_dir = Path(__file__).parents[1] / "tests" / "fixtures" / "legibility"
    count = len(list(fixture_dir.glob("*.png"))) if fixture_dir.exists() else 0
    ready = count >= 12
    return {"status": "ready" if ready else "not_ready", "checks": {"legibility_inputs": count}}


# TODO: GET /webhooks/whatsapp (verify token) + POST /webhooks/whatsapp
#   -> hand events to buffer_inbound_whatsapp_event() in app/ingestion/whatsapp_debouncer.py
# TODO: IMAP email poller ingress endpoint/job


@app.get("/verification-demo", response_class=HTMLResponse)
async def verification_demo() -> str:
    """Live verification surface built from the checked-in legibility verification images."""
    from app.ingestion.normalizer import check_legibility
    from app.query.citation_cropper import crop_citation
    from app.query.router_graph import build_query_plan

    fixture_dir = Path(__file__).parents[1] / "tests" / "fixtures" / "legibility"
    rows = []
    for path in sorted(fixture_dir.glob("*.png")):
        accepted, reason = check_legibility(path.read_bytes())
        rows.append((path.name, accepted, reason or "readable"))
    rejected = sum(not accepted for _, accepted, _ in rows)

    source = (fixture_dir / "accept_sharp_1.png").read_bytes()
    crop = crop_citation(source, [441, 77, 509, 921])
    source64 = b64encode(source).decode()
    crop64 = b64encode(crop).decode()
    plan = await build_query_plan("What rate did Shree Steel quote for 304L pipe in January?", {})
    row_html = "".join(
        f"<tr><td>{escape(name)}</td><td class={'ok' if accepted else 'bad'}>{'accepted' if accepted else 'rejected'}</td><td>{escape(reason)}</td></tr>"
        for name, accepted, reason in rows
    )
    return f"""<!doctype html><html><head><meta charset='utf-8'><title>VaultOS verification surface</title><style>
    body{{margin:0;background:#f7f4ed;color:#1d1a16;font-family:Inter,Arial,sans-serif}}main{{padding:28px 34px}}h1{{font-size:34px;margin:0 0 6px}}h2{{font-size:15px;text-transform:uppercase;letter-spacing:.12em;margin:0 0 12px;color:#596055}}.grid{{display:grid;grid-template-columns:1.05fr .95fr;gap:22px;margin-top:22px}}.card{{background:white;border:1px solid #d8d2c7;padding:18px}}table{{width:100%;border-collapse:collapse;font-size:12px}}td{{border-top:1px solid #e7e1d7;padding:6px}}.ok{{color:#11683d;font-weight:700}}.bad{{color:#9b392e;font-weight:700}}img{{width:100%;height:285px;object-fit:contain;border:1px solid #cfc8bc;background:#eee}}.pair{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}code,pre{{font-family:'IBM Plex Mono',monospace;font-size:12px}}pre{{white-space:pre-wrap;background:#171915;color:#d6f4df;padding:14px}}.metric{{font-size:30px;font-weight:750}}.caption{{font-size:12px;color:#686258;margin-top:6px}}
    </style></head><body><main><h1>VaultOS verification surface</h1><p>Live legibility gate, query routing, and citation crop generated from the checked-in reference invoice.</p><div class=grid><section class=card><h2>Legibility gate · {rejected}/{len(rows)} rejected</h2><table>{row_html}</table></section><section class=card><h2>Query router</h2><div class=metric>Parallel SQL + RAG</div><p class=caption>What rate did Shree Steel quote for 304L pipe in January?</p><pre>{escape(plan.model_dump_json(indent=2))}</pre></section></div><div class=grid><section class=card><h2>Source invoice</h2><img src='data:image/png;base64,{source64}' alt='INV-2048 source invoice'><p class=caption>Checked-in sharp reference: INV-2048, 304L pipe, SKF-6205, GSTIN, total, vendor, date.</p></section><section class=card><h2>Citation crop · citation_cropper.py</h2><img src='data:image/webp;base64,{crop64}' alt='Red-box citation crop around invoice total'><p class=caption>Generated at request time by crop_citation() with a normalized bounding box around the total field.</p></section></div></main></body></html>"""
