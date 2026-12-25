# Inter-Rel Monitor — V1 Simple MVP

A lightweight first release focused on ease of use. The initial version is a static web application with four straightforward sections:

1. **Dashboard** — a compact global overview.
2. **Interactive Map** — a 2D map with selectable country markers and a simple regional filter.
3. **Country Profiles** — basic country information and six relationship-assessment dimensions.
4. **Situation Monitor** — a single place to review verified events and their source links when the source workflow is added.

The initial country list is a small demonstration dataset used to test navigation and map behavior. It is not a complete country database, and it contains no real relationship scores or verified events.

## V1 design principles

- Keep the interface responsive and easy to understand on desktop and mobile.
- Keep the application static and lightweight; do not require a database or server to open the first version.
- Use one small country dataset in the frontend for the initial demonstration.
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

These can be considered for later versions after the V1 workflow has been tested.

## Run locally

Open `index.html` in a browser. An internet connection is required for the Leaflet library and OpenStreetMap map tiles.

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
2. Replace the small demonstration country list with a verified country dataset.
3. Add a simple, human-maintained event list with source URLs.
4. Add a clear evidence-based workflow for relationship assessments.
5. Consider backend, live feeds, authentication, and AI only when a demonstrated need exists.

Designed by น.อ.วัชรพงษ์ กลีบม่วง.
