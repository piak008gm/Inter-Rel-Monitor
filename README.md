# Inter-Rel Monitor — V1 Simple MVP

A lightweight first release focused on ease of use. The initial version is a static web application with four straightforward sections:

1. **Dashboard** — a compact global overview.
2. **Interactive Map** — a 2D map with selectable country markers and a simple regional filter.
3. **Country Profiles** — basic country information and six relationship-assessment dimensions.
4. **Situation Monitor** — a lightweight manual event register. Users only need to enter an event summary and source URL; country is optional, while date and the initial review status are set automatically.

The country directory is loaded from the World Bank Country API. It includes country/economy codes, names, capital cities, geographic coordinates, World Bank regions, income groups, and lending classifications. Aggregate rows are excluded. Thai-language names are used when the API provides them; otherwise the English name is retained. The first load is cached in the current browser (localStorage), and users can refresh it manually. If the API is unavailable, the app uses a small fallback list or the last cached copy. This browser cache is not a shared repository database and does not synchronize across devices.

## V1 design principles

- Keep the interface responsive and easy to understand on desktop and mobile.
- Keep the application static and lightweight; do not require a database or server to open the first version.
- Use World Bank country metadata as the initial country directory, with a browser cache and a small offline fallback.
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

Open `index.html` in a browser. An internet connection is required for Leaflet, OpenStreetMap map tiles, and the initial World Bank data retrieval. The browser stores a local cached copy after a successful retrieval.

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
2. Add population, GDP, and GDP-per-capita indicators with their observation years, keeping source metadata and missing values explicit.
3. Maintain the simple, human-entered event list with source URLs. V1 stores event entries in the current browser only (localStorage); records do not sync across devices or browsers and may be lost if site data is cleared.
4. Add a clear evidence-based workflow for relationship assessments.
5. Consider backend, live feeds, authentication, and AI only when a demonstrated need exists.

Designed by น.อ.วัชรพงษ์ กลีบม่วง.
