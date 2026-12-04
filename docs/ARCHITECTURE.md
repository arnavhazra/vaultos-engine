# Architecture

VaultOS separates intake, document normalization, tenant-scoped retrieval, and answer verification.

```mermaid
flowchart LR
  whatsapp[WhatsApp or email intake] --> debounce[Redis debounce]
  debounce --> worker[ARQ ingestion worker]
  worker --> normalize[Normalization and legibility gate]
  normalize --> objects[Tenant-scoped object storage]
  normalize --> chunks[Document chunks and embeddings]
  chunks --> postgres[(Postgres with RLS, pgvector, pg_trgm)]
  query[Operator question] --> router[Query router]
  router --> sql[SQL analytics path]
  router --> rag[Hybrid retrieval path]
  sql --> answer[Answer composer]
  rag --> answer
  answer --> citations[Visual citation crops]
```

## Boundaries

- `app/ingestion/` owns debounce, document conversion, legibility checks, extraction, normalization, and worker lifecycle.
- `app/query/` owns routing, retrieval tools, SQL analytics, and citation cropping.
- `app/integrations/` owns provider adapters. Local tests do not require those providers.
- Postgres row-level security is the tenant boundary; application filters are not a substitute.

## Failure handling

Illegible or unsupported documents are rejected before extraction. Provider failures belong in bounded retries and dead-letter review. Low-confidence extraction must not be presented as verified fact.
