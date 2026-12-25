"""Read-only adapter for the official World Bank Indicators API.

This module fetches and normalizes records only. Persistence and publication are
separate steps and must apply source approval and human-review controls.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

import httpx

BASE_URL = "https://api.worldbank.org/v2/"
ALLOWED_HOST = "api.worldbank.org"


class WorldBankAPIError(RuntimeError):
    pass


def _content_hash(payload: dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def normalize_country(item: dict[str, Any]) -> dict[str, Any] | None:
    iso3 = item.get("id")
    name = (item.get("name") or "").strip()
    if not isinstance(iso3, str) or len(iso3) != 3 or not name:
        return None
    iso2 = item.get("iso2Code")
    region = (item.get("region") or {}).get("value")
    subregion = (item.get("adminregion") or {}).get("value")
    normalized = {
        "record_type": "country_metadata",
        "external_id": iso3.upper(),
        "title": name,
        "source_url": f"{BASE_URL}country/{iso3.lower()}?format=json",
        "payload": {
            "iso3": iso3.upper(),
            "iso2": iso2 if isinstance(iso2, str) and len(iso2) == 2 else None,
            "name": name,
            "region": region,
            "subregion": subregion,
        },
    }
    normalized["content_hash"] = _content_hash(normalized["payload"])
    return normalized


def normalize_indicator(item: dict[str, Any], indicator_code: str) -> dict[str, Any] | None:
    country = item.get("country") or {}
    iso3 = country.get("id")
    year = item.get("date")
    if not isinstance(iso3, str) or len(iso3) != 3 or not year:
        return None
    value = item.get("value")
    payload = {
        "country_iso3": iso3.upper(),
        "indicator_code": indicator_code,
        "year": str(year),
        "value": value,
        "unit": item.get("unit"),
        "obs_status": item.get("obs_status"),
        "decimal": item.get("decimal"),
    }
    source_url = (
        f"{BASE_URL}country/{iso3.lower()}/indicator/{indicator_code}"
        f"?date={year}&format=json"
    )
    record = {
        "record_type": "economic_indicator",
        "external_id": f"{iso3.upper()}:{indicator_code}:{year}",
        "title": f"{indicator_code} — {iso3.upper()} — {year}",
        "source_url": source_url,
        "published_at": None,
        "payload": payload,
    }
    record["content_hash"] = _content_hash(payload)
    return record


async def _get_json(client: httpx.AsyncClient, url: str, params: dict[str, Any]) -> Any:
    response = await client.get(url, params=params)
    response.raise_for_status()
    try:
        return response.json()
    except ValueError as exc:
        raise WorldBankAPIError("World Bank API returned invalid JSON") from exc


async def fetch_countries(timeout_seconds: float = 20.0) -> list[dict[str, Any]]:
    """Fetch country metadata from the official World Bank API."""
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(timeout_seconds),
        follow_redirects=False,
        headers={"User-Agent": "Inter-Rel-Monitor/0.1 (source-ingestion)"},
    ) as client:
        response = await _get_json(
            client, f"{BASE_URL}country", {"format": "json", "per_page": 400}
        )
    if not isinstance(response, list) or len(response) < 2 or not isinstance(response[1], list):
        raise WorldBankAPIError("Unexpected World Bank country response structure")
    return [record for item in response[1] if (record := normalize_country(item))]


async def fetch_indicator(
    indicator_code: str,
    country_code: str = "all",
    date_range: str | None = None,
    page: int = 1,
    per_page: int = 100,
    timeout_seconds: float = 20.0,
) -> list[dict[str, Any]]:
    """Fetch one bounded page of an indicator series; callers control pagination."""
    if not indicator_code or not indicator_code.replace(".", "").isalnum():
        raise ValueError("Invalid World Bank indicator code")
    if not (1 <= page <= 1000 and 1 <= per_page <= 1000):
        raise ValueError("Pagination values are outside the allowed range")
    params: dict[str, Any] = {"format": "json", "page": page, "per_page": per_page}
    if date_range:
        params["date"] = date_range
    url = f"{BASE_URL}country/{country_code}/indicator/{indicator_code}"
    async with httpx.AsyncClient(
        timeout=httpx.Timeout(timeout_seconds),
        follow_redirects=False,
        headers={"User-Agent": "Inter-Rel-Monitor/0.1 (source-ingestion)"},
    ) as client:
        response = await _get_json(client, url, params)
    if not isinstance(response, list) or len(response) < 2 or not isinstance(response[1], list):
        raise WorldBankAPIError("Unexpected World Bank indicator response structure")
    return [
        record for item in response[1]
        if (record := normalize_indicator(item, indicator_code))
    ]


def collected_at_utc() -> str:
    return datetime.now(timezone.utc).isoformat()
