# The story of RXLytics so far

RXLytics is a final-year project about how medicines are used in the U.S. Medicare Part D program. It began with a few practical questions. Which drugs account for the most claims? Which account for the most spending? Do prescribing patterns look different across states, provider specialties, or people aged 65 and older?

Before answering those questions, we had to understand what the data could tell us. That first stage took us from a 3.61 GB download to a checked, reusable dataset covering 2023.

## 1. We started with one large file

We chose a public file from the Centers for Medicare & Medicaid Services (CMS). Medicare Part D provides prescription drug coverage, and this file summarizes activity covered by the program in 2023. Its scope is the published Part D records, so any findings describe that part of U.S. drug use.

The first thing to understand was what a row meant. Imagine a healthcare provider whose patients filled prescriptions for a particular drug during the year. CMS combines the activity for that provider, brand name, and generic name into one row. That row can include many claims and many patients. The same provider can appear again for a different drug. The provider's National Provider Identifier, or NPI, identifies a person or an organization. [CMS 2023 release methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

The file has 22 columns, including provider specialty and location, drug names, and measures such as claims, standardized 30-day fills, days of medication supplied, drug cost, and beneficiary counts. A standardized fill puts prescriptions of different lengths on a common scale. Drug cost reflects spending associated with the claims, including amounts paid by different payers.

## 2. The blanks turned out to be part of the story

We used Python and DuckDB to inspect all 26,794,878 rows. We first read the columns as text so that identifiers such as state codes could keep their leading zeros and we could see the original symbols before converting any values.

The inspection raised a question. Why were so many numbers blank? Overall beneficiary counts were blank in almost 14.8 million rows. Each of the four 65+ utilization and cost measures was blank in about 12.1 million rows. The 65+ beneficiary count was blank in about 23.7 million rows.

CMS withholds some figures to protect privacy. A blank can therefore mean the value was withheld, while a recorded zero is a published value in its own right. We kept each distinction. In this file, every blank 65+ metric had the corresponding suppression flag. We preserved the two symbols, `#` and `*`, and left their exact meanings open because the documentation reviewed did not establish the mapping. [CMS provider-and-drug data dictionary](https://data.cms.gov/sites/default/files/2022-07/MUP_DPR_RY22_20220715_DD_PRV_Drug.pdf) · [CMS 2023 release methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

## 3. We built a smaller working file

With the fields understood, we cleaned the data. We removed extra spaces, stored blanks as missing values, and gave each numeric field a suitable type. Claims and days supplied use whole numbers, while costs and standardized fills can contain decimals. We kept identifiers as text and retained every source column, including both suppression flags. Six new columns describe whether certain metrics have a reported value or a blank and, where applicable, whether a flag accompanies that blank.

We saved the result as a compressed Parquet file, a format that lets analysis tools read the columns they need. The working file is about half a gigabyte, and the original CSV stays available as the source record. We also tightened the cleaner after finding that its original conversion logic could silently turn bad input into a blank or round a fraction into a whole number. The updated version stops and identifies the offending field and value before replacing the working file.

## 4. We checked what survived the move

The raw and cleaned files had the same 26,794,878 rows. The cleaned file contained 1,104,162 distinct NPIs and 3,027 distinct brand names. We checked the content as well as the row count by comparing summaries calculated from all 22 original fields after applying the cleaning rules. Those summaries matched. All NPIs were present. One geography code and two specialty values remained blank, as they were in the source.

Some providers had several rows with the same brand name. On closer inspection, those rows had different generic names. Once we checked the provider, brand, and generic name together, every combination was unique. We found zero exact duplicates and kept all rows.

We also checked all ten numeric fields for malformed values, negatives, and conversion problems. We found none. Wherever a 65+ figure and its overall total were both published, the 65+ figure stayed within that total. We also reviewed unusually large figures, including the highest drug-cost row, at about $81.8 million. An unusually large total can warrant a closer look, and the source value was retained.

## 5. Where the project stands today

RXLytics now has a checked dataset ready for descriptive questions about published Medicare Part D claims, fills, and costs in 2023. The work so far covers understanding, cleaning, and validating the data. Ranking drugs and comparing states, specialties, and age groups are the questions this work prepares us to answer.

Two details matter when those comparisons begin. First, age-specific results need to show how much of the data CMS published, because many 65+ figures were withheld. Second, adding beneficiary counts across rows can count the same person again if they received multiple drugs. Those limits shape what we can conclude from the published data.

## Where to find the work

- The [cleaning report](provider_drug_2023_cleaning_report.md) explains the rules and records the validation results.
- The [detailed audit](provider_drug_2023_audit.json) contains the counts behind those findings.
- The [cleaning script](../src/clean_data.py) builds the working file, and the [audit script](../src/audit_data.py) reproduces the detailed checks.
- The [cleaned Parquet](../data/processed/provider_drug_2023_clean.parquet) is the working dataset.
