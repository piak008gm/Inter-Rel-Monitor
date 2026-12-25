from app.ingestion.world_bank import normalize_country, normalize_indicator
from app.source_registry import is_approved_source_url


def test_country_normalization():
    result = normalize_country({
        "id": "THA",
        "iso2Code": "TH",
        "name": "Thailand",
        "region": {"value": "East Asia & Pacific"},
        "adminregion": {"value": "East Asia & Pacific (excluding high income)"},
    })
    assert result is not None
    assert result["payload"]["iso3"] == "THA"
    assert result["payload"]["iso2"] == "TH"
    assert len(result["content_hash"]) == 64


def test_country_normalization_rejects_invalid_record():
    assert normalize_country({"id": "XX", "name": "Invalid"}) is None


def test_indicator_normalization_preserves_null_values():
    result = normalize_indicator({
        "country": {"id": "THA"},
        "date": "2024",
        "value": None,
        "unit": "",
        "obs_status": "",
        "decimal": "1",
    }, "NY.GDP.MKTP.CD")
    assert result is not None
    assert result["payload"]["value"] is None
    assert result["external_id"] == "THA:NY.GDP.MKTP.CD:2024"


def test_source_url_allowlist():
    assert is_approved_source_url("https://api.worldbank.org/v2/country", ("api.worldbank.org",))
    assert not is_approved_source_url("http://api.worldbank.org/v2/country", ("api.worldbank.org",))
    assert not is_approved_source_url("https://api.worldbank.org.attacker.example/", ("api.worldbank.org",))
