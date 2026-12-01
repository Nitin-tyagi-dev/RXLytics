-- Scan the source directly for an independent baseline and check completeness
-- before calculating ratios. Missing inputs would require a reviewed policy.
CREATE TEMP TABLE baseline AS
SELECT COUNT(*) AS published_records,
       COUNT(DISTINCT Prscrbr_NPI) AS unique_npis,
       COUNT(DISTINCT Brnd_Name) AS distinct_brand_labels,
       COUNT(DISTINCT (Brnd_Name, Gnrc_Name)) AS distinct_name_pairs,
       SUM(Tot_Clms) AS claims,
       FSUM(Tot_30day_Fills) AS fills,
       SUM(Tot_Day_Suply) AS days_supplied,
       FSUM(Tot_Drug_Cst) AS expenditure,
       COUNT(*) FILTER (WHERE Prscrbr_NPI IS NULL OR Brnd_Name IS NULL
          OR Gnrc_Name IS NULL OR Tot_Clms IS NULL OR Tot_30day_Fills IS NULL
          OR Tot_Day_Suply IS NULL OR Tot_Drug_Cst IS NULL) AS incomplete_rows,
       COUNT(*) FILTER (WHERE Tot_Clms <= 0 OR Tot_30day_Fills <= 0
          OR Tot_Day_Suply < 0 OR Tot_Drug_Cst < 0
          OR NOT isfinite(Tot_30day_Fills) OR NOT isfinite(Tot_Drug_Cst)) AS invalid_rows
FROM published;

-- Group once by both source drug names. FSUM reduces floating-point
-- summation error for DOUBLE columns without modifying the source.
CREATE TEMP TABLE drugs AS
SELECT Brnd_Name AS brand_name, Gnrc_Name AS generic_name,
       COUNT(*) AS published_records, SUM(Tot_Clms)::BIGINT AS claims,
       FSUM(Tot_30day_Fills) AS fills, SUM(Tot_Day_Suply)::BIGINT AS days_supplied,
       FSUM(Tot_Drug_Cst) AS expenditure
FROM published
GROUP BY Brnd_Name, Gnrc_Name;

-- Rank the entire population before selecting display rows. Share uses
-- all drug pairs. Unit costs use total dollars over total units.
CREATE TEMP VIEW drug_metrics AS
SELECT *,
       ROW_NUMBER() OVER (ORDER BY claims DESC, brand_name, generic_name) AS claims_rank,
       ROW_NUMBER() OVER (ORDER BY expenditure DESC, brand_name, generic_name) AS expenditure_rank,
       expenditure / NULLIF(FSUM(expenditure) OVER (), 0) AS expenditure_share,
       expenditure / NULLIF(claims, 0) AS cost_per_claim,
       expenditure / NULLIF(fills, 0) AS cost_per_fill
FROM drugs;
