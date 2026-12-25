#!/usr/bin/env python3
"""Build a static country and latest economic-indicator snapshot from World Bank API."""
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://api.worldbank.org/v2"
OUT = Path("data/countries.json")
INDICATORS = {
    "population": {"code": "SP.POP.TOTL", "label": "Population, total"},
    "gdp": {"code": "NY.GDP.MKTP.CD", "label": "GDP (current US$)"},
    "gdpPerCapita": {"code": "NY.GDP.PCAP.CD", "label": "GDP per capita (current US$)"},
    "militaryExpenditure": {"code": "MS.MIL.XPND.GD.ZS", "label": "Military expenditure (% of GDP)"},
    "exports": {"code": "NE.EXP.GNFS.ZS", "label": "Exports of goods and services (% of GDP)"},
    "imports": {"code": "NE.IMP.GNFS.ZS", "label": "Imports of goods and services (% of GDP)"},
    "trade": {"code": "NE.TRD.GNFS.ZS", "label": "Trade (% of GDP)"},
    "fdiNetInflows": {"code": "BN.KLT.DINV.CD", "label": "Foreign direct investment, net (BoP, current US$)"},
}

def get_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Inter-Rel-Monitor/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)

def fetch_countries(language="en"):
    payload = get_json(f"{BASE}/{language}/country?format=json&per_page=400")
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise RuntimeError(f"Unexpected World Bank response for language={language}")
    return payload[1]

def fetch_latest_indicator(code):
    url = f"{BASE}/country/all/indicator/{code}?format=json&mrnev=1&per_page=1000"
    payload = get_json(url)
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        raise RuntimeError(f"Unexpected World Bank indicator response for {code}")
    values = {}
    metadata = payload[0] or {}
    pages = int(metadata.get("pages", 1))
    for page in range(1, pages + 1):
        page_payload = payload if page == 1 else get_json(url + f"&page={page}")
        if not isinstance(page_payload, list) or len(page_payload) < 2 or not isinstance(page_payload[1], list):
            raise RuntimeError(f"Unexpected World Bank indicator response for {code}, page={page}")
        for row in page_payload[1]:
            # country.id is commonly ISO alpha-2; countryiso3code matches the
            # World Bank country metadata key used by the country snapshot.
            country_code = row.get("countryiso3code") or (row.get("country") or {}).get("id")
            value = row.get("value")
            if country_code and value is not None:
                values[country_code] = {"value": value, "year": row.get("date"), "indicatorCode": code}
    return values

def main():
    en = fetch_countries("en")
    try:
        th = fetch_countries("th")
        thai_names = {item.get("id"): item.get("name") for item in th if item.get("id") and item.get("name")}
    except Exception:
        thai_names = {}

    indicator_data = {}
    for key, definition in INDICATORS.items():
        indicator_data[key] = fetch_latest_indicator(definition["code"])

    fetched_at = datetime.now(timezone.utc).isoformat()
    records = []
    for item in en:
        region = (item.get("region") or {}).get("value", "").strip()
        code3 = item.get("id", "")
        code2 = item.get("iso2Code", "")
        if not code3 or len(code3) != 3 or not code2 or not region or region == "Aggregates":
            continue
        try:
            lat = float(item.get("latitude")) if item.get("latitude") not in (None, "") else None
            lng = float(item.get("longitude")) if item.get("longitude") not in (None, "") else None
        except (TypeError, ValueError):
            lat, lng = None, None
        economic = {key: values.get(code3) for key, values in indicator_data.items()}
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
            "economicIndicators": economic,
            "source": "World Bank Open Data",
            "sourceUrl": f"{BASE}/country/{code2}?format=json"
        })
    if not records:
        raise RuntimeError("No country/economy records passed validation")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schemaVersion": 3,
        "source": "World Bank Open Data",
        "sourceUrl": f"{BASE}/country?format=json&per_page=400",
        "indicatorDefinitions": INDICATORS,
        "fetchedAt": fetched_at,
        "recordCount": len(records),
        "records": sorted(records, key=lambda row: row["name"].casefold())
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(records)} country/economy records with latest indicators to {OUT}")

if __name__ == "__main__":
    main()
