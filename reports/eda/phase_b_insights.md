# RXLytics Phase B insights

California led overall claims and expenditure by prescriber location. Family Practice led claims, while Internal Medicine led expenditure by specialty. The highest-volume 10% of observed NPIs accounted for 61.60% of published claims. Together, these findings show why provider volume, geography and spending each deserve a separate measure.

## Prescriber location

California led with **124,548,116 claims** and **$20.90 billion** in aggregate expenditure, representing **8.94%** of claims and **9.83%** of expenditure. Florida ranked second by claims with **108,136,489**. New York ranked fourth by claims and second by expenditure with **$17.57 billion**. New York averaged **$194.35 per claim**, compared with **$144.25** in Florida. Florida had about **1,439 claims per observed NPI**, compared with about **1,128** in California. Total volume and volume per observed provider answer different questions.

These figures can help RXLytics identify where to examine differences in drug mix and provider activity. They describe the provider location recorded by CMS. The data cannot locate beneficiaries, measure prescribing per resident, or explain the cost difference on its own. The per-NPI denominators include only NPIs observed in that group. [State metrics](phase_b_states.csv) · [Ranked charts](phase_b_ranked_groups.png)

The FIPS inventory compares source abbreviation and FIPS pairs with the Census reference. The ranked state panels show leading groups among the **50 states and DC**. The **11** categories outside that chart universe contain **351,479 rows**, **28,420,243 claims**, and **$2.52 billion** in expenditure. They include Puerto Rico and four other island areas, five special alphanumeric code pairs, and an FM record with missing FIPS. These records contribute to the published totals and share denominators. A choropleth was omitted in favor of ranked bars that make differences in large totals easier to compare. [Geography code inventory](phase_b_geography_codes.csv) · [Census abbreviation and FIPS reference](https://cdn.www.census.gov/library/reference/code-lists/ansi/ansi-codes-for-states.html)

## Prescriber specialty

**Family Practice** produced **356.83 million claims**, or **25.61%** of published claims, averaging **3,434 claims per observed NPI**. **Internal Medicine** led spending at **$33.99 billion**, or **15.98%** of published expenditure. **Hematology-Oncology** accounted for **0.46% of claims** and **6.54% of expenditure**, with a weighted average of **$2,151.76 per claim**. This is a starting point for examining which drugs explain the difference. Specialty alone cannot explain the cost or establish prescribing quality.

All **1,104,162 NPIs** appeared in one recorded state category and one recorded specialty category each. We retained the two rows with missing specialty in the Unknown category. The specialty source was recorded for every row. **Claim-Specialty** accounted for **24,115,002 rows** and **92.36%** of claims, while the remaining rows used NPPES specialty or taxonomy. These labels describe how CMS assigned the category. A provider can work across settings even when the published file assigns them one category. [Specialty metrics](phase_b_specialties.csv) · [Specialty source coverage](phase_b_specialty_sources.csv) · [NPI category coverage](phase_b_npi_coverage.csv)

## Prescriber volume and concentration

The typical observed NPI had **219 claims** at the median, while the mean was about **1,262**. The difference reflects a long high-volume tail. The median NPI had **8** published drug name pairs and **$10,135.99** in aggregate expenditure. The largest observed volume was **665,901 claims**. Each NPI contributes one observation to these summaries.

| Claim-volume measure | Claims per observed NPI |
|---|---:|
| P25 | 55 |
| Median | 219 |
| P75 | 1,115 |
| P90 | 3,672 |
| P99 | 12,737.39 |

P90 is the estimated point at or below which 90% of observed NPI volumes fall. DuckDB uses continuous percentiles, so interpolation can produce fractions even though individual claims are counted in whole numbers. [Volume summary](phase_b_volume_summary.csv) · [Logarithmic volume bins](phase_b_volume_bins.csv)

| Highest-volume group | NPIs included | Share of published claims |
|---|---:|---:|
| Top 1% | 11,042 | 16.20% |
| Top 5% | 55,209 | 42.88% |
| Top 10% | 110,417 | 61.60% |
| Top 20% | 220,833 | 81.23% |

We sorted NPIs from most to fewest claims and broke ties by ascending NPI. At each percentage, we multiplied the total number of NPIs by that percentage and rounded up to a whole NPI. The curve repeats this calculation at each whole percentage from 0 through 100. The shares can support later descriptive segments such as low, medium and high observed volume. They measure the published activity attributed to each identifier. An NPI can identify a person or an organization. [Concentration data](phase_b_concentration.csv) · [Volume and concentration figure](phase_b_volume_concentration.png)

## Where the four selected drugs differ

The runner matched both source name fields to the Phase A inventory. Shares use each drug pair's own national published claims, including records outside the state charts. Claims per NPI uses only observed NPIs for that drug and group.

| Phase A name pair | Leading prescriber state by claims and expenditure | State claims and share | Claims per observed NPI in lead state | Leading specialty by claims and share |
|---|---|---:|---:|---|
| Atorvastatin Calcium / Atorvastatin Calcium | California | 7,335,723 · 10.85% | 199.4 | Family Practice · 32.39% |
| Eliquis / Apixaban | Florida | 1,505,847 · 7.47% | 81.3 | Internal Medicine · 23.46% |
| Ozempic / Semaglutide | Texas | 603,660 · 9.41% | 55.1 | Family Practice · 28.49% |
| Jardiance / Empagliflozin | California | 853,601 · 11.44% | 50.0 | Family Practice · 27.11% |

The overall leader, California, also led Atorvastatin Calcium and Jardiance, while Eliquis and Ozempic had different leading states. Florida and California were close for Eliquis claims, with **7.47%** and **7.10%**, respectively. Jardiance's two leading specialty shares were also close, with **27.11%** for Family Practice and **26.74%** for Internal Medicine. Eliquis led by claims in Internal Medicine (**4.73 million**) and by expenditure in Cardiology (**$4.55 billion**). These contrasts can guide a closer look at provider mix and spending by product. The four names were selected from Phase A and describe published activity for those specific pairs. Comparisons across them cannot establish treatment substitution, demand among beneficiaries, or commercial opportunity. [Selected drug states](phase_b_drug_states.csv) · [Selected drug specialties](phase_b_drug_specialties.csv) · [Comparison figure](phase_b_selected_drugs.png)

## Scope and reproduction

Aggregate drug expenditure represents claim-associated amounts across payers. Estimating company revenue, net prices or unique patients requires other data. CMS excludes small prescriber–drug claim groups, and these results cover published 2023 Medicare Part D activity. Phase B uses overall measures and leaves suppressed age-specific measures out of these calculations. [CMS 2023 methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

Run `python src/eda_phase_b.py` from the project root after Phase A outputs are available. It rebuilds the aggregated CSVs, figures and validation report. Provider-level rows stay in DuckDB. All **139** checks passed, including reconciliation against Phase A, group denominators, independent top-percent checks and source file metadata checks. [Validation report](phase_b_validation.md) · [Python runner](../../src/eda_phase_b.py) · [SQL](../../src/sql/eda_phase_b.sql)
