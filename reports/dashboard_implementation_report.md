# RXLytics dashboard implementation

## Architecture and data flow

CMS raw CSV → existing DuckDB cleaning → compressed Parquet → validated Phase A, B and C CSV exports → cached Pandas tables → Streamlit views and Plotly charts.

Opening a page reads only the small exports it uses. A widget change reruns that page, and Streamlit reuses parsed tables until their file modification time changes. Calculations such as chart coverage use filtered aggregates. The interface uses published weighted ratios directly, so a small state or drug does not receive the same weight as a large one in a national average.

- `dashboard/app.py` handles navigation, source labeling and missing-export feedback.
- `dashboard/data.py` resolves paths, caches CSV reads, applies unit-cost eligibility and joins verified pair metadata on both names.
- `dashboard/views.py` implements the page controls and charts.
- `dashboard/ui.py` provides reusable cards, chart formatting, tables and downloads. `styles.css` defines the palette and layout.
- `dashboard/validate.py` reconciles the outputs, independently verifies national and reporting totals from Parquet using DuckDB and exercises Streamlit widgets.

The application has no runtime database connection. The existing database was inspected in read-only mode and contained no tables. The analytical results are available in the validated exports. The bundled map boundary asset is served by Streamlit. [Plotly US boundary source](https://cdn.plot.ly/usa_110m.json)

## Completed features and coverage

| Page | Primary inputs | Demonstrable features |
|---|---|---|
| Market Overview | Phase A KPIs and top rankings, Phase B concentration, Phase C totals and age coverage | National cards, side-by-side volume and expenditure rankings, concentration curve, class comparison and validated insights |
| Drug Intelligence | Phase A full drug metrics | Searchable name-pair profile, Top-N charts, ranking metric, log-scale scatter, sortable/searchable table and filtered CSV |
| Prescriber Intelligence | Phase B NPI, volume, concentration and specialty exports | Volume distribution, cumulative claims curve with top-1/5/10/20% milestones, specialty metrics and selected-drug breakdown |
| Geographic Intelligence | Phase B state, geography code and selected-drug exports | Offline US choropleth, metric and drug filters, location inspection, full rankings and CSV |
| Therapeutic Class Analytics | Phase C class exports and verified mapping | Class selection, between-class comparison, ingredient shares, product-type mix, leading locations and specialties, verified pairs and CSV |
| Data Quality and Methodology | Phase C national age audit, missing-value summary and Phase A/B/C validation reports | Actual file sizes, reporting coverage, suppression flags, beneficiary count availability, mapping provenance and validation results |

## Interpretation and limits

- Drug-specific geography and specialty selectors cover the pairs investigated in Phase B.
- Geography describes prescriber location. The choropleth covers the 50 states and DC. Island areas and other source codes remain available in the full ranking.
- Results describe published 2023 Medicare Part D activity. Claims include refills. NPIs may identify individuals or organizations. Name pairs are published labels. Expenditure is aggregate drug cost from multiple payers.
- Phase C covers the verified Statins and DPP-4 inhibitor mapping. Age-specific shares use matched rows. Beneficiary counts describe field availability and may include the same individual across records.
- Historical processing, beneficiary geography integration, ML, opportunity scoring and deployment remain outside this implementation.

See the [Windows startup and demonstration guide](../dashboard/README.md).
