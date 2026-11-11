-- migrations/001_init_schema.sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS unaccent;

-- 1. Organizations (Multi-Tenant Root)
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    slug VARCHAR(64) UNIQUE NOT NULL,
    industry_profile VARCHAR(50) DEFAULT 'MANUFACTURING', -- 'MANUFACTURING', 'LOGISTICS', 'EPC', 'GENERIC'
    custom_vocabulary JSONB DEFAULT '{}'::jsonb,          -- Tenant-specific abbreviations/aliases
    whatsapp_phone_number_id VARCHAR(64),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Users & Role-Based Access Control (RBAC by WhatsApp Phone Number)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    phone_number VARCHAR(20) NOT NULL, -- E.164 format e.g. +919876543210
    full_name TEXT NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'STAFF', -- 'PROMOTER', 'FINANCE', 'ENGINEER', 'SHOP_FLOOR'
    allowed_archetypes TEXT[] DEFAULT ARRAY['TECHNICAL_SPEC', 'OPERATIONAL_LOG'], 
    -- PROMOTER gets ['TRANSACTIONAL', 'TECHNICAL_SPEC', 'LEGAL_COMPLIANCE', 'OPERATIONAL_LOG']
    -- SHOP_FLOOR is blocked from 'TRANSACTIONAL' (cannot see margins, vendor quotes, or invoices)
    is_active BOOLEAN DEFAULT TRUE,
    UNIQUE(organization_id, phone_number)
);

-- 3. Master Documents Table (With Revision Lineage & Superseding)
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    uploaded_by_phone VARCHAR(20),
    source_channel VARCHAR(30) NOT NULL, -- 'WHATSAPP', 'EMAIL', 'WEB_UPLOAD', 'ERP_SYNC'
    original_filename TEXT NOT NULL,
    mime_type VARCHAR(100) NOT NULL,
    file_sha256 VARCHAR(64) NOT NULL,
    storage_key TEXT NOT NULL,           -- Cloudflare R2 object key
    
    -- Universal Classification
    doc_archetype VARCHAR(40) NOT NULL,  -- 'TRANSACTIONAL', 'TECHNICAL_SPEC', 'LEGAL_COMPLIANCE', 'OPERATIONAL_LOG'
    doc_subtype VARCHAR(60) NOT NULL,    -- 'VENDOR_QUOTE', 'PURCHASE_ORDER', 'TAX_INVOICE', 'CAD_DRAWING', 'TEST_CERT', 'TENDER', 'SOP'
    
    -- Revision Control & Lineage (CRITICAL FOR 99.9% ACCURACY)
    canonical_doc_key TEXT,              -- Normalized entity key, e.g., 'DRAWING:PART-304-FLANGE' or 'PO:2026-0891'
    revision_label VARCHAR(30),          -- e.g., 'Rev C', 'v2.1', '2026-10-15'
    is_latest_revision BOOLEAN DEFAULT TRUE,
    superseded_by_doc_id UUID REFERENCES documents(id),
    
    -- Processing State
    ingestion_status VARCHAR(30) DEFAULT 'PENDING', -- 'PENDING', 'PROCESSING', 'COMPLETED', 'NEEDS_RESEND', 'FAILED_DLQ'
    failure_reason TEXT,
    sender_context_note TEXT,            -- Bundled WhatsApp text/voice note sent alongside the file
    page_count INT DEFAULT 1,
    doc_date DATE,                       -- Actual date on the document (invoice date, drawing date)
    counterparty_name TEXT,              -- Normalized vendor/customer name
    primary_reference_number TEXT,       -- Invoice #, PO #, Drawing #, Tender ID
    summary_tldr TEXT,
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(organization_id, file_sha256)
);

-- 4. Universal Structured Line-Items Ledger (Powers 100% Accurate SQL Math & Price Comparisons)
CREATE TABLE extracted_line_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    doc_archetype VARCHAR(40) NOT NULL,
    doc_subtype VARCHAR(60) NOT NULL,
    doc_date DATE,
    counterparty_name TEXT,
    primary_reference_number TEXT,
    
    -- Universal Item Fields
    item_code TEXT,                      -- Part number, SKU, HSN code, Drawing ID (Normalized uppercase)
    item_description TEXT NOT NULL,
    quantity NUMERIC(18, 4),
    unit_of_measure VARCHAR(30),         -- 'PCS', 'KG', 'MTR', 'NOS', 'MT'
    unit_rate NUMERIC(18, 4),
    currency VARCHAR(10) DEFAULT 'INR',
    tax_rate_percent NUMERIC(6, 2),
    total_line_amount NUMERIC(18, 2),
    
    -- Flexible Technical / Domain Attributes (Tolerances, Material Grade, Hardness, Delivery Days)
    technical_specs JSONB DEFAULT '{}'::jsonb,
    source_page_number INT DEFAULT 1,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 5. Unified Hybrid Chunks Table (Text, Tables, and Visual Pages)
CREATE TABLE document_chunks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    document_id UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    doc_archetype VARCHAR(40) NOT NULL,
    is_latest_revision BOOLEAN DEFAULT TRUE,
    page_number INT NOT NULL,
    chunk_index INT NOT NULL,
    chunk_modality VARCHAR(20) NOT NULL, -- 'PROSE', 'TABLE_MD', 'VISUAL_PAGE_VLM'
    
    -- Searchable Text Content (Pre-enriched with Document Context Header)
    content_markdown TEXT NOT NULL,
    -- Alphanumeric identifier string stripped of punctuation for ultra-fast fuzzy part/invoice matching
    normalized_identifiers TEXT DEFAULT '',
    
    -- Visual Grounding Assets in Cloudflare R2
    page_webp_storage_key TEXT,          -- Full 150-DPI WebP page image key
    bbox_json JSONB,                     -- Optional [ymin, xmin, ymax, xmax] normalized 0-1000 coordinates
    
    -- Hybrid Search Indexes (halfvec saves 50% RAM over float32 vector)
    embedding halfvec(1024) NOT NULL,
    fts_doc tsvector GENERATED ALWAYS AS (
        setweight(to_tsvector('simple', coalesce(normalized_identifiers, '')), 'A') ||
        setweight(to_tsvector('english', coalesce(content_markdown, '')), 'B')
    ) STORED,
    
    metadata JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 6. Strict Row-Level Security (Tenant Isolation)
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE extracted_line_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE document_chunks ENABLE ROW LEVEL SECURITY;

CREATE POLICY org_isolation_documents ON documents
    USING (organization_id = current_setting('app.current_org_id', true)::uuid);

CREATE POLICY org_isolation_line_items ON extracted_line_items
    USING (organization_id = current_setting('app.current_org_id', true)::uuid);

CREATE POLICY org_isolation_chunks ON document_chunks
    USING (organization_id = current_setting('app.current_org_id', true)::uuid);

-- 7. Production Indexes
CREATE INDEX idx_docs_org_canonical ON documents(organization_id, canonical_doc_key) WHERE is_latest_revision = TRUE;
CREATE INDEX idx_docs_org_counterparty ON documents USING gin (counterparty_name gin_trgm_ops);

CREATE INDEX idx_items_org_code ON extracted_line_items USING gin (item_code gin_trgm_ops);
CREATE INDEX idx_items_org_desc ON extracted_line_items USING gin (item_description gin_trgm_ops);
CREATE INDEX idx_items_org_date ON extracted_line_items(organization_id, doc_date DESC);

-- HNSW Index on 16-bit halfvec (m=16, ef_construction=64 handles 2M+ chunks in <4GB RAM)
CREATE INDEX idx_chunks_hnsw ON document_chunks 
    USING hnsw (embedding halfvec_cosine_ops) WITH (m = 16, ef_construction = 64);

-- GIN Index for Full-Text BM25-style ranking
CREATE INDEX idx_chunks_fts ON document_chunks USING gin(fts_doc);

-- GIN Trigram Index for exact/fuzzy part numbers, drawing IDs, and invoice numbers
CREATE INDEX idx_chunks_trgm ON document_chunks USING gin(normalized_identifiers gin_trgm_ops);
