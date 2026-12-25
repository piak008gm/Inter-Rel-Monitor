# Inter-Rel Monitor

A responsive, static first-stage prototype for a global relationship and geopolitical situation monitoring platform, with an Asia-Pacific / Indo-Pacific focus.

## Current prototype
- Responsive dashboard and mobile navigation
- Interactive 2D world map using Leaflet and OpenStreetMap tiles
- Country profile cards and six-dimension relationship assessment layout
- Relationship categories and regional filters
- Situation Monitor and Strategic Outlook (DIME / Indicators Matrix) starter views
- Explicit labels identifying all displayed scores, events, and sample records as illustrative demo data

## Important data and security limitations
- This is a UI prototype. It does not yet connect to authoritative datasets, a backend, a database, or live news feeds.
- The displayed relationship scores, event entries, and locations are sample data for interface testing only. They are not intelligence assessments and must not be used as factual conclusions.
- The assessment methodology, indicators, weights, evidence provenance, confidence grading, and human review workflow must be defined before production use.
- No user API key is collected or stored in this frontend. AI provider keys must be handled by a secure server-side service (for example, a Cloudflare Worker/Pages Function with encrypted per-user secret storage). Never put provider keys in browser code, localStorage, or a public repository.

## Deploy to Cloudflare Pages
This repository currently contains a static site. In Cloudflare:
1. Open Workers & Pages and create a Pages project.
2. Connect the GitHub repository `piak008gm/Inter-Rel-Monitor`.
3. Use the production branch `main`.
4. Set the build command to blank / none.
5. Set the build output directory to `/`.
6. Deploy.

The map uses external Leaflet assets and OpenStreetMap tiles, so the deployed site needs internet access to those services.

## Next development stages
1. Establish a verified source registry and ingestion pipeline (UN, World Bank, IMF, WTO, official government sources, and licensed event/news sources).
2. Implement PostgreSQL/PostGIS data storage and evidence provenance.
3. Define a reproducible, directional bilateral assessment methodology.
4. Add authentication, role-based access, audit logs, and review/approval workflow.
5. Implement secure server-side AI integration and per-user key management.
6. Add DIME analysis, indicators matrix, alerts, and exportable reports.

Designed by น.อ.วัชรพงษ์ กลีบม่วง.
