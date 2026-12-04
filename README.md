# VaultOS

WhatsApp-native document intelligence for Indian MSMEs: incoming documents are normalized, indexed in PostgreSQL, and answered with tenant-scoped retrieval and visual citation context.

## Run

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
docker compose up -d postgres redis
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/verification-demo` for the local verification surface. It computes the checked-in legibility verification results, shows a live query-routing plan, and generates the invoice citation crop with `app/query/citation_cropper.py`.

External provider keys are required for WhatsApp, OCR, embeddings, storage, and voice transcription. The unit tests below use checked-in verification inputs and do not need those keys.

## Test

```bash
python3 -m pytest -q
python3 scripts/measure_legibility_fixtures.py
```

## Reproducible numbers

- `25` passing pytest cases: `python3 -m pytest -q`
- `50%` legibility-gate rejection rate (`6/12` verification inputs): `python3 scripts/measure_legibility_fixtures.py`
- `25` jobs per worker recycle: hard worker setting in `app/ingestion/worker.py`; inspect with `grep -n "max_jobs" app/ingestion/worker.py`

The local p50 document-query latency is not published because the retrieval path requires PostgreSQL, pgvector, seeded tenant data, and embedding credentials. The worker-recycle value is the hard runtime spec used instead.

## Stack

- FastAPI and ARQ workers
- PostgreSQL 16, pgvector, pg_trgm, and row-level security
- Redis-backed WhatsApp debounce window
- Cloudflare R2 object storage
- OpenCV legibility checks before paid extraction
