# vaultos-engine

VaultOS / KarkhanaBrain — universal enterprise document intelligence engine for Indian MSMEs. Clients forward docs on WhatsApp → dual-indexed into a Postgres vault → voice/text queries answered in <4.5s with a red-boxed citation crop from the original document.

**Tracker:** [Linear → deploy4 workspace, team VaultOS (VLT)](https://linear.app/deploy4/team/VLT/all). Weekend MVP issues are in Cycle 1 (Nov 9–15) under label `mvp-weekend`.

## Stack (zero-GPU, single-DB)

- FastAPI + ARQ workers (recycle every 25 jobs)
- PostgreSQL 16 + `pgvector` (`halfvec(1024)`) + `pg_trgm` + RLS
- Redis (8-second WhatsApp debouncer)
- Cloudflare R2 (raw files + 150-DPI WebP page images)
- VLM-first extraction: Gemini 2.5 Flash → Groq Llama-4-Scout → OpenRouter Qwen2.5-VL (LiteLLM ladder)
- Sarvam `saaras:v3` for Hinglish voice notes

## Layout

```
migrations/        001_init_schema.sql + 002_hybrid_rrf_function.sql + 003_force_rls.sql + 004_app_role.sql (spec §4, verbatim)
app/
  main.py          FastAPI entry + webhooks
  config.py        Pydantic Settings + LiteLLM ladder
  db.py            AsyncSQLAlchemy + RLS tenant context
  schemas/         UniversalDocumentExtraction, QueryPlan, GroundedAnswer
  ingestion/       debouncer, normalizer, pdf_processor, vlm_extractor, worker
  query/           router_graph, sql_analytics_tool, hybrid_rrf_tool, citation_cropper
  integrations/    whatsapp_cloud, sarvam_voice, storage_r2
scripts/           weekly_promoter_audit.py (Monday 8:30 IST digest)
docker-compose.yml pgvector:pg16 + redis:7.4 + uvicorn x4 + arq x2 (spec §9.2, verbatim)
```

## Quickstart

Install [`uv`](https://docs.astral.sh/uv/) first, then copy the environment template and start the app:
```bash
cp .env.example .env
make setup && make db && make dev
```

In a second terminal, run `make check`. Use `make up` to start the full stack.
Production and development both use the 4 GB MVP compose override until we outgrow a 4 GB box.

## Working with AI tools

Read [AGENTS.md](AGENTS.md) before making changes. Use the `vlt-NN` branch convention: `<name>/vlt-NN-short-slug`.

Files marked `TODO(VLT-n)` map to Linear issues. Full spec lives as Documents inside each VaultOS Linear project.
