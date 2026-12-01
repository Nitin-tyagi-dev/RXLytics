
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_PATH = (
    PROJECT_ROOT / "data" / "raw" / "provider_drug"
    / "MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
)

CLEAN_PATH = (
    PROJECT_ROOT / "data" / "processed"
    / "provider_drug_2023_clean.parquet"
)

if not CLEAN_PATH.exists():
    raise FileNotFoundError(f"Cleaned file not found: {CLEAN_PATH}")

con = duckdb.connect()

print("\n========== 1. PARQUET SCHEMA ==========")

schema = con.execute(
    "DESCRIBE SELECT * FROM read_parquet(?)",
    [str(CLEAN_PATH)]
).fetchdf()

print(schema.to_string(index=False))

print("\n========== 2. RECORD COUNT ==========")

clean_count = con.execute(
    "SELECT COUNT(*) FROM read_parquet(?)",
    [str(CLEAN_PATH)]
).fetchone()[0]

print(f"Cleaned records: {clean_count:,}")

if RAW_PATH.exists():
    raw_count = con.execute(
        "SELECT COUNT(*) FROM read_csv(?, all_varchar=true, header=true)",
        [str(RAW_PATH)]
    ).fetchone()[0]

    print(f"Original records: {raw_count:,}")
    print("Record counts match:", raw_count == clean_count)

print("\n========== 3. MISSING VALUES ==========")

columns = schema["column_name"].tolist()

expressions = []

for col in columns:
    expressions.append(
        f'COUNT(*) FILTER (WHERE "{col}" IS NULL) AS "{col}"'
    )

null_query = f"""
    SELECT {", ".join(expressions)}
    FROM read_parquet(?)
"""

nulls = con.execute(null_query, [str(CLEAN_PATH)]).fetchdf()

for col in columns:
    value = int(nulls.iloc[0][col])
    print(f"{col}: {value:,}")

print("\n========== 4. NUMERIC VALUE CHECKS ==========")

numeric_columns = [
    "Tot_Clms",
    "Tot_30day_Fills",
    "Tot_Day_Suply",
    "Tot_Drug_Cst",
    "Tot_Benes",
    "GE65_Tot_Clms",
    "GE65_Tot_30day_Fills",
    "GE65_Tot_Drug_Cst",
    "GE65_Tot_Day_Suply",
    "GE65_Tot_Benes",
]

available = set(columns)

for col in numeric_columns:
    if col not in available:
        print(f"{col}: NOT FOUND")
        continue

    result = con.execute(
        f"""
        SELECT
            COUNT(*) FILTER (WHERE "{col}" < 0) AS negative_count,
            MIN("{col}") AS minimum_value,
            MAX("{col}") AS maximum_value
        FROM read_parquet(?)
        """,
        [str(CLEAN_PATH)]
    ).fetchone()

    print(
        f"{col}: negative={result[0]:,}, "
        f"min={result[1]}, max={result[2]}"
    )

print("\n========== 5. SUPPRESSION FLAGS ==========")

for col in ["GE65_Sprsn_Flag", "GE65_Bene_Sprsn_Flag"]:
    if col not in available:
        print(f"{col}: NOT FOUND")
        continue

    result = con.execute(
        f"""
        SELECT
            COALESCE(CAST("{col}" AS VARCHAR), '<NULL>') AS flag,
            COUNT(*) AS records
        FROM read_parquet(?)
        GROUP BY 1
        ORDER BY records DESC
        """,
        [str(CLEAN_PATH)]
    ).fetchdf()

    print(f"\n{col}")
    print(result.to_string(index=False))

print("\n========== VALIDATION COMPLETED ==========")

con.close()
