-- A separate reporting mask for each measure keeps the numerator and
-- denominator on the same published rows. SUM preserves all-NULL groups.
CREATE TEMP MACRO age_totals(age_value, overall_value, flag, status, expected_status, additive) AS STRUCT_PACK(
    published_records := COUNT(*),
    reported_records := COUNT(age_value),
    missing_records := COUNT(*) - COUNT(age_value),
    hash_flag := COUNT(*) FILTER (WHERE flag = '#'),
    star_flag := COUNT(*) FILTER (WHERE flag = '*'),
    other_flag := COUNT(*) FILTER (WHERE flag IS NOT NULL AND flag NOT IN ('#', '*')),
    no_flag := COUNT(*) FILTER (WHERE flag IS NULL),
    flagged_missing := COUNT(*) FILTER (WHERE flag IS NOT NULL AND age_value IS NULL),
    unflagged_missing := COUNT(*) FILTER (WHERE flag IS NULL AND age_value IS NULL),
    flagged_reported := COUNT(*) FILTER (WHERE flag IS NOT NULL AND age_value IS NOT NULL),
    reported_zeros := COUNT(*) FILTER (WHERE age_value = 0),
    missing_overall_on_reported := COUNT(*) FILTER (WHERE age_value IS NOT NULL AND overall_value IS NULL),
    exceeds_overall := COUNT(*) FILTER (WHERE age_value > overall_value),
    status_mismatches := COUNT(*) FILTER (WHERE status IS DISTINCT FROM expected_status),
    reported_65plus := FSUM(CASE WHEN additive THEN age_value END),
    matched_overall := FSUM(CASE WHEN additive AND age_value IS NOT NULL THEN overall_value END),
    all_overall := FSUM(CASE WHEN additive THEN overall_value END)
);

CREATE TEMP MACRO class_totals(npi, claims, fills, expenditure) AS STRUCT_PACK(
    published_records := COUNT(*),
    npis := COUNT(DISTINCT npi),
    claims := SUM(claims)::BIGINT,
    fills := FSUM(fills),
    expenditure := FSUM(expenditure),
    cost_per_claim := FSUM(expenditure) / NULLIF(SUM(claims), 0),
    cost_per_fill := FSUM(expenditure) / NULLIF(FSUM(fills), 0)
);
