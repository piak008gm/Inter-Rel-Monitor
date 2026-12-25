"""Curated source metadata and URL allowlist checks.

A source remains inactive until it is reviewed and explicitly enabled in the database.
"""
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass(frozen=True)
class SourceDefinition:
    source_key: str
    display_name: str
    publisher: str
    source_kind: str
    base_url: str
    approved_domains: tuple[str, ...]
    description: str
    update_expectation: str


SOURCE_DEFINITIONS = (
    SourceDefinition(
        source_key="world_bank_api",
        display_name="World Bank Indicators API",
        publisher="World Bank",
        source_kind="official_api",
        base_url="https://api.worldbank.org/v2/",
        approved_domains=("api.worldbank.org",),
        description="Official API for country metadata and development indicators.",
        update_expectation="As published by the World Bank",
    ),
)


def is_approved_source_url(url: str, approved_domains: tuple[str, ...] | list[str]) -> bool:
    """Accept HTTPS URLs only when their exact hostname is allowlisted."""
    try:
        parsed = urlparse(url)
        hostname = (parsed.hostname or "").lower().rstrip(".")
        return parsed.scheme == "https" and hostname in {
            domain.lower().rstrip(".") for domain in approved_domains
        }
    except (TypeError, ValueError):
        return False
