# Inter-Rel Monitor — Data and Assessment Methodology

## Design principles

1. **Directional relationships:** A's relationship assessment toward B is separate from B's assessment toward A.
2. **Evidence first:** Every published assessment must link to dated evidence with a source URL and collection timestamp.
3. **Separation of fact and analysis:** Source records, analyst interpretations, and AI-generated suggestions must be stored separately.
4. **No automatic publication:** AI may assist with extraction or drafting, but must not publish or change a country score without human review.
5. **Uncertainty is explicit:** Confidence and source reliability are recorded independently; missing evidence is not treated as neutral evidence.

## Initial dimensions

- Military
- Diplomatic
- Government
- Societal
- Trade
- Economic Policy

Each dimension may be scored from -100 to +100 only after indicator definitions, scoring anchors, weights, time windows, and evidence rules are approved. The initial database permits null scores to avoid presenting unsupported values.

## Publication workflow

Draft → Reviewed → Published → Superseded

Only reviewed and published assessments are exposed by the initial read API. Production authorization and reviewer identity controls are still to be implemented.

## Proposed source registry — not yet connected

- United Nations datasets and voting records
- World Bank and IMF datasets
- WTO trade and policy publications
- Official government and foreign ministry releases
- Licensed event and news providers
- Specialist datasets subject to license, coverage, and provenance review

No source is considered connected until ingestion, licensing, update cadence, and validation are implemented and tested.
