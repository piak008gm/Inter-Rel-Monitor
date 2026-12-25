# Inter-Rel Monitor — V1 Simple MVP

A lightweight first release focused on ease of use. The initial version is a static web application with four straightforward sections:

1. **Dashboard** — a compact global overview.
2. **Interactive Map** — a 2D map with selectable country markers and a simple regional filter.
3. **Country Profiles** — basic country information and six relationship-assessment dimensions.
4. **Situation Monitor** — a lightweight manual event register. Users only need to enter an event summary and source URL; country is optional, while date and the initial review status are set automatically.

The country directory is sourced from the World Bank Country API. It includes World Bank country/economy identifiers (which may fall back to World Bank codes where ISO codes are unavailable), names, capital cities, geographic coordinates, World Bank regions, income groups, and lending classifications. Country profiles also include the latest available population, GDP (current US$), GDP per capita (current US$), military expenditure (% of GDP), exports and imports of goods and services (% of GDP), total trade (% of GDP), and net FDI inflows (BoP, current US$). Each indicator retains its own observation year; missing values are displayed as unavailable rather than estimated. The military-expenditure series is sourced from SIPRI via World Bank; the FDI balance-of-payments series is sourced from IMF via World Bank. Trade and national-accounts indicators follow the source organizations identified in World Bank indicator metadata. Aggregate rows are excluded. Thai-language names are used when the API provides them; otherwise the English name is retained. The app first looks for the shared static snapshot at `data/countries.json`, then falls back to the World Bank API, and caches the retrieved copy in the current browser (localStorage). Users can refresh the database manually. If online sources are unavailable, the app uses the last cached copy or a small fallback list.

## V1 design principles

- Keep the interface responsive and easy to understand on desktop and mobile.
- Keep the application static and lightweight; do not require a database or server to open the first version.
- Use a shared World Bank country metadata snapshot (`data/countries.json`) with browser cache and an offline fallback.
- Show assessment dimensions as **not assessed** until evidence and a review process are available.
- Do not invent relationship scores, news, or events.
- Keep the map on an English-language OpenStreetMap basemap.
- Defer advanced features until the basic workflow is useful and stable.

## Explicitly out of scope for V1

- PostgreSQL/PostGIS and a complex backend.
- Automated multi-source data ingestion and scheduled crawlers.
- User accounts, role management, and complex approval workflows.
- AI provider integration and API-key management.
- Automated relationship scoring, forecasting, alerts, and report exports.
- Advanced DIME / Indicators Matrix workbench.
- Cross-device synchronization for manually entered events.

These can be considered for later versions after the V1 workflow has been tested.

## Run locally

Open `index.html` in a browser. An internet connection is required for Leaflet and OpenStreetMap map tiles. If the static snapshot is not yet present, the app attempts to retrieve country metadata directly from the World Bank API. The browser stores a local cached copy after a successful retrieval.

## Refresh the shared country database

The repository includes `scripts/update_country_database.py` and `.github/workflows/refresh-country-database.yml`. The workflow can be run manually from GitHub Actions and is configured for a weekly refresh. It retrieves country metadata plus the latest non-empty observations for population (`SP.POP.TOTL`), GDP (`NY.GDP.MKTP.CD`), GDP per capita (`NY.GDP.PCAP.CD`), military expenditure (`MS.MIL.XPND.GD.ZS`), exports (`NE.EXP.GNFS.ZS`), imports (`NE.IMP.GNFS.ZS`), trade (`NE.TRD.GNFS.ZS`), and net FDI inflows (`BN.KLT.DINV.CD`). It writes `data/countries.json`, which the app uses as its shared static snapshot. The scheduled workflow becomes active on the repository's default branch after this change is merged there. Until the first successful workflow run creates the snapshot, the app falls back to the World Bank API and then to its browser cache.

## Deploy to Cloudflare Pages

This is a static site:
1. Create a Cloudflare Pages project connected to this GitHub repository.
2. Select the intended production branch.
3. Leave the build command blank.
4. Set the build output directory to `/`.
5. Deploy.

Deployment has not been performed as part of this change.

## Later development path

1. Confirm the V1 navigation and map work well on desktop and mobile.
2. Keep the V1 indicator set focused; add further indicators only when useful, preserving the observation year, source metadata, and missing values.
3. Maintain the simple, human-entered event list with source URLs. V1 stores event entries in the current browser only (localStorage); records do not sync across devices or browsers and may be lost if site data is cleared.
4. Add a clear evidence-based workflow for relationship assessments.
5. Consider backend, live feeds, authentication, and AI only when a demonstrated need exists.

Designed by น.อ.วัชรพงษ์ กลีบม่วง.
