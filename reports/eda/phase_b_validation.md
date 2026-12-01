# Phase B validation

Additive totals reconcile to Phase A. Counts are exact and the absolute tolerance for expenditure and fills is 0.001.
Grouped NPI memberships are verified against the national provider aggregation and membership diagnostics.

| Check | Observed | Expected | Result |
|---|---:|---:|---|
| states published_records | 26794878 | 26794878 | PASS |
| states claims | 1393568104 | 1393568104 | PASS |
| states expenditure | 212689454816.12 | 212689454816.12 | PASS |
| states fills | 2571011753.2 | 2571011753.2 | PASS |
| specialties published_records | 26794878 | 26794878 | PASS |
| specialties claims | 1393568104 | 1393568104 | PASS |
| specialties expenditure | 212689454816.12 | 212689454816.12 | PASS |
| specialties fills | 2571011753.2 | 2571011753.2 | PASS |
| specialty_sources published_records | 26794878 | 26794878 | PASS |
| specialty_sources claims | 1393568104 | 1393568104 | PASS |
| specialty_sources expenditure | 212689454816.12003 | 212689454816.12 | PASS |
| specialty_sources fills | 2571011753.2 | 2571011753.2 | PASS |
| geography_codes published_records | 26794878 | 26794878 | PASS |
| geography_codes claims | 1393568104 | 1393568104 | PASS |
| geography_codes expenditure | 212689454816.12 | 212689454816.12 | PASS |
| geography_codes fills | 2571011753.2 | 2571011753.2 | PASS |
| volume_summary published_records | 26794878 | 26794878 | PASS |
| volume_summary claims | 1393568104 | 1393568104 | PASS |
| volume_summary expenditure | 212689454816.12 | 212689454816.12 | PASS |
| volume_summary fills | 2571011753.2 | 2571011753.2 | PASS |
| provider groups | 1104162 | 1104162 | PASS |
| non-NULL provider groups | 1104162 | 1104162 | PASS |
| histogram NPIs | 1104162 | 1104162 | PASS |
| coverage NPIs | 1104162 | 1104162 | PASS |
| Coverage claims | 1393568104 | 1393568104 | PASS |
| states NPI memberships | 1104162 | 1104162 | PASS |
| specialties NPI memberships | 1104162 | 1104162 | PASS |
| Source invalid denominator or measure rows | 0 | 0 | PASS |
| states unknown rows retained | 0 | 0 | PASS |
| specialties unknown rows retained | 2 | 2 | PASS |
| specialty_sources unknown rows retained | 0 | 0 | PASS |
| states positive denominators | True | True | PASS |
| states claims_per_npi maximum error | 0.0 | 0 | PASS |
| states expenditure_per_npi maximum error | 0.0 | 0 | PASS |
| states cost_per_claim maximum error | 0.0 | 0 | PASS |
| states claims share maximum error | 0.0 | 0 | PASS |
| states claims ranking | True | True | PASS |
| states expenditure share maximum error | 0.0 | 0 | PASS |
| states expenditure ranking | True | True | PASS |
| specialties positive denominators | True | True | PASS |
| specialties claims_per_npi maximum error | 0.0 | 0 | PASS |
| specialties expenditure_per_npi maximum error | 0.0 | 0 | PASS |
| specialties cost_per_claim maximum error | 0.0 | 0 | PASS |
| specialties claims share maximum error | 0.0 | 0 | PASS |
| specialties claims ranking | True | True | PASS |
| specialties expenditure share maximum error | 0.0 | 0 | PASS |
| specialties expenditure ranking | True | True | PASS |
| specialty_sources positive denominators | True | True | PASS |
| specialty_sources claims_per_npi maximum error | 0.0 | 0 | PASS |
| specialty_sources expenditure_per_npi maximum error | 0.0 | 0 | PASS |
| specialty_sources cost_per_claim maximum error | 0.0 | 0 | PASS |
| specialty_sources claims share maximum error | 0.0 | 0 | PASS |
| specialty_sources claims ranking | True | True | PASS |
| specialty_sources expenditure share maximum error | 1.1102230246251565e-16 | 0 | PASS |
| specialty_sources expenditure ranking | True | True | PASS |
| drug_states positive denominators | True | True | PASS |
| drug_states claims_per_npi maximum error | 0.0 | 0 | PASS |
| drug_states expenditure_per_npi maximum error | 0.0 | 0 | PASS |
| drug_states cost_per_claim maximum error | 0.0 | 0 | PASS |
| drug_states Atorvastatin Calcium published_records | 360564 | 360564 | PASS |
| drug_states Atorvastatin Calcium claims | 67628906 | 67628906 | PASS |
| drug_states Atorvastatin Calcium expenditure | 989102670.55 | 989102670.55 | PASS |
| drug_states Atorvastatin Calcium fills | 166257141.6 | 166257141.6 | PASS |
| drug_states Atorvastatin Calcium claims share maximum error | 0.0 | 0 | PASS |
| drug_states Atorvastatin Calcium claims ranking | True | True | PASS |
| drug_states Atorvastatin Calcium expenditure share maximum error | 0.0 | 0 | PASS |
| drug_states Atorvastatin Calcium expenditure ranking | True | True | PASS |
| drug_states Eliquis published_records | 245552 | 245552 | PASS |
| drug_states Eliquis claims | 20163420 | 20163420 | PASS |
| drug_states Eliquis expenditure | 17392162956.07 | 17392162956.07 | PASS |
| drug_states Eliquis fills | 32167831.2 | 32167831.2 | PASS |
| drug_states Eliquis claims share maximum error | 0.0 | 0 | PASS |
| drug_states Eliquis claims ranking | True | True | PASS |
| drug_states Eliquis expenditure share maximum error | 2.7755575615628914e-17 | 0 | PASS |
| drug_states Eliquis expenditure ranking | True | True | PASS |
| drug_states Jardiance published_records | 160206 | 160206 | PASS |
| drug_states Jardiance claims | 7460553 | 7460553 | PASS |
| drug_states Jardiance expenditure | 8031744087.31 | 8031744087.31 | PASS |
| drug_states Jardiance fills | 13778580.9 | 13778580.9 | PASS |
| drug_states Jardiance claims share maximum error | 0.0 | 0 | PASS |
| drug_states Jardiance claims ranking | True | True | PASS |
| drug_states Jardiance expenditure share maximum error | 0.0 | 0 | PASS |
| drug_states Jardiance expenditure ranking | True | True | PASS |
| drug_states Ozempic published_records | 131910 | 131910 | PASS |
| drug_states Ozempic claims | 6416007 | 6416007 | PASS |
| drug_states Ozempic expenditure | 8535565766.47 | 8535565766.47 | PASS |
| drug_states Ozempic fills | 8962226.0 | 8962226.0 | PASS |
| drug_states Ozempic claims share maximum error | 0.0 | 0 | PASS |
| drug_states Ozempic claims ranking | True | True | PASS |
| drug_states Ozempic expenditure share maximum error | 0.0 | 0 | PASS |
| drug_states Ozempic expenditure ranking | True | True | PASS |
| drug_states number of matched name pairs | 4 | 4 | PASS |
| drug_specialties positive denominators | True | True | PASS |
| drug_specialties claims_per_npi maximum error | 0.0 | 0 | PASS |
| drug_specialties expenditure_per_npi maximum error | 0.0 | 0 | PASS |
| drug_specialties cost_per_claim maximum error | 0.0 | 0 | PASS |
| drug_specialties Atorvastatin Calcium published_records | 360564 | 360564 | PASS |
| drug_specialties Atorvastatin Calcium claims | 67628906 | 67628906 | PASS |
| drug_specialties Atorvastatin Calcium expenditure | 989102670.55 | 989102670.55 | PASS |
| drug_specialties Atorvastatin Calcium fills | 166257141.6 | 166257141.6 | PASS |
| drug_specialties Atorvastatin Calcium claims share maximum error | 0.0 | 0 | PASS |
| drug_specialties Atorvastatin Calcium claims ranking | True | True | PASS |
| drug_specialties Atorvastatin Calcium expenditure share maximum error | 0.0 | 0 | PASS |
| drug_specialties Atorvastatin Calcium expenditure ranking | True | True | PASS |
| drug_specialties Eliquis published_records | 245552 | 245552 | PASS |
| drug_specialties Eliquis claims | 20163420 | 20163420 | PASS |
| drug_specialties Eliquis expenditure | 17392162956.07 | 17392162956.07 | PASS |
| drug_specialties Eliquis fills | 32167831.2 | 32167831.2 | PASS |
| drug_specialties Eliquis claims share maximum error | 0.0 | 0 | PASS |
| drug_specialties Eliquis claims ranking | True | True | PASS |
| drug_specialties Eliquis expenditure share maximum error | 0.0 | 0 | PASS |
| drug_specialties Eliquis expenditure ranking | True | True | PASS |
| drug_specialties Jardiance published_records | 160206 | 160206 | PASS |
| drug_specialties Jardiance claims | 7460553 | 7460553 | PASS |
| drug_specialties Jardiance expenditure | 8031744087.31 | 8031744087.31 | PASS |
| drug_specialties Jardiance fills | 13778580.9 | 13778580.9 | PASS |
| drug_specialties Jardiance claims share maximum error | 0.0 | 0 | PASS |
| drug_specialties Jardiance claims ranking | True | True | PASS |
| drug_specialties Jardiance expenditure share maximum error | 5.551115123125783e-17 | 0 | PASS |
| drug_specialties Jardiance expenditure ranking | True | True | PASS |
| drug_specialties Ozempic published_records | 131910 | 131910 | PASS |
| drug_specialties Ozempic claims | 6416007 | 6416007 | PASS |
| drug_specialties Ozempic expenditure | 8535565766.469999 | 8535565766.47 | PASS |
| drug_specialties Ozempic fills | 8962226.0 | 8962226.0 | PASS |
| drug_specialties Ozempic claims share maximum error | 0.0 | 0 | PASS |
| drug_specialties Ozempic claims ranking | True | True | PASS |
| drug_specialties Ozempic expenditure share maximum error | 5.551115123125783e-17 | 0 | PASS |
| drug_specialties Ozempic expenditure ranking | True | True | PASS |
| drug_specialties number of matched name pairs | 4 | 4 | PASS |
| Curve percentile selection | True | True | PASS |
| Curve claims monotonic | True | True | PASS |
| Curve starts at zero | 0 | 0 | PASS |
| Curve ends at published national claims | 1393568104 | 1393568104 | PASS |
| Curve share maximum error | 0.0 | 0 | PASS |
| Independent top 1% claims | 225690956 | 225690956 | PASS |
| Independent top 5% claims | 597582723 | 597582723 | PASS |
| Independent top 10% claims | 858422192 | 858422192 | PASS |
| Independent top 20% claims | 1132013334 | 1132013334 | PASS |
| Raw, Parquet and database file size and modification time unchanged | True | True | PASS |

## Geographic chart scope

The eligible chart universe is 51 verified state or DC abbreviations. Charts show only the leading eligible groups.
Outside that universe are 11 geography categories with 351,479 rows, 28,420,243 claims and $2,522,232,435.16 in expenditure. All categories remain in the tables and national or drug-level share denominators. See the geography code inventory for each abbreviation and FIPS combination.
