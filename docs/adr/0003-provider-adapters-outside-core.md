# ADR 0003: Keep live providers behind adapters

## Decision

WhatsApp, OCR, embeddings, object storage, and voice transcription stay behind integration adapters. Core tests use checked-in verification inputs.

## Consequences

The repository can be evaluated without secrets, and provider behavior is explicit rather than ambient. Live-provider correctness still requires separate credentialed verification.

## Alternatives rejected

A credential-required local demo was rejected because external provider state and customer documents are neither deterministic nor appropriate for a public portfolio repository.
