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
migrations/        001_init_schema.sql + 002_hybrid_rrf_function.sql (spec §4, verbatim)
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

```bash
cp .env.example .env        # fill keys (VLT-30/47/48)
docker compose up -d postgres redis
docker compose up           # api + workers
```

Files marked `TODO(VLT-n)` map to Linear issues. Full spec lives as Documents inside each VaultOS Linear project.
