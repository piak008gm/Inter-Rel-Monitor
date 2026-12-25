-- Source registry and ingestion audit schema.
-- Apply after 001_initial_schema.sql. No external feed is activated by this migration.

CREATE TABLE IF NOT EXISTS source_registry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_key VARCHAR(100) NOT NULL UNIQUE,
    display_name VARCHAR(200) NOT NULL,
    publisher VARCHAR(200) NOT NULL,
    source_kind VARCHAR(40) NOT NULL CHECK (source_kind IN ('official_api', 'official_document', 'news', 'research', 'other')),
    base_url TEXT NOT NULL,
    approved_domains TEXT[] NOT NULL,
    description TEXT,
    update_expectation VARCHAR(100),
    enabled BOOLEAN NOT NULL DEFAULT FALSE,
    approval_status VARCHAR(20) NOT NULL DEFAULT 'proposed' CHECK (approval_status IN ('proposed', 'approved', 'suspended')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ingestion_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID NOT NULL REFERENCES source_registry(id),
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    status VARCHAR(20) NOT NULL DEFAULT 'running' CHECK (status IN ('running', 'succeeded', 'partial', 'failed')),
    records_seen INTEGER NOT NULL DEFAULT 0 CHECK (records_seen >= 0),
    records_inserted INTEGER NOT NULL DEFAULT 0 CHECK (records_inserted >= 0),
    records_updated INTEGER NOT NULL DEFAULT 0 CHECK (records_updated >= 0),
    error_summary TEXT,
    request_metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);
CREATE INDEX IF NOT EXISTS idx_ingestion_runs_source_started ON ingestion_runs(source_id, started_at DESC);

CREATE TABLE IF NOT EXISTS source_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID NOT NULL REFERENCES source_registry(id),
    ingestion_run_id UUID REFERENCES ingestion_runs(id),
    external_id VARCHAR(300),
    record_type VARCHAR(80) NOT NULL,
    title TEXT,
    source_url TEXT NOT NULL,
    published_at TIMESTAMPTZ,
    collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    content_hash CHAR(64) NOT NULL,
    payload JSONB NOT NULL,
    review_status VARCHAR(20) NOT NULL DEFAULT 'unreviewed' CHECK (review_status IN ('unreviewed', 'accepted', 'rejected')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (source_id, content_hash)
);
CREATE INDEX IF NOT EXISTS idx_source_records_published ON source_records(published_at DESC);
CREATE INDEX IF NOT EXISTS idx_source_records_type ON source_records(record_type);
CREATE INDEX IF NOT EXISTS idx_source_records_payload ON source_records USING GIN(payload);

-- Initial source is registered but disabled until an administrator approves it.
INSERT INTO source_registry (
    source_key, display_name, publisher, source_kind, base_url, approved_domains,
    description, update_expectation, enabled, approval_status
) VALUES (
    'world_bank_api',
    'World Bank Indicators API',
    'World Bank',
    'official_api',
    'https://api.worldbank.org/v2/',
    ARRAY['api.worldbank.org'],
    'Official World Bank API for country metadata and development indicators.',
    'As published by the World Bank',
    FALSE,
    'proposed'
) ON CONFLICT (source_key) DO NOTHING;
