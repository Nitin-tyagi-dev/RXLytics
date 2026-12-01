# RXLytics Phase A insights

The drugs with the most claims were usually different from the drugs with the most spending in the **published 2023 Medicare Part D Provider and Drug data**. Atorvastatin Calcium led by claims, Eliquis led by expenditure, and Trikafta led both unit-cost rankings among drug name pairs that met the applicable volume threshold.

## 1. Overall published activity

| Measure | Result |
|---|---:|
| Published provider–drug records | 26,794,878 |
| Distinct prescriber NPIs | 1,104,162 |
| Distinct drug name pairs | 3,144 |
| Prescription claims | 1,393,568,104 |
| Standardized 30-day fills | 2,571,011,753.2 |
| Days supplied | 72,353,654,237 |
| Aggregate drug expenditure | $212,689,454,816.12 |
| Weighted average cost per claim | $152.62 |
| Weighted average cost per standardized 30-day fill | $82.73 |

A record combines activity for one prescriber NPI and drug name pair. A claim is a prescription claim, including refills. A standardized fill expresses volume on a common 30-day scale, so its total can be fractional. These totals establish the size of the published activity and give the rankings a common benchmark. The two average costs divide the same total expenditure by different units. [KPI data](overall_kpis.csv) · [KPI figure](overall_kpis.png)

## 2. What led by claims

**Atorvastatin Calcium** had **67,628,906 claims**, ahead of Amlodipine Besylate (**46,596,474**) and Levothyroxine Sodium (**40,911,797**). It ranked **38th by expenditure**, with **$989.10 million** in published cost and an average of **$14.63 per claim**.

Taken together, the top 15 drug name pairs by claims accounted for **33.27% of published claims** and **11.27% of published expenditure**. A commercial analysis focused on utilization would therefore prioritize a different set of drugs than an analysis focused on spending. A follow-up question is whether the most-used name pairs hold their positions across specialties or locations. [Claims ranking](top_claims.csv) · [Claims chart](top_claims.png) · [Ranking comparison](ranking_comparison.csv)

## 3. What led by expenditure

| Drug name pair | Expenditure rank | Claims rank | Published expenditure | Share of published expenditure |
|---|---:|---:|---:|---:|
| Eliquis / Apixaban | 1 | 13 | $17.39 billion | 8.18% |
| Ozempic / Semaglutide | 2 | 54 | $8.54 billion | 4.01% |
| Jardiance / Empagliflozin | 3 | 44 | $8.03 billion | 3.78% |

The top 15 by expenditure accounted for **36.49%** of published drug expenditure. **Eliquis was the only pair on both top-15 lists.** Its **20,163,420 claims** averaged **$862.56 per claim**. Ozempic ranked **54th by claims** and **second by expenditure**, with an average of **$1,330.35 per claim**. Volume and average cost together explain why a product can move up the spending ranking even when it sits lower in the claims ranking.

This makes expenditure rank a useful starting point for prioritizing spending analysis. A follow-up question is how much the leading products' spending patterns vary by provider specialty and by beneficiary age, where reporting coverage permits. [Expenditure ranking with claims ranks and expenditure shares](top_expenditure.csv) · [Expenditure chart](top_expenditure.png) · [Ranking comparison](ranking_comparison.csv)

## 4. What the two unit costs tell us

For each drug name pair, we divided its total expenditure by its total claims or by its total standardized fills. This gives a claim-weighted or fill-weighted average. Averaging the costs calculated separately for each prescriber would give a small-volume prescriber the same influence as a large-volume prescriber.

**Trikafta** led both eligible rankings. Its **$644.77 million** in expenditure across **23,578 claims** and **24,183.5 standardized fills** yielded **$27,346.18 per claim** and **$26,661.49 per standardized fill**. It ranked **883rd by claims** and **57th by expenditure**. This is a useful example of why a low claims rank can still accompany substantial aggregate spending. The choice of unit can also change the ranking. **Stelara** ranked second by cost per claim at **$26,711.86**, while **Epclusa** ranked second by cost per standardized fill at **$25,973.33**.

Each unit-cost ranking requires at least **10,000** units of its own denominator. This is an exploratory volume screen to reduce the influence of very low-volume pairs. It excludes **2,040** pairs from the per-claim ranking and **2,001** from the per-fill ranking. All name pairs stay in the underlying metrics and the overall totals. A follow-up question is whether the cost leaders change materially under a different minimum or when strength, formulation and dispensing duration can be measured separately. [Cost per claim data](top_cost_per_claim.csv) · [Cost per claim chart](top_cost_per_claim.png) · [Cost per fill data](top_cost_per_fill.csv) · [Cost per fill chart](top_cost_per_fill.png)

## How to interpret and reproduce the results

- The rankings group by both CMS drug name fields. A name pair can include several strengths or formulations, and the `Brnd_Name` field alone does not establish branded status.
- The totals describe the published 2023 Part D records. CMS excludes small prescriber–drug claim groups, and the data does not cover the full U.S. market. These aggregate costs include several payers. Company revenue, net cost after rebates, list price and patient out-of-pocket cost require other data. [CMS 2023 release methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)
- Phase A uses the overall measures, which were complete in the audited file. Suppressed age-specific data and beneficiary counts were outside these calculations. The same beneficiary can appear in multiple rows.
- DuckDB calculated the source KPIs and grouped the data by drug name pair. Only aggregate results went to Pandas. All **27 checks passed**, including agreement with the audit baseline, reconciliation of direct and grouped totals, ranking order, shares and weighted denominators. [Validation report](phase_a_validation.md)
- From the project root, run `python src/eda_phase_a.py` to rebuild the tables, figures and validation report. The report above interprets this run. [Full drug metrics](drug_metrics.csv) · [Python runner](../../src/eda_phase_a.py) · [SQL](../../src/sql/eda_phase_a.sql)
