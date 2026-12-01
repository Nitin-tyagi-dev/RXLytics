# 2023 Medicare Part D provider–drug cleaning audit

The audit covers the CMS calendar-year 2023 detail file and its cleaned Parquet. Each row describes an NPI, brand name and generic name combination. The file covers Medicare Part D activity and excludes prescriber–drug combinations with fewer than 11 claims. NPIs can represent individuals or organizations. [CMS 2023 release methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

## Transformations and safeguards

- Read the CSV as strings, trim surrounding spaces and normalize empty values to NULL. Keep all 22 source columns. Preserve NPI and state FIPS as strings, including leading zeroes and alphanumeric geography codes. Retain both source suppression flags.
- Convert six count and supply fields to BIGINT and four fill and cost fields to DOUBLE. DOUBLE retains the existing Parquet schema and uses binary floating-point representation. Keep genuine zeros and NULLs distinct.
- Supply six availability columns. Overall beneficiary blanks keep the conservative label `missing_or_suppressed_unknown`. The 65+ statuses describe whether a value is reported, a flag accompanies a NULL, or a NULL has no flag.
- The cleaner now checks numeric syntax and representability before publication. A malformed token, fractional integer token, numeric marker, overflow or non-finite result stops the export and identifies the field and token. Previously, TRY_CAST could silently produce NULL or round a fractional integer. The cleaner stages a ZSTD-compressed Parquet beside the destination and replaces the destination after the export and basic checks succeed.
- Preserve source records and retain blank geography and specialty fields. There is no imputation or deduplication.

## Suppression and interpretation

CMS documents blank overall beneficiary counts for counts below 11 and blank 65+ metrics when suppressed. The 2023 methodology describes both primary and complementary suppression. The provider-and-drug dictionary reviewed confirms the flag fields' purpose but does not give a symbol-by-symbol legend. The audit tabulates the literal symbols and leaves their exact mapping unresolved. [CMS provider-and-drug dictionary](https://data.cms.gov/sites/default/files/2022-07/MUP_DPR_RY22_20220715_DD_PRV_Drug.pdf) · [CMS 2023 release methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

## Reproduce

From the project root, run `python src/clean_data.py` to regenerate the Parquet, `python src/validate_cleaned.py` for the existing summary, and `python src/audit_data.py` for the detailed JSON. The audit uses DuckDB 2.0.1 and SQL scans with temporary spill space. Its preservation check compares row counts and two order-independent row-hash aggregates across the 22 normalized, typed source fields. This is a probabilistic whole-file check.

## Availability across 26,794,878 rows

| Metric | Reported | NULL | NULL with `#` | NULL with `*` | NULL without an age-specific flag |
|---|---:|---:|---:|---:|---:|
| Overall claims, fills, drug cost and days supplied, each | 26,794,878 | 0 | — | — | — |
| Overall beneficiaries | 12,037,369 | 14,757,509 | — | — | 14,757,509 |
| 65+ claims, fills, drug cost and days supplied, each | 14,724,059 | 12,070,819 | 8,893,902 | 3,176,917 | 0 |
| 65+ beneficiaries | 3,094,106 | 23,700,772 | 7,856,121 | 15,844,651 | 0 |

The release has one blank FIPS code (state abbreviation `FM`) and two blank specialty values (source `NPPES-Taxonomy`). It also has 3,036 alphanumeric geography codes across `9A`–`9E`. Keep these source values when grouping by geography, and decide explicitly which locations to include in any 50-state analysis.

## Descriptive use

Use the published claims, standardized fills, days supplied and aggregate costs for descriptive analysis of the published Medicare Part D records. Report coverage when comparing the full population with age 65+, because suppressed groups are systematically absent from the reported age-specific values. A sum of row-level beneficiary counts can include the same person repeatedly. Aggregate drug costs include amounts from multiple payers. [CMS 2023 release methodology](https://data.cms.gov/sites/default/files/2025-04/MUP_DPR_RY25_20250401_Methodology_508.pdf)

## Validation results

| Check | Result |
|---|---|
| Row counts and schema | 26,794,878 rows in each file. All 22 source fields and six status columns present in the Parquet with expected types. |
| Source preservation | Both row-hash aggregates match across all 22 normalized source fields. The Parquet retains 4,439,890 leading-zero FIPS values. |
| Identifiers | 1,104,162 distinct NPIs and 3,027 distinct brand names. All NPIs are present and have ten digits. |
| Numeric conversion | Across all ten metrics, zero malformed tokens, numeric-field suppression markers, decimal or exponent tokens in integer fields, overflows, non-finite values or negatives. The four overall utilization and cost fields have zero NULLs. The JSON contains each issue count and example slots, which are empty for absent issues. |
| Availability statuses | Zero mismatches across the six status fields. All flagged age-specific values are NULL and every NULL in those fields carries its corresponding flag. |
| 65+ comparisons | Zero instances above the corresponding full-population total for claims, fills, cost or days supplied, each across 14,724,059 comparable rows. Zero for beneficiaries across 3,094,106 comparable rows. |
| Zero values | Overall drug cost has 2,523 reported zeros. Age-65+ claims has 786,880 and age-65+ beneficiaries has 7,825. The audit lists zero counts for all metrics. |

### Duplicate analysis

- The NPI/brand/generic combination is unique in both files. An exact raw duplicate must share that same normalized combination, so there are zero exact raw duplicates.
- The NPI/brand pair repeats in 47,158 groups containing 101,104 rows. Each group has distinct generic names, as established by the unique triplet. For example, one NPI has four rows under the Sure Comfort brand, spanning diabetic pen needles and different syringe products.
- 943,421 NPIs appear in multiple rows, with a maximum of 645 records per NPI. This is expected given the provider–drug grain.

### Numeric extremes

Overall claims range from 11 to 285,496 with an approximate 99th percentile of 414. The largest overall cost is $81,776,016.73 for an Arexvy row with 258,807 claims, compared with an approximate 99th percentile of $141,543 across rows. The second-largest cost is $60,927,390.95 for a Shingrix row with 285,496 claims. These are large aggregates from the source. Their size alone does not establish an error. The JSON reports the minimum, maximum and approximate 99th percentile for each metric.

The cleaner and existing validator completed successfully after regeneration. A follow-up check matched the regenerated Parquet to the source signatures, audited schema and availability status checks. Targeted checks also confirmed that the cleaner preserves zero and NULL and rejects malformed text, fractional integers, literal markers, overflow and non-finite values.
