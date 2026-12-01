
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "provider_drug"
    / "MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
)

con = duckdb.connect()

source = "read_csv(?, all_varchar=true, header=true)"

# Columns we need to investigate
columns = [
    "Tot_Benes",
    "GE65_Sprsn_Flag",
    "GE65_Tot_Clms",
    "GE65_Tot_30day_Fills",
    "GE65_Tot_Drug_Cst",
    "GE65_Tot_Day_Suply",
    "GE65_Bene_Sprsn_Flag",
    "GE65_Tot_Benes",
]

print("\n========== FLAG VALUE DISTRIBUTION ==========")

for col in ["GE65_Sprsn_Flag", "GE65_Bene_Sprsn_Flag"]:

    query = f"""
        SELECT
            COALESCE(NULLIF(TRIM("{col}"), ''), '<NULL>') AS flag_value,
            COUNT(*) AS records
        FROM {source}
        GROUP BY 1
        ORDER BY records DESC
    """

    result = con.execute(query, [str(CSV_PATH)]).fetchdf()

    print(f"\n{col}")
    print(result.to_string(index=False))


print("\n========== SUPPRESSION MARKERS IN ALL TARGET COLUMNS ==========")

for col in columns:

    query = f"""
        SELECT
            COUNT(*) FILTER (
                WHERE TRIM("{col}") = '#'
            ) AS hash_count,

            COUNT(*) FILTER (
                WHERE TRIM("{col}") = '*'
            ) AS star_count,

            COUNT(*) FILTER (
                WHERE "{col}" IS NULL OR TRIM("{col}") = ''
            ) AS missing_count

        FROM {source}
    """

    result = con.execute(query, [str(CSV_PATH)]).fetchone()

    print(
        f"{col}: #={result[0]:,}, "
        f"*={result[1]:,}, "
        f"Missing={result[2]:,}"
    )


print("\n========== RECORDS WITH MISSING PRESCRIBER INFORMATION ==========")

query = f"""
    SELECT *
    FROM {source}
    WHERE
        "Prscrbr_State_FIPS" IS NULL
        OR "Prscrbr_Type" IS NULL
    LIMIT 10
"""

result = con.execute(query, [str(CSV_PATH)]).fetchdf()

print(result.to_string(index=False))

print("\nInvestigation completed!")

con.close()
