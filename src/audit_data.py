"""Audit the 2023 CSV and Parquet with DuckDB. Run python src/audit_data.py."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/provider_drug/MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
CLEAN = ROOT / "data/processed/provider_drug_2023_clean.parquet"
REPORTS = ROOT / "reports"
INTEGERS = (
    "Tot_Clms", "Tot_Day_Suply", "Tot_Benes",
    "GE65_Tot_Clms", "GE65_Tot_Day_Suply", "GE65_Tot_Benes",
)
DECIMALS = (
    "Tot_30day_Fills", "Tot_Drug_Cst", "GE65_Tot_30day_Fills", "GE65_Tot_Drug_Cst",
)
METRICS = INTEGERS + DECIMALS
FLAGS = ("GE65_Sprsn_Flag", "GE65_Bene_Sprsn_Flag")
KEY = "Prscrbr_NPI, Brnd_Name, Gnrc_Name"


def normalized(column):
    return f"NULLIF(TRIM({column}), '')"


def flag_for(metric):
    if metric == "GE65_Tot_Benes":
        return FLAGS[1]
    if metric.startswith("GE65_"):
        return FLAGS[0]
    return "NULL"


def status_for(metric):
    if metric == "Tot_Benes":
        return f"CASE WHEN {metric} IS NULL THEN 'missing_or_suppressed_unknown' ELSE 'reported' END"
    return f"""CASE WHEN {metric} IS NOT NULL THEN 'reported'
        WHEN {flag_for(metric)} IS NOT NULL THEN 'suppression_flag_present'
        ELSE 'missing_flag_unavailable' END"""


def records(con, query):
    cursor = con.execute(query)
    columns = [description[0] for description in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def count(condition):
    return f"count(*) FILTER (WHERE {condition})"


def numeric_audit(con):
    expressions = ["count(*) AS row_count"]
    checks = {}
    for metric in METRICS:
        integer = metric in INTEGERS
        dtype = "BIGINT" if integer else "DOUBLE"
        token = normalized(metric)
        value = f"TRY_CAST({token} AS {dtype})"
        # Check the source token itself because BIGINT casts can round decimals.
        pattern = "[+-]?[0-9]+" if integer else r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?"
        valid = f"regexp_full_match({token}, '{pattern}')"
        marker = f"{token} IN ('#', '*')"
        malformed = f"{token} IS NOT NULL AND NOT ({marker}) AND NOT {valid}"
        conversion = f"{valid} AND ({value} IS NULL OR NOT isfinite({value}))"
        checks[metric] = {
            "null_source": f"{token} IS NULL",
            "literal_marker": marker,
            "invalid_format": malformed,
            "decimal_or_exponent_in_integer": (
                f"{malformed} AND TRY_CAST({token} AS DOUBLE) IS NOT NULL"
                f" AND regexp_matches({token}, '[.eE]')" if integer else "FALSE"
            ),
            "overflow_or_nonfinite": conversion,
            "negative": f"{valid} AND {value} < 0",
        }
        for name, condition in checks[metric].items():
            expressions.append(f"{count(condition)} AS {metric}_{name}")
            if name != "null_source":
                expressions.extend(
                    f"{aggregate}({token}) FILTER (WHERE {condition}) AS {metric}_{name}_{aggregate}_example"
                    for aggregate in ("min", "max")
                )
    result = records(con, f"SELECT {', '.join(expressions)} FROM raw")[0]
    return result.pop("row_count"), {
        metric: {key.removeprefix(metric + "_"): value for key, value in result.items()
                 if key.startswith(metric + "_")}
        for metric in METRICS
    }


def group_summary(con, source, key):
    return records(con, f"""
        SELECT count(*) AS groups, count(*) FILTER (WHERE n > 1) AS repeated_groups,
               coalesce(sum(n) FILTER (WHERE n > 1), 0) AS rows_in_repeated_groups,
               sum(n - 1) AS extra_rows, max(n) AS largest_group
        FROM (SELECT count(*) AS n FROM {source} GROUP BY {key})
    """)[0]


def signature(con, source, columns):
    row_hash = f"hash({', '.join(columns)})"
    return records(con, f"""
        SELECT count(*) AS rows, sum({row_hash}) AS hash_sum,
               bit_xor({row_hash}) AS hash_xor FROM {source}
    """)[0]


def audit(con):
    con.read_csv(str(RAW), header=True, all_varchar=True).create_view("raw")
    con.read_parquet(str(CLEAN)).create_view("clean")
    raw_schema = records(con, "DESCRIBE raw")
    clean_schema = records(con, "DESCRIBE clean")
    columns = [field["column_name"] for field in raw_schema]
    statuses = [metric for metric in METRICS if metric == "Tot_Benes" or metric.startswith("GE65_")]
    projection = []
    expected_types = {}
    for column in columns:
        token = normalized(column)
        dtype = "BIGINT" if column in INTEGERS else "DOUBLE" if column in DECIMALS else "VARCHAR"
        projection.append(f"CAST({token} AS {dtype}) AS {column}")
        expected_types[column] = dtype
    expected_types.update({f"{metric}_Status": "VARCHAR" for metric in statuses})
    con.execute(f"CREATE VIEW expected AS SELECT {', '.join(projection)} FROM raw")

    print("Checking source numeric tokens", flush=True)
    raw_rows, numeric = numeric_audit(con)
    print("Checking cleaned values, availability and business rules", flush=True)
    ranges = {}
    availability = {}
    for metric in METRICS:
        flag = flag_for(metric)
        ranges[metric] = records(con, f"""
            SELECT min({metric}) AS minimum, max({metric}) AS maximum,
                   approx_quantile({metric}, 0.99) AS p99,
                   {count(f'{metric} < 0')} AS negative,
                   {count(f'{metric} = 0')} AS zero,
                   {count(f'{metric} IS NOT NULL AND NOT isfinite({metric})')} AS nonfinite
            FROM clean
        """)[0]
        status = f"{metric}_Status" if metric in statuses else "NULL"
        availability[metric] = records(con, f"""
            SELECT {flag} AS flag, {status} AS status, count({metric}) AS reported,
                   count(*) - count({metric}) AS nulls
            FROM clean GROUP BY ALL ORDER BY flag NULLS FIRST, status NULLS FIRST
        """)
    mismatches = records(con, "SELECT " + ", ".join(
        f"{count(f'{metric}_Status IS DISTINCT FROM ({status_for(metric)})')} AS {metric}"
        for metric in statuses
    ) + " FROM clean")[0]
    relationships = {}
    for older in (metric for metric in METRICS if metric.startswith("GE65_")):
        total = older.removeprefix("GE65_")
        comparable = f"{older} IS NOT NULL AND {total} IS NOT NULL"
        relationships[older] = records(con, f"""
            SELECT {count(comparable)} AS comparable,
                   {count(f'{older} > {total}')} AS exceeds_total,
                   max({older} - {total}) FILTER (WHERE {older} > {total}) AS max_excess
            FROM clean
        """)[0]

    print("Checking source preservation and duplicate candidates", flush=True)
    conversion_issues = ("literal_marker", "invalid_format", "overflow_or_nonfinite")
    source_converts_cleanly = not any(
        result[issue] for result in numeric.values() for issue in conversion_issues
    )
    raw_signature = signature(con, "expected", columns) if source_converts_cleanly else None
    clean_signature = signature(con, "clean", columns)
    # Exact duplicates must share the same normalized NPI, brand and generic key.
    # Check full original rows only for repeated keys.
    triplet = group_summary(con, "clean", KEY)
    raw_key = ", ".join(normalized(column) for column in KEY.split(", "))
    raw_triplet = group_summary(con, "raw", raw_key)
    raw_duplicates = {"repeated_groups": 0, "rows_in_repeated_groups": 0, "extra_rows": 0}
    if raw_triplet["repeated_groups"]:
        con.execute(f"CREATE VIEW raw_keys AS SELECT *, ({raw_key}) AS candidate_key FROM raw")
        con.execute("""CREATE TEMP TABLE repeated_keys AS
            SELECT candidate_key FROM raw_keys GROUP BY candidate_key HAVING count(*) > 1""")
        raw_duplicates = group_summary(
            con, "(SELECT raw_keys.* FROM raw_keys SEMI JOIN repeated_keys "
                 "ON raw_keys.candidate_key IS NOT DISTINCT FROM repeated_keys.candidate_key)",
            ", ".join(columns),
        )
    brand_pair = group_summary(con, "clean", "Prscrbr_NPI, Brnd_Name")
    brand_examples = records(con, """
        SELECT Prscrbr_NPI, Brnd_Name, count(*) AS rows, count(DISTINCT Gnrc_Name) AS generics,
               min(Gnrc_Name) AS first_generic, max(Gnrc_Name) AS last_generic
        FROM clean GROUP BY Prscrbr_NPI, Brnd_Name HAVING count(*) > 1
        ORDER BY rows DESC, Prscrbr_NPI, Brnd_Name LIMIT 5
    """) if brand_pair["repeated_groups"] else []
    identifiers = records(con, """
        SELECT count(DISTINCT Prscrbr_NPI) AS npis, count(DISTINCT Brnd_Name) AS brands,
               count(*) - count(Prscrbr_NPI) AS missing_npi,
               count(*) - count(Prscrbr_State_FIPS) AS missing_fips,
               count(*) - count(Prscrbr_Type) AS missing_type,
               count(*) FILTER (WHERE NOT regexp_full_match(Prscrbr_NPI, '[0-9]{10}')) AS malformed_npi,
               count(*) FILTER (WHERE NOT regexp_full_match(Prscrbr_State_FIPS, '[0-9]{2}')) AS non_two_digit_fips,
               count(*) FILTER (WHERE starts_with(Prscrbr_State_FIPS, '0')) AS leading_zero_fips
        FROM clean
    """)[0]
    return {
        "duckdb_version": duckdb.__version__, "raw_rows": raw_rows,
        "raw_schema": raw_schema, "clean_schema": clean_schema,
        "schema_matches": {f["column_name"]: f["column_type"] for f in clean_schema} == expected_types,
        "raw_normalized_signature": raw_signature, "clean_signature": clean_signature,
        "signatures_match": raw_signature == clean_signature if source_converts_cleanly else None,
        "identifiers": identifiers, "numeric_source": numeric, "numeric_ranges": ranges,
        "availability": availability, "status_mismatches": mismatches,
        "age65_relationships": relationships,
        "duplicates": {"raw_exact": raw_duplicates, "raw_normalized_triplet": raw_triplet,
                       "clean_triplet": triplet, "clean_brand_pair": brand_pair,
                       "brand_pair_examples": brand_examples,
                       "clean_npi": group_summary(con, "clean", "Prscrbr_NPI")},
    }


def main():
    with TemporaryDirectory(prefix="rxlytics-audit-") as scratch, duckdb.connect() as con:
        con.execute("SET threads = 4")
        con.execute("SET memory_limit = '2GB'")
        con.execute("SET preserve_insertion_order = false")
        con.execute("SET temp_directory = ?", [scratch])
        report = audit(con)
    path = REPORTS / "provider_drug_2023_audit.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
