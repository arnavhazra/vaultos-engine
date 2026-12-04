# ADR 0001: Enforce tenant isolation in Postgres

## Decision

Tenant isolation is enforced with row-level security in Postgres rather than only in application query filters.

## Consequences

A missing application predicate is less likely to expose another tenant's documents. Operational complexity increases because migrations, database roles, and tests must preserve the RLS contract.

## Alternatives rejected

Application-only filtering was rejected because a single missed `WHERE` clause can become cross-tenant data exposure.
