# Backend foundation

FastAPI service for Inter-Rel Monitor. This increment provides read-only API endpoints and a PostgreSQL/PostGIS schema foundation.

## Local setup

1. Install PostgreSQL 15+ with PostGIS 3+.
2. Create a database and enable the PostGIS extension.
3. Copy .env.example to .env and set DATABASE_URL.
4. Install dependencies with pip install -r requirements.txt.
5. Apply migrations/001_initial_schema.sql to the database.
6. Run from this directory: uvicorn app.main:app --reload.
7. Open /docs for the interactive API reference.

## Endpoints

- GET /api/v1/health
- GET /api/v1/countries?region=Asia-Pacific&search=Thailand
- GET /api/v1/relationships?country=THA
- GET /api/v1/events?region=Asia-Pacific

## Current limits

- No authentication or write endpoints yet.
- No external data ingestion is enabled.
- No API keys are accepted by this service.
- Relationship records are directional and only reviewed/published records are returned.
- Scores remain nullable until methodology and evidence are approved.
- API health does not imply source-data freshness.

## Security baseline

Do not commit .env, database passwords, provider API keys, or tokens. Production deployment must add authentication, role-based authorization, TLS, rate limits, audit controls, secret management, backups, and restricted CORS origins before exposing sensitive endpoints.
