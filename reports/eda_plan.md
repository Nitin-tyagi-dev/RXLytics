# RXLytics exploratory data analysis plan

**Milestone target** · 5 December 2026  
**Dataset** · 2023 CMS Medicare Part D Provider and Drug  
**Status** · Proposed. The work for this document was limited to inspecting the project and preparing the plan. The SQL below is for implementation after review.

## Starting point

The project already has a reproducible cleaner, a basic Parquet validator and a more detailed DuckDB audit. The cleaner reads the original CSV as text, preserves identifiers and suppression flags, checks numeric conversions, and stages the compressed Parquet before publishing it. The audit found matching source and cleaned row counts and matching aggregate row hashes after normalization. It also confirmed that an NPI, brand name and generic name together identify a row in this release. [Cleaning and audit report](provider_drug_2023_cleaning_report.md)

I inspected the Parquet schema and opened `database/rxlitics.db` in read-only mode. The database is present and its catalog lists zero user tables or views. The analytical source will be `data/processed/provider_drug_2023_clean.parquet`, which has 22 original fields and six availability status fields. The audit baseline is 26,794,878 rows, 1,104,162 NPIs and 3,027 distinct values of `Brnd_Name`. NPI and state FIPS are strings. Claims, days supplied and beneficiary counts are integers. Standardized fills and cost are doubles. [Detailed audit](provider_drug_2023_audit.json)

One row summarizes published claims for a provider and drug name pair over 2023. The file covers published Medicare Part D activity, with small claim groups omitted by CMS. Drug expenditures combine amounts from several payers and cannot establish manufacturer revenue or Medicare's payment alone. An NPI can identify a person or an organization. [CMS 2023 release methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

## How to implement the analysis

1. **Read the source in place.** Open an in-memory DuckDB connection and create a session-scoped view over the Parquet. This lets each query name the same source without copying it. Leave both datasets and the existing database untouched.
2. **Fit the workload to 16 GB RAM.** Start with four DuckDB threads and a 4 GB memory limit. Use a project scratch directory with adequate free disk for spill, and run large aggregations sequentially. Check process memory because DuckDB's setting does not cap every allocation. Select only needed columns.
3. **Reuse small grouped results.** Create temporary DuckDB aggregates by drug name pair and by NPI for the analyses that share those levels. Keep even the million-row NPI grouping inside DuckDB. Transfer only final chart-sized tables, summary statistics and histogram bins to Pandas.
4. **Validate before charting.** Reconcile additive totals against the baseline, check denominator and ranking rules, and retain coverage alongside 65+ values. Save compact CSVs, static figures and interpretation notes under `reports/eda/` during implementation. Record the query, data year, grouping, exclusions and units for every output.

Proposed setup from the project root:

```sql
SET threads = 4;
SET memory_limit = '4GB';
SET temp_directory = 'reports/eda/_scratch';
CREATE TEMP VIEW p AS
SELECT * FROM read_parquet('data/processed/provider_drug_2023_clean.parquet');

CREATE TEMP TABLE drug AS
SELECT Brnd_Name, Gnrc_Name, SUM(Tot_Clms) AS claims,
       SUM(Tot_30day_Fills) AS fills, SUM(Tot_Drug_Cst) AS drug_cost
FROM p GROUP BY Brnd_Name, Gnrc_Name;

CREATE TEMP TABLE provider AS
SELECT Prscrbr_NPI, SUM(Tot_Clms) AS claims
FROM p GROUP BY Prscrbr_NPI;
```

Each proposed analysis below names the source columns, even when its SQL reads from one of these aggregates.

## 1. Overall dataset KPIs

**Question and value.** How large is the published dataset and how much activity does it represent? These figures orient the reader and give us a baseline to reconcile later charts.

**Columns.** `Prscrbr_NPI`, `Brnd_Name`, `Gnrc_Name`, `Tot_Clms`, `Tot_30day_Fills`, `Tot_Day_Suply`, `Tot_Drug_Cst`.

```sql
SELECT COUNT(*) AS rows, COUNT(DISTINCT Prscrbr_NPI) AS prescribers,
       COUNT(DISTINCT Brnd_Name) AS brand_name_labels,
       SUM(Tot_Clms) AS claims, SUM(Tot_30day_Fills) AS standardized_fills,
       SUM(Tot_Day_Suply) AS days_supplied, SUM(Tot_Drug_Cst) AS drug_cost
FROM p;
SELECT COUNT(*) AS distinct_name_pairs FROM drug;
```

**Visualization.** Use a compact KPI table with a unit and definition for each value.

**Limits.** Rows, claims, fills and people are different units. A beneficiary can appear under multiple providers and drugs, so omit unique patient totals. The distinct brand label count is a text-field count and does not imply branded product status.

## 2. Top drugs by prescription claims

**Question and value.** Which drug name pairs account for the most published claims? This gives RXLytics a volume ranking that can be compared with the spending ranking.

**Columns.** `Brnd_Name`, `Gnrc_Name`, `Tot_Clms`.

```sql
SELECT Brnd_Name, Gnrc_Name, claims
FROM drug ORDER BY claims DESC, Brnd_Name, Gnrc_Name LIMIT 15;
```

**Visualization.** Horizontal bars with claim counts and both names in the labels or companion table.

**Limits.** Claims include original fills and refills. One name pair can cover multiple strengths, formulations or products. Separate name pairs can refer to the same ingredient, so an ingredient-level ranking would require a reviewed crosswalk.

## 3. Top drugs by total expenditure

**Question and value.** Which drug name pairs contribute the most aggregate drug cost? Comparing this ranking with claims helps identify products whose expenditure and utilization ranks differ.

**Columns.** `Brnd_Name`, `Gnrc_Name`, `Tot_Drug_Cst`, `Tot_Clms` for context.

```sql
SELECT Brnd_Name, Gnrc_Name, drug_cost, claims,
       drug_cost / NULLIF(SUM(drug_cost) OVER (), 0) AS share_of_published_cost
FROM drug ORDER BY drug_cost DESC, Brnd_Name, Gnrc_Name LIMIT 15;
```

**Visualization.** Horizontal bars in USD millions with a companion column for claims and share of total published expenditure.

**Limits.** This is aggregate claim-associated cost from multiple payers. It cannot establish company revenue, net spend after rebates or Medicare-only payments.

## 4. Average drug cost per claim and standardized 30-day fill

**Question and value.** How much expenditure corresponds to one claim or one standardized 30-day fill? These ratios help distinguish high aggregate expenditure driven by volume from high expenditure per unit.

**Columns.** `Brnd_Name`, `Gnrc_Name`, `Tot_Drug_Cst`, `Tot_Clms`, `Tot_30day_Fills`.

```sql
SELECT Brnd_Name, Gnrc_Name, claims, fills, drug_cost,
       drug_cost / NULLIF(claims, 0) AS cost_per_claim,
       drug_cost / NULLIF(fills, 0) AS cost_per_30day_fill
FROM drug;
```

Compute the national ratios as total cost divided by total claims or fills. Using a ratio of sums weights each row by its denominator. Choose a disclosed minimum volume for ranking and keep the denominator visible. Filter and limit the chart input in DuckDB.

**Visualization.** Two horizontal bar charts for a disclosed set of high-volume drugs, with one chart per denominator.

**Limits.** These are weighted descriptive averages. Strength, formulation and dispensing patterns can affect comparisons. They do not establish a list price, patient out-of-pocket cost or cost per unique patient.

## 5. State-wise prescribing activity

**Question and value.** Where are providers associated with the most published claims and expenditure? Claims per observed NPI adds context when comparing provider locations of different sizes.

**Columns.** `Prscrbr_State_Abrvtn`, `Prscrbr_State_FIPS`, `Prscrbr_NPI`, `Tot_Clms`, `Tot_30day_Fills`, `Tot_Drug_Cst`.

```sql
SELECT COALESCE(Prscrbr_State_Abrvtn, 'Unknown') AS provider_location,
       COUNT(DISTINCT Prscrbr_NPI) AS prescribers,
       SUM(Tot_Clms) AS claims, SUM(Tot_30day_Fills) AS fills,
       SUM(Tot_Drug_Cst) AS drug_cost,
       SUM(Tot_Clms) / NULLIF(COUNT(DISTINCT Prscrbr_NPI), 0) AS claims_per_npi
FROM p GROUP BY 1 ORDER BY claims DESC;
```

Cross-tabulate abbreviation and FIPS first to check mapping. Keep alternate, non-state and unmapped codes visible in the full table. If mapping, use an explicit list of covered locations and disclose excluded totals.

**Visualization.** Ranked state bars first. A static choropleth can follow once the geographic join is verified.

**Limits.** This is prescriber geography. The dataset cannot locate beneficiaries or estimate state-level prescribing per resident. A provider may serve patients across state lines.

## 6. Prescriber specialty

**Question and value.** Which provider specialties contribute the most observed claims and expenditure? Claims per observed NPI helps distinguish groups with more providers from groups with higher observed volume per provider.

**Columns.** `Prscrbr_Type`, `Prscrbr_Type_Src`, `Prscrbr_NPI`, `Tot_Clms`, `Tot_30day_Fills`, `Tot_Drug_Cst`.

```sql
SELECT COALESCE(Prscrbr_Type, 'Unknown') AS specialty,
       COUNT(DISTINCT Prscrbr_NPI) AS prescribers,
       SUM(Tot_Clms) AS claims, SUM(Tot_30day_Fills) AS fills,
       SUM(Tot_Drug_Cst) AS drug_cost,
       SUM(Tot_Clms) / NULLIF(COUNT(DISTINCT Prscrbr_NPI), 0) AS claims_per_npi
FROM p GROUP BY 1 ORDER BY claims DESC;
```

Check specialty source coverage with counts grouped by `Prscrbr_Type_Src`. Check whether any NPI appears in multiple specialties before reconciling NPI counts across groups.

**Visualization.** Horizontal bars for top specialties and a companion table with NPI counts, cost and claims per NPI.

**Limits.** The CMS specialty assignment uses different sources and can include organizations and non-physician providers. Comparisons describe observed groups and cannot determine practice quality or prescribing appropriateness.

## 7. Prescriber volume distribution

**Question and value.** What is a typical observed claim volume per NPI and how long is the high-volume tail? This puts averages and high-volume groups in context.

**Columns.** `Prscrbr_NPI`, `Tot_Clms`.

```sql
SELECT COUNT(*) AS npis, AVG(claims) AS mean_claims,
       MEDIAN(claims) AS median_claims,
       APPROX_QUANTILE(claims, 0.90) AS p90,
       APPROX_QUANTILE(claims, 0.99) AS p99, MAX(claims) AS maximum
FROM provider;

SELECT FLOOR(LOG10(claims)) AS log10_bin, COUNT(*) AS npis
FROM provider WHERE claims > 0 GROUP BY 1 ORDER BY 1;
```

**Visualization.** Histogram with labeled powers-of-ten bins and a small table of summary statistics. Each NPI contributes once.

**Limits.** Observed volume omits unpublished combinations and activity outside Medicare Part D. An organization's NPI may cover activity attributable to multiple prescribers.

## 8. Prescribing concentration

**Question and value.** What share of claims comes from the highest-volume NPIs? How much is accounted for by the leading drug name pairs? Concentration shows how activity is distributed and complements the ranking charts.

**Columns.** `Prscrbr_NPI`, `Brnd_Name`, `Gnrc_Name`, `Tot_Clms`.

```sql
WITH ranked AS (
  SELECT claims, ROW_NUMBER() OVER (ORDER BY claims DESC, Prscrbr_NPI) AS rank_no,
         COUNT(*) OVER () AS n, SUM(claims) OVER () AS total_claims
  FROM provider
)
SELECT SUM(claims) FILTER (WHERE rank_no <= CEIL(n * 0.01))
         / NULLIF(MAX(total_claims), 0) AS top_1_pct_npi_share,
       SUM(claims) FILTER (WHERE rank_no <= CEIL(n * 0.10))
         / NULLIF(MAX(total_claims), 0) AS top_10_pct_npi_share
FROM ranked;
```

Rank `drug` by claims with brand and generic name as tie-breakers. Calculate the top 10 name pairs' claim share using total claims across all name pairs. For a concentration curve, calculate cumulative share in DuckDB from the highest-volume groups down, then export only percentile cut points.

**Visualization.** A cumulative chart with share of NPIs on the horizontal axis and share of published claims on the vertical axis. Show the top drug share separately.

**Limits.** Shares depend on the published population and selected grouping. This concentration measure does not establish competition, market power or a share of the full U.S. market.

## 9. Utilization among beneficiaries aged 65 and older

**Question and value.** How much activity is reported for beneficiaries aged 65 and older, and how much of the published dataset supports this comparison? Coverage makes the comparison interpretable.

**Columns.** `GE65_Tot_Clms`, `GE65_Tot_30day_Fills`, `GE65_Tot_Day_Suply`, `GE65_Tot_Drug_Cst`, their corresponding overall fields, `GE65_Sprsn_Flag`, `GE65_Bene_Sprsn_Flag`, `GE65_Tot_Benes`, and the corresponding status fields. Include a grouping column when breaking results down by location, specialty or drug.

```sql
SELECT COUNT(*) AS all_rows,
       COUNT(GE65_Tot_Clms) AS reporting_rows,
       COUNT(*) FILTER (WHERE GE65_Tot_Clms IS NULL
                          AND GE65_Sprsn_Flag IS NOT NULL) AS suppressed_rows,
       COUNT(*) FILTER (WHERE GE65_Tot_Clms IS NULL
                          AND GE65_Sprsn_Flag IS NULL) AS unflagged_null_rows,
       COUNT(GE65_Tot_Clms)::DOUBLE / NULLIF(COUNT(*), 0) AS row_coverage,
       SUM(GE65_Tot_Clms) AS reported_65plus_claims,
       SUM(Tot_Clms) FILTER (WHERE GE65_Tot_Clms IS NOT NULL)
         / NULLIF(SUM(Tot_Clms), 0) AS overall_claims_coverage,
       SUM(GE65_Tot_Clms) / NULLIF(
         SUM(Tot_Clms) FILTER (WHERE GE65_Tot_Clms IS NOT NULL), 0
       ) AS share_65plus_on_reporting_rows
FROM p;
```

Repeat for fills, days supplied and cost using each measure's own reporting mask. Tabulate NULL and reported counts by flag and status. For beneficiary counts, report field coverage using the beneficiary-specific flag. Keep reported zeros in the reporting count, and preserve NULL for groups without a reported age-specific value.

**Visualization.** Pair bars for reporting coverage with a chart of 65+ shares on reporting rows, starting nationally and then for a limited set of drugs or specialties.

**Limits.** Suppression is systematic, so the matched-row share describes only rows with a reported age-specific metric and may differ from the full-population share. Treat literal flags as recorded and leave their exact mapping unresolved. Avoid estimating withheld values or unique patients.

## 10. Statin and DPP-4 inhibitor availability in the file

**Question and value.** Which products in these two drug classes appear in published 2023 Medicare Part D records? A coverage inventory establishes which products can be included in later class-level analysis.

**Columns.** `Gnrc_Name`, `Brnd_Name`, `Tot_Clms`, and a separate reviewed mapping from the dataset's name pairs to canonical ingredients and classes. The Parquet has no drug class or product identifier field.

Build a candidate ingredient list using WHO ATC/DDD references, starting with the statin family around C10AA and DPP-4 inhibitors around A10BH. Review combination products individually, including combinations classified outside these groups. Use RxNorm to check names and ingredient synonyms. Match against distinct name pairs from DuckDB using reviewed exact keys after documented normalization. Record ingredient components, class, single-ingredient or combination status, source version and ambiguous matches. [WHO statin classification](https://atcddd.fhi.no/atc_ddd_index/?code=C10AA) · [WHO DPP-4 inhibitor classification](https://atcddd.fhi.no/atc_ddd_index/?code=A10BH) · [NLM RxNorm](https://www.nlm.nih.gov/research/umls/rxnorm/index.html)

```sql
-- class_map is a proposed lookup unique by name pair and drug_class.
SELECT m.drug_class, m.ingredient_set, m.product_type,
       COUNT(*) AS published_name_pairs, SUM(d.claims) AS claims
FROM drug d
JOIN class_map m USING (Brnd_Name, Gnrc_Name)
GROUP BY m.drug_class, m.ingredient_set, m.product_type
ORDER BY m.drug_class, claims DESC;
```

Left-join the reviewed reference ingredient list to confirmed matches to distinguish observed ingredients from ingredients with no verified match. Track ambiguous mappings for review. A combination can qualify for both classes. Show class totals separately and deduplicate name pairs for a combined total.

**Visualization.** An availability table grouped by class and ingredient, with matched names, combination status, match status and published claims.

**Limits.** Presence means a matching name pair appears in this CMS release. Absence could reflect publication thresholds, dataset scope or unmatched naming. The inventory cannot verify commercial availability, regulatory status or branded or generic status from `Brnd_Name` alone.

## Milestone schedule and completion evidence

| Date | Proposed work | Evidence of completion |
|---|---|---|
| 28–30 November | Set up read-only DuckDB analysis and implement KPIs, claims ranking, expenditure ranking and unit costs. | Reconciled baseline and four compact output tables with definitions. |
| 1–2 December | Implement geography, specialty, volume distribution and concentration. | Grouped totals reconcile, geographic exceptions are documented, and chart data is aggregated. |
| 3–4 December | Add 65+ coverage and the two-class inventory. Review ambiguous drug names. | Age-specific outputs carry denominators and suppression counts. Confirmed and unresolved class mappings are documented. |
| 5 December | Rerun the queries, review the static figures and assemble the milestone summary. | Outputs reproduce from Parquet and every figure includes its scope, metric and limitations. |

Treat the 30–40% target as a planning estimate. The milestone evidence is the completed data preparation plus a reproducible descriptive EDA package. Keep dashboards and machine learning outside this milestone. Before signing off, check additive totals with a documented floating-point tolerance, validate mapping cardinality, verify all reporting denominators, and confirm the source files stayed unchanged.
