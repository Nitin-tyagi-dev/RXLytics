# Phase A validation

The comparison uses direct Parquet totals and totals rolled up from the drug-name-pair table.
Integer comparisons are exact. The absolute tolerance for grouped expenditure and fills is 0.001.
The source file check compares sizes and modification times before and after the DuckDB run.

| Check | Observed | Expected | Result |
|---|---|---|---|
| Audit baseline published_records | 26794878 | 26794878 | PASS |
| Audit baseline unique_npis | 1104162 | 1104162 | PASS |
| Audit baseline distinct_brand_labels | 3027 | 3027 | PASS |
| Grouped versus source published_records | 26794878 | 26794878 | PASS |
| Grouped versus source distinct_name_pairs | 3144 | 3144 | PASS |
| Grouped versus source claims | 1393568104 | 1393568104 | PASS |
| Grouped versus source fills | 2571011753.2 | 2571011753.2 | PASS |
| Grouped versus source days_supplied | 72353654237 | 72353654237 | PASS |
| Grouped versus source expenditure | 212689454816.12 | 212689454816.12 | PASS |
| incomplete_rows | 0 | 0 | PASS |
| invalid_rows | 0 | 0 | PASS |
| Duplicate drug name pairs | 0 | 0 | PASS |
| Expenditure shares sum to one | 1.0 | 1 | PASS |
| Maximum absolute error for cost_per_claim | 0.0 | 0 | PASS |
| Maximum absolute error for cost_per_fill | 0.0 | 0 | PASS |
| Maximum absolute error for expenditure_share | 0.0 | 0 | PASS |
| Weighted drug-level ratio versus overall claims | 152.62221789206504 | 152.62221789206507 | PASS |
| Weighted drug-level ratio versus overall fills | 82.72597530967988 | 82.7259753096799 | PASS |
| Full claims rank sequence | True | True | PASS |
| Full expenditure rank sequence | True | True | PASS |
| top_claims matches independently sorted eligible pairs | True | True | PASS |
| top_expenditure matches independently sorted eligible pairs | True | True | PASS |
| top_cost_per_claim matches independently sorted eligible pairs | True | True | PASS |
| top_cost_per_claim threshold violations | 0 | 0 | PASS |
| top_cost_per_fill matches independently sorted eligible pairs | True | True | PASS |
| top_cost_per_fill threshold violations | 0 | 0 | PASS |
| Source and existing database size and modification time unchanged | True | True | PASS |

## Unit-cost ranking exclusions

- Claims minimum of 10,000 excludes 2,040 name pairs.
- Fill minimum of 10,000 excludes 2,001 name pairs.
- Thresholds apply only to the unit-cost rankings. The overall and top-15 volume and expenditure analyses use the full source.
