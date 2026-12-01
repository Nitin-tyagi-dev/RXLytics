# RXLytics — Complete Project Documentation and Learning Guide

**Reading route.** Start with Chapters 1–11 for the domain and pipeline. Study Chapters 12–17 with the CSVs open, use Chapters 18–27 to trace and reproduce the implementation, and rehearse Chapters 28–30 before the demonstration. Unless stated otherwise, figures describe published 2023 Medicare Part D Provider and Drug records.

## Contents

1. [Introduction to RXLytics](#chapter-1)
2. [Pharmaceutical domain knowledge](#chapter-2)
3. [Understanding the medicines in our project](#chapter-3)
4. [Understanding our data source](#chapter-4)
5. [Understanding the original dataset](#chapter-5)
6. [Important dataset concepts](#chapter-6)
7. [Complete data inspection process](#chapter-7)
8. [Complete data cleaning pipeline](#chapter-8)
9. [Missing data and CMS suppression](#chapter-9)
10. [Data validation and auditing](#chapter-10)
11. [Exploratory data analysis fundamentals](#chapter-11)
12. [Phase A — Drug and Market Intelligence](#chapter-12)
13. [Phase B — Prescriber and Geographic Intelligence](#chapter-13)
14. [Phase C — Therapeutic Class and Age-Specific Analytics](#chapter-14)
15. [Complete inventory of analytical questions](#chapter-15)
16. [Understanding our technology stack](#chapter-16)
17. [Important mathematical formulas](#chapter-17)
18. [Complete project architecture](#chapter-18)
19. [Complete directory and file-by-file explanation](#chapter-19)
20. [Function-by-function code walkthrough](#chapter-20)
21. [SQL query walkthrough](#chapter-21)
22. [Dashboard implementation and user guide](#chapter-22)
23. [Important project results and business insights](#chapter-23)
24. [Technical decisions and justification](#chapter-24)
25. [Current project progress and remaining work](#chapter-25)
26. [Project limitations](#chapter-26)
27. [Installation, execution and reproducibility](#chapter-27)
28. [University viva preparation](#chapter-28)
29. [Presentation and demonstration guide](#chapter-29)
30. [Quick revision cheat sheet](#chapter-30)

<a id="chapter-1"></a>

## Chapter 1 — Introduction to RXLytics

RXLytics is a descriptive analytics application for understanding how dispensing activity and drug expenditure vary by drug name, prescriber, specialty, recorded provider location and selected therapeutic class. A public, large, real-world dataset provides both a commercial analytics problem and an engineering problem. The useful output is a reproducible comparison with clear denominators, traceable back to the source data.

Commercial analytics supports decisions about what to investigate, which segments deserve attention and where additional evidence is needed. Potential users include commercial analysts, market access teams, territory planners and researchers. A recommendation system would suggest a treatment, and a prediction system would estimate a future outcome. RXLytics currently answers questions about the published past. [Project story](reports/rxlytics_project_story.md) · [EDA plan](reports/eda_plan.md) · [Dashboard implementation](reports/dashboard_implementation_report.md)

| Original objective in the supplied brief | Status at inspection | Evidence or dependency |
|---|---|---|
| Prescriber segmentation | Partial groundwork | NPI-level workload distribution and concentration are complete. Segment rules, assignments and clustering remain future work. |
| Geographic opportunity identification | Partial groundwork | Prescriber geography is complete for the published rows. Beneficiary geography and opportunity scoring remain future work. |
| Brand versus generic analysis | Planned | Verified ingredient mapping exists for two classes. Product-level branded status has no implemented classifier. |
| Generic erosion | Planned | Requires consistent multiyear product classifications and generic-entry dates. |
| Historical trend analysis | Planned | The pipeline currently covers 2023. |
| Forecasting | Planned | Requires longitudinal data, baselines and time-based holdouts. |
| Sales representative allocation | Planned | Requires territory constraints, objectives and field-force data. |
| Data suppression handling | Completed for current descriptive scope | Source flags, NULLs, coverage and matched-row masks are implemented. Sensitivity scenarios remain future work. |

**Example.** A company studying an oral diabetes medicine can already compare Jardiance and Ozempic across published prescriber locations and specialties. The current maps show observed activity. A future workflow could combine beneficiary geography, historical product shares and field capacity to test alternative territory plans. That requires additional data and validation. See [Chapter 25](#chapter-25).

<a id="chapter-2"></a>

## Chapter 2 — Pharmaceutical domain knowledge

| Concept | Plain-language meaning and project example |
|---|---|
| Drug and active pharmaceutical ingredient (API) | A drug product is the medicine as supplied. An API is an ingredient responsible for its therapeutic action. Apixaban is the API in Eliquis. |
| Brand and generic name | A brand is a marketed name. A generic name identifies the drug substance or combination. A generic *product* is a regulatory/product concept. Identical CMS brand and generic strings are insufficient to classify one. |
| Formulation | The physical dosage form and design, such as tablet, injection, or extended-release tablet. Ingredient, strength, form and route together describe a product more precisely than a CMS name pair. |
| Therapeutic class | A group defined by an action, use or classification system. Statins are a class. Atorvastatin is one ingredient in it. |
| Single ingredient and combination | One API versus multiple APIs. Sitagliptin alone is one example. Sitagliptin plus metformin is another. Phase C assigns the combination's observed measures once to its mapped target ingredient. |
| Patent and expiration | A patent grants time-limited rights over specified claims. Expiration removes that particular barrier. Other patents, regulatory exclusivity, approval and launch timing can affect actual generic entry. |
| Generic entry and substitution | Entry means a generic becomes available. Substitution means dispensing an eligible generic instead of a reference product under applicable rules. Approval and substitution are separate questions. |
| Generic erosion | A decline in a reference brand's volume, share or price after generic entry. One year cannot establish a decline or its cause. |
| Utilization and penetration | Utilization is measured activity, such as claims. Penetration is adoption relative to a declared eligible base, such as active class prescribers. The dashboard has descriptive shares and no eligible-population penetration score. |
| Share | Drug claims divided by chosen total claims is utilization share. Commercial market share additionally requires a declared market and sales or volume measure. Part D contribution is a defined subset. |
| Expenditure and manufacturer revenue | Expenditure is the claim-associated amount across payers and components. Revenue concerns money recognized by a manufacturer, which requires different data. |
| Prescribing behavior and specialty | Patterns in observed drug choices and volumes can differ across recorded provider specialties. An aggregate cannot establish why any provider prescribed a drug. |
| Pharmaceutical sales representative | A field role communicating product information to eligible healthcare stakeholders within compliance requirements. Allocation belongs to future territory planning. |
| Commercial intelligence | Combining domain, market and data knowledge to understand signals such as the difference between a volume leader and an expenditure leader. |

Sources for regulatory concepts and clinical terminology. [FDA generic drug facts](https://www.fda.gov/drugs/generic-drugs/generic-drug-facts) · [FDA exclusivity and generics](https://www.fda.gov/media/111069/download) · [CMS methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

<a id="chapter-3"></a>

## Chapter 3 — Understanding the medicines in our project

**Statins** inhibit HMG-CoA reductase, an enzyme the liver uses in cholesterol synthesis. The liver can respond by clearing more LDL from circulation. Statins are used in lipid management and, for appropriate populations, cardiovascular risk reduction. The verified mapping includes atorvastatin, rosuvastatin, simvastatin, pravastatin, lovastatin, fluvastatin and pitavastatin. They share a class mechanism. Claims do not disclose an individual's reason for treatment. Statins provide a high-volume case for studying ingredient mix and provider reach. [Lipitor label](https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=a60cc18b-0631-4cf0-b021-9f52224ece65) · [WHO ATC statins](https://atcddd.fhi.no/atc_ddd_index/?code=C10AA)

**DPP-4 inhibitors** treat type 2 diabetes. DPP-4 normally breaks down incretin hormones. Inhibiting it prolongs their action, which helps increase glucose-dependent insulin release and reduce glucagon. Sitagliptin, linagliptin, saxagliptin and alogliptin appear in the verified mapping. This class makes spending and combination products especially visible. Phase C observes about 21 times as many claims for statins, with DPP-4 inhibitors at about 53 times the weighted dollars per claim. Those ratios follow from the measured totals. The project does not isolate prices, formulations, indications, payer or policy effects. [WHO ATC DPP-4 inhibitors](https://atcddd.fhi.no/atc_ddd_index/?code=A10BH) · [Mapping methodology](reports/eda/drug_mapping_methodology.md) · [Class totals](reports/eda/phase_c_class_totals.csv)

| CMS pair or labeled product | Clinical background | Role in the project |
|---|---|---|
| Atorvastatin Calcium / Atorvastatin Calcium | Statin for lipid management. Lipitor is a separate mapped label. | #1 on claims, 67.63M, and #38 on expenditure. Phase B shows California and Family Practice leading its respective views. |
| Amlodipine Besylate / Amlodipine Besylate | Dihydropyridine calcium-channel blocker used for hypertension and some types of angina. Norvasc is a marketed brand. | #2 by claims, 46.60M. Shows the scale of chronic-use labels. |
| Levothyroxine Sodium / Levothyroxine Sodium | Synthetic thyroid hormone T4 used for hormone replacement in hypothyroidism. Synthroid is a marketed brand. | #3 by claims, 40.91M. Distinguishes routine high utilization from spending leadership. |
| Eliquis / Apixaban | Factor Xa inhibitor. Labeled uses include stroke risk reduction in nonvalvular atrial fibrillation and treatment of certain venous clots. | #1 spending at $17.39B and #13 claims. Florida leads its claims geography. |
| Ozempic / Semaglutide | GLP-1 receptor agonist with labeled uses in type 2 diabetes, including specified risk-reduction indications. | #2 spending at $8.54B and #54 claims. Texas leads its claims geography. |
| Jardiance / Empagliflozin | SGLT2 inhibitor with labeled uses for type 2 diabetes and specified heart failure and chronic kidney disease outcomes. | #3 spending at $8.03B and #44 claims. California leads its claims geography. |
| Trikafta | Elexacaftor/tezacaftor/ivacaftor and ivacaftor co-pack, a CFTR modulator for eligible cystic fibrosis populations. | Leads both eligible unit-cost rankings. Its 23,578 claims incurred $644.77M in published drug cost. |
| Stelara / Ustekinumab | IL-12/23 antagonist used for certain inflammatory conditions including plaque psoriasis and inflammatory bowel disease. | Its 73,053 claims cost $1.95B, or $26,711.86 per claim. It illustrates how an eligible specialty medicine can carry substantial spending at moderate volume. |
| Epclusa / Sofosbuvir/Velpatasvir | Direct-acting antiviral combination for chronic hepatitis C. | Its 12,263 claims cost $319.18M, or $26,028.18 per claim. Claim totals do not identify unique courses or people. |

Drug labels are educational references. The CMS measures do not encode diagnoses. [Phase A drug metrics](reports/eda/drug_metrics.csv) · [Unit-cost ranking](reports/eda/top_cost_per_claim.csv) · [Phase B insights](reports/eda/phase_b_insights.md) · [DailyMed drug label search](https://dailymed.nlm.nih.gov/dailymed/) · [Trikafta label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f354423a-85c2-41c3-a9db-0f3aee135d8d) · [Stelara label](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=c77a9664-e3bb-4023-b400-127aa53bca2b)

For clinical mechanism and indications see the individual product labels. [Januvia](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=eb81a45f-05b8-49de-99ce-5089bd360d9b) · [Norvasc](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7367289c-b0b0-466a-83e2-558e2985c29f) · [Eliquis](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=e9481622-7cc6-418a-acb6-c5450daae9b0) · [Ozempic](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=adec4fd2-6858-4c99-91d4-531f5f2a2d79) · [Jardiance](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=faf3dd6a-9cd0-39c2-0d2e-232cb3f67565) · [Epclusa](https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=7f30631a-ee3b-4cfe-866b-964df3f0a44f)

### All verified published name pairs

The table below preserves the CMS labels, including abbreviated combination names. Canonical sets come from the reviewed mapping. See the [source mapping and per-pair references](reports/eda/therapeutic_class_mapping_v1.csv).

| CMS brand label | CMS generic label | Canonical ingredient set | Target ingredient | Class | Type | ATC | RxCUI |
|---|---|---|---|---|---|---|---|
| Alogliptin | Alogliptin Benzoate | alogliptin | alogliptin | DPP-4 inhibitors | single ingredient | A10BH04 | 1368000 |
| Alogliptin-Metformin | Alogliptin Benz/Metformin Hcl | alogliptin + metformin | alogliptin | DPP-4 inhibitors | combination | A10BD13 | 1368384 |
| Alogliptin-Pioglitazone | Alogliptin Benz/Pioglitazone | alogliptin + pioglitazone | alogliptin | DPP-4 inhibitors | combination | A10BD09 | 1368402 |
| Altoprev | Lovastatin | lovastatin | lovastatin | Statins | single ingredient | C10AA02 | 6472 |
| Amlodipine-Atorvastatin | Amlodipine/Atorvastatin | amlodipine + atorvastatin | atorvastatin | Statins | combination | C10BX03 | 404773 |
| Atorvastatin Calcium | Atorvastatin Calcium | atorvastatin | atorvastatin | Statins | single ingredient | C10AA05 | 83366 |
| Caduet | Amlodipine/Atorvastatin | amlodipine + atorvastatin | atorvastatin | Statins | combination | C10BX03 | 404773 |
| Crestor | Rosuvastatin Calcium | rosuvastatin | rosuvastatin | Statins | single ingredient | C10AA07 | 323828 |
| Ezallor Sprinkle | Rosuvastatin Calcium | rosuvastatin | rosuvastatin | Statins | single ingredient | C10AA07 | 323828 |
| Ezetimibe-Simvastatin | Ezetimibe/Simvastatin | ezetimibe + simvastatin | simvastatin | Statins | combination | C10BA02 | 484211 |
| Fluvastatin Er | Fluvastatin Sodium | fluvastatin | fluvastatin | Statins | single ingredient | C10AA04 | 72875 |
| Fluvastatin Sodium | Fluvastatin Sodium | fluvastatin | fluvastatin | Statins | single ingredient | C10AA04 | 72875 |
| Glyxambi | Empagliflozin/Linagliptin | empagliflozin + linagliptin | linagliptin | DPP-4 inhibitors | combination | A10BD19 | 1598392 |
| Janumet | Sitagliptin Phos/Metformin Hcl | metformin + sitagliptin | sitagliptin | DPP-4 inhibitors | combination | A10BD07 | 729717 |
| Janumet Xr | Sitagliptin Phos/Metformin Hcl | metformin + sitagliptin | sitagliptin | DPP-4 inhibitors | combination | A10BD07 | 729717 |
| Januvia | Sitagliptin Phosphate | sitagliptin | sitagliptin | DPP-4 inhibitors | single ingredient | A10BH01 | 621590 |
| Jentadueto | Linagliptin/Metformin Hcl | linagliptin + metformin | linagliptin | DPP-4 inhibitors | combination | A10BD11 | 1243019 |
| Jentadueto Xr | Linagliptin/Metformin Hcl | linagliptin + metformin | linagliptin | DPP-4 inhibitors | combination | A10BD11 | 1243019 |
| Kazano | Alogliptin Benz/Metformin Hcl | alogliptin + metformin | alogliptin | DPP-4 inhibitors | combination | A10BD13 | 1368384 |
| Kombiglyze Xr | Saxagliptin Hcl/Metformin Hcl | metformin + saxagliptin | saxagliptin | DPP-4 inhibitors | combination | A10BD10 | 1043562 |
| Lescol Xl | Fluvastatin Sodium | fluvastatin | fluvastatin | Statins | single ingredient | C10AA04 | 72875 |
| Lipitor | Atorvastatin Calcium | atorvastatin | atorvastatin | Statins | single ingredient | C10AA05 | 83366 |
| Livalo | Pitavastatin Calcium | pitavastatin | pitavastatin | Statins | single ingredient | C10AA08 | 861640 |
| Lovastatin | Lovastatin | lovastatin | lovastatin | Statins | single ingredient | C10AA02 | 6472 |
| Nesina | Alogliptin Benzoate | alogliptin | alogliptin | DPP-4 inhibitors | single ingredient | A10BH04 | 1368000 |
| Onglyza | Saxagliptin Hcl | saxagliptin | saxagliptin | DPP-4 inhibitors | single ingredient | A10BH03 | 1043560 |
| Oseni | Alogliptin Benz/Pioglitazone | alogliptin + pioglitazone | alogliptin | DPP-4 inhibitors | combination | A10BD09 | 1368402 |
| Pitavastatin Calcium | Pitavastatin Calcium | pitavastatin | pitavastatin | Statins | single ingredient | C10AA08 | 861640 |
| Pravastatin Sodium | Pravastatin Sodium | pravastatin | pravastatin | Statins | single ingredient | C10AA03 | 203144 |
| Qtern | Dapagliflozin/Saxagliptin Hcl | dapagliflozin + saxagliptin | saxagliptin | DPP-4 inhibitors | combination | A10BD21 | 1727500 |
| Rosuvastatin Calcium | Rosuvastatin Calcium | rosuvastatin | rosuvastatin | Statins | single ingredient | C10AA07 | 323828 |
| Saxagliptin Hcl | Saxagliptin Hcl | saxagliptin | saxagliptin | DPP-4 inhibitors | single ingredient | A10BH03 | 1043560 |
| Saxagliptin-Metformin Er | Saxagliptin Hcl/Metformin Hcl | metformin + saxagliptin | saxagliptin | DPP-4 inhibitors | combination | A10BD10 | 1043562 |
| Simvastatin | Simvastatin | simvastatin | simvastatin | Statins | single ingredient | C10AA01 | 36567 |
| Steglujan | Ertugliflozin/Sitagliptin Phos | ertugliflozin + sitagliptin | sitagliptin | DPP-4 inhibitors | combination | A10BD24 | 1992825 |
| Tradjenta | Linagliptin | linagliptin | linagliptin | DPP-4 inhibitors | single ingredient | A10BH05 | 1100699 |
| Vytorin | Ezetimibe/Simvastatin | ezetimibe + simvastatin | simvastatin | Statins | combination | C10BA02 | 484211 |
| Zocor | Simvastatin | simvastatin | simvastatin | Statins | single ingredient | C10AA01 | 36567 |
| Zypitamag | Pitavastatin Magnesium | pitavastatin | pitavastatin | Statins | single ingredient | C10AA08 | 2001252 |
| Trijardy Xr | Empaglifloz/Linaglip/Metformin | empagliflozin + linagliptin + metformin | linagliptin | DPP-4 inhibitors | combination | A10BD27 | 2281864 |

<a id="chapter-4"></a>

## Chapter 4 — Understanding our data source

CMS is the US Centers for Medicare & Medicaid Services. Medicare is a federal health insurance program for eligible populations, primarily people aged 65 or older and certain younger people. Part D provides prescription drug coverage. Plans submit Prescription Drug Event (PDE) records, which CMS aggregates into public use files. Public summaries support transparency and analysis while publication rules remove or suppress sensitive small counts. The data do not describe everyone's dispensing, cash purchases outside Part D, or the full US drug market. [CMS 2023 release methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

| Product | Grain | Analytical point |
|---|---|---|
| Provider and Drug detail | NPI × brand label × generic label | Supports prescriber, specialty and provider-location analyses. Small provider–drug activity is excluded. |
| Provider summary | Provider NPI | Includes separate CMS summary measures. A rollup of the detail file need not reproduce this summary. |
| Geography and Drug summary | CMS geography level/entity × brand × generic | Supports analysis by beneficiary geography as defined by CMS. Aggregation comes from underlying PDE data under its own rules. |

**Inventory.** The project has one downloaded data file under `data/raw`. [Raw 2023 detail CSV](data/raw/provider_drug/MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv) is 3,877,447,342 bytes or 3.61 GiB. The data year is 2023 and the release is 2025, reflected in the RY25 methodology and filename. Its processed derivative is the 539,406,467-byte [Parquet](data/processed/provider_drug_2023_clean.parquet). The curated mapping is a reference CSV, separate from CMS data. A downloaded copy of Geography and Drug or a historical dataset could not be verified in the project tree. The historical selection rationale can be supported to this extent. The project started with one complete published year and a detail grain that supports all three current EDA phases. No separate synopsis or decision log was found. [Project story](reports/rxlytics_project_story.md)

<a id="chapter-5"></a>

## Chapter 5 — Understanding the original dataset

There are 26,794,878 records, 22 source columns, 1,104,162 observed NPIs, 3,027 distinct brand labels and 3,144 distinct brand/generic pairs. The composite key is `(Prscrbr_NPI, Brnd_Name, Gnrc_Name)`. The audit found zero exact duplicates, and the normalized triplet was unique. There were 47,158 repeating NPI/brand groups containing 101,104 rows. The generic component distinguishes them. One NPI can appear for multiple medicines.

**Illustrative row.** A fictional identifier records 20 claims, 29 standardized fills, 870 days supplied and $600 of cost for one name pair in 2023. A second name pair has a separate row for the same NPI. The figures are made up to teach the grain. [Audit](reports/provider_drug_2023_audit.json) · [Phase A KPIs](reports/eda/overall_kpis.csv)

### Complete data dictionary

Source fields are text in CSV and read as `VARCHAR`. Clean types below match the audited schema. Examples are illustrative and do not expose individual providers. Group means a dimension can be grouped or counted. Sum means the field is additive at the published grain, with the age reporting restrictions in [Chapter 9](#chapter-9).

| Exact column | Meaning | Clean type | Unit | Example | Missing rows | Aggregation | Project use |
|---|---|---|---|---|---:|---|---|
| `Prscrbr_NPI` | Prescriber identifier | VARCHAR | identifier | fictional 0000000000 | 0 | Group/distinct | Composite key and NPI workload |
| `Prscrbr_Last_Org_Name` | Last or organization name | VARCHAR | label | Example Clinic | 0 | Group | Source metadata retained |
| `Prscrbr_First_Name` | First name | VARCHAR | label | Example | 0 | Group | Source metadata retained |
| `Prscrbr_City` | Prescriber city | VARCHAR | label | Example City | 0 | Group | Source metadata retained |
| `Prscrbr_State_Abrvtn` | Provider state or category | VARCHAR | code | CA | 0 | Group | Phase B and C location |
| `Prscrbr_State_FIPS` | Provider geography FIPS | VARCHAR | code | 06 | 1 | Group | Reference code audit, keep leading zeros |
| `Prscrbr_Type` | Provider specialty | VARCHAR | label | Family Practice | 2 | Group | Specialty aggregates; Unknown in analytical views |
| `Prscrbr_Type_Src` | Specialty source | VARCHAR | category | Claim-Specialty | 0 | Group | Category provenance |
| `Brnd_Name` | Published brand label | VARCHAR | label | Eliquis | 0 | Group | Second component of composite key |
| `Gnrc_Name` | Published generic label | VARCHAR | label | Apixaban | 0 | Group | Third component and exact mapping key |
| `Tot_Clms` | Overall claims | BIGINT | claims | 20 | 0 | Sum | Utilization and weighted denominators |
| `Tot_30day_Fills` | Overall standardized fills | DOUBLE | 30-day fills | 29.0 | 0 | Sum | Standardized unit cost |
| `Tot_Day_Suply` | Overall days supplied | BIGINT | days | 870 | 0 | Sum | Activity baseline and age matching |
| `Tot_Drug_Cst` | Overall drug expenditure | DOUBLE | USD | 600.00 | 0 | Sum | Spend, shares and cost ratios |
| `Tot_Benes` | Overall beneficiaries in the row | BIGINT | people within row | 15 | 14,757,509 | Coverage only here | No unique-person sum across records |
| `GE65_Sprsn_Flag` | 65+ utilization/cost suppression flag | VARCHAR | symbol | # | 14,724,059 | Count by flag | Flag for four 65+ utilization and cost metrics |
| `GE65_Tot_Clms` | 65+ claims | BIGINT | claims | 15 | 12,070,819 | Sum reported | Age claims coverage and comparison |
| `GE65_Tot_30day_Fills` | 65+ standardized fills | DOUBLE | 30-day fills | 19.5 | 12,070,819 | Sum reported | Age standardized volume |
| `GE65_Tot_Drug_Cst` | 65+ expenditure | DOUBLE | USD | 420.00 | 12,070,819 | Sum reported | Age cost coverage and comparison |
| `GE65_Tot_Day_Suply` | 65+ days supplied | BIGINT | days | 585 | 12,070,819 | Sum reported | Age days coverage and comparison |
| `GE65_Bene_Sprsn_Flag` | 65+ beneficiary suppression flag | VARCHAR | symbol | * | 3,094,106 | Count by flag | Separate age beneficiary flag |
| `GE65_Tot_Benes` | 65+ beneficiaries in the row | BIGINT | people within row | 11 | 23,700,772 | Coverage only here | Age beneficiary coverage |

The six status fields are derived VARCHAR categories with no raw type. They are assigned a category on every row. Group/count them to assess availability. The age statuses use the utilization or beneficiary flag appropriate to the source measure.

| Exact column | Meaning | Example or allowed categories | Field described |
|---|---|---|---|
| `Tot_Benes_Status` | Overall beneficiary availability | reported or missing_or_suppressed_unknown | Tot_Benes |
| `GE65_Tot_Clms_Status` | Age claims availability | reported / suppression_flag_present / missing_flag_unavailable | GE65_Tot_Clms |
| `GE65_Tot_30day_Fills_Status` | Age fill availability | reported / suppression_flag_present / missing_flag_unavailable | GE65_Tot_30day_Fills |
| `GE65_Tot_Drug_Cst_Status` | Age cost availability | reported / suppression_flag_present / missing_flag_unavailable | GE65_Tot_Drug_Cst |
| `GE65_Tot_Day_Suply_Status` | Age supply availability | reported / suppression_flag_present / missing_flag_unavailable | GE65_Tot_Day_Suply |
| `GE65_Tot_Benes_Status` | Age beneficiary availability | reported / suppression_flag_present / missing_flag_unavailable | GE65_Tot_Benes |

[Raw quality CSV](reports/data_quality_report.csv) · [Audited schema](reports/provider_drug_2023_audit.json)

<a id="chapter-6"></a>

## Chapter 6 — Important dataset concepts

- **NPI.** Ten-digit provider identifier. A group organization and an individual provider are both possible. `COUNT(DISTINCT Prscrbr_NPI)` counts identifiers in scope.
- **Claims and fills.** An initial 90-day dispense followed by a 15-day refill gives two claims and 105 days supplied. An illustrative division by 30 gives 3.5 standardized fills. Use CMS's published fill measure and its methodology for the actual calculation. A claim is a dispensing measure that includes refills.
- **Days supplied.** The aggregate quantity expressed in days of medication supplied. It does not establish adherence or unique treatment-days for a patient.
- **Expenditure.** If 20 claims carry $600 in total drug cost, weighted cost per claim is $30. Aggregate cost includes payments/components beyond manufacturer receipts.
- **Beneficiary.** A person covered by the program. If 12 people appear for drug A and 14 for drug B, including five people in both groups, the distinct total is 21. The file has no patient key to compute the overlap.
- **Age 65+.** An aggregate within the record for the older age group, with some values withheld. 80 reported older claims against 100 overall claims on matched rows means 80% on those rows.
- **State codes.** California uses `CA` and `06`. Losing the leading zero changes the identifier. Alphanumeric codes and missing FIPS survive cleaning. Provider address and beneficiary residence are distinct.
- **Specialty and provenance.** `Prscrbr_Type` is the assigned provider category. `Prscrbr_Type_Src` records whether CMS assigned it from claims, NPPES specialty or taxonomy.
- **Suppression flag and composite key.** Flag symbols describe unavailable measures in context. The three-field key defines one published unit. A shared brand string does not establish a common product or branded status. [Cleaning report](reports/provider_drug_2023_cleaning_report.md) · [CMS methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

<a id="chapter-7"></a>

## Chapter 7 — Complete data inspection process

| Investigation and reason | Actual operation | Finding and decision |
|---|---|---|
| Shape, schema and sample to establish grain | `DESCRIBE SELECT *`, `LIMIT 10`, `COUNT(*)` on all-VARCHAR CSV | 22 source fields and 26,794,878 rows. Samples help interpret labels and types. The guide uses an illustrative row. [Inspection script](src/inspect_data.py) |
| Missingness and numeric parsing to establish safe types | `COUNT(*) FILTER` on NULL/trimmed empty, separate marker counts and `TRY_CAST` checks | Overall claims, fills, days and expenditure complete. Beneficiary and 65+ fields have substantial blanks. No literal numeric markers or failed casts. [Raw profile](reports/data_quality_report.csv) · [Validation script](src/validate_data.py) |
| Flags and missing provider information | `COALESCE(NULLIF(TRIM(...), ''), '<NULL>')` and grouping; bounded sample of missing FIPS/specialty | Two literal flag symbols. One missing FIPS (FM), two missing specialty values. Preserve source information. [Investigation script](src/investigate_missing.py) |
| Exact duplicates and candidate key | Group by normalized triplet and test repeat groups. Conditional semi-join limits full-row checks to repeat candidates. | Zero repeated triplets and zero exact duplicates. The shorter NPI/brand key repeats. Keep all rows. [Audit script](src/audit_data.py) |
| Identifier format and consistency | Regex on NPI, count zero-prefixed FIPS, provider state/specialty distinct counts, join reference codes | All NPIs present and ten digits. 4,439,890 rows retain leading-zero FIPS and 3,036 have alphanumeric codes. Each observed NPI is assigned one state and one specialty group in this release. [Audit](reports/provider_drug_2023_audit.json) · [NPI coverage](reports/eda/phase_b_npi_coverage.csv) |
| Numeric integrity and extremes | Regex, cast, finiteness, sign checks; min, max and approximate P99 | No malformed, overflow, nonfinite or negative values. Overall claims range 11–285,496, P99 about 414. Overall cost has 2,523 zeros and a maximum $81,776,016.73. Preserve extremes as published. [Audit](reports/provider_drug_2023_audit.json) |
| Age relationships | Pair each age value with its overall counterpart and test `age > overall` | No exceedances among comparable rows. Preserve age blanks and use distinct reporting masks. [Age coverage](reports/eda/phase_c_age_national.csv) |

The initial scripts handled schema, missing data and obvious conversion problems. The exact-key, normalized-content and range checks are documented in the later raw-versus-clean audit. Provider consistency and the Census comparison belong to Phase B. This distinction matters when explaining execution order.

<a id="chapter-8"></a>

## Chapter 8 — Complete data cleaning pipeline

1. **Paths and connection.** The module resolves the project root from `__file__`, validates the raw path, makes output and database folders and connects to `database/rxlitics.db`. The source scans directly with `read_csv(..., header=true, all_varchar=true)`. Inferring types could strip zeros or miss unusual tokens outside a sample.
2. **Preserve and normalize text.** Build an explicit projection for 12 text fields, including the two flags. The SQL generated for each is `NULLIF(TRIM("column"), '') AS "column"`, with the actual field substituted. This removes surrounding whitespace and preserves values such as `02`, `9A` and `#`. Raw bytes and textual formatting remain in the input file.
3. **Enforce numeric types.** Use BIGINT for six count/supply fields and DOUBLE for four fill/cost fields. For a trimmed token, the cleaner tests a full regex, then representability and finiteness. The integer regex is `[+-]?[0-9]+`. The wider DOUBLE pattern permits fractional and exponent notation. A plain CAST may round a fractional integer in DuckDB. Bare TRY_CAST would turn invalid text into a NULL. The explicit error branch keeps those failures observable. This guard checks syntax and representability. Sign and cross-field checks are performed in validation.

```python
CASE
    WHEN {token} IS NULL THEN NULL
    WHEN regexp_full_match({token}, '{pattern}') AND isfinite({value})
        THEN {value}
    ELSE error('Invalid {col}: ' || {token})
END AS "{col}"
```

This is the actual f-string SQL fragment in the cleaner. The token expression strips whitespace and the value expression is a typed TRY_CAST.

4. **Derive availability flags.** Check the metric's presence first. Overall beneficiary blanks become `missing_or_suppressed_unknown`. For absent 65+ measures, use the appropriate literal flag's presence to distinguish `suppression_flag_present` and `missing_flag_unavailable`. The status is metadata about observability. Values and flags remain separate fields.
5. **Publish a staged Parquet.** `COPY ({select_query}) TO '{output_file}' (FORMAT PARQUET, COMPRESSION ZSTD)` writes inside a temporary sibling directory. The cleaner scans staged counts and distinct identifiers, closes the connection and calls `staged_output.replace(OUTPUT_PATH)`. A failed export cannot replace the previously published file. The staged query checks readability and provides counts. Full count comparison and content checks happen separately.
6. **Validate.** Run the Parquet validator for schema, counts, missingness, ranges and flags, then the detailed normalized source audit. Duplicate checks and outlier review are evidence-gathering steps. The transform contains no deduplication, imputation, clipping or negative-value filter. [Cleaner](src/clean_data.py) · [Cleaned validator](src/validate_cleaned.py) · [Audit](src/audit_data.py)

| Aspect | Raw | Clean |
|---|---|---|
| Size | 3,877,447,342 bytes | 539,406,467 bytes or 514.42 MiB, about 86.1% smaller |
| Format | CSV text | Columnar ZSTD Parquet |
| Rows | 26,794,878 | 26,794,878 |
| Columns | 22 text fields on input | 28 fields; 6 BIGINT, 4 DOUBLE, 18 VARCHAR including statuses |
| Missing and zeros | Missing tokens, source flags and reported zeros | SQL NULLs and retained flags; reported zeros remain numeric |
| Identifiers | NPI, state code and FIPS text | Trimmed text, same coding and leading zeros |
| Duplicates | Zero exact duplicates | Zero repeated normalized triplets |
| Query cost | Repeated text parsing | Typed columns, compressed storage and selective reads |

Compression exploits repeated column values and compact numeric representations. The audit checks the normalized content, so byte-for-byte equivalence is neither the goal nor the claim. [Cleaning audit](reports/provider_drug_2023_cleaning_report.md)

```mermaid
flowchart LR
  A[Raw CSV] --> B[All-VARCHAR scan]
  B --> C[Trim and normalize blanks]
  C --> D[Validate tokens and cast measures]
  D --> E[Derive availability statuses]
  E --> F[Staged ZSTD Parquet]
  F --> G[Read staged counts]
  G --> H[Replace published Parquet]
  H --> I[Schema and content audit]
  A --> I
```

<a id="chapter-9"></a>

## Chapter 9 — Missing data and CMS suppression

Missing means unavailable. Suppressed means withheld by disclosure rules. Zero is a published value. CMS describes primary and complementary suppression. The project verifies the observed patterns for `#` and `*`. A verified symbol-to-rule legend was unavailable, so assigning them exact meanings would go beyond the evidence. Overall beneficiary NULLs use the conservative status in Chapter 8. In this release, all age-specific blanks have the corresponding flag.

| Measure | Reported rows | Missing | # | * |
|---|---:|---:|---:|---:|
| Overall beneficiary count | 12,037,369 | 14,757,509 | — | — |
| Each 65+ utilization/cost measure | 14,724,059 | 12,070,819 | 8,893,902 | 3,176,917 |
| 65+ beneficiary count | 3,094,106 | 23,700,772 | 7,856,121 | 15,844,651 |

Suppose a reported row has 8 older claims of 10 overall and an otherwise comparable row has 10 overall with age suppressed. Filling the blank with zero implies 8/20 or 40%. The evidence supports 8/10 or 80% **on observed rows**. It also supports reporting that 50% of the overall example volume lies under the reporting mask. Real suppression can correlate with activity and group size. Sensitivity analysis would vary plausible missing values or bounds to see whether interpretations change. It remains future work. [Phase C national results](reports/eda/phase_c_age_national.csv) · [CMS methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

<a id="chapter-10"></a>

## Chapter 10 — Data validation and auditing

| Check | Expected and observed | What failure would indicate |
|---|---|---|
| Raw, staged and clean readability | Original 22 fields plus six statuses retained. Raw and clean both have 26,794,878 rows. | A schema change, bad cast or incomplete export. |
| Whole-source content | Two order-independent hash aggregates over the 22 normalized typed fields match. The audit uses count, sum of row hashes and bitwise XOR of the same row hashes. | Changed values, lost rows or a faulty projection. Hash equality is probabilistic and omits the added statuses, which are checked independently. |
| Keys, flags, ranges | Zero repeated triplets, bad numeric tokens, status mismatches and comparable age exceedances. | Incorrect grain, invalid values or a suppression handling bug. |
| Phase A aggregates and ranks | Source and drug-pair grouped totals agree. Shares sum to one. Independent rankings and thresholds pass. | Lost or duplicated drug rows, a denominator or ordering defect. |
| Phase B reconciliation | State, specialty and source totals agree with baseline. Unknowns are retained. Endpoint at 100% equals national claims. | Dropped groups, inconsistent scope or a concentration cutoff error. |
| Phase C joins and masks | 40 verified one-to-one pair entries, zero duplicated joined provider keys, class subtotals reconcile and age masks agree with audit. | A multiplying reference join, omitted mapping or unmatched numerator and denominator. |
| File preservation | Analytical runners compare size and modification time for tracked inputs. | A write or replacement during the run. This check is metadata-based. |
| Dashboard | AppTest, Edge and separate DuckDB reconciliation passed in the documented run. | Broken controls, missing exports, display issues or drift from source. |

DOUBLE uses binary representation, so decimal values such as 0.1 may be inexact and operation order changes the last bits. DuckDB's FSUM reduces accumulated error. Phase validations use `TOLERANCE = 0.001` where appropriate, with exact comparisons for keys and integer counts. The reports contain **27**, **139** and **157** passed checks for A, B and C. They validate the transformation and arithmetic under the stated publication scope, leaving external data correctness and representativeness outside the audit. [Audit source](src/audit_data.py) · [A](reports/eda/phase_a_validation.md) · [B](reports/eda/phase_b_validation.md) · [C](reports/eda/phase_c_validation.md) · [Dashboard QA](reports/dashboard_validation_report.md)

<a id="chapter-11"></a>

## Chapter 11 — Exploratory data analysis fundamentals

EDA is structured exploration before formal modeling. It exposes missing values, skew, grains, denominators and candidate features. This project implements descriptive analytics and diagnostic drill-downs that suggest questions. Causal diagnosis, prediction and optimization require additional evidence or methods.

- **Aggregation and group.** Rows with 12 and 18 claims sum to 30. Grouping by both drug names puts activity for the same pair together.
- **Rank and share.** With claims 60, 30 and 10, the leader is ranked first and has 60/100 = 60% share. Rank depends on ordering and tie rules.
- **Weighted ratio.** A 10-claim row with $100 and a 90-claim row with $180 give $280/100 = $2.80 per claim. Their unweighted ratio average is $6.00, which describes a different quantity.
- **Mean, median and percentiles.** Volumes 10, 20 and 90 have mean 40 and median 20. P90 marks the upper tail and can interpolate between values. The distribution shows spread and skew.
- **Concentration.** Ordering 80, 15 and 5 claims by volume gives an 80% top-one share. The Pareto or 80/20 pattern is a heuristic. Here the project measures the actual cumulative shares.
- **Correlation and outliers.** Variables can move together without a causal relationship. A point far from others may be real. The dashboard plots relationships and the audit checks extremes. No fitted correlation model is part of the outputs.
- **Minimum volume.** A $500 one-claim group looks large per claim but is highly sensitive to one observation. A screen improves comparability at the cost of excluding some low-volume cases. [Phase A methodology](reports/eda/phase_a_insights.md)

<a id="chapter-12"></a>

## Chapter 12 — Phase A — Drug and Market Intelligence

[Python runner](src/eda_phase_a.py) · [SQL definitions](src/sql/eda_phase_a.sql) · [Published insights](reports/eda/phase_a_insights.md)

### A1. How much published activity is there?

- **Business question and rationale.** Establish the scale before comparing products.
- **Input.** 2023 cleaned Parquet. Fields include NPI, both names, claims, fills, days, cost.
- **Method and formula.** Count source rows and unique identifiers, sum additive measures. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `COUNT(*) AS published_records` measures source rows. `COUNT(DISTINCT Prscrbr_NPI) AS unique_npis` deduplicates the identifier. `SUM(Tot_Clms) AS claims` adds exact claim counts, and `FSUM(Tot_Drug_Cst) AS expenditure` uses compensated summation for costs. [Implementation](src/sql/eda_phase_a.sql)
- **Python implementation.** `analyze()` reads `baseline`, checks incompleteness and invalidity, then computes the two national ratios. `main()` turns the resulting metric dictionary into `overall_kpis.csv`. [Runner](src/eda_phase_a.py)
- **Actual result and interpretation.** 26,794,878 rows, 1,104,162 NPIs, 3,144 name pairs, 1,393,568,104 claims, 2,571,011,753.2 fills, 72,353,654,237 days and $212,689,454,816.12. Read these values within the published scope and denominator in the method. [Output](reports/eda/overall_kpis.csv)
- **Commercial significance, limitations and future connection.** Use as a published-scope baseline for future years. Small omitted cells limit comparison with full PDE totals.

### A2. Which pairs lead by claims?

- **Business question and rationale.** Identify high-utilization labels.
- **Input.** 2023 cleaned Parquet. Fields include Brnd_Name, Gnrc_Name, Tot_Clms.
- **Method and formula.** Sum claims by both names, rank descending, break ties alphabetically and take 15. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `ROW_NUMBER() OVER (ORDER BY claims DESC, brand_name, generic_name)` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_a.sql)
- **Python implementation.** `analyze()` selects the precomputed national claims rank, binds the top-15 limit, and keeps the result for the corresponding CSV and chart. [Runner](src/eda_phase_a.py)
- **Actual result and interpretation.** Atorvastatin Calcium 67,628,906, Amlodipine Besylate 46,596,474 and Levothyroxine Sodium 40,911,797. Read these values within the published scope and denominator in the method. [Output](reports/eda/top_claims.csv)
- **Commercial significance, limitations and future connection.** Prioritize follow-up on provider reach. Claims include refills and can cluster within people.

### A3. Which pairs lead spending?

- **Business question and rationale.** See where the largest claim-associated dollar amounts accrue.
- **Input.** 2023 cleaned Parquet. Fields include Brnd_Name, Gnrc_Name, Tot_Drug_Cst.
- **Method and formula.** Sum dollar costs with FSUM and rank before display. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `ROW_NUMBER() OVER (ORDER BY expenditure DESC, brand_name, generic_name)` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_a.sql)
- **Python implementation.** `analyze()` selects by national expenditure rank. `charts()` draws the horizontal spending bars from the returned frame. [Runner](src/eda_phase_a.py)
- **Actual result and interpretation.** Eliquis $17.39B, Ozempic $8.54B and Jardiance $8.03B. Read these values within the published scope and denominator in the method. [Output](reports/eda/top_expenditure.csv)
- **Commercial significance, limitations and future connection.** Examine specialty and location mix next. Expenditure alone cannot establish net prices or company income.

### A4. What are weighted expenditure per claim and per fill?

- **Business question and rationale.** Compare cost with a consistent workload denominator.
- **Input.** 2023 cleaned Parquet. Fields include Tot_Drug_Cst, Tot_Clms, Tot_30day_Fills.
- **Method and formula.** Divide total dollars by total claims or standardized fills in the same scope. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `expenditure / NULLIF(claims, 0) AS cost_per_claim, expenditure / NULLIF(fills, 0) AS cost_per_fill` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_a.sql)
- **Python implementation.** `analyze()` computes the two national ratios directly and also fetches the per-pair ratios from `drug_metrics`. The validator independently checks those grouped ratios and their weighted national reconciliation. [Runner](src/eda_phase_a.py)
- **Actual result and interpretation.** National $152.62 per claim and $82.73 per fill. Atorvastatin Calcium $14.63 per claim. Read these values within the published scope and denominator in the method. [Output](reports/eda/drug_metrics.csv)
- **Commercial significance, limitations and future connection.** Test whether comparisons remain when standardized fills replace claims. Ratios combine heterogeneous products and utilization.

### A5. How much spending does each pair represent?

- **Business question and rationale.** Find concentration of published dollars.
- **Input.** 2023 cleaned Parquet. Fields include Name pair and Tot_Drug_Cst.
- **Method and formula.** Divide pair dollars by dollars across all grouped pairs using an unpartitioned window. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `expenditure / NULLIF(FSUM(expenditure) OVER (), 0) AS expenditure_share` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_a.sql)
- **Python implementation.** `analyze()` fetches the window-based shares. `validate()` checks their sum and recomputes the expected pair share from expenditure. [Runner](src/eda_phase_a.py)
- **Actual result and interpretation.** Eliquis 8.18%; the top 15 by spending account for 36.49%. Read these values within the published scope and denominator in the method. [Output](reports/eda/drug_metrics.csv)
- **Commercial significance, limitations and future connection.** Compare mix across consistent annual extracts. A Part D share is scope-specific.

### A6. Do volume leaders also lead expenditure?

- **Business question and rationale.** Check whether ranking by claims answers the same commercial question as ranking by cost.
- **Input.** 2023 cleaned Parquet. Fields include Claims, expenditure and both ranks.
- **Method and formula.** Intersect top-15 ranks and sum their shares against national totals. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `COUNT(*) FILTER (WHERE claims_rank <= $top AND expenditure_rank <= $top) AS overlap` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_a.py)
- **Python implementation.** `analyze()` binds `$top` and fetches a one-row comparison frame. The dashboard reads it for the overlap callout. [Runner](src/eda_phase_a.py)
- **Actual result and interpretation.** One shared pair, Eliquis. Claims leaders have 33.27% of claims and 11.27% of spending. Read these values within the published scope and denominator in the method. [Output](reports/eda/ranking_comparison.csv)
- **Commercial significance, limitations and future connection.** Select products for drill-down on both axes. Rank does not establish therapeutic similarity.

### A7. Which eligible pairs lead cost per claim?

- **Business question and rationale.** Flag high dollars per claim at meaningful observed volume.
- **Input.** 2023 cleaned Parquet. Fields include Tot_Drug_Cst and Tot_Clms.
- **Method and formula.** For this query substitute claims and bind 10,000, then sort cost per claim descending and take 15. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `WHERE {denominator} >= ?` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_a.py)
- **Python implementation.** `analyze()` passes `[MIN_VOLUME, TOP]` to the query when the denominator is `claims`. `validate()` checks the list against independently sorted eligible rows. [Runner](src/eda_phase_a.py)
- **Actual result and interpretation.** Trikafta $27,346.18 per claim on 23,578 claims. Read these values within the published scope and denominator in the method. [Output](reports/eda/top_cost_per_claim.csv)
- **Commercial significance, limitations and future connection.** Inspect high-cost labels with meaningful published activity. The design threshold excludes rare uses and has no inferential guarantee.

### A8. Which eligible pairs lead cost per standardized fill?

- **Business question and rationale.** Check if findings persist with length-normalized volume.
- **Input.** 2023 cleaned Parquet. Fields include Tot_Drug_Cst and Tot_30day_Fills.
- **Method and formula.** For this query substitute fills and bind 10,000, then sort cost per fill descending and take 15. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `WHERE {denominator} >= ?` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_a.py)
- **Python implementation.** `analyze()` performs the same query construction with `fills` as the denominator. `validate()` independently checks the fill floor and ordering. [Runner](src/eda_phase_a.py)
- **Actual result and interpretation.** Trikafta $26,661.49 per fill on 24,183.5 fills. Read these values within the published scope and denominator in the method. [Output](reports/eda/top_cost_per_fill.csv)
- **Commercial significance, limitations and future connection.** Compare rank sensitivity to denominator. Neither ratio establishes the price of a fixed package.

<a id="chapter-13"></a>

## Chapter 13 — Phase B — Prescriber and Geographic Intelligence

[Python runner](src/eda_phase_b.py) · [SQL definitions](src/sql/eda_phase_b.sql) · [Published insights](reports/eda/phase_b_insights.md)

### B1. Where are the most claims and spending?

- **Business question and rationale.** Locate concentrations of recorded provider activity.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include State abbreviation, claims, cost, NPI and fills.
- **Method and formula.** Group by provider state; divide each group's claims or dollars by all published activity. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `COUNT(DISTINCT npi) AS npis, SUM(claims)::BIGINT AS claims` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_b.sql)
- **Python implementation.** `analyze()` calls `rollup()` on `activity` with dimension `state`. `validate()` compares additive state totals with Phase A. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** California leads with 124,548,116 claims and $20.90B. Florida is second in claims. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_states.csv)
- **Commercial significance, limitations and future connection.** Design geographic drill-downs. Provider address cannot locate beneficiaries.

### B2. How do per-NPI and per-claim measures vary by state?

- **Business question and rationale.** Separate size, average observed workload and expenditure intensity.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include State abbreviation, NPI, claims, cost.
- **Method and formula.** Divide group activity by distinct observed group NPIs or group claims, as appropriate. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `claims / NULLIF(npis, 0) AS claims_per_npi, expenditure / NULLIF(npis, 0) AS expenditure_per_npi` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_b.py)
- **Python implementation.** `rollup()` calculates all three ratios in the SELECT after creating the grouped CTE. It returns counts and denominators alongside ratios. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** Florida ~1,439 claims/NPI vs California ~1,128. New York $194.35/claim vs Florida $144.25. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_states.csv)
- **Commercial significance, limitations and future connection.** Compare groups with different NPI bases. Neither NPI nor claim is a resident or unique patient.

### B3. Which geography codes are suitable for the US state display?

- **Business question and rationale.** Retain complete totals while drawing only valid state units.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include Prscrbr_State_Abrvtn, Prscrbr_State_FIPS and additive measures.
- **Method and formula.** Group observed abbreviation/FIPS pairs then compare with the reference, classifying match, missing and special categories. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `observed LEFT JOIN geography_reference r USING (abbreviation)` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_b.sql)
- **Python implementation.** `analyze()` queries the `geography` view. `main()` prepares the state/DC set for charting while retaining the original code inventory CSV. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** 11 categories outside 50 states/DC account for 351,479 rows and 28,420,243 claims. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_geography_codes.csv)
- **Commercial significance, limitations and future connection.** Make map coverage explicit. Excluded polygons do not imply excluded analytical rows.

### B4. Which specialties lead activity?

- **Business question and rationale.** Identify broad provider categories for drug-specific comparison.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include Prscrbr_Type, NPI, claims, expenditure and fills.
- **Method and formula.** Keep unknown labels and roll up size, weights, ranks and scope shares. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `COALESCE(Prscrbr_Type, 'Unknown') AS specialty` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_b.sql)
- **Python implementation.** `analyze()` calls `rollup()` with `specialty` and separately records how many source rows have missing specialty, which the validator reconciles to Unknown. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** Family Practice 356.83M claims; Internal Medicine leads expenditure at $33.99B. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_specialties.csv)
- **Commercial significance, limitations and future connection.** Compare specialty mixes. Spending differences cannot establish clinical practice quality.

### B5. Where did CMS specialty labels come from?

- **Business question and rationale.** Assess category provenance.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include Prscrbr_Type_Src, NPI and overall measures.
- **Method and formula.** Roll up records and claims by source; claims share uses all published claims. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `COALESCE(Prscrbr_Type_Src, 'Unknown') AS specialty_source` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_b.sql)
- **Python implementation.** `analyze()` uses the same rollup with `specialty_source`; its group labels track assignment provenance. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** Claim-Specialty accounts for 24,115,002 rows and 92.36% of claims. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_specialty_sources.csv)
- **Commercial significance, limitations and future connection.** Track taxonomy shifts if integrating new years.

### B6. How consistent are state and specialty assignments per NPI?

- **Business question and rationale.** Check whether group counts can overlap in observed data.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include NPI, state and specialty.
- **Method and formula.** Group by NPI; then count NPIs by the pair of distinct category counts. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `COUNT(DISTINCT state) AS state_count` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_b.sql)
- **Python implementation.** `analyze()` queries the per-provider category counts. `validate()` checks the NPI and claims totals of this coverage distribution. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** Each of 1,104,162 NPIs has one observed state and one specialty category. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_npi_coverage.csv)
- **Commercial significance, limitations and future connection.** Recheck when dataset scope changes. A row label does not describe every employment setting.

### B7. What is typical provider workload and how wide is its distribution?

- **Business question and rationale.** Identify skew and useful descriptive segmentation inputs.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include NPI and claims, with cost/fills/pair counts for parallel measures.
- **Method and formula.** Aggregate per NPI before taking mean, median, quantiles and logarithmic bins. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `AVG(claims) AS mean_claims, MEDIAN(claims) AS median_claims` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_b.py)
- **Python implementation.** `analyze()` reads one summary row and builds the log-volume bins in a separate query. `plot()` charts the bins rather than exporting all NPI rows. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** Mean 1,262.10, median 219, P25 55, P75 1,115, P90 3,672 and P99 12,737.39 claims/NPI. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_volume_summary.csv)
- **Commercial significance, limitations and future connection.** Consider scale transforms for segmentation. The observed distribution excludes unpublished activity.

### B8. How concentrated are national claims?

- **Business question and rationale.** Quantify dependence on the highest-volume observed NPIs.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include NPI and claims.
- **Method and formula.** Order providers once. At p%, take ceil(pN/100) and divide cumulative claims by all provider claims. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `SUM(claims) OVER (ORDER BY claims DESC, npi ROWS UNBOUNDED PRECEDING)` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_b.sql)
- **Python implementation.** `analyze()` fetches all integer-percent cutoffs and computes independent ordered LIMIT sums for 1%, 5%, 10% and 20%. `validate()` compares both implementations. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** Top 1% 16.20%, 5% 42.88%, 10% 61.60%, 20% 81.23%. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_concentration.csv)
- **Commercial significance, limitations and future connection.** Explore future descriptive bands. High total volume does not establish fit for a specific medicine.

### B9. Where do four selected drugs concentrate?

- **Business question and rationale.** Compare product-specific geography.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include Both names, state, NPI and overall measures.
- **Method and formula.** Select pairs without multiplying rows, group by both names and state, partition shares by pair. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `SEMI JOIN phase_a_selection s USING (brand_name, generic_name)` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_b.py)
- **Python implementation.** `main()` selects the four unique Phase A pairs. `analyze()` registers the selection and uses the selected scope for state rollups. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** Lead states for Atorvastatin Calcium, Eliquis, Ozempic and Jardiance are CA, FL, TX and CA respectively. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_drug_states.csv)
- **Commercial significance, limitations and future connection.** Compare different provider footprints. Beneficiary geography remains a separate source.

### B10. Which specialties lead for selected drugs?

- **Business question and rationale.** Distinguish product mix from overall specialty size.
- **Input.** 2023 cleaned Parquet and Phase A selection where used. Fields include Both names, specialty, NPI and overall measures.
- **Method and formula.** Reuse the pair-filtered view and roll up by specialty. Partition ranks and shares by pair. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `PARTITION BY brand_name, generic_name` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_b.py)
- **Python implementation.** `analyze()` calls `rollup()` with `specialty` and `by_drug=True` on the selected-pair relation. Each rank uses that pair's scope. [Runner](src/eda_phase_b.py)
- **Actual result and interpretation.** Family Practice leads claims for three pairs. Internal Medicine leads Eliquis claims; Cardiology leads its dollars. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_b_drug_specialties.csv)
- **Commercial significance, limitations and future connection.** Define candidate groups for further study. Outreach impact cannot be inferred.

<a id="chapter-14"></a>

## Chapter 14 — Phase C — Therapeutic Class and Age-Specific Analytics

[Python runner](src/eda_phase_c.py) · [SQL definitions](src/sql/eda_phase_c.sql) · [Published insights](reports/eda/phase_c_insights.md)

The CMS name fields provide labels and no therapeutic taxonomy. RxNorm normalizes drug concepts and links names to ingredients using identifiers called RxCUIs. WHO ATC puts substances and named combinations in pharmacological groups. The workflow screens both source labels, verifies full ingredient sets manually, normalizes salts and shortened names, assigns one target ingredient per pair, and keeps a verification status and evidence URLs. Canonical ingredient sets retain the companion ingredients. An unresolved queue stays separate from the verified join. The source records the WHO ATC/DDD 2026 and RxNorm 02-Nov-2026 reference versions. [Mapping methodology](reports/eda/drug_mapping_methodology.md) · [RxNorm overview](https://www.nlm.nih.gov/research/umls/rxnorm/index.html)

### C1. Which published pairs are verifiably in either class?

- **Business question and rationale.** Build an auditable classification reference.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Brnd_Name, Gnrc_Name and mapping evidence fields.
- **Method and formula.** Screen candidate strings, use independently reviewed references, then join by exact name pair. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `WHERE regexp_matches(lower(Gnrc_Name || ' ' || Brnd_Name), ?) ORDER BY 1, 2` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_c.py)
- **Python implementation.** `class_analysis()` reads the curated CSV as text, verifies required evidence and unique matching keys, and records separate candidate and unresolved frames. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** 40 verified pairs, 20 per class, no unresolved entries in the screened review and no overlap. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_mapping_review.csv)
- **Commercial significance, limitations and future connection.** Version new classes and re-review future labels. Regex screening can miss unknown spellings.

### C2. How do mapped classes compare in claims, cost and observed reach?

- **Business question and rationale.** Contrast utilization and expenditure intensity.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Class mapping, NPI, claims, fills, cost.
- **Method and formula.** Use class sums and weighted unit ratios. Count NPIs within each class. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `npis := COUNT(DISTINCT npi)` counts providers within the class. `cost_per_claim := FSUM(expenditure) / NULLIF(SUM(claims), 0)` divides summed expenditure by summed claims and yields NULL if the denominator is zero. [Implementation](src/sql/eda_phase_c.sql)
- **Python implementation.** `class_analysis()` applies `class_totals` to the verified joined view and flattens the returned struct into the totals table. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** Statins 119,689,342 claims, $2.06B, 369,656 NPIs, $17.23/claim, $6.89/fill. DPP-4 5,654,034, $5.21B, 113,760, $921.63/claim, $528.81/fill. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_class_totals.csv)
- **Commercial significance, limitations and future connection.** Separate measures of reach and spending. The classes have different clinical uses.

### C3. Which target ingredients and sets contribute most?

- **Business question and rationale.** Understand the composition of each verified class.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Target ingredient, canonical set, class, claims and expenditure.
- **Method and formula.** Group by target or canonical set; use full mapped class totals as denominator. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `claims / NULLIF(SUM(claims) OVER ({partition}), 0) AS claims_share` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_c.py)
- **Python implementation.** `class_analysis()` iterates grouping specifications for target ingredient, target plus product type, and the full canonical ingredient set. It validates that grouped claims and costs reconcile to class totals. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** Atorvastatin contributes 56.53% of statin claims. Sitagliptin contributes 74.87% of DPP-4 claims. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_class_ingredient_totals.csv)
- **Commercial significance, limitations and future connection.** Prioritize ingredients for detailed review. The full combination is assigned once.

### C4. How big is combination activity?

- **Business question and rationale.** Distinguish one-ingredient and fixed combination contributions.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Class, product_type, claims, cost and fills.
- **Method and formula.** Aggregate by class and product type. Divide by respective class total. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `class_totals(Prscrbr_NPI, Tot_Clms, Tot_30day_Fills, Tot_Drug_Cst) AS totals` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_c.py)
- **Python implementation.** `class_analysis()` groups on class and product type, preserving class denominators in window functions. The class view uses this output to draw the dropdown-controlled donut. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** 105,316 statin combination claims (0.09%) and 948,591 DPP-4 combination claims (16.78%). Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_class_product_types.csv)
- **Commercial significance, limitations and future connection.** Study formulation mix. Spending cannot be decomposed into component prices.

### C5. Where and by whom are mapped drugs prescribed?

- **Business question and rationale.** Locate variation in class mix across provider groups.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Class, state, specialty, NPI and overall measures.
- **Method and formula.** Run class/state and class/specialty rollups. Keep provider geography and within-class denominators. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `GROUP BY {group}` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_c.py)
- **Python implementation.** `class_analysis()` runs distinct grouping specifications for class/state and class/specialty. Both inherit Unknown categories from the mapped view. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** CA leads both classes. Family Practice leads statin claims and Internal Medicine leads DPP-4 claims. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_class_states.csv)
- **Commercial significance, limitations and future connection.** Compare cohort footprints and explain scope. No patient location or disease prevalence inference.

### C6. Do mapped pair aggregates reconcile with Phase A?

- **Business question and rationale.** Verify the classification join preserves source activity.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Two names, record count, claims, fills and cost.
- **Method and formula.** Group matched rows by pair and merge to Phase A one-to-one, comparing additive metrics. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `FROM published p JOIN verified_mapping m USING (Brnd_Name, Gnrc_Name)` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_c.py)
- **Python implementation.** `class_analysis()` performs a one-to-one Pandas merge to Phase A, checks that all verified keys remain, and checks maximum per-pair deltas. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** All 40 pairs reconcile within the specified tolerance. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_class_pairs.csv)
- **Commercial significance, limitations and future connection.** Build a regression check for future mapping revisions.

### C7. How often are age-specific values reported or suppressed?

- **Business question and rationale.** Measure the size and type of reporting gaps.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Each age value, its flag and status.
- **Method and formula.** Count values and literal flags independently for each field; include reported zero. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `reported_records := COUNT(age_value), missing_records := COUNT(*) - COUNT(age_value)` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_c.sql)
- **Python implementation.** `age_analysis()` loops over five suffixes and picks the correct flag column. `validate_age()` compares the national masks with the audit. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** 54.95% row coverage for claims, fills, days and cost. 11.55% for beneficiaries. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_age_national.csv)
- **Commercial significance, limitations and future connection.** Assess bias risk before subgroup comparisons. Blank rows do not reveal the suppressed values.

### C8. What share is age 65+ among reporting rows?

- **Business question and rationale.** Build a like-for-like numerator and denominator.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Age and corresponding overall claims, fills, days and expenditure.
- **Method and formula.** Sum reported age activity and matching overall activity. Divide their sums; also compare matched and complete overall volume. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `matched_overall := FSUM(CASE WHEN additive AND age_value IS NOT NULL THEN overall_value END)` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/sql/eda_phase_c.sql)
- **Python implementation.** `age_analysis()` builds the three sums, computes coverage and matched shares and emits NULL additive results for beneficiaries. `validate_age()` checks the results against the corresponding overall and audit evidence. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** Claims 759,628,180 / 924,226,043 = 82.19% matched share; 66.32% of all published claims lie under the mask. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_age_national.csv)
- **Commercial significance, limitations and future connection.** Compare coverage with the matched share. The beneficiary metric is coverage-only.

### C9. Does age reporting vary by drug and specialty?

- **Business question and rationale.** Check whether subgroup age comparisons face different masks.
- **Input.** 2023 cleaned Parquet and verified mapping or selected pairs where used. Fields include Selected pair or specialty and the metric-specific age fields.
- **Method and formula.** Repeat the metric-specific macro by group and compare within each scope. See the formula reference in [Chapter 17](#chapter-17).
- **SQL implementation.** `totals.reported_records / NULLIF(totals.published_records, 0) AS reporting_coverage` is the relevant expression or query fragment. Its role is the grouping, filtering, counting, ranking or denominator operation described above. [Implementation](src/eda_phase_c.py)
- **Python implementation.** `main()` creates specialty and selected-drug relations. `age_analysis()` repeats the macro for both grouping levels and concatenates one result frame per metric. [Runner](src/eda_phase_c.py)
- **Actual result and interpretation.** Eliquis 58.40% claims row coverage and 93.36% matched share; Ozempic 53.81% and 72.65%. Read these values within the published scope and denominator in the method. [Output](reports/eda/phase_c_age_drugs.csv)
- **Commercial significance, limitations and future connection.** Investigate coverage differences before interpreting apparent age mix. Matched rows differ across groups.

For the age breakdown by specialty, Cardiology has 61.45% age-claims row coverage and a 92.42% matched share. The two percentages answer different questions. [Specialty age results](reports/eda/phase_c_age_specialties.csv)

<a id="chapter-15"></a>

## Chapter 15 — Complete inventory of analytical questions

A, B and C denote the three analytical phases. Each listed analysis is implemented. Dashboard visualizations supplement the static EDA figures.

| ID | Analytical question | Business objective | Dataset | Required fields | Method | Main finding | Visualization | Output | Status | Future relevance |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | How much published activity is there? | Establish the scale before comparing products. | 2023 cleaned Parquet | NPI, both names, claims, fills, days, cost | Count source rows and unique identifiers, sum additive measures. | 26,794,878 rows, 1,104,162 NPIs, 3,144 name pairs, 1,393,568,104 claims, 2,571,011,753.2 fills, 72,353,654,237 days and $212,689,454,816.12. | Overall KPI PNG | [CSV](reports/eda/overall_kpis.csv) | Complete | Use as a published-scope baseline for future years. |
| A2 | Which pairs lead by claims? | Identify high-utilization labels. | 2023 cleaned Parquet | Brnd_Name, Gnrc_Name, Tot_Clms | Sum claims by both names, rank descending, break ties alphabetically and take 15. | Atorvastatin Calcium 67,628,906, Amlodipine Besylate 46,596,474 and Levothyroxine Sodium 40,911,797. | Horizontal bars | [CSV](reports/eda/top_claims.csv) | Complete | Prioritize follow-up on provider reach. |
| A3 | Which pairs lead spending? | See where the largest claim-associated dollar amounts accrue. | 2023 cleaned Parquet | Brnd_Name, Gnrc_Name, Tot_Drug_Cst | Sum dollar costs with FSUM and rank before display. | Eliquis $17.39B, Ozempic $8.54B and Jardiance $8.03B. | Horizontal bars | [CSV](reports/eda/top_expenditure.csv) | Complete | Examine specialty and location mix next. |
| A4 | What are weighted expenditure per claim and per fill? | Compare cost with a consistent workload denominator. | 2023 cleaned Parquet | Tot_Drug_Cst, Tot_Clms, Tot_30day_Fills | Divide total dollars by total claims or standardized fills in the same scope. | National $152.62 per claim and $82.73 per fill. Atorvastatin Calcium $14.63 per claim. | KPI cards and tables | [CSV](reports/eda/drug_metrics.csv) | Complete | Test whether comparisons remain when standardized fills replace claims. |
| A5 | How much spending does each pair represent? | Find concentration of published dollars. | 2023 cleaned Parquet | Name pair and Tot_Drug_Cst | Divide pair dollars by dollars across all grouped pairs using an unpartitioned window. | Eliquis 8.18%; the top 15 by spending account for 36.49%. | Rank table and spending bars | [CSV](reports/eda/drug_metrics.csv) | Complete | Compare mix across consistent annual extracts. |
| A6 | Do volume leaders also lead expenditure? | Check whether ranking by claims answers the same commercial question as ranking by cost. | 2023 cleaned Parquet | Claims, expenditure and both ranks | Intersect top-15 ranks and sum their shares against national totals. | One shared pair, Eliquis. Claims leaders have 33.27% of claims and 11.27% of spending. | Rank comparison table and scatter | [CSV](reports/eda/ranking_comparison.csv) | Complete | Select products for drill-down on both axes. |
| A7 | Which eligible pairs lead cost per claim? | Flag high dollars per claim at meaningful observed volume. | 2023 cleaned Parquet | Tot_Drug_Cst and Tot_Clms | For this query substitute claims and bind 10,000, then sort cost per claim descending and take 15. | Trikafta $27,346.18 per claim on 23,578 claims. | Horizontal bars | [CSV](reports/eda/top_cost_per_claim.csv) | Complete | Inspect high-cost labels with meaningful published activity. |
| A8 | Which eligible pairs lead cost per standardized fill? | Check if findings persist with length-normalized volume. | 2023 cleaned Parquet | Tot_Drug_Cst and Tot_30day_Fills | For this query substitute fills and bind 10,000, then sort cost per fill descending and take 15. | Trikafta $26,661.49 per fill on 24,183.5 fills. | Horizontal bars | [CSV](reports/eda/top_cost_per_fill.csv) | Complete | Compare rank sensitivity to denominator. |
| B1 | Where are the most claims and spending? | Locate concentrations of recorded provider activity. | 2023 cleaned Parquet and Phase A selection where used | State abbreviation, claims, cost, NPI and fills | Group by provider state; divide each group's claims or dollars by all published activity. | California leads with 124,548,116 claims and $20.90B. Florida is second in claims. | Rank bars and choropleth | [CSV](reports/eda/phase_b_states.csv) | Complete | Design geographic drill-downs. |
| B2 | How do per-NPI and per-claim measures vary by state? | Separate size, average observed workload and expenditure intensity. | 2023 cleaned Parquet and Phase A selection where used | State abbreviation, NPI, claims, cost | Divide group activity by distinct observed group NPIs or group claims, as appropriate. | Florida ~1,439 claims/NPI vs California ~1,128. New York $194.35/claim vs Florida $144.25. | Sortable table and metric map | [CSV](reports/eda/phase_b_states.csv) | Complete | Compare groups with different NPI bases. |
| B3 | Which geography codes are suitable for the US state display? | Retain complete totals while drawing only valid state units. | 2023 cleaned Parquet and Phase A selection where used | Prscrbr_State_Abrvtn, Prscrbr_State_FIPS and additive measures | Group observed abbreviation/FIPS pairs then compare with the reference, classifying match, missing and special categories. | 11 categories outside 50 states/DC account for 351,479 rows and 28,420,243 claims. | Coverage table | [CSV](reports/eda/phase_b_geography_codes.csv) | Complete | Make map coverage explicit. |
| B4 | Which specialties lead activity? | Identify broad provider categories for drug-specific comparison. | 2023 cleaned Parquet and Phase A selection where used | Prscrbr_Type, NPI, claims, expenditure and fills | Keep unknown labels and roll up size, weights, ranks and scope shares. | Family Practice 356.83M claims; Internal Medicine leads expenditure at $33.99B. | Ranked bars and tables | [CSV](reports/eda/phase_b_specialties.csv) | Complete | Compare specialty mixes. |
| B5 | Where did CMS specialty labels come from? | Assess category provenance. | 2023 cleaned Parquet and Phase A selection where used | Prscrbr_Type_Src, NPI and overall measures | Roll up records and claims by source; claims share uses all published claims. | Claim-Specialty accounts for 24,115,002 rows and 92.36% of claims. | Coverage table | [CSV](reports/eda/phase_b_specialty_sources.csv) | Complete | Track taxonomy shifts if integrating new years.. |
| B6 | How consistent are state and specialty assignments per NPI? | Check whether group counts can overlap in observed data. | 2023 cleaned Parquet and Phase A selection where used | NPI, state and specialty | Group by NPI; then count NPIs by the pair of distinct category counts. | Each of 1,104,162 NPIs has one observed state and one specialty category. | Coverage table | [CSV](reports/eda/phase_b_npi_coverage.csv) | Complete | Recheck when dataset scope changes. |
| B7 | What is typical provider workload and how wide is its distribution? | Identify skew and useful descriptive segmentation inputs. | 2023 cleaned Parquet and Phase A selection where used | NPI and claims, with cost/fills/pair counts for parallel measures | Aggregate per NPI before taking mean, median, quantiles and logarithmic bins. | Mean 1,262.10, median 219, P25 55, P75 1,115, P90 3,672 and P99 12,737.39 claims/NPI. | Distribution chart and percentiles | [CSV](reports/eda/phase_b_volume_summary.csv) | Complete | Consider scale transforms for segmentation. |
| B8 | How concentrated are national claims? | Quantify dependence on the highest-volume observed NPIs. | 2023 cleaned Parquet and Phase A selection where used | NPI and claims | Order providers once. At p%, take ceil(pN/100) and divide cumulative claims by all provider claims. | Top 1% 16.20%, 5% 42.88%, 10% 61.60%, 20% 81.23%. | Cumulative curve | [CSV](reports/eda/phase_b_concentration.csv) | Complete | Explore future descriptive bands. |
| B9 | Where do four selected drugs concentrate? | Compare product-specific geography. | 2023 cleaned Parquet and Phase A selection where used | Both names, state, NPI and overall measures | Select pairs without multiplying rows, group by both names and state, partition shares by pair. | Lead states for Atorvastatin Calcium, Eliquis, Ozempic and Jardiance are CA, FL, TX and CA respectively. | Selected-drug plots and map | [CSV](reports/eda/phase_b_drug_states.csv) | Complete | Compare different provider footprints. |
| B10 | Which specialties lead for selected drugs? | Distinguish product mix from overall specialty size. | 2023 cleaned Parquet and Phase A selection where used | Both names, specialty, NPI and overall measures | Reuse the pair-filtered view and roll up by specialty. Partition ranks and shares by pair. | Family Practice leads claims for three pairs. Internal Medicine leads Eliquis claims; Cardiology leads its dollars. | Selected-drug bars | [CSV](reports/eda/phase_b_drug_specialties.csv) | Complete | Define candidate groups for further study. |
| C1 | Which published pairs are verifiably in either class? | Build an auditable classification reference. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Brnd_Name, Gnrc_Name and mapping evidence fields | Screen candidate strings, use independently reviewed references, then join by exact name pair. | 40 verified pairs, 20 per class, no unresolved entries in the screened review and no overlap. | Mapping table | [CSV](reports/eda/phase_c_mapping_review.csv) | Complete | Version new classes and re-review future labels. |
| C2 | How do mapped classes compare in claims, cost and observed reach? | Contrast utilization and expenditure intensity. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Class mapping, NPI, claims, fills, cost | Use class sums and weighted unit ratios. Count NPIs within each class. | Statins 119,689,342 claims, $2.06B, 369,656 NPIs, $17.23/claim, $6.89/fill. DPP-4 5,654,034, $5.21B, 113,760, $921.63/claim, $528.81/fill. | Class activity chart | [CSV](reports/eda/phase_c_class_totals.csv) | Complete | Separate measures of reach and spending. |
| C3 | Which target ingredients and sets contribute most? | Understand the composition of each verified class. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Target ingredient, canonical set, class, claims and expenditure | Group by target or canonical set; use full mapped class totals as denominator. | Atorvastatin contributes 56.53% of statin claims. Sitagliptin contributes 74.87% of DPP-4 claims. | Grouped ingredient bars | [CSV](reports/eda/phase_c_class_ingredient_totals.csv) | Complete | Prioritize ingredients for detailed review. |
| C4 | How big is combination activity? | Distinguish one-ingredient and fixed combination contributions. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Class, product_type, claims, cost and fills | Aggregate by class and product type. Divide by respective class total. | 105,316 statin combination claims (0.09%) and 948,591 DPP-4 combination claims (16.78%). | Product mix donut | [CSV](reports/eda/phase_c_class_product_types.csv) | Complete | Study formulation mix. |
| C5 | Where and by whom are mapped drugs prescribed? | Locate variation in class mix across provider groups. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Class, state, specialty, NPI and overall measures | Run class/state and class/specialty rollups. Keep provider geography and within-class denominators. | CA leads both classes. Family Practice leads statin claims and Internal Medicine leads DPP-4 claims. | Class location and specialty bars | [CSV](reports/eda/phase_c_class_states.csv) | Complete | Compare cohort footprints and explain scope. |
| C6 | Do mapped pair aggregates reconcile with Phase A? | Verify the classification join preserves source activity. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Two names, record count, claims, fills and cost | Group matched rows by pair and merge to Phase A one-to-one, comparing additive metrics. | All 40 pairs reconcile within the specified tolerance. | Verified pair table | [CSV](reports/eda/phase_c_class_pairs.csv) | Complete | Build a regression check for future mapping revisions.. |
| C7 | How often are age-specific values reported or suppressed? | Measure the size and type of reporting gaps. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Each age value, its flag and status | Count values and literal flags independently for each field; include reported zero. | 54.95% row coverage for claims, fills, days and cost. 11.55% for beneficiaries. | Reporting and flag charts | [CSV](reports/eda/phase_c_age_national.csv) | Complete | Assess bias risk before subgroup comparisons. |
| C8 | What share is age 65+ among reporting rows? | Build a like-for-like numerator and denominator. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Age and corresponding overall claims, fills, days and expenditure | Sum reported age activity and matching overall activity. Divide their sums; also compare matched and complete overall volume. | Claims 759,628,180 / 924,226,043 = 82.19% matched share; 66.32% of all published claims lie under the mask. | Coverage chart and table | [CSV](reports/eda/phase_c_age_national.csv) | Complete | Compare coverage with the matched share. |
| C9 | Does age reporting vary by drug and specialty? | Check whether subgroup age comparisons face different masks. | 2023 cleaned Parquet and verified mapping or selected pairs where used | Selected pair or specialty and the metric-specific age fields | Repeat the metric-specific macro by group and compare within each scope. | Eliquis 58.40% claims row coverage and 93.36% matched share; Ozempic 53.81% and 72.65%. | Drug age figure and specialty CSV | [CSV](reports/eda/phase_c_age_drugs.csv) | Complete | Investigate coverage differences before interpreting apparent age mix. |

<a id="chapter-16"></a>

## Chapter 16 — Understanding our technology stack

**Python** orchestrates files, queries, validation, charts and the interface. Functions package work into named steps. Modules expose reusable functions and constants. Lists preserve order for columns and ranks. Dictionaries associate metrics with configuration. Loops build repetitive SQL. Exceptions stop unsafe publication. Context managers close temporary resources. `Path(__file__).resolve().parents[1]` locates data independently of the script's invocation path in most modules. A `__main__` guard runs the entry function only when invoked as a program. The inspection and cleaning modules instead run top-level steps. Trace concrete examples in [Chapter 20](#chapter-20).

| SQL feature | Example from the project | What it does |
|---|---|---|
| SELECT and WHERE | `SELECT claims FROM providers ORDER BY claims DESC, npi LIMIT ?` and `FROM providers WHERE claims > 0` | Project columns, restrict rows before grouping, then order for display or top-k. |
| GROUP BY | `GROUP BY Brnd_Name, Gnrc_Name` | Form one aggregate row per name pair. |
| HAVING | `HAVING count(*) > 1` | Restrict groups after computing their sizes. |
| JOIN and SEMI JOIN | `JOIN verified_mapping m USING (Brnd_Name, Gnrc_Name)` | Enrich matching rows. A SEMI JOIN keeps eligible left rows without copying right attributes or multiplying left rows. |
| COUNT and DISTINCT | `COUNT(*)`, `COUNT(age_value)`, `COUNT(DISTINCT npi)` | Count rows, present values or unique present IDs respectively. |
| SUM, FSUM and AVG | `SUM(claims)`, `FSUM(expenditure)`, `AVG(claims) AS mean_claims` | Add, compensate floating summation or calculate a mean. |
| CASE, COALESCE and NULLIF | `CASE WHEN additive THEN age_value END`, `COALESCE(Prscrbr_Type, 'Unknown')`, `NULLIF(claims, 0)` | Branch per row, give a dimension a fallback label and guard a denominator. |
| CTE | `WITH grouped AS (...)` in rollups | Name an intermediate query. |
| Window and rank | `ROW_NUMBER() OVER (ORDER BY claims DESC, npi)` | Rank rows without collapsing them. PARTITION BY scopes a window to each pair or class. |
| Aggregate FILTER | `COUNT(*) FILTER (WHERE n > 1)` | Apply a condition to one aggregate without changing the group. |
| Quantile | `QUANTILE_CONT(claims, 0.90)` | Calculate an interpolated percentile across NPI aggregates. |

**DuckDB** embeds analytical SQL in the Python process. Temporary views name a query and temporary tables materialize intermediate results, both connection-scoped. Persistent connections can store objects on disk. The local database is used by early scripts, while EDA uses fresh in-memory connections with temporary spill directories. A connection can operate on CSV or Parquet without an import into permanent tables. Columnar vectorized execution processes batches. Threads can parallelize scans and aggregation. EDA uses four threads and a 4 GB memory limit, the audit uses four threads and 2 GB, and the separate dashboard Parquet test uses two threads and 1 GB. Temporary disk spill can increase disk demand. The memory setting applies to DuckDB-managed structures and is not a process-wide cap. [EDA runner](src/eda_phase_a.py) · [Audit runner](src/audit_data.py) · [DuckDB documentation](https://duckdb.org/docs/stable/)

| Alternative | Fit for this project |
|---|---|
| Pandas | DataFrames are practical for ranked CSVs, filtering, joins and plots. Loading raw text rows into a single frame would consume memory for millions of repeated strings and intermediate objects. |
| SQLite or MySQL | Useful for transactional state and indexed records. The current workload is large analytical scans of files and needs no transactional application service. |
| PostgreSQL | Can serve concurrent persistent workloads, at the cost of installation, administration and ingestion for this use case. |
| Distributed engine | Useful when one machine is insufficient. Setup and scheduling would add complexity at this scale. |

**CSV and Parquet.** CSV stores rows as text with no embedded numeric type guarantee. Parquet stores typed columns in row groups and compresses repeated values with Zstandard in this project. Column pruning avoids reading unrelated columns. Predicate pushdown may skip row groups via statistics when filters permit it. This improves scan economics while CSV remains useful for handoff of small outputs. [Parquet documentation](https://parquet.apache.org/docs/)

**Matplotlib, Plotly and Streamlit.** The EDA runners use Matplotlib's Agg backend to save reproducible static PNGs. Plotly renders interactive charts, hovers and a map. Streamlit reruns the Python page on widget changes. Widget values persist in session state, and the page radio controls routing. `st.cache_data` caches small parsing results by path and file modification time. CSS adds shared styling and TOML sets the theme and local assets. A Python-only app avoids the separate API, front-end build and deployment steps of React/FastAPI for this milestone. [Dashboard configuration](.streamlit/config.toml) · [Application](dashboard/app.py) · [Streamlit caching](https://docs.streamlit.io/develop/concepts/architecture/caching)

<a id="chapter-17"></a>

## Chapter 17 — Important mathematical formulas

Let (i) index published rows in the current scope, (g) index a group, (N) count observed NPIs, (C) denote claims, (F) standardized fills, (D) days and (E) drug expenditure. A subscript (65) marks the older age value. Examples are illustrative.

| Measure | Formula and example | Implemented SQL or expression | Meaning and common mistake |
|---|---|---|---|
| Total claims | Σ Cᵢ; 12 + 18 = 30 | `SUM(Tot_Clms)` | Dispensing activity including refills. |
| Total expenditure | Σ Eᵢ; $80 + $120 = $200 | `FSUM(Tot_Drug_Cst)` | Published drug cost; avoid interpreting it as revenue. |
| Fills and days | Σ Fᵢ or Σ Dᵢ; 1.5 + 2 = 3.5 fills | `FSUM(Tot_30day_Fills)`, `SUM(Tot_Day_Suply)` | Different units; use CMS fills as published. |
| Distinct providers | Size of set of NPIᵢ; A,A,B → 2 | `COUNT(DISTINCT Prscrbr_NPI)` | Count once within scope; group counts may overlap. |
| Expenditure per claim | Σ Eᵢ / Σ Cᵢ; $200 / 30 = $6.67 | `expenditure / NULLIF(claims, 0)` | Weighted dollars per claim. |
| Expenditure per fill | Σ Eᵢ / Σ Fᵢ; $200 / 40 = $5 | `expenditure / NULLIF(fills, 0)` | Unit is standardized fill, which can be fractional. |
| Claims per NPI | Cg / Ng; 30 / 2 = 15 | `claims / NULLIF(npis, 0)` | Average across observed group NPIs. |
| Expenditure per NPI | Eg / Ng; $200 / 2 = $100 | `expenditure / NULLIF(npis, 0)` | Drug costs normalized by observed group size. |
| Drug expenditure share | Ep / Σ E; $50 / $200 = 25% | `expenditure / NULLIF(FSUM(expenditure) OVER (), 0)` | Full Phase A pair population denominator. |
| State and specialty claims share | Cg / Σ C; 18 / 30 = 60% | `claims / NULLIF(SUM(claims) OVER ({partition}), 0)` | Overall denominator or same drug nationally. Include non-map categories in scope totals. |
| Therapeutic ingredient share | Cingredient / Cclass; 60 / 80 = 75% | Same window ratio with `PARTITION BY therapeutic_class` | Assign each combination once. Expenditure share substitutes E. |
| Row coverage | Present age rows / all rows; 3 / 5 = 60% | `totals.reported_records / NULLIF(totals.published_records, 0)` | Presence includes zero. Coverage differs from volume share. |
| Matched age share | Σ ageᵢ / Σ overallᵢ over rows where age exists; 8 / 10 = 80% | `totals.reported_65plus / NULLIF(totals.matched_overall, 0)` | Numerator and denominator use the same rows. |
| Overall volume coverage | Overall units under age mask / all overall units; 10 / 20 = 50% | `totals.matched_overall / NULLIF(totals.all_overall, 0)` | Quantifies how much published volume is represented by the mask. |
| Top-p cutoff | k = ceil(pN / 100); 20% of 11 → 3 NPIs | `(pct * n + 99) // 100` | Round up for integer requests; report actual included share k/N. |
| Cumulative claims share | Sum of top k claims / total claims; 80,15,5 → top two 95% | `COALESCE(cumulative_claims, 0) / NULLIF(c.claims, 0)` | Rank high to low with deterministic ties; read as concentration. |
| Mean | Σ x / N; (10 + 20 + 90) / 3 = 40 | `AVG(claims)` | Here x is one NPI's already-aggregated claims. |
| Median and percentile | Sorted midpoint or requested quantile; median of 10,20,90 is 20; P90 is 76 | `MEDIAN(claims)`, `QUANTILE_CONT(claims, 0.90)` | Quantiles locate a cutoff, rather than computing the mean of a top group. |
| Log volume bins | floor(log10 C); 990 → bin 2 | `FLOOR(LOG10(claims))::INTEGER` | Group positive provider totals by powers of ten. |
| Map claim coverage | Mapped claims / all chosen-scope claims; 29 / 30 ≈ 96.7% | `mapped.claims.sum() / states.claims.sum()` in Python | Boundaries displayed are fewer than the source categories. |

The weighted ratio equals the mean of row ratios weighted by each denominator. For example, (10 × $10 + 90 × $2) / 100 = $2.80. An unweighted average gives $6 because both rows have equal weight. Use ratios of sums for group-level unit spending. [Phase A SQL](src/sql/eda_phase_a.sql) · [Phase B SQL](src/sql/eda_phase_b.sql) · [Phase C SQL](src/sql/eda_phase_c.sql) · [Dashboard view](dashboard/views.py)

<a id="chapter-18"></a>

## Chapter 18 — Complete project architecture

The engineering layer preserves and validates the source. The analytics layer computes reusable aggregates in DuckDB. The presentation layer builds the local Streamlit app from those aggregates. Phase A establishes a comparable national baseline. Phase B consumes its selected pairs and baseline. Phase C uses Phase A pair totals, the audit and its verified lookup. Streamlit uses the generated CSVs and reports and measures file sizes. Normal navigation does not scan or query Parquet.

```mermaid
flowchart LR
  subgraph Engineering
    CSV[CMS raw CSV] --> Inspection[Inspection and raw profiling]
    CSV --> Clean[Guarded cleaning]
    Clean --> P[ZSTD Parquet]
    CSV --> Audit[Raw vs normalized clean audit]
    P --> Audit
  end
  subgraph Analytics
    P --> A[Phase A drug totals]
    P --> B[Phase B provider and geography]
    P --> C[Phase C age and class]
    Audit --> A
    Audit --> C
    A --> B
    A --> C
    R[Verified mapping] --> C
  end
  A --> O[CSV results and reports]
  B --> O
  C --> O
  O --> UI[Streamlit and Plotly]
```

```mermaid
sequenceDiagram
    participant User
    participant Streamlit
    participant Cache
    participant Exports
    User->>Streamlit: Select page or change widget
    Streamlit->>Cache: Request aggregate by path and mtime
    opt Cache miss
        Cache->>Exports: Parse compact CSV
        Exports-->>Cache: Aggregated frame
    end
    Cache-->>Streamlit: Frame
    Streamlit-->>User: Updated cards, charts, tables or CSV
```

[Implementation report](reports/dashboard_implementation_report.md) · [Code entry point](dashboard/app.py)

<a id="chapter-19"></a>

## Chapter 19 — Complete directory and file-by-file explanation

The tree and inventories below describe meaningful files present at inspection. The installed dependency folders and `__pycache__` are local tooling artifacts. A virtual environment, if created, isolates packages. Git internals are outside this inventory. Deleting generated outputs breaks dependent dashboard pages or reproducibility checks until regeneration. Deleting the raw file removes the local rebuild source. Retain the manually curated mapping independently of generated mapping-review tables.

```text
RXLytics/
├── .gitignore
├── .streamlit/
│   └── config.toml
├── dashboard/
│   ├── README.md
│   ├── app.py
│   ├── data.py
│   ├── static/
│   │   └── usa_110m.json
│   ├── styles.css
│   ├── ui.py
│   ├── validate.py
│   └── views.py
├── data/
│   ├── processed/
│   │   └── provider_drug_2023_clean.parquet
│   └── raw/
│       └── provider_drug/
│           └── MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv
├── database/
│   └── rxlitics.db
├── reports/
│   ├── dashboard_implementation_report.md
│   ├── dashboard_validation_report.md
│   ├── data_quality_report.csv
│   ├── eda/
│   │   ├── drug_mapping_methodology.md
│   │   ├── drug_metrics.csv
│   │   ├── overall_kpis.csv
│   │   ├── overall_kpis.png
│   │   ├── phase_a_insights.md
│   │   ├── phase_a_validation.md
│   │   ├── phase_b_concentration.csv
│   │   ├── phase_b_drug_specialties.csv
│   │   ├── phase_b_drug_states.csv
│   │   ├── phase_b_geography_codes.csv
│   │   ├── phase_b_insights.md
│   │   ├── phase_b_npi_coverage.csv
│   │   ├── phase_b_ranked_groups.png
│   │   ├── phase_b_selected_drugs.png
│   │   ├── phase_b_specialties.csv
│   │   ├── phase_b_specialty_sources.csv
│   │   ├── phase_b_states.csv
│   │   ├── phase_b_validation.md
│   │   ├── phase_b_volume_bins.csv
│   │   ├── phase_b_volume_concentration.png
│   │   ├── phase_b_volume_summary.csv
│   │   ├── phase_c_age_coverage.png
│   │   ├── phase_c_age_drugs.csv
│   │   ├── phase_c_age_national.csv
│   │   ├── phase_c_age_selected_drugs.png
│   │   ├── phase_c_age_specialties.csv
│   │   ├── phase_c_class_activity.png
│   │   ├── phase_c_class_ingredient_sets.csv
│   │   ├── phase_c_class_ingredient_totals.csv
│   │   ├── phase_c_class_ingredients.csv
│   │   ├── phase_c_class_pairs.csv
│   │   ├── phase_c_class_product_types.csv
│   │   ├── phase_c_class_specialties.csv
│   │   ├── phase_c_class_states.csv
│   │   ├── phase_c_class_totals.csv
│   │   ├── phase_c_insights.md
│   │   ├── phase_c_mapping_review.csv
│   │   ├── phase_c_mapping_unresolved.csv
│   │   ├── phase_c_validation.md
│   │   ├── ranking_comparison.csv
│   │   ├── therapeutic_class_mapping_v1.csv
│   │   ├── top_claims.csv
│   │   ├── top_claims.png
│   │   ├── top_cost_per_claim.csv
│   │   ├── top_cost_per_claim.png
│   │   ├── top_cost_per_fill.csv
│   │   ├── top_cost_per_fill.png
│   │   ├── top_expenditure.csv
│   │   └── top_expenditure.png
│   ├── eda_plan.md
│   ├── provider_drug_2023_audit.json
│   ├── provider_drug_2023_cleaning_report.md
│   └── rxlytics_project_story.md
├── requirements-dashboard.txt
└── src/
    ├── audit_data.py
    ├── clean_data.py
    ├── eda_phase_a.py
    ├── eda_phase_b.py
    ├── eda_phase_c.py
    ├── inspect_data.py
    ├── investigate_missing.py
    ├── sql/
    │   ├── eda_phase_a.sql
    │   ├── eda_phase_b.sql
    │   └── eda_phase_c.sql
    ├── validate_cleaned.py
    └── validate_data.py
```

| Path and file type | Origin, role and dependencies |
|---|---|
| [`.gitignore`](.gitignore) | Manual Git configuration; excludes local dependencies, venv and bytecode from version tracking. Editing it affects Git visibility. |
| [`.streamlit/config.toml`](.streamlit/config.toml) | Manual Streamlit configuration; supplies theme, local static serving, headless mode and telemetry settings. |
| [`dashboard/README.md`](dashboard/README.md) | Manual Windows setup, command, demonstration and validation instructions for dashboard users. |
| [`dashboard/app.py`](dashboard/app.py) | Manual Streamlit entry point; dispatches selected view, loading CSS and showing data access failures. |
| [`dashboard/data.py`](dashboard/data.py) | Manual dashboard loader, path/cache setup, ranking and class pair join; consumed by views and tests. |
| [`dashboard/static/usa_110m.json`](dashboard/static/usa_110m.json) | Downloaded Plotly US boundary asset, served locally for the choropleth; needed for offline geography rendering. |
| [`dashboard/styles.css`](dashboard/styles.css) | Manual local stylesheet loaded by the application; changes visual presentation. |
| [`dashboard/ui.py`](dashboard/ui.py) | Manual formatting, tables, downloads and shared Plotly render helpers; consumed by views. |
| [`dashboard/validate.py`](dashboard/validate.py) | Manual dashboard test CLI; reads generated exports and Parquet, runs reconciliation and AppTest. |
| [`dashboard/views.py`](dashboard/views.py) | Manual six page definitions; reads aggregate exports through data.py and renders using ui.py. |
| [`data/processed/provider_drug_2023_clean.parquet`](data/processed/provider_drug_2023_clean.parquet) | Generated typed ZSTD file from clean_data.py; validate before use by EDA, audit and standalone Parquet checks. |
| [`data/raw/provider_drug/MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv`](data/raw/provider_drug/MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv) | Downloaded CMS source; input to inspection, cleaning, quality and audit. Replace only as a deliberate release change. |
| [`database/rxlitics.db`](database/rxlitics.db) | Local persistent DuckDB file opened by early inspection and cleaning. EDA tracks its metadata; dashboard does not query it. |
| [`reports/dashboard_implementation_report.md`](reports/dashboard_implementation_report.md) | Manual architecture, completed features and limitations record. |
| [`reports/dashboard_validation_report.md`](reports/dashboard_validation_report.md) | Manual QA record of reconciliations, browser tests and source preservation. |
| [`reports/data_quality_report.csv`](reports/data_quality_report.csv) | Generated raw-column quality and missingness row; consumed by quality view and Parquet QA. |
| [`reports/eda/drug_mapping_methodology.md`](reports/eda/drug_mapping_methodology.md) | Manual Phase C evidence, candidate workflow and exact-match mapping instructions; exposed by the quality view. |
| [`reports/eda/drug_metrics.csv`](reports/eda/drug_metrics.csv) | Generated Phase A pair totals and ranks; consumed by Phases B/C, Drug Intelligence and tests. |
| [`reports/eda/overall_kpis.csv`](reports/eda/overall_kpis.csv) | Generated Phase A national figures; inputs to Phase B and dashboard KPIs and tests. |
| [`reports/eda/overall_kpis.png`](reports/eda/overall_kpis.png) | Generated Phase A national KPI figure. |
| [`reports/eda/phase_a_insights.md`](reports/eda/phase_a_insights.md) | Manual interpretation of Phase A ranks and national scope. |
| [`reports/eda/phase_a_validation.md`](reports/eda/phase_a_validation.md) | Generated Phase A reconciliation and ranking checks; inspected by dashboard users. |
| [`reports/eda/phase_b_concentration.csv`](reports/eda/phase_b_concentration.csv) | Generated cumulative cutoff points; consumed by Overview and Prescriber Intelligence. |
| [`reports/eda/phase_b_drug_specialties.csv`](reports/eda/phase_b_drug_specialties.csv) | Generated four selected drug-pair specialty rollups; consumed by Prescriber Intelligence. |
| [`reports/eda/phase_b_drug_states.csv`](reports/eda/phase_b_drug_states.csv) | Generated four selected drug-pair state rollups; consumed by Geography. |
| [`reports/eda/phase_b_geography_codes.csv`](reports/eda/phase_b_geography_codes.csv) | Generated abbreviation/FIPS consistency and coverage inventory; controls dashboard map scope. |
| [`reports/eda/phase_b_insights.md`](reports/eda/phase_b_insights.md) | Manual interpretation of Phase B geography, specialty and concentration. |
| [`reports/eda/phase_b_npi_coverage.csv`](reports/eda/phase_b_npi_coverage.csv) | Generated distribution of NPI state/specialty category counts. |
| [`reports/eda/phase_b_ranked_groups.png`](reports/eda/phase_b_ranked_groups.png) | Generated Phase B leading state/DC and specialty bar panels. |
| [`reports/eda/phase_b_selected_drugs.png`](reports/eda/phase_b_selected_drugs.png) | Generated Phase B selected-drug state and specialty figure. |
| [`reports/eda/phase_b_specialties.csv`](reports/eda/phase_b_specialties.csv) | Generated specialty totals and ratios; consumed by Prescriber Intelligence and QA. |
| [`reports/eda/phase_b_specialty_sources.csv`](reports/eda/phase_b_specialty_sources.csv) | Generated group totals by CMS specialty assignment source. |
| [`reports/eda/phase_b_states.csv`](reports/eda/phase_b_states.csv) | Generated all provider-location totals and ratios; consumed by map, location table and QA. |
| [`reports/eda/phase_b_validation.md`](reports/eda/phase_b_validation.md) | Generated Phase B scope, specialty, geography and concentration checks; inspected by dashboard users. |
| [`reports/eda/phase_b_volume_bins.csv`](reports/eda/phase_b_volume_bins.csv) | Generated logarithmic provider volume bin counts; used for dashboard distribution. |
| [`reports/eda/phase_b_volume_concentration.png`](reports/eda/phase_b_volume_concentration.png) | Generated Phase B volume bins and cumulative concentration figure. |
| [`reports/eda/phase_b_volume_summary.csv`](reports/eda/phase_b_volume_summary.csv) | Generated NPI totals, central tendency and percentiles; used for dashboard cards. |
| [`reports/eda/phase_c_age_coverage.png`](reports/eda/phase_c_age_coverage.png) | Generated Phase C national age reporting coverage figure. |
| [`reports/eda/phase_c_age_drugs.csv`](reports/eda/phase_c_age_drugs.csv) | Generated four-pair age reporting and matched measures. |
| [`reports/eda/phase_c_age_national.csv`](reports/eda/phase_c_age_national.csv) | Generated metric-specific age coverage, flags and matched sums; consumed by Overview, quality and QA. |
| [`reports/eda/phase_c_age_selected_drugs.png`](reports/eda/phase_c_age_selected_drugs.png) | Generated Phase C four-drug age reporting figure. |
| [`reports/eda/phase_c_age_specialties.csv`](reports/eda/phase_c_age_specialties.csv) | Generated specialty-level age reporting and matched measures. |
| [`reports/eda/phase_c_class_activity.png`](reports/eda/phase_c_class_activity.png) | Generated Phase C class size and weighted unit-cost figure. |
| [`reports/eda/phase_c_class_ingredient_sets.csv`](reports/eda/phase_c_class_ingredient_sets.csv) | Generated class, product type and canonical full ingredient-set aggregates. |
| [`reports/eda/phase_c_class_ingredient_totals.csv`](reports/eda/phase_c_class_ingredient_totals.csv) | Generated class-and-target ingredient shares across product types; consumed by class view and QA. |
| [`reports/eda/phase_c_class_ingredients.csv`](reports/eda/phase_c_class_ingredients.csv) | Generated class/product type/target ingredient aggregates, with shares of the class. |
| [`reports/eda/phase_c_class_pairs.csv`](reports/eda/phase_c_class_pairs.csv) | Generated metrics for verified source pairs; used in the dashboard's one-to-one join and QA. |
| [`reports/eda/phase_c_class_product_types.csv`](reports/eda/phase_c_class_product_types.csv) | Generated class single/combination totals; consumed by class view and QA. |
| [`reports/eda/phase_c_class_specialties.csv`](reports/eda/phase_c_class_specialties.csv) | Generated class/specialty totals; consumed by class view. |
| [`reports/eda/phase_c_class_states.csv`](reports/eda/phase_c_class_states.csv) | Generated class/provider-location totals; consumed by class view. |
| [`reports/eda/phase_c_class_totals.csv`](reports/eda/phase_c_class_totals.csv) | Generated verified class headline measures; consumed by Overview, class view and QA. |
| [`reports/eda/phase_c_insights.md`](reports/eda/phase_c_insights.md) | Manual interpretation of Phase C mappings, age and class findings. |
| [`reports/eda/phase_c_mapping_review.csv`](reports/eda/phase_c_mapping_review.csv) | Generated candidate audit with evidence and status; displayed in Data Quality. |
| [`reports/eda/phase_c_mapping_unresolved.csv`](reports/eda/phase_c_mapping_unresolved.csv) | Generated manual-review queue; currently header-only. A future unresolved candidate requires evidence review. |
| [`reports/eda/phase_c_validation.md`](reports/eda/phase_c_validation.md) | Generated Phase C mapping and age reconciliation checks; inspected by dashboard users. |
| [`reports/eda/ranking_comparison.csv`](reports/eda/ranking_comparison.csv) | Generated Phase A overlap and top-list contribution; consumed by Overview. |
| [`reports/eda/therapeutic_class_mapping_v1.csv`](reports/eda/therapeutic_class_mapping_v1.csv) | Curated 40-pair verified reference with sources and versions; preserve it when regenerating Phase C, and use versioned changes for reclassification. |
| [`reports/eda/top_claims.csv`](reports/eda/top_claims.csv) | Generated Phase A top 15 pairs by claims; consumed by Overview and QA. |
| [`reports/eda/top_claims.png`](reports/eda/top_claims.png) | Generated Phase A top-volume bar figure. |
| [`reports/eda/top_cost_per_claim.csv`](reports/eda/top_cost_per_claim.csv) | Generated Phase A eligible cost-per-claim top 15; used for validation and interpretation. |
| [`reports/eda/top_cost_per_claim.png`](reports/eda/top_cost_per_claim.png) | Generated Phase A eligible cost-per-claim figure. |
| [`reports/eda/top_cost_per_fill.csv`](reports/eda/top_cost_per_fill.csv) | Generated Phase A eligible cost-per-fill top 15; used for validation and interpretation. |
| [`reports/eda/top_cost_per_fill.png`](reports/eda/top_cost_per_fill.png) | Generated Phase A eligible cost-per-fill figure. |
| [`reports/eda/top_expenditure.csv`](reports/eda/top_expenditure.csv) | Generated Phase A top 15 pairs by dollars; consumed by Overview and QA. |
| [`reports/eda/top_expenditure.png`](reports/eda/top_expenditure.png) | Generated Phase A top-cost bar figure. |
| [`reports/eda_plan.md`](reports/eda_plan.md) | Manual EDA roadmap and analytical rationale; use alongside actual phase sources. |
| [`reports/provider_drug_2023_audit.json`](reports/provider_drug_2023_audit.json) | Generated detailed normalization and raw/clean audit; consumed by A and C and documented in the cleaning report. |
| [`reports/provider_drug_2023_cleaning_report.md`](reports/provider_drug_2023_cleaning_report.md) | Manual summary of cleaner, flags, audit and limitations; surfaced by dashboard quality. |
| [`reports/rxlytics_project_story.md`](reports/rxlytics_project_story.md) | Manual narrative of the earlier engineering milestone; useful background and historical context. |
| [`requirements-dashboard.txt`](requirements-dashboard.txt) | Manual pinned Streamlit, Plotly, Pandas and DuckDB requirements used at environment setup. |
| [`src/audit_data.py`](src/audit_data.py) | Manual detailed normalization, integrity and availability validation; reads raw and Parquet and regenerates audit JSON. |
| [`src/clean_data.py`](src/clean_data.py) | Manual transformation; reads raw CSV, opens database and stages then publishes compressed typed Parquet. |
| [`src/eda_phase_a.py`](src/eda_phase_a.py) | Manual EDA runner; Parquet, audit and Phase A SQL in, Phase A validation, CSVs and PNGs out. |
| [`src/eda_phase_b.py`](src/eda_phase_b.py) | Manual EDA runner; Parquet, Phase A CSVs and Phase B SQL in, provider, geography and specialty artifacts out. |
| [`src/eda_phase_c.py`](src/eda_phase_c.py) | Manual EDA runner; Parquet, audit, Phase A CSV, mapping and Phase C SQL in, age, class and mapping review artifacts out. |
| [`src/inspect_data.py`](src/inspect_data.py) | Manual first inspection; reads raw CSV, opens local database and prints size, schema, sample and record count. |
| [`src/investigate_missing.py`](src/investigate_missing.py) | Manual raw flag and provider missingness investigation; prints aggregate counts and bounded examples. |
| [`src/sql/eda_phase_a.sql`](src/sql/eda_phase_a.sql) | Manual SQL building independent baseline, drug pairs and metrics for Phase A runner. |
| [`src/sql/eda_phase_b.sql`](src/sql/eda_phase_b.sql) | Manual SQL building geography, provider activity, ranks and concentration for Phase B runner. |
| [`src/sql/eda_phase_c.sql`](src/sql/eda_phase_c.sql) | Manual SQL macros for age availability and class measures used by the Phase C runner. |
| [`src/validate_cleaned.py`](src/validate_cleaned.py) | Manual console validation of Parquet schema, rows, NULLs, ranges and flags, optionally comparing raw row count. |
| [`src/validate_data.py`](src/validate_data.py) | Manual raw data profile; scans raw CSV and regenerates data_quality_report.csv. |

<a id="chapter-20"></a>

## Chapter 20 — Function-by-function code walkthrough

The inventory includes named module-level functions and nested helpers. Function signatures identify parameters and defaults. The links point to the definition line. Functions returning data feed later computations, while render, file-writing and assertion functions use side effects. Variables such as `con` carry a DuckDB connection and `tables` maps output names to compact frames. Exceptions in validation prevent a new publication stage. An earlier successful output may remain on disk.

```python
def close(a, b, tolerance=TOLERANCE):
    return isclose(a, b, rel_tol=0, abs_tol=tolerance)
```

Phase A's helper uses an absolute error budget. This matters when comparing sums built in different aggregation orders. [Source](src/eda_phase_a.py#L40)

```python
return _read_csv(path, path.stat().st_mtime_ns)
```

The loader passes modification time into the cached function so replacing an export normally invalidates the cache. The surrounding `try` converts I/O and parse failures into `DataUnavailable`. [Source](dashboard/data.py#L28)

**Top-level scripts.** `inspect_data.py` prints metadata, the schema, a bounded sample and the count. `validate_data.py` loops over source fields and emits a one-row quality CSV. `investigate_missing.py` prints flag distributions and bounded examples. `clean_data.py` builds the expression list and staged copy in [Chapter 8](#chapter-8). `validate_cleaned.py` prints Parquet counts, schema, NULL counts, numeric ranges and flag summaries. `dashboard/app.py` configures the page, builds the sidebar and dispatches the chosen view, surfacing missing-data errors. These files contain executable module code without named functions.

**Runner lifecycle.** The audit scans raw and clean, compares normalized values and writes JSON. Phase A runs baseline and drug SQL then validates before CSV and plot export. Phase B uses Phase A CSVs, its own provider grouping, coverage and independent top-k checks. Phase C validates age masks against the audit and class joins against Phase A. The dashboard validation CLI uses argument parsing to select app tests and/or an independent Parquet check. See the inventory for per-function inputs, outputs and callers.

| Signature and exact file location | Called from | Inputs, behavior and output |
|---|---|---|
| [`_read_csv(path, modified)`](dashboard/data.py#L24) | `csv` | Caches and returns a small parsed frame. The modified argument participates in the cache key and blanks are parsed as missing. |
| [`csv(name, folder=EDA)`](dashboard/data.py#L28) | `baseline`, `verified_pairs` | Resolves the named export within a folder, uses its mtime for loading and raises DataUnavailable on read or parse errors. |
| [`report(name, folder=EDA)`](dashboard/data.py#L36) | Sidebar, views or test entry point | Returns UTF-8 report Markdown and converts file access failure to DataUnavailable. |
| [`baseline()`](dashboard/data.py#L44) | Sidebar, views or test entry point | Returns Phase A national values in a Series indexed by the metric key. |
| [`ranked(frame, metric)`](dashboard/data.py#L48) | Sidebar, views or test entry point | Applies metric-specific claim/fill eligibility when relevant and returns a stable, deterministic measure-ordered frame. |
| [`labeled_drugs(frame)`](dashboard/data.py#L55) | Sidebar, views or test entry point | Returns a copy with a combined display label constructed from both name columns. |
| [`verified_pairs()`](dashboard/data.py#L59) | Sidebar, views or test entry point | Filters verified mapping rows and attaches class, ingredient and product type to Phase C pairs with a one-to-one merge. |
| [`count(value)`](dashboard/ui.py#L20) | `compact` | Returns a comma-grouped whole-number display string. |
| [`money(value)`](dashboard/ui.py#L24) | Sidebar, views or test entry point | Returns a USD display string with cents. |
| [`compact(value)`](dashboard/ui.py#L28) | Sidebar, views or test entry point | Returns a K/M/B display string using a magnitude branch, falling back to count. |
| [`cards(items, secondary=False)`](dashboard/ui.py#L35) | Sidebar, views or test entry point | Escapes labels/values and emits primary or secondary card HTML through Streamlit. |
| [`chart(fig, title, key, *, dark=False, height=325, config=None)`](dashboard/ui.py#L44) | `bars`, `concentration` | Applies shared color, margins, axes and sizing to a Plotly figure, then renders it with optional config and dark panel styling. |
| [`bars(frame, category, metric, title, key, n=10)`](dashboard/ui.py#L63) | `class_comparison` | Ranks and bounds a subset, shortens axis text, preserves hover labels and renders a horizontal chart or empty-state feedback. |
| [`concentration(data, *, dark)`](dashboard/ui.py#L80) | Sidebar, views or test entry point | Renders a cumulative curve plus equal-share reference and top 1/5/10/20% markers from Phase B points. |
| [`class_comparison(frame)`](dashboard/ui.py#L96) | Sidebar, views or test entry point | Places class claim totals and expenditure per claim next to each other using the shared bar renderer. |
| [`table(frame, *, download=None)`](dashboard/ui.py#L104) | Sidebar, views or test entry point | Renders a sortable dataframe and optionally a UTF-8 CSV download of the same frame. |
| [`reconcile()`](dashboard/validate.py#L14) | `module entry point` | Asserts consistency of A/B/C export totals, threshold-based ordering, key uniqueness, class aggregates and age flag arithmetic. |
| [`verify_parquet()`](dashboard/validate.py#L55) | `module entry point` | Reads standard CSV references and independently scans Parquet under two threads and a 1 GB limit to assert national and age counts. |
| [`smoke()`](dashboard/validate.py#L80) | `module entry point` | Runs Streamlit AppTest across six pages and controls, verifies an empty search and simulates an unavailable export. |
| [`overview()`](dashboard/views.py#L18) | Sidebar, views or test entry point | Loads Phase A national and rank exports, Phase B concentration and Phase C class/age outputs, then renders introductory cards and comparisons. |
| [`drugs()`](dashboard/views.py#L65) | Sidebar, views or test entry point | Builds a verified unique display selector, pair KPIs, eligibility-ranked bars/scatter and a filtered Top-N table plus CSV. |
| [`selected_activity(dataset, label)`](dashboard/views.py#L119) | `geography`, `prescribers` | Loads paired Phase B activity, renders a pair selector and returns rows for the chosen label without repeated name columns. |
| [`prescribers()`](dashboard/views.py#L125) | Sidebar, views or test entry point | Combines NPI summary, distribution, concentration and normal/selected specialty activity with a selectable measure. |
| [`geography()`](dashboard/views.py#L160) | Sidebar, views or test entry point | Filters Phase B overall or selected-drug locations, renders the local choropleth and coverage, and displays selected KPIs and complete ranked rows. |
| [`classes()`](dashboard/views.py#L207) | Sidebar, views or test entry point | Shows class KPIs, comparison panels, ingredient and product mixes, state and specialty bars and verified pair download. |
| [`for_class(name)`](dashboard/views.py#L222) | `classes` | Nested helper returning a named CSV subset for the currently selected therapeutic class. |
| [`quality()`](dashboard/views.py#L257) | Sidebar, views or test entry point | Reads file metadata and audit-derived exports, shows age/beneficiary availability and provides phase validation expanders. |
| [`normalized(column)`](src/audit_data.py#L24) | `audit`, `numeric_audit` | Builds the trim/NULL SQL expression from a source column name. |
| [`flag_for(metric)`](src/audit_data.py#L28) | `audit`, `status_for` | Returns the appropriate age suppression SQL field, or a NULL expression for overall metrics. |
| [`status_for(metric)`](src/audit_data.py#L36) | `audit` | Returns the expected status CASE expression for a metric. Phase C imports it to independently compare stored statuses. |
| [`records(con, query)`](src/audit_data.py#L44) | `audit`, `group_summary`, `numeric_audit`, `signature` | Executes a query and maps result column names to row values in a list of dictionaries. |
| [`count(condition)`](src/audit_data.py#L50) | `audit`, `numeric_audit` | Returns a conditional COUNT FILTER SQL fragment. |
| [`numeric_audit(con)`](src/audit_data.py#L54) | `audit` | Builds a scan of raw numeric tokens and returns per-field counts and example bounds for missing, marker, syntax, cast, range and sign issues. |
| [`group_summary(con, source, key)`](src/audit_data.py#L94) | `audit` | Groups the supplied source by a candidate key and returns counts and multiplicities of repeated groups. |
| [`signature(con, source, columns)`](src/audit_data.py#L103) | `audit` | Returns row count and two hash aggregates for the selected typed columns of a relation. |
| [`audit(con)`](src/audit_data.py#L111) | `main` | Reads raw and Parquet into views, builds the expected normalized projection, audits schema, numerics, ranges, age relationships, keys and identifiers, and returns a report dictionary. |
| [`main()`](src/audit_data.py#L219) | `module entry point` | Creates the bounded in-memory connection and temporary spill location, calls audit and writes strict JSON. |
| [`snapshot()`](src/eda_phase_a.py#L36) | `main` | Reads size and last-modification nanoseconds for the tracked raw, Parquet and database files. Returns a path-to-metadata dictionary used by all phases. |
| [`close(a, b, tolerance=TOLERANCE)`](src/eda_phase_a.py#L40) | `add` | Returns whether two numbers are within an absolute tolerance with relative tolerance zero. |
| [`fetch_one(con, sql, params=None)`](src/eda_phase_a.py#L44) | `analyze` | Runs SQL with optional parameters and converts one result row into a dictionary. |
| [`analyze(con)`](src/eda_phase_a.py#L49) | `main` | Reads independent baseline and grouped tables, raises on invalid source rows, generates top lists and comparison frames, and returns baseline, grouped totals and tables. |
| [`validate(baseline, grouped, tables, files_unchanged)`](src/eda_phase_a.py#L93) | `main` | Reads the audit JSON, compares baseline and group totals, checks ratios, rankings and metadata, and returns labeled results. |
| [`add(label, actual, expected, tolerance=0)`](src/eda_phase_a.py#L97) | `validate` | Nested check helper. Compares exact values or applies tolerance and appends a result tuple to the surrounding checklist. |
| [`charts(baseline, tables)`](src/eda_phase_a.py#L147) | `main` | Plots the national KPI summary and top ranking tables using Matplotlib and writes PNGs. |
| [`main()`](src/eda_phase_a.py#L194) | `module entry point` | Loads Phase A SQL over the Parquet, runs analysis and validation, writes Markdown and publishes CSV/PNG files if checks pass. |
| [`rollup(con, scope, dimension, by_drug=False)`](src/eda_phase_b.py#L12) | `analyze` | Takes a scope relation and dimension, optionally partitions by both drug names, then returns group counts, weighted ratios, shares and ranks. |
| [`analyze(con, selected)`](src/eda_phase_b.py#L34) | `main` | Registers selected pairs and uses a semi-join, runs rollups and diagnostics, then returns analytical tables, input quality and independent top-k sums. |
| [`validate(tables, quality, reference, baseline, selected, untouched)`](src/eda_phase_b.py#L91) | `main` | Reconciles phase totals, country-code scope, per-group denominators, selected pairs and concentration against references and metadata. |
| [`check(label, observed, expected, tolerance=0)`](src/eda_phase_b.py#L94) | `reconcile`, `validate` | Nested helper comparing observed and expected values and recording the result, optionally with tolerance. |
| [`reconcile(label, table, expected)`](src/eda_phase_b.py#L98) | `validate` | Nested helper iterating additive totals for a table and invoking the check helper with metric-appropriate tolerance. |
| [`save(fig, name)`](src/eda_phase_b.py#L162) | `plot` | Saves a figure to the EDA output path and closes the Matplotlib figure. |
| [`plot(tables, mapped)`](src/eda_phase_b.py#L169) | `main` | Builds groups, distribution, concentration and selected drug charts using the aggregate tables and mapped state set. |
| [`main()`](src/eda_phase_b.py#L209) | `module entry point` | Reads Phase A reference CSVs, requires four unique selected pairs, applies SQL to Parquet, checks outputs and writes Phase B artifacts. |
| [`age_analysis(con)`](src/eda_phase_c.py#L22) | `main` | Runs metric-specific macros for national, specialty and selected drug scopes, concatenates results and returns three tables of age observability and matched activity. |
| [`class_analysis(con, tables, check)`](src/eda_phase_c.py#L54) | `main` | Builds the candidate review, verifies required mapping evidence and keys, joins eligible pairs to Parquet, populates class outputs, reconciles to Phase A and returns the verified mapping count. |
| [`validate_age(tables, selected, check)`](src/eda_phase_c.py#L136) | `main` | Compares age tables, coverage, matched values and suppression patterns with expected invariants and audit results using the supplied check callback. |
| [`figures(tables)`](src/eda_phase_c.py#L174) | `main` | Builds national age coverage, selected drug age and class comparisons and saves them via a nested helper. |
| [`save(fig, filename)`](src/eda_phase_c.py#L175) | `figures` | Nested helper that saves and closes one Matplotlib figure. |
| [`main()`](src/eda_phase_c.py#L208) | `module entry point` | Loads Phase A pair selection and Parquet, executes age/class SQL, checks metadata and writes reports and phase files after successful checks. |
| [`check(label, actual, expected, tolerance=0)`](src/eda_phase_c.py#L212) | `class_analysis`, `main`, `validate_age` | Nested helper compares actual and expected values using exact or tolerance-based logic and appends a check result. |

<a id="chapter-21"></a>

## Chapter 21 — SQL query walkthrough

SQL's logical flow starts with FROM and joins, applies WHERE to rows, groups and computes aggregates, applies HAVING to groups, and produces expressions including windows before ordering/limiting final results. The current files define reusable relations, with more queries embedded in Python.

### Phase A SQL

- `baseline` independently scans `published`. `COUNT(*) FILTER` checks incomplete or invalid sources and the other aggregates establish national totals. Distinct tuple counting gives observed name pairs.
- `drugs` materializes one row per both name columns. SQL aliases shorten the names. FSUM is used for DOUBLE cost and fills.
- `drug_metrics` adds window ranks, national spend share and the two weighted costs. One national denominator survives display filtering because the window belongs to the unfiltered view. The Python runner selects top-N with parameter binding and independently validates sorting and thresholds. [SQL](src/sql/eda_phase_a.sql) · [Runner](src/eda_phase_a.py)

```sql
ROW_NUMBER() OVER (ORDER BY claims DESC, brand_name, generic_name) AS claims_rank,
ROW_NUMBER() OVER (ORDER BY expenditure DESC, brand_name, generic_name) AS expenditure_rank,
expenditure / NULLIF(FSUM(expenditure) OVER (), 0) AS expenditure_share,
expenditure / NULLIF(claims, 0) AS cost_per_claim,
expenditure / NULLIF(fills, 0) AS cost_per_fill
```

The first two lines rank the current group results once with a deterministic tie break. The third divides each cost by the subtotal window across all rows. The final two divide by different denominators.

### Phase B SQL

- `geography_reference` splits a literal Census abbreviation/FIPS list into a small relation. `geography` aggregates observed pairs and LEFT JOINs to it. CASE labels valid state/DC, island, mismatched, missing or special source codes, retaining all observed pairs.
- `activity` aliases published fields and converts absent location, specialty and source *labels* to an explicit Unknown group.
- `providers` groups by NPI before percentiles or rankings. COUNT(*) is a drug-pair count because the audit proved the NPI/name-pair grain.
- `ranked_providers` applies a deterministic window with a cumulative ROWS frame. `concentration` creates 101 cutoffs and LEFT JOINs ranks, using COALESCE to make the zero cutoff report zero.
- Python SQL builds `selected_activity` via SEMI JOIN, runs dimensional rollups, builds volume bins and checks independent LIMIT-based concentration totals. [SQL](src/sql/eda_phase_b.sql) · [Runner](src/eda_phase_b.py)

If A has 60 claims on two drugs and B has 40 on one, the provider table contains two rows. Top 50% takes one NPI and yields 60%. Applying the percentile directly to the three drug rows would answer a different question.

### Phase C SQL

- `age_totals` is a reusable macro that packs row counts, flags, genuine zeros, status mismatches, valid comparisons and additive summaries. Three scopes use it, one measure at a time. The age numerator requires a present age value implicitly through FSUM's NULL behavior. The overall denominator explicitly uses the same presence condition. Beneficiaries have additive false.
- `class_totals` groups by the requested keys, counts distinct NPIs and divides total cost by total claims/fills. In the Python layer the mapped view joins on both labels, the query flattens the struct with `totals.*`, and window partitions define within-class shares in class subgroups. The class headline tables compare the two mapped classes. Pair tables without a class partition use all mapped pairs. [SQL](src/sql/eda_phase_c.sql) · [Runner](src/eda_phase_c.py)

```sql
reported_65plus := FSUM(CASE WHEN additive THEN age_value END),
matched_overall := FSUM(CASE WHEN additive AND age_value IS NOT NULL THEN overall_value END),
all_overall := FSUM(CASE WHEN additive THEN overall_value END)
```

With age/overall rows (8,10) and (NULL,10), the struct has 8, 10 and 20. These yield 80% matched age share and 50% volume coverage. With additive false the three sums are NULL.

<a id="chapter-22"></a>

## Chapter 22 — Dashboard implementation and user guide

`app.py` sets the page configuration, loads custom CSS and maps six sidebar labels to rendering functions. The single app reruns top-to-bottom on input. Only the selected view runs. `data.py` resolves release paths, loads small CSVs with cache keys based on modification time, filters unit rankings and attaches verified mapping metadata. `ui.py` creates formats, cards, Plotly wrappers, charts and sortable tables. Downloads serialize the current frame with a UTF-8 BOM for spreadsheet compatibility. Plotly map boundaries are bundled and served locally. [Entry point](dashboard/app.py) · [Data layer](dashboard/data.py) · [Components](dashboard/ui.py) · [Theme](.streamlit/config.toml)

| Page | Data and controls | Read it as | Scope to mention |
|---|---|---|---|
| Market Overview | Phase A KPIs/top rankings, Phase B concentration and Phase C class/age aggregates. Hover charts and sort the leading table. | Size, rankings, concentration and the claims-versus-cost contrast at a glance. | National means published Part D detail scope. Rounded cards are display formatting. |
| Drug Intelligence | Full Phase A drug table. Choose a pair, change Top-N, switch table ranking metric or filter by label. | The selector changes pair KPIs and scatter highlighting. Top-N changes bar lengths in row count and table limits. The chosen ranking metric orders and screens the comparison table. | Scatter uses positive values on log scales. Thresholds affect unit-cost rankings and leave the single-pair profile available. |
| Prescriber Intelligence | Phase B provider summary, distribution, concentration and specialty aggregates. Choose specialty metric and one of four pairs. | Compare mean with median, locate top-percent shares and inspect specialty mix. | NPI is an identifier. Specialty categories do not prove provider behavior or sales reach. |
| Geographic Intelligence | Phase B location, code reference and four drug-pair aggregates. Choose scope, measure and location. | Scope and metric change the map and ranking. The state selector displays that row's KPIs. Excluded codes remain in the full table and download. | 50 states and DC are map-eligible. Geography records the prescriber. |
| Therapeutic Class Analytics | Phase C totals, ingredients, products, states, specialties and verified pairs. Select a class and donut measure. | Class selection changes class KPIs and detailed plots; class comparison remains a common reference. | Two verified classes only. Combination dollars cannot be split by active ingredient. |
| Data Quality and Methodology | File metadata, Phase C age coverage, raw quality counts and reports. Expand mapping, raw missingness or phase checks. | Compare size and field coverage, identify suppression, and inspect validation evidence. | Beneficiary charts count reporting rows. Files missing locally cannot supply a measured size. |

The design uses light panels, teal accent, navy concentration charts and responsive CSS cards. `DataUnavailable` produces a restoration message for a missing export. Empty drug searches return an empty table with feedback. The test CLI verifies outputs and widget behavior. Recorded browser QA verified six pages, 25 charts, a downloaded filtered CSV and the offline map. There is no authentication, prediction or database write from the interface. [View code](dashboard/views.py) · [Styles](dashboard/styles.css) · [Dashboard validation](reports/dashboard_validation_report.md)

<a id="chapter-23"></a>

## Chapter 23 — Important project results and business insights

These observations suggest investigation paths. Their denominators and constraints remain part of the interpretation.

| Evidence | Meaning and commercial relevance | Limit and next question |
|---|---|---|
| 26.79M rows and 1.10M observed NPIs | A sizeable published provider footprint supports group comparisons. | Missing small groups affect reach. How stable is coverage in another release? |
| 1.394B claims versus 2.571B 30-day fills | Dispensing count and standardized volume reveal different scale. | Differences reflect published units. Does rank change across the two measures? |
| $212.69B in expenditure | Large claim-associated costs make dollar ranking a separate analytical lens. | Revenue and net price require additional sources. |
| Atorvastatin Calcium 67.63M claims; #38 spending | A utilization leader can rank much lower by dollars. | Investigate its provider mix and units before comparing competitors. |
| Eliquis $17.39B; 8.18% spend | A single pair contributes substantial published expenditure. | Does the same share hold across comparable years? |
| Ozempic $8.54B and #54 claims; Jardiance $8.03B and #44 claims | Spending leadership can coexist with moderate claims rank. | Explore units, indications and specialties separately. |
| Only one overlap in top 15; claims leaders 33.27% of claims and 11.27% of dollars | High-level targeting priorities depend on the measure. | A fixed list length is a design choice. Would top-25 overlap differ? |
| Trikafta $27,346 per eligible claim | A high-cost cohort remains visible even after a volume floor. | How much depends on the chosen cutoff or standardized fill definition? |
| California 124.55M claims and $20.90B | Extensive published prescriber activity. | Check share within product scope and beneficiary geography separately. |
| Florida ~1,439 claims/NPI vs California ~1,128 | Provider workload averages change ordering. | Study specialty mix and number of observed provider IDs. |
| 11 non-map categories with 28.42M claims | Excluded boundaries are consequential for denominators. | Which categories should future beneficiary maps show? |
| Family Practice 356.83M claims; Internal Medicine $33.99B | Specialty rankings also depend on metric. | Which drug mix contributes to the change in rank? |
| Hematology-Oncology 0.46% of claims and 6.54% of dollars | Low claims share may coexist with high cost intensity. | Explore specific contributing medicines before inferring drivers. |
| 219 median vs 1,262 mean claims per NPI | A long tail makes typical volume look different from average volume. | Would stable segments persist across years? |
| Top 20% of NPIs contribute 81.23% | Observed activity is concentrated. | Check product-level fit before translating into a targeting hypothesis. |
| Eliquis Florida lead vs Ozempic Texas lead | No single national state ordering fits every selected pair. | Would patterns persist after accounting for eligible population? |
| Statins 119.69M claims vs mapped DPP-4 5.65M | Verified statins offer a large utilization cohort. | Two classes differ clinically and do not establish substitution. |
| DPP-4 $921.63 vs statin $17.23 per claim | Dollar intensity diverges sharply from claims. | Product mix and prices require separate evidence. |
| Sitagliptin 74.87% of DPP-4 claims | Target ingredient dominates this verified class by volume. | Check how combinations contribute and how mapping versions affect share. |
| Combination share 16.78% for DPP-4 vs 0.09% for statins | Formulation mix is analytically important. | Cannot attribute the combination's cost to its components. |
| Age claims at 54.95% row coverage and 66.32% volume coverage | Reporting rows are not a volume-neutral subset. | Compare reporting masks before interpreting specialty differences. |
| Only 11.55% of rows report 65+ beneficiary counts | Patient-count coverage is very limited. | Seek an appropriate distinct-person data source for that question. |

[Phase A insights](reports/eda/phase_a_insights.md) · [Phase B insights](reports/eda/phase_b_insights.md) · [Phase C insights](reports/eda/phase_c_insights.md)

<a id="chapter-24"></a>

## Chapter 24 — Technical decisions and justification

| Decision | Benefit and trade-off | Revisit when |
|---|---|---|
| Start with one public CMS detail year | Real costs, provider and drug grain, and transparent publication rules. Gives up historical and whole-market coverage. A survey or claim-level source would offer different coverage and access constraints. | A longitudinal or commercial data partner is available. |
| Begin with provider detail before geography integration | One validated grain already covers all current phases. A second release would increase reconciliation work. | Beneficiary location becomes a required feature. |
| DuckDB over whole-frame Pandas or a service database | Direct file queries and bounded analytics without a server. SQL and temporary storage require care. | Concurrent workloads, ingest frequency or size outgrow one machine. |
| Typed compressed Parquet over repeatedly parsing CSV | Smaller working file and selective scans. Less convenient for direct manual reading. | Use CSV exports for interoperability, preserve Parquet for computation. |
| Keep identifiers as text | Retains leading zeros and special codes. Numeric sorting should be explicit where needed. | A new identifier scheme is verified and offers a better typed representation. |
| Preserve NULL and flags | Avoids inventing zeros and makes coverage measurable. Comparisons need matched masks. | Sensitivity bounds or a verified additional data source become available. |
| Preserve numeric extremes and reject malformed conversions | Retains published evidence and exposes invalid tokens. Full audit adds scan time. | Investigate robust models separately if using outlier-sensitive objectives. |
| Validate before and after transformation | Detects errors at the right stage and checks source preservation. Costs more compute than simple inspection. | Add automation and versioned checks as inputs grow. |
| Three EDA phases | Baseline, dimensional activity and mapped/age analysis have clear dependencies. More output files require provenance. | Broader recurring use may warrant a unified orchestration layer. |
| Start with two verified classes | Contrasting claim and spending patterns with a reviewable mapping. Coverage is narrow. Automated substring assignment would risk false matches. | Expand with curated references, mapping versions and gold examples. |
| Ratio of sums | Weights observations by actual relevant units. Does not describe a mean of prescriber-specific rates. | Report both estimands if a question requires them. |
| Dashboard before ML | Makes finished outputs usable and reviewable, while predictive or prescriptive models need targets and validation data. | Define the target, data availability and evaluation design. |
| Streamlit over a separate web stack | Faster implementation with Python-only charts and widgets. Offers less low-level UI and multiuser infrastructure control. | Deployment, access control or complex workflows become requirements. |

[Project engineering story](reports/rxlytics_project_story.md) · [EDA plan](reports/eda_plan.md) · [Implementation report](reports/dashboard_implementation_report.md)

<a id="chapter-25"></a>

## Chapter 25 — Current project progress and remaining work

A standalone synopsis was unavailable in the workspace. This comparison uses the original objectives supplied with the guide brief, checked against the project files. Project completion has no measured percentage.

| Module | Status and evidence | Dependency and proposed next step |
|---|---|---|
| Source profiling, cleaning and audit | Complete for 2023 detail. Raw/clean reconciliation, schema and status checks exist. | Repeat the audit for each new release before combining results. |
| Drug, NPI, geography, specialty, class and age EDA | Complete within the present scope. Each phase has exports and a validation report. | Extend years, validated groups and product references. |
| Dashboard | Six pages complete for the current exports. | Add usability and cross-browser testing as scope grows. |
| Geography and Drug cleaning | No integrated pipeline or local source verified. | Obtain CMS Geography and Drug and inspect its grain, thresholds and file years independently. |
| Beneficiary geography | Planned. | Build location dimensions from the correct CMS summary and compare with provider location as two different measures. |
| Historical data | Planned. | Acquire consistent years; document schema drift and revisions before tracking trends. |
| Further drug and brand/generic mapping | Partial groundwork. Two verified class mappings exist. | Add independently sourced product status, including status date, and expand manually reviewed pairs. |
| Rule-based prescriber segments | Planned on top of Phase B. | Set scope and explainable cutoffs for observed volume or class engagement. |
| K-means and evaluation | Planned. | Engineer features, scale skewed values, test several cluster counts, evaluate stability and business interpretability, and compare with rules. |
| Geographic opportunity score | Planned. | Define an eligible denominator, inputs, weights, score validation and decision use. A claims rank is an input, not a score. |
| Brand penetration | Planned. | Use verified labels and a clear provider or product-volume denominator. |
| Generic erosion | Planned. | Establish entry dates, comparator products and consistent historical shares. Separate descriptive shifts from causal estimates. |
| Forecasting | Planned. | Acquire longitudinal observations, define target and horizon, compare against naive baselines with time-ordered tests. |
| Sales allocation | Planned. | Specify capacity, travel and compliance constraints, then test an objective using documented data. |
| Suppression sensitivity | Planned. | Define defensible scenarios and report which published comparisons change. |

[A validation](reports/eda/phase_a_validation.md) · [B validation](reports/eda/phase_b_validation.md) · [C validation](reports/eda/phase_c_validation.md) · [Dashboard validation](reports/dashboard_validation_report.md)

<a id="chapter-26"></a>

## Chapter 26 — Project limitations

- **Coverage.** Published Part D detail excludes small provider–drug groups and utilization outside the program. National comparisons require that scope in their label.
- **Suppression.** Age values and beneficiary fields can be withheld. Masked results apply only to reporting rows. The project does not recover missing subgroup totals.
- **Time.** One year supports cross-sectional description. It does not support pre/post trends, seasonality or future demand evaluation.
- **Product identity.** A label pair often lacks explicit strength, dose, formulation and manufacturer IDs. Aggregates cannot reliably establish product-equivalence or regulatory brand status.
- **Geography and specialty.** Prescriber addresses differ from beneficiary residence. One observed specialty can mask multiple practice settings.
- **Patient and sales information.** Public aggregates omit patient IDs, diagnoses and actual sales conversions. They cannot deduplicate patients, assess adherence or measure net manufacturer revenue.
- **Inference.** Counts, ratios and maps suggest questions. They cannot establish treatment effects, reasons for spending differences, or the outcome of a sales intervention.
- **Mapping and display.** Only two verified classes and four Phase B pairs receive dedicated views. A choropleth shows state/DC boundaries while tables preserve other codes.
- **Implementation.** Cached exports must be regenerated after source revisions. The EDA runners write generated outputs after validation, but a later I/O failure can produce a partially updated export set. QA recorded headless Edge and a narrow-card check. Exhaustive mobile and cross-browser testing is unverified. [Cleaning audit](reports/provider_drug_2023_cleaning_report.md) · [Dashboard validation](reports/dashboard_validation_report.md)

<a id="chapter-27"></a>

## Chapter 27 — Installation, execution and reproducibility

Open PowerShell in VS Code. The commands assume Python 3.13 and the project files at their exact relative paths. Installing packages requires connectivity or a local wheel cache. Matplotlib is needed for EDA export and is outside the dashboard-only requirements file.

```powershell
Set-Location 'C:\Users\Nitin Tyagi\Desktop\RXLytics'
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dashboard.txt
.\.venv\Scripts\python.exe -m pip install matplotlib==3.10.7
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

Open [localhost](http://127.0.0.1:8501). With existing validated outputs, start directly and use the workflow below only when reproducing from source. The dashboard setup and local-dependency alternative are documented separately. [Dashboard startup](dashboard/README.md) · [Dependencies](requirements-dashboard.txt)

```powershell
.\.venv\Scripts\python.exe src/inspect_data.py
.\.venv\Scripts\python.exe src/validate_data.py
.\.venv\Scripts\python.exe src/investigate_missing.py
.\.venv\Scripts\python.exe src/clean_data.py
.\.venv\Scripts\python.exe src/validate_cleaned.py
.\.venv\Scripts\python.exe src/audit_data.py
.\.venv\Scripts\python.exe src/eda_phase_a.py
.\.venv\Scripts\python.exe src/eda_phase_b.py
.\.venv\Scripts\python.exe src/eda_phase_c.py
.\.venv\Scripts\python.exe -m dashboard.validate
```

1. Supply the raw CSV under `data/raw/provider_drug` and keep the curated mapping in `reports/eda`. The inspection and EDA snapshots expect the database path to exist by the time EDA runs. The inspection or cleaning connection creates it when absent.
2. Raw validation overwrites the quality CSV. Inspection tools print bounded rows that may contain public provider details. Avoid projecting those terminal samples in a demo.
3. The cleaner replaces the generated Parquet after staging. Keep free disk space for the old and staged files. The audit and EDA runs may additionally spill temporary data to disk.
4. The audit overwrites the JSON. Phase A needs the audit and cleaned file. Phase B needs Phase A KPIs and drug metrics. Phase C needs Phase A pairs, audited age information and the reference mapping. EDA writes phase CSVs, PNGs and validation Markdown. Reading existing exports leaves them intact.
5. Validation supports `--part app` and `--part parquet`. The latter performs an independent DuckDB scan. Open the existing [validation report](reports/dashboard_validation_report.md) for the recorded QA environment and limits.

<a id="chapter-28"></a>

## Chapter 28 — University viva preparation

Use these as speaking prompts. Follow a technical answer with an example from the code or a release number when asked for evidence.

### Project fundamentals

1. **Why did you choose RXLytics?** It combines a real commercial question with large-scale data engineering, auditable SQL, and a dashboard I can demonstrate.
2. **What problem does it solve today?** It turns published Part D provider–drug files into clear comparisons of utilization, costs, provider groups, geography, class and age reporting.
3. **What is the main contribution?** A traceable path from a multi-gigabyte public dataset to validated, interactive measures with explicit limits on what each measure means.
4. **What exactly did you implement yourself?** Describe only your own contributions. Be ready to walk through a script, explain its checks, and say where you used assistance.
5. **Is this a clinical recommender?** The app describes aggregate past use. It has no individual patient input, clinical decision rule or treatment recommendation.

### Pharmaceutical domain

6. **What is an API in this context?** It is the active pharmaceutical ingredient. Apixaban is the active ingredient associated with Eliquis.
7. **What is a formulation?** The form and design of the medicine, such as an extended-release tablet or injection. One ingredient can appear in multiple formulations.
8. **Why are generic names different from generic products?** The name describes an ingredient or combination. Generic product status requires regulatory or product evidence.
9. **What causes generic erosion?** Entry can change substitution and competition. Estimating erosion requires historical evidence and cannot be done with a one-year snapshot.
10. **How do drug expenditure and company revenue differ?** CMS drug cost measures claim-associated spending from multiple payers. Manufacturer revenue is a separate financial measure.

### Dataset and grain

11. **What is CMS Part D data?** Public summaries of prescription drug events paid under the Part D benefit, within CMS release rules.
12. **What does one detail row represent?** One prescriber identifier and the two published drug name fields, aggregated for the year.
13. **What is the composite key?** Prscrbr_NPI, Brnd_Name and Gnrc_Name. The audit found that the three-field combination was unique.
14. **What was the data year and release year?** The detail activity is from 2023, and this is the 2025 release.
15. **How large is the dataset?** The raw file is 3.61 GiB and has 26,794,878 records and 22 fields. The clean file has 28 fields and about 514 MiB.

### Measures and geography

16. **How do claims and fills differ?** Claims count dispensing events including refills. Standardized fills convert the supply amount into a common 30-day unit.
17. **Why can standardized fills be fractional?** An amount of supply need not be a whole multiple of 30 days.
18. **Why can a provider appear many times?** The same NPI may have separately published activity for multiple drug name pairs.
19. **Is each NPI a doctor?** An NPI can identify a person or an organization.
20. **Why is prescriber geography different from beneficiary geography?** The detail file records where the provider is listed. Beneficiary residence requires the separate geography data.

### Data cleaning

21. **Why scan the raw CSV as text first?** Text preserves NPI and FIPS formatting and lets the pipeline inspect source tokens before conversion.
22. **What do TRIM and NULLIF accomplish?** TRIM removes surrounding whitespace. NULLIF turns a resulting empty string into SQL NULL.
23. **Why use a regex before numeric conversion?** It prevents decimal or exponent strings from silently becoming integers and gives a clear failure for malformed data.
24. **Why stage the output?** If writing or reading the staged file fails, the existing published Parquet remains in place.
25. **Did the cleaner delete duplicates or outliers?** The audit verified zero exact duplicates. The cleaner preserves the records and their numeric extremes.

### Missingness and suppression

26. **Why are many values blank?** CMS withholds measures under disclosure rules. The project retains those values as unavailable.
27. **What do the two flag symbols mean?** The release has literal # and * values. The project verified their distributions and left the exact symbol-to-rule mapping unresolved.
28. **Why avoid filling blanks with zero?** Zero represents a published amount, and substituting for suppressed values can bias totals and percentages.
29. **What is a matched-row denominator?** The sum of the corresponding overall measure on exactly the rows with a reported age-specific value.
30. **Why can beneficiary counts not be summed as unique patients?** The same person can appear under multiple providers or medicines, and the file has no patient identifier for deduplication.

### Data validation

31. **How do you know the cleaned dataset is reliable?** Counts, key uniqueness, types, normalized content signatures, flags, ranges and age relationships were independently checked.
32. **What does the row hash check cover?** Two summary hashes and the row count compare all 22 normalized typed source fields, regardless of row order.
33. **Is a file size and mtime check cryptographic?** It compares metadata for signs of modification. It does not hash exact file bytes.
34. **Why use floating-point tolerance?** Binary decimal approximations can cause tiny differences when totals are summed in different orders.
35. **What is join cardinality validation?** It verifies intended match multiplicity. Phase C requires one verified mapping per name pair so each provider–drug row is counted once.

### Python

36. **What does the main guard do?** It runs main when a file is invoked directly and allows other modules to import functions without running that entry point.
37. **How are paths resolved?** Most modules start with the script path and navigate to the project root using pathlib.
38. **Why use context managers?** They bound the lifetime of connections and temporary directories and clean up resources when control leaves the block.
39. **What does fetchdf do?** It converts a DuckDB query result into a Pandas DataFrame. The EDA calls it after aggregation or for small reference data.
40. **How is repetitive SQL built?** Loops over known columns or grouping definitions produce expressions and use parameters for selection values where applicable.

### SQL

41. **What is the difference between COUNT(*) and COUNT(column)?** COUNT(*) counts rows. COUNT(column) counts non-NULL values, including reported zeros.
42. **What is the difference between WHERE and HAVING?** WHERE filters input rows. HAVING filters groups after aggregation.
43. **Why use a window function?** It adds rank, shares or cumulative values without collapsing the current query rows.
44. **How does a SEMI JOIN help?** It selects left rows with matches and does not duplicate them when right-side keys repeat.
45. **Why use NULLIF in a ratio?** It converts a zero denominator to NULL, preserving the fact that the ratio is undefined.

### DuckDB

46. **Why DuckDB instead of MySQL?** It works in the Python process and queries analytical files directly, avoiding a server and an import for this workload.
47. **Why not use Pandas for the full CSV?** The data has millions of rows and many repeated strings. The project uses DuckDB for full scans and Pandas for compact results.
48. **What is an in-memory database here?** It is a connection-scoped analytical workspace for temporary relations. Source files and exports still live on disk.
49. **What is disk spilling?** Using temporary disk storage when a DuckDB operator cannot hold all intermediate data in memory.
50. **What is the difference between a temporary view and table?** A view stores a query definition. A table materializes results within the connection.

### CSV and Parquet

51. **Why is Parquet smaller?** Typed column encodings and compression exploit repeated values and avoid storing every number as text.
52. **What are row groups?** Chunks of rows whose columns are stored separately, allowing readers to skip unrelated columns or groups when supported.
53. **What is column pruning?** A query that needs claims and cost can read those columns without decoding provider names.
54. **What is predicate pushdown?** Passing a filter toward the scan, so a file reader may skip irrelevant row groups using statistics.
55. **Where is CSV still useful?** It serves as the raw interchange format and as a simple handoff for small analytical tables.

### EDA and statistics

56. **Why do EDA before ML?** It exposes data quality, scope, skew and measurable targets before models learn from the inputs.
57. **How do mean and median differ?** The mean uses every value's magnitude. The median is the middle of the sorted values.
58. **What does P90 mean?** It is an estimated cutoff near which 90% of observed values fall at or below. Continuous percentiles may interpolate.
59. **What is a weighted cost per claim?** Total dollars divided by total claims. A row with more claims contributes more to the average.
60. **Does a scatter plot establish causality?** It shows an association. Confounding, selection and direction of causation require separate evidence.

### Phase A

61. **What did Phase A measure?** National totals, drug pair ranks, shares, weighted costs and top-list overlap.
62. **Which pair led claims and which led expenditure?** Atorvastatin Calcium led claims at 67.63 million. Eliquis led spending at $17.39 billion.
63. **Why are those leaders different?** Spending combines volume and expenditure per claim, and products vary on both dimensions.
64. **How does the 10,000-unit screen work?** Use at least 10,000 claims for cost per claim or at least 10,000 standardized fills for cost per fill.
65. **Which eligible drug led both unit-cost rankings?** Trikafta, with about $27,346 per claim and $26,661 per standardized fill.

### Phase B

66. **What did Phase B add?** State, specialty, provenance, provider-volume, concentration and four drug-specific views.
67. **How did you compute the top 20% group?** Aggregate once per NPI, sort by claims with NPI ties, take the ceiling count and divide cumulative claims by total claims.
68. **What does the 80/20 finding help with?** It shows where observed workload is concentrated and motivates testing descriptive segments. It cannot identify the best sales targets by itself.
69. **Which state led overall claims, and must it lead each drug?** California led overall. Florida led Eliquis and Texas led Ozempic, showing pair-specific footprints.
70. **What happens to records outside the map?** They remain in full tables and published totals. The interface reports the map's coverage.

### Phase C

71. **What two questions does Phase C answer?** It shows verified therapeutic class activity and separately measures age-specific data coverage and matched-row values.
72. **Why choose statins and DPP-4 inhibitors?** They give two reviewable cohorts with sharply different utilization and spending. The comparison is descriptive.
73. **How large is the class contrast?** Statins have about 119.69 million claims and $17.23 per claim. DPP-4 inhibitors have about 5.65 million claims and $921.63 per claim.
74. **How many rows report age 65+ claims?** 14,724,059 rows, about 54.95% of published provider–drug rows.
75. **What does the 82.19% age claim share mean?** It is the older share of overall claims on rows where the age claim field is present.

### Mapping

76. **How did you identify candidate pairs?** The runner applies a case-insensitive regex screen to both names. Candidate status alone does not verify membership.
77. **What is RxNorm?** A normalized clinical drug terminology with concept identifiers and ingredient relationships.
78. **What is WHO ATC?** An anatomical, therapeutic and chemical classification used as evidence for class membership and combination codes.
79. **How are combination medicines counted?** Each verified pair has one mapped class and target ingredient. The full product's activity is counted once.
80. **What happens when a reference key repeats?** A duplicated verified pair triggers a validation failure before the join so overlapping or duplicated mappings cannot inflate totals.

### Dashboard

81. **What happens when a page changes?** Streamlit reruns the script and the selected sidebar value determines which view function executes.
82. **What is cached?** Parsed small CSV tables keyed by source path and modification time.
83. **What does the drug CSV button export?** The displayed frame after analytical eligibility, ranking, text search and Top-N are applied.
84. **How does the map work offline?** Plotly uses a bundled US boundary JSON served by Streamlit and data from local aggregate exports.
85. **What happens if an aggregate is missing?** The data loader raises a file-specific exception shown as a restoration message in the application.

### System architecture

86. **What are the three layers?** Engineering prepares Parquet, analytics generates verified exports, and presentation reads those exports.
87. **Where is the persistent database used?** Early inspection and cleaning open the local file. Analytical work uses temporary in-memory connections, and the dashboard has no runtime database connection.
88. **What happens when the dataset changes?** Inspect and audit the revision, reconcile schema and grain, regenerate the phases in dependency order, then rerun tests.
89. **Would this architecture scale?** Parquet, selective reads and bounded SQL support the observed scale. More years or users could warrant partitioning, orchestration and caching changes.
90. **How do you reproduce the project?** Use the raw file and frozen mapping, install the documented dependencies, then run inspection, cleaning, audit, A, B, C and validation in order.

### Business interpretation and limits

91. **Can you infer individual diagnoses?** The file provides drug and provider summaries. It has no patient-level diagnosis field.
92. **Can you calculate manufacturer revenue?** The published cost measure cannot reconstruct manufacturer net receipts or revenue.
93. **Is claims share commercial market share?** It is claims share for the defined published Part D scope. A commercial market needs a specified market and coverage.
94. **Why can you not use state claims to choose sales territories directly?** They show provider activity, but opportunity depends on product fit, beneficiaries, capacity and additional business evidence.
95. **Why is the single-year design a limit?** It cannot establish changes over time, forecast accuracy, seasonal patterns or changes after generic entry.

### Future work

96. **Where is machine learning in the project?** ML is future work. The present deliverable is a validated descriptive data pipeline and dashboard.
97. **Why did you postpone ML?** The features, population, objective and validation strategy need to be defined on reliable data first.
98. **How would you evaluate K-means?** Compare with rule-based groups, scale features, vary k and seeds, and evaluate stability, cohesion and usefulness.
99. **How would you validate a forecast?** Use time-ordered holdouts, a simple baseline, appropriate error metrics and a clear horizon after acquiring historical data.
100. **What work remains before final submission?** Priorities include beneficiary geography, aligned history, product-status references, then validated segmentation, forecasting or allocation if the data supports them.

<a id="chapter-29"></a>

## Chapter 29 — Presentation and demonstration guide

### Thirty seconds

> RXLytics is a commercial analytics dashboard for 2023 Medicare Part D. We cleaned and validated about 26.8 million provider–drug records, then turned the published activity into comparisons of drugs, providers, locations and therapeutic classes. You can see which drugs lead volume, which lead spending, and what gets missed when subgroup values are suppressed.

### One minute

> We started with the CMS Provider and Drug CSV. Each row captures one NPI and one brand/generic name pair. DuckDB preserved identifiers and flags, typed the metrics and produced a compressed Parquet. We checked the same records and normalized values on both sides. Then we built three analytical phases. Phase A ranks drugs, B studies prescriber and geographic activity, and C verifies two classes and analyzes age-reporting coverage. Streamlit consumes the validated aggregate CSVs. What you see is published Part D history. Forecasting, beneficiary geography and commercial targeting models are future work.

### Three-minute progress explanation

1. **0:00–0:50.** Establish grain, source and 3.61 GiB to 514 MiB transformation. Use the Chapter 8 diagram. Explain why an NPI plus two names is the key.
2. **0:50–1:35.** Show the cleaning audit and Phase A ranks. Atorvastatin Calcium leads claims. Eliquis leads dollars. Describe the ratio of sums and what expenditure means.
3. **1:35–2:20.** Show the Phase B curve and Phase C comparison. Roughly one fifth of NPIs account for 81.23% of claims. Statins have high volume, and mapped DPP-4 inhibitors have high expenditure per claim.
4. **2:20–3:00.** Explain flags and masks. Give the 8/10 matched-row example. End with current scope and required inputs for future beneficiary geography and longitudinal analysis.

### Five-minute live dashboard demonstration

| Time | What to do and say |
|---|---|
| 0:00–0:45 | Open Market Overview. Point to published claims and expenditure. Compare the first bar in each ranking. |
| 0:45–1:40 | Choose Eliquis on Drug Intelligence. Point out rank #13 in claims and #1 in expenditure. Search Semaglutide in the claims-ranked table and download. Then show the unit-cost threshold. |
| 1:40–2:30 | Open Prescriber Intelligence. Compare median 219 with mean 1,262. Hover the 20% point. Explain that NPIs include organizations. |
| 2:30–3:20 | Open Geographic Intelligence. Select a Phase B drug and metric. Show the leading location, table and coverage line. Explain provider versus beneficiary geography. |
| 3:20–4:10 | Switch between Statins and DPP-4 inhibitors. Contrast claims, weighted costs and combination shares. |
| 4:10–5:00 | Open Data Quality. Show file sizes, suppression distributions and a validation expander. State the next work and its data dependencies. |

**Teacher-friendly cleaning explanation.** “We kept identifiers as text, trimmed whitespace, turned missing tokens into NULL, strictly checked numbers, saved a staged Parquet and independently audited the normalized source against the output.”

**Files to have ready.** Open [cleaner](src/clean_data.py), [audit report](reports/provider_drug_2023_cleaning_report.md), [Phase B curve](reports/eda/phase_b_volume_concentration.png), [class chart](reports/eda/phase_c_class_activity.png), and [dashboard guide](dashboard/README.md). If asked whether the result predicts demand, identifies patients, estimates company revenue or finds the best sales targets, explain the required additional data and model.

<a id="chapter-30"></a>

## Chapter 30 — Quick revision cheat sheet

**Objective and scope.** Descriptive pharmaceutical commercial analytics for published 2023 CMS Part D detail. One row is an NPI and both drug labels. There are 26,794,878 rows, 1,104,162 NPIs, 3,144 pairs, 1,393,568,104 claims and $212.69B expenditure.

**Engineering.** Python and SQL orchestrate DuckDB scans. Trim, retain identifiers/flags, guard casts, preserve NULL, add six statuses, stage and publish ZSTD Parquet, then reconcile. Small CSVs feed Pandas, Streamlit and Plotly. Static EDA uses Matplotlib.

**Memory hooks.** Phase A ranks drugs. Phase B studies providers and recorded geography. Phase C maps 40 pairs and checks age masks. Atorvastatin is a statin and leads claims. Eliquis is an anticoagulant and leads cost. Ozempic is a GLP-1 agonist. Jardiance is an SGLT2 inhibitor. Trikafta is a CFTR modulator and leads eligible unit costs.

**Formulas to say aloud.** Total cost divided by total claims is weighted cost per claim. Group claims divided by group NPIs is claims per observed NPI. A share needs a named total. Age share divides reported age activity by the overall sum on rows reporting that metric. Concentration uses descending NPI totals and ceiling cutoffs.

**Main findings.** Top 20% NPI share 81.23%. Statins 119.69M claims at $17.23/claim. DPP-4 inhibitors 5.65M at $921.63/claim. Age claim reporting on 54.95% of rows. Geography follows providers. Company revenue, distinct patients, prediction, historical erosion and territory optimization remain outside current capabilities.

**Files and commands.** Use [pipeline commands](#chapter-27). Remember [cleaner](src/clean_data.py), [audit](src/audit_data.py), [A](src/eda_phase_a.py), [B](src/eda_phase_b.py), [C](src/eda_phase_c.py), [app](dashboard/app.py) and [tests](dashboard/validate.py). `python -m streamlit run dashboard/app.py` starts the app from the root after dependencies are installed. `python -m dashboard.validate` validates.

### Twenty rapid-review questions

1. **What is RXLytics?** A descriptive prescribing and spending dashboard.
2. **Which source?** CMS Medicare Part D Provider and Drug.
3. **Which year?** 2023 activity in the 2025 release.
4. **What does a row mean?** One NPI and two drug names.
5. **What is an NPI?** An identifier for an individual or organization.
6. **Claims versus fills?** Dispenses versus standardized 30-day units.
7. **Why Parquet?** Typed columnar storage with efficient reads and compression.
8. **Why preserve strings?** Leading zeros and special identifiers matter.
9. **Why preserve NULLs?** Missing and suppressed measures differ from reported zeros.
10. **How did we check the transform?** Schema, counts, normalized signatures and independent audits.
11. **Who leads volume?** Atorvastatin Calcium.
12. **Who leads expenditure?** Eliquis.
13. **Why screen unit cost?** Limit sensitivity to very small denominators.
14. **What is the concentration result?** Top 20% of observed NPIs account for 81.23% of claims.
15. **Which classes?** Statins and DPP-4 inhibitors, 20 verified pairs each.
16. **How do we count combinations?** Once per mapped target within the verified class.
17. **What does matched age share mean?** Older activity divided by overall activity on the same reporting rows.
18. **What geography is shown?** Recorded prescriber location.
19. **What can we say about beneficiaries?** Row-level reporting coverage, with no unique-person total across products.
20. **What remains?** Beneficiary geography, history, expanded verified classification and evaluated predictive or optimization modules.

## Appendix — Unavailable or unresolved evidence

- No standalone original synopsis or local Geography and Drug/historical data file was found. Earlier story text describes an engineering milestone. Current completion status follows phase outputs and the dashboard.
- The exact mapping of CMS suppression symbols to disclosure rules remains unresolved. The literal source symbols and counts are verified.
- No patient-level diagnosis, unique-person linkage, ingredient-level cost allocation, manufacturer revenue, official progress percentage or causal explanation of class cost differences is supported by this workspace.
- Browser QA evidence comes from the existing local validation report. This documentation update does not regenerate the pipeline outputs.
