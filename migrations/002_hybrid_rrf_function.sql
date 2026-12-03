-- migrations/002_hybrid_rrf_function.sql
CREATE OR REPLACE FUNCTION search_hybrid_chunks(
    p_org_id UUID,
    p_query_embedding halfvec(1024),
    p_query_text TEXT,
    p_identifier_token TEXT,           -- Extracted SKU/Part#/Invoice# token (or empty string)
    p_allowed_archetypes TEXT[],
    p_include_superseded BOOLEAN DEFAULT FALSE,
    p_limit INT DEFAULT 12
)
RETURNS TABLE (
    chunk_id UUID,
    document_id UUID,
    original_filename TEXT,
    doc_subtype VARCHAR(60),
    doc_date DATE,
    counterparty_name TEXT,
    revision_label VARCHAR(30),
    is_latest_revision BOOLEAN,
    page_number INT,
    chunk_modality VARCHAR(20),
    content_markdown TEXT,
    page_webp_storage_key TEXT,
    bbox_json JSONB,
    rrf_score NUMERIC
) LANGUAGE sql STABLE AS $$
WITH semantic_search AS (
    SELECT c.id,
           ROW_NUMBER() OVER (ORDER BY c.embedding <=> p_query_embedding) AS rank_ix
    FROM document_chunks c
    WHERE c.organization_id = p_org_id
      AND c.doc_archetype = ANY(p_allowed_archetypes)
      AND (p_include_superseded = TRUE OR c.is_latest_revision = TRUE)
    ORDER BY c.embedding <=> p_query_embedding
    LIMIT 40
),
lexical_search AS (
    SELECT c.id,
           ROW_NUMBER() OVER (
               ORDER BY ts_rank_cd(c.fts_doc, websearch_to_tsquery('simple', p_query_text), 32) DESC
           ) AS rank_ix
    FROM document_chunks c
    WHERE c.organization_id = p_org_id
      AND c.doc_archetype = ANY(p_allowed_archetypes)
      AND (p_include_superseded = TRUE OR c.is_latest_revision = TRUE)
      AND c.fts_doc @@ websearch_to_tsquery('simple', p_query_text)
    LIMIT 40
),
trigram_identifier_search AS (
    SELECT c.id,
           ROW_NUMBER() OVER (
               ORDER BY similarity(c.normalized_identifiers, upper(regexp_replace(p_identifier_token, '[^a-zA-Z0-9]', '', 'g'))) DESC
           ) AS rank_ix
    FROM document_chunks c
    WHERE p_identifier_token <> ''
      AND c.organization_id = p_org_id
      AND c.doc_archetype = ANY(p_allowed_archetypes)
      AND (p_include_superseded = TRUE OR c.is_latest_revision = TRUE)
      AND c.normalized_identifiers % upper(regexp_replace(p_identifier_token, '[^a-zA-Z0-9]', '', 'g'))
    LIMIT 25
),
rrf_combined AS (
    SELECT
        COALESCE(s.id, l.id, t.id) AS cid,
        -- Weighted RRF (k = 60): Semantic (0.40) + Lexical (0.35) + Exact/Fuzzy Identifier Boost (0.50)
        (
            COALESCE(0.40 / (60 + s.rank_ix), 0.0) +
            COALESCE(0.35 / (60 + l.rank_ix), 0.0) +
            COALESCE(0.50 / (30 + t.rank_ix), 0.0)
        )::numeric(10, 6) AS score
    FROM semantic_search s
    FULL OUTER JOIN lexical_search l ON s.id = l.id
    FULL OUTER JOIN trigram_identifier_search t ON COALESCE(s.id, l.id) = t.id
)
SELECT
    c.id AS chunk_id,
    c.document_id,
    d.original_filename,
    d.doc_subtype,
    d.doc_date,
    d.counterparty_name,
    d.revision_label,
    c.is_latest_revision,
    c.page_number,
    c.chunk_modality,
    c.content_markdown,
    c.page_webp_storage_key,
    c.bbox_json,
    r.score AS rrf_score
FROM rrf_combined r
JOIN document_chunks c ON c.id = r.cid
JOIN documents d ON d.id = c.document_id
ORDER BY r.score DESC
LIMIT p_limit;
$$;
