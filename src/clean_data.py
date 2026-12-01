
from pathlib import Path
from tempfile import TemporaryDirectory
import duckdb

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "provider_drug"
    / "MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "provider_drug_2023_clean.parquet"
)

DB_PATH = PROJECT_ROOT / "database" / "rxlitics.db"

if not CSV_PATH.exists():
    raise FileNotFoundError(f"Input CSV not found: {CSV_PATH}")

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. CONNECT TO DUCKDB
# ==========================================

con = duckdb.connect(str(DB_PATH))

# Escape file paths for SQL strings
csv_file = CSV_PATH.as_posix().replace("'", "''")

source = f"""
    read_csv(
        '{csv_file}',
        header=true,
        all_varchar=true
    )
"""

# ==========================================
# 3. DEFINE COLUMN TYPES
# ==========================================

integer_columns = [
    "Tot_Clms",
    "Tot_Day_Suply",
    "Tot_Benes",
    "GE65_Tot_Clms",
    "GE65_Tot_Day_Suply",
    "GE65_Tot_Benes"
]

decimal_columns = [
    "Tot_30day_Fills",
    "Tot_Drug_Cst",
    "GE65_Tot_30day_Fills",
    "GE65_Tot_Drug_Cst"
]

numeric_columns = integer_columns + decimal_columns

text_columns = [
    "Prscrbr_NPI",
    "Prscrbr_Last_Org_Name",
    "Prscrbr_First_Name",
    "Prscrbr_City",
    "Prscrbr_State_Abrvtn",
    "Prscrbr_State_FIPS",
    "Prscrbr_Type",
    "Prscrbr_Type_Src",
    "Brnd_Name",
    "Gnrc_Name",
    "GE65_Sprsn_Flag",
    "GE65_Bene_Sprsn_Flag"
]

# ==========================================
# 4. BUILD CLEANING EXPRESSIONS
# ==========================================

expressions = []

# Clean text columns without changing their meaning
for col in text_columns:
    expressions.append(
        f'NULLIF(TRIM("{col}"), \'\') AS "{col}"'
    )

# Reject malformed tokens before BIGINT can round them or a cast can hide them.
for col in numeric_columns:
    integer = col in integer_columns
    dtype = "BIGINT" if integer else "DOUBLE"
    token = f"""NULLIF(TRIM("{col}"), '')"""
    value = f"TRY_CAST({token} AS {dtype})"
    pattern = "[+-]?[0-9]+" if integer else r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)([eE][+-]?[0-9]+)?"
    expressions.append(f"""
        CASE
            WHEN {token} IS NULL THEN NULL
            WHEN regexp_full_match({token}, '{pattern}') AND isfinite({value})
                THEN {value}
            ELSE error('Invalid {col}: ' || {token})
        END AS "{col}"
    """)

# ==========================================
# 5. ADD DATA AVAILABILITY STATUS COLUMNS
# ==========================================

# Overall beneficiary count
expressions.append("""
    CASE
        WHEN NULLIF(TRIM("Tot_Benes"), '') IS NULL
            THEN 'missing_or_suppressed_unknown'
        ELSE 'reported'
    END AS Tot_Benes_Status
""")

# 65+ utilization metrics
for col in [
    "GE65_Tot_Clms",
    "GE65_Tot_30day_Fills",
    "GE65_Tot_Drug_Cst",
    "GE65_Tot_Day_Suply"
]:
    expressions.append(f"""
        CASE
            WHEN NULLIF(TRIM("{col}"), '') IS NOT NULL
                THEN 'reported'
            WHEN NULLIF(TRIM("GE65_Sprsn_Flag"), '') IS NOT NULL
                THEN 'suppression_flag_present'
            ELSE 'missing_flag_unavailable'
        END AS "{col}_Status"
    """)

# 65+ beneficiary count
expressions.append("""
    CASE
        WHEN NULLIF(TRIM("GE65_Tot_Benes"), '') IS NOT NULL
            THEN 'reported'
        WHEN NULLIF(TRIM("GE65_Bene_Sprsn_Flag"), '') IS NOT NULL
            THEN 'suppression_flag_present'
        ELSE 'missing_flag_unavailable'
    END AS GE65_Tot_Benes_Status
""")

# ==========================================
# 6. CREATE CLEANED PARQUET FILE
# ==========================================

select_query = f"""
    SELECT
        {", ".join(expressions)}
    FROM {source}
"""

print("\n========== RXLytics DATA CLEANING ==========")
print("Input:", CSV_PATH)
print("Output:", OUTPUT_PATH)
print("\nCleaning started. Please wait...")

# Publish only after the entire export and basic checks succeed.
with TemporaryDirectory(prefix="rxlytics-clean-", dir=OUTPUT_PATH.parent) as scratch:
    staged_output = Path(scratch) / OUTPUT_PATH.name
    output_file = staged_output.as_posix().replace("'", "''")
    con.execute(f"""
        COPY ({select_query})
        TO '{output_file}'
        (FORMAT PARQUET, COMPRESSION ZSTD)
    """)

    result = con.execute("""
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT Prscrbr_NPI) AS unique_prescribers,
            COUNT(DISTINCT Brnd_Name) AS unique_brand_names,
            COUNT(*) FILTER (WHERE Prscrbr_NPI IS NULL) AS missing_npi
        FROM read_parquet(?)
    """, [str(staged_output)]).fetchone()
    con.close()
    staged_output.replace(OUTPUT_PATH)

print("\nCleaning completed successfully!")
print("\n========== VALIDATING CLEANED DATA ==========")
print("Total records:", f"{result[0]:,}")
print("Unique prescribers:", f"{result[1]:,}")
print("Unique brand names:", f"{result[2]:,}")
print("Missing NPI:", f"{result[3]:,}")

print(
    "Parquet file size (GB):",
    round(OUTPUT_PATH.stat().st_size / (1024 ** 3), 2)
)

print("\nCleaned data saved successfully!")
