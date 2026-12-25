#!/usr/bin/env python3
"""Build the static country metadata snapshot from the World Bank API."""
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://api.worldbank.org/v2"
OUT = Path("data/countries.json")

def get_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Inter-Rel-Monitor/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=45) as response:
        return json.load(response)

def fetch_countries(language="en"):
    url = f"{BASE}/{language}/country?format=json&per_page=400"
    payload = get_json(url)
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise RuntimeError(f"Unexpected World Bank response for language={language}")
    return payload[1]

def main():
    en = fetch_countries("en")
    try:
        th = fetch_countries("th")
        thai_names = {item.get("id"): item.get("name") for item in th if item.get("id") and item.get("name")}
    except Exception:
        thai_names = {}

    fetched_at = datetime.now(timezone.utc).isoformat()
    records = []
    for item in en:
        region = (item.get("region") or {}).get("value", "").strip()
        code3 = item.get("id", "")
        code2 = item.get("iso2Code", "")
        if not code3 or len(code3) != 3 or not code2 or not region or region == "Aggregates":
            continue
        lat = item.get("latitude")
        lng = item.get("longitude")
        try:
            lat = float(lat) if lat not in (None, "") else None
            lng = float(lng) if lng not in (None, "") else None
        except (TypeError, ValueError):
            lat, lng = None, None
        records.append({
            "worldBankCode3": code3,
            "worldBankCode2": code2,
            "name": item.get("name", ""),
            "nameLocal": thai_names.get(code3) or item.get("name", ""),
            "capital": item.get("capitalCity") or "",
            "region": region,
            "regionCode": (item.get("region") or {}).get("id", ""),
            "incomeLevel": (item.get("incomeLevel") or {}).get("value", ""),
            "incomeCode": (item.get("incomeLevel") or {}).get("id", ""),
            "lendingType": (item.get("lendingType") or {}).get("value", ""),
            "latitude": lat,
            "longitude": lng,
            "source": "World Bank Open Data",
            "sourceUrl": f"{BASE}/country/{code2}?format=json"
        })
    if not records:
        raise RuntimeError("No country/economy records passed validation")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schemaVersion": 1,
        "source": "World Bank Open Data",
        "sourceUrl": f"{BASE}/country?format=json&per_page=400",
        "fetchedAt": fetched_at,
        "recordCount": len(records),
        "records": sorted(records, key=lambda row: row["name"].casefold())
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(records)} country/economy records to {OUT}")

if __name__ == "__main__":
    main()
