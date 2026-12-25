# Source Registry & Data Ingestion

## Current scope

This increment adds:
- A source registry with explicit approval and activation fields.
- An ingestion-run audit table and immutable source-record payload storage.
- A read-only adapter for the official World Bank Indicators API.
- Deterministic normalization and SHA-256 content hashes.
- URL allowlist validation and unit tests for normalization.

The migration registers the World Bank API as **proposed and disabled**. No feed is activated and no live data is imported by applying the migration alone.

## Apply migration

After applying `001_initial_schema.sql`, apply:

```bash
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f migrations/002_source_registry.sql
```

## Adapter usage

The adapter functions are asynchronous:
- `fetch_countries()`
- `fetch_indicator(indicator_code, country_code="all", date_range=None, page=1, per_page=100)`

Indicator requests are bounded to one page per call. The caller is responsible for controlled pagination and rate limiting. The adapter does not write to the database, alter country relationship scores, or publish assessments.

## Review and activation

Before enabling any source:
1. Confirm publisher ownership and the official API/documentation.
2. Review licensing, terms of use, rate limits, and attribution requirements.
3. Verify the source domain and endpoint behavior.
4. Set `approval_status='approved'` and `enabled=TRUE` through an authenticated administrative workflow.
5. Record ingestion run metadata and retain source payloads for traceability.

## Data governance

- Preserve null values; do not replace missing observations with zero.
- Store original source payload separately from analyst interpretation.
- Deduplicate by source and content hash.
- Do not treat economic indicators as direct measures of diplomatic alignment.
- AI may assist with classification or summaries, but must not approve sources or publish country scores.
- API credentials, if introduced later, must remain server-side and outside Git.
