from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from .config import settings
from .database import database_is_configured, get_db, ping_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Inter-Rel Monitor API", version="0.1.0", description="Directional country relationship assessments and geopolitical evidence API.", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=False, allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["Content-Type", "Authorization"])


@app.get("/", tags=["system"])
def root():
    return {"service": "Inter-Rel Monitor API", "version": "0.1.0", "docs": "/docs"}


@app.get(f"{settings.api_prefix}/health", tags=["system"])
def health():
    if not database_is_configured():
        return {"status": "degraded", "database": "not_configured", "environment": settings.app_env}
    try:
        ping_database()
        return {"status": "ok", "database": "connected", "environment": settings.app_env}
    except Exception:
        return {"status": "degraded", "database": "unavailable", "environment": settings.app_env}


@app.get(f"{settings.api_prefix}/countries", tags=["countries"])
def list_countries(region: str | None = Query(default=None, max_length=100), search: str | None = Query(default=None, max_length=100), limit: int = Query(default=100, ge=1, le=250), db: Session = Depends(get_db)):
    sql = """SELECT iso3, iso2, name, region, subregion FROM countries WHERE is_active = TRUE AND (:region IS NULL OR region = :region) AND (:search IS NULL OR name ILIKE :pattern OR iso3 ILIKE :pattern) ORDER BY name LIMIT :limit"""
    rows = db.execute(text(sql), {"region": region, "search": search, "pattern": f"%{search}%" if search else None, "limit": limit}).mappings().all()
    return [dict(row) for row in rows]


@app.get(f"{settings.api_prefix}/relationships", tags=["relationships"])
def list_relationships(country: str | None = Query(default=None, min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"), status: str | None = Query(default=None, max_length=30), limit: int = Query(default=100, ge=1, le=250), db: Session = Depends(get_db)):
    sql = """SELECT id::text AS id, source_country_iso3, target_country_iso3, assessment_date, overall_score, status, confidence, methodology_version FROM relationship_assessments WHERE status IN ('reviewed', 'published') AND (:country IS NULL OR source_country_iso3 = UPPER(:country) OR target_country_iso3 = UPPER(:country)) AND (:status IS NULL OR status = :status) ORDER BY assessment_date DESC LIMIT :limit"""
    rows = db.execute(text(sql), {"country": country, "status": status, "limit": limit}).mappings().all()
    return [dict(row) for row in rows]


@app.get(f"{settings.api_prefix}/events", tags=["events"])
def list_events(region: str | None = Query(default=None, max_length=100), limit: int = Query(default=100, ge=1, le=250), db: Session = Depends(get_db)):
    sql = """SELECT id::text AS id, title, event_type, region, event_date, source_url, confidence, verification_status FROM global_events WHERE (:region IS NULL OR region = :region) AND verification_status <> 'rejected' ORDER BY event_date DESC LIMIT :limit"""
    rows = db.execute(text(sql), {"region": region, "limit": limit}).mappings().all()
    return [dict(row) for row in rows]
