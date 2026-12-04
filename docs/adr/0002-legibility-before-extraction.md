# ADR 0002: Reject illegible inputs before extraction

## Decision

Resolution and blur checks run before OCR or vision-model extraction.

## Consequences

Some inputs are rejected even though a model might guess partial content. That is preferable to silently converting poor scans into confident but wrong records.

## Alternatives rejected

Extract-first review was rejected because bad source images consume provider cost and produce text that looks more reliable than the evidence justifies.
