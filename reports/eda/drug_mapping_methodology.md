# Therapeutic class mapping methodology

**Reference version** · v1 for the 2023 CMS Provider and Drug Parquet  
**Verification sources** · WHO ATC/DDD 2026 and NLM RxNorm release 02-Nov-2026

## From source names to ingredients

A source row identifies a drug by two text fields, `Brnd_Name` and `Gnrc_Name`. DuckDB first lists the distinct pairs containing a target ingredient stem or selected combination name. Stems help catch shortened values. One example is `Trijardy Xr / Empaglifloz/Linaglip/Metformin`, which a search for the full word `linagliptin` misses. Candidate discovery is a review aid. Class membership requires an exact pair in the verified reference.

The scope is the seven requested statins and four requested DPP-4 inhibitors. WHO establishes the ingredient and combination classifications. The RxNorm API supplies a concept identifier and related base ingredients. For example, RxNorm connects atorvastatin calcium to atorvastatin, and both pitavastatin calcium and pitavastatin magnesium to pitavastatin. For combinations, the checked RxNorm multiple-ingredient concept confirms every component. In the Trijardy XR example, the combination concept confirms empagliflozin, linagliptin and metformin, and WHO lists that combination under A10BD27. The table records the WHO page and RxNorm lookup beside each original pair. [WHO statins](https://atcddd.fhi.no/atc_ddd_index/?code=C10AA) · [WHO DPP-4 inhibitors](https://atcddd.fhi.no/atc_ddd_index/?code=A10BH) · [WHO diabetes combinations](https://atcddd.fhi.no/atc_ddd_index/?code=A10BD) · [NLM RxNorm documentation](https://lhncbc-portal.lhcaws-prod-pub.nlm.nih.gov/RxNav/APIs/RxNormAPIs.html)

## Applying the reference

The runner uses [mapping v1](therapeutic_class_mapping_v1.csv) offline. It joins the cleaned Parquet on both original text fields and filters the mapping to verified rows. Salt variants and shortened spellings keep their original source names in the join. The reference records canonical ingredient sets, a target ingredient, an ATC code, a product type and evidence. It does not assign a specific strength, product identifier, or branded or generic status.

For a combination, the full claim and expenditure belong to the combination product. Ingredient-level summaries credit those claims once to the relevant target ingredient and show combination status in the type-specific table. For example, the linagliptin total can include standalone linagliptin and linagliptin-containing combinations, each contributing once. No portion of the cost is allocated separately to each component. Ingredient and product-type shares use the whole verified class as the denominator. The class totals table's shares compare the two verified classes together. NPIs are counted distinctly within each group and can appear in multiple groups or classes.

Any candidate without a verified row appears in the [manual review queue](phase_c_mapping_unresolved.csv). The [review inventory](phase_c_mapping_review.csv) shows the candidate set and its status. A missing match indicates that the workflow did not verify a published pair within its candidate scope. This can reflect publication thresholds or naming. These checks cannot establish market availability.

## Reproducing or updating the mapping

Run `python src/eda_phase_c.py` from the project root to regenerate the candidate inventory and analytical outputs with the frozen lookup. To review a new candidate, check its full source pair, expand any abbreviations using the NLM concept and related ingredient endpoint, and verify the complete ingredient set and ATC code in WHO. Keep ambiguous entries in the review queue. For a reference update, save a new version and reconcile it against Phase A before interpreting any differences.
