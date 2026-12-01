# Phase C validation

Verified mapped pairs joined: 40. Candidate pairs awaiting verification: 0.
Age reporting masks use metric-specific non-NULL values. Beneficiary fields are used only for coverage and consistency checks.
Class claim counts and matched source row counts reconcile exactly. Floating-point fills and expenditure use an absolute tolerance of 0.001.

| Check | Observed | Expected | Result |
|---|---:|---:|---|
| Unique verified pair/class keys | 0 | 0 | PASS |
| Overlapping verified class keys | 0 | 0 | PASS |
| Verified rows with missing required evidence | 0 | 0 | PASS |
| Verified keys present in Phase A | 40 | 40 | PASS |
| Repeated published NPI and drug key after join | 0 | 0 | PASS |
| Mapped pairs present after join | 40 | 40 | PASS |
| Maximum per-pair Phase A delta for published_records | 0.0 | 0 | PASS |
| Maximum per-pair Phase A delta for claims | 0.0 | 0 | PASS |
| Maximum per-pair Phase A delta for fills | 0.0 | 0 | PASS |
| Maximum per-pair Phase A delta for expenditure | 7.275957614183426e-12 | 0 | PASS |
| class_product_types DPP-4 inhibitors claims reconciles | 5654034.0 | 5654034.0 | PASS |
| class_product_types DPP-4 inhibitors claims share error | 0.0 | 0 | PASS |
| class_product_types DPP-4 inhibitors expenditure reconciles | 5210937568.3 | 5210937568.3 | PASS |
| class_product_types DPP-4 inhibitors expenditure share error | 0.0 | 0 | PASS |
| class_product_types Statins claims reconciles | 119689342.0 | 119689342.0 | PASS |
| class_product_types Statins claims share error | 0.0 | 0 | PASS |
| class_product_types Statins expenditure reconciles | 2061898596.1200001 | 2061898596.12 | PASS |
| class_product_types Statins expenditure share error | 2.220446049250313e-16 | 0 | PASS |
| class_ingredients DPP-4 inhibitors claims reconciles | 5654034.0 | 5654034.0 | PASS |
| class_ingredients DPP-4 inhibitors claims share error | 0.0 | 0 | PASS |
| class_ingredients DPP-4 inhibitors expenditure reconciles | 5210937568.3 | 5210937568.3 | PASS |
| class_ingredients DPP-4 inhibitors expenditure share error | 0.0 | 0 | PASS |
| class_ingredients Statins claims reconciles | 119689342.0 | 119689342.0 | PASS |
| class_ingredients Statins claims share error | 0.0 | 0 | PASS |
| class_ingredients Statins expenditure reconciles | 2061898596.12 | 2061898596.12 | PASS |
| class_ingredients Statins expenditure share error | 0.0 | 0 | PASS |
| class_ingredient_totals DPP-4 inhibitors claims reconciles | 5654034.0 | 5654034.0 | PASS |
| class_ingredient_totals DPP-4 inhibitors claims share error | 0.0 | 0 | PASS |
| class_ingredient_totals DPP-4 inhibitors expenditure reconciles | 5210937568.3 | 5210937568.3 | PASS |
| class_ingredient_totals DPP-4 inhibitors expenditure share error | 0.0 | 0 | PASS |
| class_ingredient_totals Statins claims reconciles | 119689342.0 | 119689342.0 | PASS |
| class_ingredient_totals Statins claims share error | 0.0 | 0 | PASS |
| class_ingredient_totals Statins expenditure reconciles | 2061898596.1200004 | 2061898596.12 | PASS |
| class_ingredient_totals Statins expenditure share error | 0.0 | 0 | PASS |
| class_ingredient_sets DPP-4 inhibitors claims reconciles | 5654034.0 | 5654034.0 | PASS |
| class_ingredient_sets DPP-4 inhibitors claims share error | 0.0 | 0 | PASS |
| class_ingredient_sets DPP-4 inhibitors expenditure reconciles | 5210937568.3 | 5210937568.3 | PASS |
| class_ingredient_sets DPP-4 inhibitors expenditure share error | 0.0 | 0 | PASS |
| class_ingredient_sets Statins claims reconciles | 119689342.0 | 119689342.0 | PASS |
| class_ingredient_sets Statins claims share error | 0.0 | 0 | PASS |
| class_ingredient_sets Statins expenditure reconciles | 2061898596.12 | 2061898596.12 | PASS |
| class_ingredient_sets Statins expenditure share error | 0.0 | 0 | PASS |
| class_states DPP-4 inhibitors claims reconciles | 5654034.0 | 5654034.0 | PASS |
| class_states DPP-4 inhibitors claims share error | 0.0 | 0 | PASS |
| class_states DPP-4 inhibitors expenditure reconciles | 5210937568.3 | 5210937568.3 | PASS |
| class_states DPP-4 inhibitors expenditure share error | 0.0 | 0 | PASS |
| class_states Statins claims reconciles | 119689342.0 | 119689342.0 | PASS |
| class_states Statins claims share error | 0.0 | 0 | PASS |
| class_states Statins expenditure reconciles | 2061898596.1200001 | 2061898596.12 | PASS |
| class_states Statins expenditure share error | 0.0 | 0 | PASS |
| class_specialties DPP-4 inhibitors claims reconciles | 5654034.0 | 5654034.0 | PASS |
| class_specialties DPP-4 inhibitors claims share error | 0.0 | 0 | PASS |
| class_specialties DPP-4 inhibitors expenditure reconciles | 5210937568.299999 | 5210937568.3 | PASS |
| class_specialties DPP-4 inhibitors expenditure share error | 0.0 | 0 | PASS |
| class_specialties Statins claims reconciles | 119689342.0 | 119689342.0 | PASS |
| class_specialties Statins claims share error | 0.0 | 0 | PASS |
| class_specialties Statins expenditure reconciles | 2061898596.1200001 | 2061898596.12 | PASS |
| class_specialties Statins expenditure share error | 5.551115123125783e-17 | 0 | PASS |
| class_totals cost per claim maximum error | 0.0 | 0 | PASS |
| class_totals cost per fill maximum error | 0.0 | 0 | PASS |
| class_product_types cost per claim maximum error | 0.0 | 0 | PASS |
| class_product_types cost per fill maximum error | 0.0 | 0 | PASS |
| class_pairs cost per claim maximum error | 0.0 | 0 | PASS |
| class_pairs cost per fill maximum error | 0.0 | 0 | PASS |
| GE65_Tot_Clms source rows | 26794878.0 | 26794878 | PASS |
| GE65_Tot_Clms audit hash_flag | 8893902.0 | 8893902 | PASS |
| GE65_Tot_Clms audit star_flag | 3176917.0 | 3176917 | PASS |
| GE65_Tot_Clms audit no_flag | 14724059.0 | 14724059 | PASS |
| GE65_Tot_Clms audit reports | 14724059.0 | 14724059 | PASS |
| GE65_Tot_Clms audit blanks | 12070819.0 | 12070819 | PASS |
| GE65_Tot_Clms specialties reconcile published_records | 26794878.0 | 26794878.0 | PASS |
| GE65_Tot_Clms specialties reconcile reported_records | 14724059.0 | 14724059.0 | PASS |
| GE65_Tot_Clms specialties reconcile missing_records | 12070819.0 | 12070819.0 | PASS |
| GE65_Tot_Clms specialties reconcile reported_65plus | 759628180.0 | 759628180.0 | PASS |
| GE65_Tot_Clms specialties reconcile matched_overall | 924226043.0 | 924226043.0 | PASS |
| GE65_Tot_Clms specialties reconcile all_overall | 1393568104.0 | 1393568104.0 | PASS |
| GE65_Tot_30day_Fills source rows | 26794878.0 | 26794878 | PASS |
| GE65_Tot_30day_Fills audit hash_flag | 8893902.0 | 8893902 | PASS |
| GE65_Tot_30day_Fills audit star_flag | 3176917.0 | 3176917 | PASS |
| GE65_Tot_30day_Fills audit no_flag | 14724059.0 | 14724059 | PASS |
| GE65_Tot_30day_Fills audit reports | 14724059.0 | 14724059 | PASS |
| GE65_Tot_30day_Fills audit blanks | 12070819.0 | 12070819 | PASS |
| GE65_Tot_30day_Fills specialties reconcile published_records | 26794878.0 | 26794878.0 | PASS |
| GE65_Tot_30day_Fills specialties reconcile reported_records | 14724059.0 | 14724059.0 | PASS |
| GE65_Tot_30day_Fills specialties reconcile missing_records | 12070819.0 | 12070819.0 | PASS |
| GE65_Tot_30day_Fills specialties reconcile reported_65plus | 1444707388.0 | 1444707388.0 | PASS |
| GE65_Tot_30day_Fills specialties reconcile matched_overall | 1680967757.6999998 | 1680967757.7 | PASS |
| GE65_Tot_30day_Fills specialties reconcile all_overall | 2571011753.2 | 2571011753.2 | PASS |
| GE65_Tot_Day_Suply source rows | 26794878.0 | 26794878 | PASS |
| GE65_Tot_Day_Suply audit hash_flag | 8893902.0 | 8893902 | PASS |
| GE65_Tot_Day_Suply audit star_flag | 3176917.0 | 3176917 | PASS |
| GE65_Tot_Day_Suply audit no_flag | 14724059.0 | 14724059 | PASS |
| GE65_Tot_Day_Suply audit reports | 14724059.0 | 14724059 | PASS |
| GE65_Tot_Day_Suply audit blanks | 12070819.0 | 12070819 | PASS |
| GE65_Tot_Day_Suply specialties reconcile published_records | 26794878.0 | 26794878.0 | PASS |
| GE65_Tot_Day_Suply specialties reconcile reported_records | 14724059.0 | 14724059.0 | PASS |
| GE65_Tot_Day_Suply specialties reconcile missing_records | 12070819.0 | 12070819.0 | PASS |
| GE65_Tot_Day_Suply specialties reconcile reported_65plus | 41058961383.0 | 41058961383.0 | PASS |
| GE65_Tot_Day_Suply specialties reconcile matched_overall | 47684402322.0 | 47684402322.0 | PASS |
| GE65_Tot_Day_Suply specialties reconcile all_overall | 72353654237.0 | 72353654237.0 | PASS |
| GE65_Tot_Drug_Cst source rows | 26794878.0 | 26794878 | PASS |
| GE65_Tot_Drug_Cst audit hash_flag | 8893902.0 | 8893902 | PASS |
| GE65_Tot_Drug_Cst audit star_flag | 3176917.0 | 3176917 | PASS |
| GE65_Tot_Drug_Cst audit no_flag | 14724059.0 | 14724059 | PASS |
| GE65_Tot_Drug_Cst audit reports | 14724059.0 | 14724059 | PASS |
| GE65_Tot_Drug_Cst audit blanks | 12070819.0 | 12070819 | PASS |
| GE65_Tot_Drug_Cst specialties reconcile published_records | 26794878.0 | 26794878.0 | PASS |
| GE65_Tot_Drug_Cst specialties reconcile reported_records | 14724059.0 | 14724059.0 | PASS |
| GE65_Tot_Drug_Cst specialties reconcile missing_records | 12070819.0 | 12070819.0 | PASS |
| GE65_Tot_Drug_Cst specialties reconcile reported_65plus | 114668763848.67001 | 114668763848.67 | PASS |
| GE65_Tot_Drug_Cst specialties reconcile matched_overall | 147451837984.56 | 147451837984.56 | PASS |
| GE65_Tot_Drug_Cst specialties reconcile all_overall | 212689454816.12 | 212689454816.12 | PASS |
| GE65_Tot_Benes source rows | 26794878.0 | 26794878 | PASS |
| GE65_Tot_Benes audit hash_flag | 7856121.0 | 7856121 | PASS |
| GE65_Tot_Benes audit star_flag | 15844651.0 | 15844651 | PASS |
| GE65_Tot_Benes audit no_flag | 3094106.0 | 3094106 | PASS |
| GE65_Tot_Benes audit reports | 3094106.0 | 3094106 | PASS |
| GE65_Tot_Benes audit blanks | 23700772.0 | 23700772 | PASS |
| GE65_Tot_Benes specialties reconcile published_records | 26794878.0 | 26794878.0 | PASS |
| GE65_Tot_Benes specialties reconcile reported_records | 3094106.0 | 3094106.0 | PASS |
| GE65_Tot_Benes specialties reconcile missing_records | 23700772.0 | 23700772.0 | PASS |
| age_national mask completeness | True | True | PASS |
| age_national flag completeness | True | True | PASS |
| age_national coverage maximum error | 0.0 | 0 | PASS |
| age_national blank flag partition | True | True | PASS |
| age_national status_mismatches | 0 | 0 | PASS |
| age_national flagged_reported | 0 | 0 | PASS |
| age_national exceeds_overall | 0 | 0 | PASS |
| age_national missing_overall_on_reported | 0 | 0 | PASS |
| age_national all-blank groups keep NULL sums | True | True | PASS |
| age_national beneficiaries used for coverage only | True | True | PASS |
| age_national matched-share maximum error | 0.0 | 0 | PASS |
| age_specialties mask completeness | True | True | PASS |
| age_specialties flag completeness | True | True | PASS |
| age_specialties coverage maximum error | 0.0 | 0 | PASS |
| age_specialties blank flag partition | True | True | PASS |
| age_specialties status_mismatches | 0 | 0 | PASS |
| age_specialties flagged_reported | 0 | 0 | PASS |
| age_specialties exceeds_overall | 0 | 0 | PASS |
| age_specialties missing_overall_on_reported | 0 | 0 | PASS |
| age_specialties all-blank groups keep NULL sums | True | True | PASS |
| age_specialties beneficiaries used for coverage only | True | True | PASS |
| age_specialties matched-share maximum error | 0.0 | 0 | PASS |
| age_drugs mask completeness | True | True | PASS |
| age_drugs flag completeness | True | True | PASS |
| age_drugs coverage maximum error | 0.0 | 0 | PASS |
| age_drugs blank flag partition | True | True | PASS |
| age_drugs status_mismatches | 0 | 0 | PASS |
| age_drugs flagged_reported | 0 | 0 | PASS |
| age_drugs exceeds_overall | 0 | 0 | PASS |
| age_drugs missing_overall_on_reported | 0 | 0 | PASS |
| age_drugs all-blank groups keep NULL sums | True | True | PASS |
| age_drugs beneficiaries used for coverage only | True | True | PASS |
| age_drugs matched-share maximum error | 0.0 | 0 | PASS |
| Selected pairs have every age metric | 20 | 20 | PASS |
| Selected pair row count maximum error | 0 | 0 | PASS |
| Raw, Parquet and database metadata unchanged | True | True | PASS |
