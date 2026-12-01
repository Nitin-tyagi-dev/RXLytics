# RXLytics Phase C insights

The published 2023 Medicare Part D data supports two different views. The age fields show what CMS reported for beneficiaries aged 65 and older, with substantial gaps in reporting. The verified therapeutic class mapping shows a contrast between high claim volume for statins and higher published spending for the selected DPP-4 inhibitors.

## Age 65+ reporting and utilization

We counted a value as reported whenever it was present, including a published zero. A blank remained a NULL. We counted each metric separately and compared the reported age-specific total with the overall total **on those same rows**. For beneficiaries, we measured reporting coverage only.

| Metric | Reported rows | Blank rows | Row coverage | Reported 65+ amount | Overall amount on reporting rows | 65+ share on reporting rows |
|---|---:|---:|---:|---:|---:|---:|
| Claims | 14,724,059 | 12,070,819 | 54.95% | 759,628,180 | 924,226,043 | 82.19% |
| Standardized 30-day fills | 14,724,059 | 12,070,819 | 54.95% | 1,444,707,388.0 | 1,680,967,757.7 | 85.94% |
| Days supplied | 14,724,059 | 12,070,819 | 54.95% | 41,058,961,383 | 47,684,402,322 | 86.11% |
| Drug expenditure | 14,724,059 | 12,070,819 | 54.95% | $114.67 billion | $147.45 billion | 77.77% |
| Beneficiaries | 3,094,106 | 23,700,772 | 11.55% | — | — | — |

The claims reporting rows accounted for **66.32%** of all published claims. The expenditure reporting rows accounted for **69.33%** of all published expenditure. This difference is why both row coverage and volume coverage matter. It also limits what we can infer from the **82.19%** claims share and **77.77%** expenditure share. Each applies to its own reporting rows. The data cannot establish those shares for all published activity or the entire Part D population. [National results](phase_c_age_national.csv) · [Reporting coverage chart](phase_c_age_coverage.png)

For each of the four utilization and expenditure metrics, **8,893,902** blank rows carried `#` and **3,176,917** carried `*`. For the beneficiary field, the counts were **7,856,121** with `#` and **15,844,651** with `*`. Every blank age-specific value had its corresponding flag. We preserved the literal flags and left their exact meanings unresolved. The same beneficiary may appear in multiple provider–drug records, so the beneficiary column cannot be summed into a count of unique people. [National flag distribution](phase_c_age_national.csv) · [Cleaning audit](../provider_drug_2023_cleaning_report.md)

### Selected drugs and specialties

| Group | Share of rows reporting 65+ claims | 65+ share of claims on reporting rows |
|---|---:|---:|
| Atorvastatin Calcium | 60.50% | 87.68% |
| Eliquis / Apixaban | 58.40% | 93.36% |
| Jardiance / Empagliflozin | 54.40% | 83.47% |
| Ozempic / Semaglutide | 53.81% | 72.65% |
| Cardiology | 61.45% | 92.42% |
| Family Practice | 56.49% | 85.43% |
| Internal Medicine | 60.37% | 88.42% |
| Nurse Practitioner | 51.47% | 73.67% |

Eliquis had a higher 65+ claims share than Ozempic on their respective reporting rows. The comparison is useful for deciding which products to examine further, because the reporting coverage is visible beside each share. Cardiology and Nurse Practitioner also differed on both measures. Differences in which provider–drug rows report age-specific activity can affect these comparisons. [Drug coverage](phase_c_age_drugs.csv) · [Selected drug chart](phase_c_age_selected_drugs.png) · [Specialty coverage](phase_c_age_specialties.csv)

## Verified therapeutic class activity

We screened actual source name pairs and verified **40** against WHO ATC and RxNorm. Both classes had **20** verified pairs. The reviewed candidate list had no unresolved entries, and the verified pairs had no overlapping class membership. A distinct NPI can still appear in both class totals. [Mapping v1](therapeutic_class_mapping_v1.csv) · [Mapping methodology](drug_mapping_methodology.md)

| Verified class | Claims | Expenditure | Distinct observed NPIs | Cost per claim | Cost per standardized fill |
|---|---:|---:|---:|---:|---:|
| Statins | 119,689,342 | $2.06 billion | 369,656 | $17.23 | $6.89 |
| DPP-4 inhibitors | 5,654,034 | $5.21 billion | 113,760 | $921.63 | $528.81 |

The statin mapping covered far more claims and more observed prescribers. The mapped DPP-4 inhibitors had greater aggregate expenditure despite lower volume. Unit costs are ratios of total expenditure to total units, so this contrast helps explain how the lower-volume class can have higher spending. It supports different descriptive modules. Statins offer a larger base for studying utilization and prescriber reach. DPP-4 inhibitors offer a way to study spending differences and the contribution of fixed combinations. The classes cover different clinical uses, so these are descriptive comparisons of published activity. [Class totals](phase_c_class_totals.csv) · [Class activity chart](phase_c_class_activity.png)

**Ingredient mix.** Atorvastatin-containing products accounted for **56.53%** of mapped statin claims and **48.45%** of statin expenditure. Sitagliptin-containing products had **74.87%** of mapped DPP-4 claims and **78.99%** of DPP-4 expenditure. These leading ingredients are useful starting points for understanding each class's composition. [Ingredient totals and shares](phase_c_class_ingredient_totals.csv)

**Combination products.** Verified combinations accounted for **105,316 statin claims** and **948,591 DPP-4 claims**, or **0.09%** and **16.78%** of their respective mapped class claims. The DPP-4 combinations contributed about **$848.74 million**. The full amount belongs to the combination product. The ingredient view attributes it once to the target ingredient for class accounting. It cannot estimate how much the individual component cost. [Product types](phase_c_class_product_types.csv) · [Ingredient and product type](phase_c_class_ingredients.csv) · [Full ingredient sets](phase_c_class_ingredient_sets.csv)

**Prescriber location and specialty.** California led both classes by claims and expenditure, with **11,742,897 statin claims** and **669,652 DPP-4 claims**. Family Practice led statin claims with **39.46 million**, while Internal Medicine led DPP-4 claims with **2.02 million**. Each also led expenditure for its respective class. These splits can guide later work on provider mix. The location is where the prescriber is recorded, and the figures cannot identify beneficiary residence. [State rankings](phase_c_class_states.csv) · [Specialty rankings](phase_c_class_specialties.csv)

## Scope, checks and reproduction

The class results cover the verified name pairs for the requested ingredients in the published 2023 file. A name pair does not establish branded status. Aggregate expenditure includes claim-associated amounts from multiple payers and cannot establish manufacturer revenue or net price. Measuring historical generic erosion would require multiple years and an independent product status reference. [CMS 2023 methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

All **157** checks passed. The age reporting masks matched the audit, and the mapped pairs reconciled with Phase A. No joined provider–drug key was duplicated. DuckDB built the aggregates in memory and sent only compact results to Pandas. Run `python src/eda_phase_c.py` from the project root to regenerate the tables, figures and validation report. [Validation report](phase_c_validation.md) · [Mapped name-pair results](phase_c_class_pairs.csv) · [Python runner](../../src/eda_phase_c.py) · [SQL](../../src/sql/eda_phase_c.sql)
