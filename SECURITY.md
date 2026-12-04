# Security policy

## Reporting

Email security concerns to work.arvhaz@gmail.com with the affected route or worker path and a reproduction. Do not attach customer WhatsApp media, tenant documents, OCR output, embeddings, or provider credentials.

## Scope

The public repository is a local verification and ingestion architecture. Provider keys are optional for local tests and required only for live WhatsApp, OCR, embeddings, storage, and transcription adapters. A production deployment must enforce Postgres row-level security, tenant-scoped object keys, encrypted secret storage, webhook signature validation, retention controls, and audit review.

## Boundary

Tenant-scoped retrieval and citation crops improve traceability, but they do not prove OCR extraction or a model answer is correct. Low-confidence extraction must remain reviewable by an operator.
