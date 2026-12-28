-- Inter-Rel Monitor initial schema. Requires PostgreSQL 15+ and PostGIS 3+.
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS countries (
    iso3 CHAR(3) PRIMARY KEY, iso2 CHAR(2) UNIQUE, name VARCHAR(160) NOT NULL,
    official_name VARCHAR(240), region VARCHAR(100), subregion VARCHAR(100), capital VARCHAR(160),
    centroid GEOGRAPHY(POINT, 4326), is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS relationship_assessments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_country_iso3 CHAR(3) NOT NULL REFERENCES countries(iso3),
    target_country_iso3 CHAR(3) NOT NULL REFERENCES countries(iso3),
    assessment_date TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    overall_score SMALLINT CHECK (overall_score BETWEEN -100 AND 100),
    status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'reviewed', 'published', 'superseded')),
    confidence VARCHAR(20) CHECK (confidence IN ('low', 'moderate', 'high')),
    methodology_version VARCHAR(40) NOT NULL, analyst_note TEXT, reviewed_by VARCHAR(160), reviewed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), CHECK (source_country_iso3 <> target_country_iso3)
);
CREATE INDEX IF NOT EXISTS idx_relationship_pair_date ON relationship_assessments(source_country_iso3, target_country_iso3, assessment_date DESC);
CREATE INDEX IF NOT EXISTS idx_relationship_status_date ON relationship_assessments(status, assessment_date DESC);

CREATE TABLE IF NOT EXISTS relationship_dimensions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    assessment_id UUID NOT NULL REFERENCES relationship_assessments(id) ON DELETE CASCADE,
    dimension VARCHAR(40) NOT NULL CHECK (dimension IN ('military', 'diplomatic', 'government', 'societal', 'trade', 'economic_policy')),
    score SMALLINT CHECK (score BETWEEN -100 AND 100), rationale TEXT, UNIQUE (assessment_id, dimension)
);

CREATE TABLE IF NOT EXISTS evidence (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), source_name VARCHAR(200) NOT NULL, source_type VARCHAR(40) NOT NULL,
    source_url TEXT NOT NULL, title TEXT NOT NULL, published_at TIMESTAMPTZ, collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    source_reliability VARCHAR(20) CHECK (source_reliability IN ('A', 'B', 'C', 'D', 'E', 'F')),
    information_credibility VARCHAR(20) CHECK (information_credibility IN ('1', '2', '3', '4', '5', '6')),
    summary TEXT, content_hash CHAR(64), language VARCHAR(12), created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (source_url, content_hash)
);
CREATE INDEX IF NOT EXISTS idx_evidence_published ON evidence(published_at DESC);

CREATE TABLE IF NOT EXISTS assessment_evidence (
    assessment_id UUID NOT NULL REFERENCES relationship_assessments(id) ON DELETE CASCADE,
    evidence_id UUID NOT NULL REFERENCES evidence(id) ON DELETE RESTRICT,
    relevance VARCHAR(20) NOT NULL DEFAULT 'supporting' CHECK (relevance IN ('supporting', 'contradicting', 'contextual')),
    analyst_comment TEXT, PRIMARY KEY (assessment_id, evidence_id)
);

CREATE TABLE IF NOT EXISTS global_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), title TEXT NOT NULL, description TEXT, event_type VARCHAR(50) NOT NULL,
    region VARCHAR(100), event_date TIMESTAMPTZ NOT NULL, location GEOGRAPHY(POINT, 4326), source_url TEXT,
    confidence VARCHAR(20) CHECK (confidence IN ('low', 'moderate', 'high')),
    verification_status VARCHAR(20) NOT NULL DEFAULT 'unverified' CHECK (verification_status IN ('unverified', 'corroborated', 'verified', 'rejected')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_events_date ON global_events(event_date DESC);
CREATE INDEX IF NOT EXISTS idx_events_location ON global_events USING GIST(location);

CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), actor_id VARCHAR(160), action VARCHAR(100) NOT NULL,
    entity_type VARCHAR(80) NOT NULL, entity_id VARCHAR(160), occurred_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb
);

-- Country-pair assessments are directional: A->B and B->A are separate records.
-- Scores remain nullable until supported by evidence and approved methodology.
-- Do not seed fabricated country scores or events into production.
