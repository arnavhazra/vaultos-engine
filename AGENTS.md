# AGENTS.md — vaultos-engine

Read this before writing code. It applies to every AI coding tool (Cursor, Claude Code, Devin, Copilot, Codex) and to humans.

## What this is

VaultOS / KarkhanaBrain: WhatsApp-first document intelligence for Indian MSMEs. A client forwards documents on WhatsApp. We normalize them, then **one** VLM call extracts both SQL ledger rows and RAG chunks. Text or Hinglish voice queries get an answer plus a red-boxed citation crop of the source page.

- **Spec:** Linear Documents inside each VaultOS project → https://linear.app/deploy4/team/VLT/projects. Docstring references like `Spec §6` point to those sections.
- **Board:** https://linear.app/deploy4/team/VLT/active. Cycle 1 = weekend MVP (label `mvp-weekend`).

## Work tracking (this is what keeps Linear in sync — do it every time)

- Every change maps to a Linear issue `VLT-NN`. The `TODO(VLT-NN)` marker in the file you're editing tells you which one.
- Branch: `<name>/vlt-NN-short-slug` (e.g. `arnav/vlt-22-whatsapp-webhook`).
- PR title contains `VLT-NN`, and the PR body has `Fixes VLT-NN`. Opening the PR moves the issue to In Review; merging moves it to Done. Don't update status by hand.
- When you complete a `TODO(VLT-NN)`, delete the marker.
- Stay in scope. Only `mvp-weekend` issues are in play this cycle. Don't implement `v2-production` work (.zip/.eml/.dxf unpacking, Docling ladder, tier-ladder hardening) unless the issue asks for it.

## Commands

```bash
make setup     # .venv (Python 3.12 via uv) + all deps
make db        # postgres + redis via docker compose
make dev       # uvicorn with reload on :8000
make worker    # arq ingestion worker
make fmt       # ruff format + autofix
make check     # lint + tests — run before every push (CI runs the same + a migrations job)
```

## Hard rules

1. **Verbatim-spec files** must not be refactored or restyled: `app/schemas/extraction.py`, `app/ingestion/whatsapp_debouncer.py`, `app/ingestion/pdf_processor.py`, `app/query/sql_analytics_tool.py`, `migrations/001_*`, `migrations/002_*`, `docker-compose.yml`. Change them only to fix a real bug, and say so in the PR.
2. **Migrations are append-only.** Never edit an existing file in `migrations/`; add `NNN_description.sql`. They run in filename order on a *fresh* Postgres volume (`docker-entrypoint-initdb.d`); use `make db-reset` to re-apply them.
3. **Tenant isolation (RLS).**
   - All DB access goes through `app.db.session_for_org(org_id)`.
   - The org context is transaction-local, so use one transaction per session, and open a new session after a commit.
   - The app must connect as a **non-superuser** role. Superusers bypass RLS.
   - Derive `org_id` server-side from the sender's phone → `users.organization_id` (one shared bot number serves all tenants), never from message content.
4. **SQL is parameterized only** (`text()` + bind params). Never f-string SQL. LLM output never becomes SQL text: it fills `QueryPlan.sql_filter_params`, which maps onto fixed parameter slots.
5. **LLM calls go through `litellm` only,** with structured output validated against the Pydantic models in `app/schemas/`. Don't add provider SDKs.
6. **Secrets come only from `app.config.settings` / `.env`.** Never hardcode keys; never commit `.env`.
7. **Async in request and job paths:** `httpx.AsyncClient`, asyncpg, `redis.asyncio`. No blocking I/O in FastAPI handlers. CPU-heavy work (Docling, OpenCV, PyMuPDF) runs in ARQ workers, never in the webhook.
8. **Every answer is grounded.** No answer without `primary_citation`; otherwise `ABSTAIN_ILLEGIBLE`. The model never guesses numbers, rates or dates.
9. **Tests:**
   - Pure functions get unit tests in `tests/`.
   - Tests never hit real external APIs (Meta, Gemini, Sarvam, R2); monkeypatch them.
   - Keep `make check` green.
10. **Minimal dependencies.** Add to `requirements.txt` with a lower bound only. Nothing that needs a GPU.

## Definition of done

The issue's acceptance criteria work end-to-end (for user-facing features: demo-able on WhatsApp), `make check` is green, and the PR links `VLT-NN`.

## Layout

```
app/main.py              FastAPI entry + WhatsApp webhooks
app/config.py            pydantic-settings (all env vars)
app/db.py                async engine + session_for_org (RLS)
app/schemas/             UniversalDocumentExtraction, QueryPlan, GroundedAnswer
app/ingestion/           debouncer → normalizer → pdf_processor → vlm_extractor → worker (ARQ)
app/query/               router_graph → sql_analytics_tool + hybrid_rrf_tool → citation_cropper
app/integrations/        whatsapp_cloud, sarvam_voice, storage_r2
migrations/              append-only SQL, applied in order
tests/                   pytest
```
