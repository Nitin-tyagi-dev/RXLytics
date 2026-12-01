
from pathlib import Path
import duckdb

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "provider_drug"
    / "MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
)

REPORT_PATH = PROJECT_ROOT / "reports" / "data_quality_report.csv"

if not CSV_PATH.exists():
    raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()

# Read original values without automatically converting data types
source = "read_csv(?, all_varchar=true, header=true)"

# Columns that should contain numeric values
numeric_columns = {
    "Tot_Clms": "BIGINT",
    "Tot_30day_Fills": "DOUBLE",
    "Tot_Day_Suply": "BIGINT",
    "Tot_Drug_Cst": "DOUBLE",
    "Tot_Benes": "BIGINT",
    "GE65_Tot_Clms": "BIGINT",
    "GE65_Tot_30day_Fills": "DOUBLE",
    "GE65_Tot_Drug_Cst": "DOUBLE",
    "GE65_Tot_Day_Suply": "BIGINT",
    "GE65_Tot_Benes": "BIGINT",
}

# All columns found during initial inspection
columns = [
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
    "Tot_Clms",
    "Tot_30day_Fills",
    "Tot_Day_Suply",
    "Tot_Drug_Cst",
    "Tot_Benes",
    "GE65_Sprsn_Flag",
    "GE65_Tot_Clms",
    "GE65_Tot_30day_Fills",
    "GE65_Tot_Drug_Cst",
    "GE65_Tot_Day_Suply",
    "GE65_Bene_Sprsn_Flag",
    "GE65_Tot_Benes",
]

# Build quality checks dynamically
expressions = ["COUNT(*) AS total_records"]

for col in columns:
    expressions.append(
        f"""COUNT(*) FILTER (
            WHERE "{col}" IS NULL OR TRIM("{col}") = ''
        ) AS "{col}_missing" """
    )

# Count suppression markers in numeric fields
for col in numeric_columns:
    expressions.append(
        f"""COUNT(*) FILTER (
            WHERE TRIM("{col}") IN ('#', '*')
        ) AS "{col}_suppressed_marker" """
    )

# Count non-missing, non-suppressed values
# that cannot be converted to their expected numeric type
for col, dtype in numeric_columns.items():
    expressions.append(
        f"""COUNT(*) FILTER (
            WHERE "{col}" IS NOT NULL
              AND TRIM("{col}") <> ''
              AND TRIM("{col}") NOT IN ('#', '*')
              AND TRY_CAST(TRIM("{col}") AS {dtype}) IS NULL
        ) AS "{col}_invalid_numeric" """
    )

query = f"""
    SELECT
        {", ".join(expressions)}
    FROM {source}
"""

print("\n========== DATA QUALITY REPORT ==========")
print("Scanning the CSV. This may take a few minutes...")

report = con.execute(query, [str(CSV_PATH)]).fetchdf()

print("\nTotal records:", f"{int(report.iloc[0]['total_records']):,}")

# Convert the wide report into a readable CSV
report.to_csv(REPORT_PATH, index=False)

print("\n========== MISSING VALUE COUNTS ==========")

for col in columns:
    value = int(report.iloc[0][f"{col}_missing"])
    print(f"{col}: {value:,}")

print("\n========== SUPPRESSION MARKERS ==========")

for col in numeric_columns:
    value = int(report.iloc[0][f"{col}_suppressed_marker"])
    if value > 0:
        print(f"{col}: {value:,}")

print("\n========== INVALID NUMERIC VALUES ==========")

for col in numeric_columns:
    value = int(report.iloc[0][f"{col}_invalid_numeric"])
    print(f"{col}: {value:,}")

print("\nReport saved at:")
print(REPORT_PATH)

print("\nData quality inspection completed!")

con.close()
