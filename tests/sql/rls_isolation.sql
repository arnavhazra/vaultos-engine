BEGIN;

INSERT INTO organizations (id, name, slug) VALUES
    ('00000000-0000-0000-0000-00000000000a', 'RLS Org A', 'rls-org-a'),
    ('00000000-0000-0000-0000-00000000000b', 'RLS Org B', 'rls-org-b');

INSERT INTO documents (
    id, organization_id, source_channel, original_filename, mime_type, file_sha256,
    storage_key, doc_archetype, doc_subtype
) VALUES
    (
        '00000000-0000-0000-0000-00000000001a',
        '00000000-0000-0000-0000-00000000000a',
        'WHATSAPP', 'org-a.pdf', 'application/pdf', 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
        'rls/org-a.pdf', 'TRANSACTIONAL', 'TAX_INVOICE'
    ),
    (
        '00000000-0000-0000-0000-00000000001b',
        '00000000-0000-0000-0000-00000000000b',
        'WHATSAPP', 'org-b.pdf', 'application/pdf', 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb',
        'rls/org-b.pdf', 'TRANSACTIONAL', 'TAX_INVOICE'
    );

WITH embedding AS (
    SELECT (
        '[' || array_to_string(array_fill(0::real, ARRAY[1024]), ',') || ']'
    )::halfvec AS value
)
INSERT INTO document_chunks (
    id, organization_id, document_id, doc_archetype, page_number, chunk_index,
    chunk_modality, content_markdown, embedding
)
SELECT
    seed_data.id, seed_data.organization_id, seed_data.document_id, 'TRANSACTIONAL', 1, 1,
    'PROSE', seed_data.content_markdown, embedding.value
FROM embedding
CROSS JOIN (
    VALUES
        (
            '00000000-0000-0000-0000-00000000002a'::uuid,
            '00000000-0000-0000-0000-00000000000a'::uuid,
            '00000000-0000-0000-0000-00000000001a'::uuid,
            'Org A document chunk'
        ),
        (
            '00000000-0000-0000-0000-00000000002b'::uuid,
            '00000000-0000-0000-0000-00000000000b'::uuid,
            '00000000-0000-0000-0000-00000000001b'::uuid,
            'Org B document chunk'
        )
) AS seed_data(id, organization_id, document_id, content_markdown);

SET ROLE vaultos_app;
SELECT set_config('app.current_org_id', '00000000-0000-0000-0000-00000000000a', false);

DO $$
DECLARE
    visible_count BIGINT;
    only_expected_org BOOLEAN;
BEGIN
    SELECT count(*), COALESCE(bool_and(organization_id = '00000000-0000-0000-0000-00000000000a'), false)
    INTO visible_count, only_expected_org
    FROM documents;
    IF visible_count <> 1 OR NOT only_expected_org THEN
        RAISE EXCEPTION 'Org A document isolation failed: count %, only expected org %',
            visible_count, only_expected_org;
    END IF;

    SELECT count(*), COALESCE(bool_and(organization_id = '00000000-0000-0000-0000-00000000000a'), false)
    INTO visible_count, only_expected_org
    FROM document_chunks;
    IF visible_count <> 1 OR NOT only_expected_org THEN
        RAISE EXCEPTION 'Org A chunk isolation failed: count %, only expected org %',
            visible_count, only_expected_org;
    END IF;
END
$$;

SELECT set_config('app.current_org_id', '00000000-0000-0000-0000-00000000000b', false);

DO $$
DECLARE
    visible_count BIGINT;
    only_expected_org BOOLEAN;
BEGIN
    SELECT count(*), COALESCE(bool_and(organization_id = '00000000-0000-0000-0000-00000000000b'), false)
    INTO visible_count, only_expected_org
    FROM documents;
    IF visible_count <> 1 OR NOT only_expected_org THEN
        RAISE EXCEPTION 'Org B document isolation failed: count %, only expected org %',
            visible_count, only_expected_org;
    END IF;

    SELECT count(*), COALESCE(bool_and(organization_id = '00000000-0000-0000-0000-00000000000b'), false)
    INTO visible_count, only_expected_org
    FROM document_chunks;
    IF visible_count <> 1 OR NOT only_expected_org THEN
        RAISE EXCEPTION 'Org B chunk isolation failed: count %, only expected org %',
            visible_count, only_expected_org;
    END IF;
END
$$;

-- An empty tenant setting either returns zero rows or fails closed on the UUID cast.
SELECT set_config('app.current_org_id', '', false);

DO $$
DECLARE
    visible_count BIGINT;
BEGIN
    BEGIN
        SELECT count(*) INTO visible_count FROM documents;
    EXCEPTION
        WHEN invalid_text_representation THEN
            visible_count := 0;
    END;
    IF visible_count <> 0 THEN
        RAISE EXCEPTION 'Documents visible without an organization context: %', visible_count;
    END IF;
END
$$;

RESET ROLE;
ROLLBACK;
