# RXLytics dashboard validation

Validated on 29 November 2026 on Windows with Python 3.13, Streamlit 1.54.0, Plotly 6.5.2, Pandas 2.3.3 and DuckDB 2.0.1.

| Check | Observed result |
|---|---|
| Local server | Streamlit started on loopback. Both its health endpoint and the bundled map asset returned HTTP 200. |
| Navigation and charts | All six pages loaded through the sidebar with 25 Plotly figures in total. Streamlit AppTest and headless Microsoft Edge both passed. |
| Filters and empty results | AppTest exercised drug selection, Top-N, unit-cost eligibility, ranking search, a no-match search, geography scope/metric/state, specialty metric/drug and therapeutic class/product metric. |
| Download | Edge downloaded a CSV after a Semaglutide search. All three downloaded name pairs matched the filter. |
| Offline map | Edge rendered 51 state/DC polygons with external browser requests blocked. Non-state codes remained in the full table. |
| Responsive cards | The overview KPI grid fit a 390-pixel browser viewport without horizontal overflow. |
| Missing exports | A simulated missing KPI export showed a file-specific restoration message in the app. |
| Phase A totals | The 3,144 name pairs were unique. Drug aggregates reconciled to the national totals and all four ranking exports matched their independently filtered and sorted lists. |
| Phase B totals | State and specialty claims, fills, records and expenditure reconciled to Phase A. Weighted state costs, special geography codes, unknown specialties and concentration endpoints were checked. |
| Phase C totals | Verified pairs, ingredient totals and product types reconciled to the class totals. Age reported/missing counts and suppression flags reconciled to the published row count. |
| Source preservation | Byte sizes and modification timestamps were identical before and after for the raw CSV, cleaned Parquet and existing database. |

An independent bounded DuckDB scan of the cleaned Parquet matched the exports on **26,794,878 records**, **1,393,568,104 claims**, **$212,689,454,816.12 in drug expenditure**, **2,571,011,753.2 standardized fills** and **1,104,162 observed NPIs**. It also counted **14,724,059 rows reporting age 65+ claims**, **3,094,106 rows reporting age 65+ beneficiaries** and **12,037,369 rows reporting overall beneficiaries**. These are row coverage counts.

The dashboard shows the existing Phase A, B and C check reports with 27, 139 and 157 passing rows respectively and zero failing rows. The Streamlit process used about **152 MiB** of working set after the browser tests, with a **154 MiB** reported peak. This measurement covers the server process in the local test and excludes the browser and separate DuckDB validation process.

The supplied visual direction was implemented from the written palette and layout because the reference image was absent from the attachment. Browser QA used headless Edge at desktop size and a narrow-width overview check. Cross-browser layout and exhaustive mobile interactions remain unverified.

Run `python -m dashboard.validate` from the project root after installing the requirements. The managed verification environment required separate invocations because installed UI packages and the DuckDB Parquet scan were accessible in different execution modes. The script exposes `--part app` and `--part parquet` for those runs.
