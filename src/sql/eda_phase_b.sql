-- Census USPS/FIPS pairs for 50 states, DC and five island areas.
CREATE TEMP TABLE geography_reference AS
SELECT split_part(code, ':', 1) AS abbreviation, split_part(code, ':', 2) AS fips
FROM unnest(string_split(
 'AL:01 AK:02 AZ:04 AR:05 CA:06 CO:08 CT:09 DE:10 DC:11 FL:12 GA:13 HI:15 ID:16 IL:17 IN:18 IA:19 KS:20 KY:21 LA:22 ME:23 MD:24 MA:25 MI:26 MN:27 MS:28 MO:29 MT:30 NE:31 NV:32 NH:33 NJ:34 NM:35 NY:36 NC:37 ND:38 OH:39 OK:40 OR:41 PA:42 RI:44 SC:45 SD:46 TN:47 TX:48 UT:49 VT:50 VA:51 WA:53 WV:54 WI:55 WY:56 AS:60 GU:66 MP:69 PR:72 VI:78', ' '
)) AS t(code);

CREATE TEMP VIEW geography AS
SELECT abbreviation, observed.fips,
       CASE WHEN abbreviation IS NULL THEN 'missing abbreviation'
            WHEN r.fips = observed.fips AND r.fips < '60' THEN 'state or DC'
            WHEN r.fips = observed.fips THEN 'US island area'
            WHEN r.fips IS NOT NULL AND observed.fips IS NULL THEN 'missing FIPS'
            WHEN r.fips IS NOT NULL THEN 'FIPS mismatch'
            WHEN abbreviation IN ('AA','AE','AP','XX','ZZ','FM','MH','PW')
                THEN 'non-state source code'
            ELSE 'unmapped abbreviation' END AS geography_status,
       r.fips AS reference_fips, published_records, claims, expenditure, fills
FROM (
    SELECT Prscrbr_State_Abrvtn AS abbreviation, Prscrbr_State_FIPS AS fips,
           COUNT(*) AS published_records, SUM(Tot_Clms)::BIGINT AS claims,
           FSUM(Tot_Drug_Cst) AS expenditure, FSUM(Tot_30day_Fills) AS fills
    FROM published GROUP BY ALL
) observed LEFT JOIN geography_reference r USING (abbreviation);

CREATE TEMP VIEW activity AS
SELECT Prscrbr_NPI AS npi,
       COALESCE(Prscrbr_State_Abrvtn, 'Unknown') AS state,
       COALESCE(Prscrbr_Type, 'Unknown') AS specialty,
       COALESCE(Prscrbr_Type_Src, 'Unknown') AS specialty_source,
       Brnd_Name AS brand_name, Gnrc_Name AS generic_name,
       Tot_Clms AS claims, Tot_Drug_Cst AS expenditure, Tot_30day_Fills AS fills
FROM published;

-- Audited grain is unique by NPI and both drug names. Count rows per NPI
-- to count name pairs without maintaining millions of distinct strings.
CREATE TEMP TABLE providers AS
SELECT npi, SUM(claims)::BIGINT AS claims, FSUM(expenditure) AS expenditure,
       FSUM(fills) AS fills, COUNT(*) AS drug_pairs,
       COUNT(DISTINCT state) AS state_count,
       COUNT(DISTINCT specialty) AS specialty_count
FROM activity GROUP BY npi;

CREATE TEMP TABLE ranked_providers AS
SELECT claims, ROW_NUMBER() OVER (ORDER BY claims DESC, npi) AS provider_rank,
       SUM(claims) OVER (ORDER BY claims DESC, npi ROWS UNBOUNDED PRECEDING)::BIGINT
           AS cumulative_claims
FROM providers;

-- At each integer percentile, take ceil(percentile * N / 100) providers.
-- Keep the actual provider count and share so rounding is visible.
CREATE TEMP VIEW concentration AS
WITH totals AS (SELECT COUNT(*) AS n, SUM(claims) AS claims FROM providers),
cutoffs AS (
    SELECT pct, (pct * n + 99) // 100 AS providers_included, n, claims FROM totals, range(101) AS p(pct)
)
SELECT pct, providers_included, providers_included / NULLIF(n, 0) AS provider_share,
       COALESCE(cumulative_claims, 0) AS cumulative_claims,
       COALESCE(cumulative_claims, 0) / NULLIF(c.claims, 0) AS claims_share
FROM cutoffs c LEFT JOIN ranked_providers r ON c.providers_included = r.provider_rank;
