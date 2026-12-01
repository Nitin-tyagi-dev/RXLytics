from pathlib import Path
import duckdb

# to locate RXLytics project folder
PROJECT_ROOT = Path(__file__).resolve().parents[1]


CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "provider_drug"
    / "MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
)

DB_PATH = PROJECT_ROOT / "database" / "rxlitics.db"

# check weather the csv exists 
if not CSV_PATH.exists() :
    raise FileNotFoundError(f"CSV not found : {CSV_PATH}")   


DB_PATH.parent.mkdir(parents=True , exist_ok=True)

# connect to duckDB

con = duckdb.connect(str(DB_PATH))

print("\n========== FILE INFORMATION ==========")
print("File:", CSV_PATH.name)
print("Size (GB):", round(CSV_PATH.stat().st_size / (1024 ** 3), 2))

# Preserve all values as strings during initial inspection
query = """
    read_csv(?, all_varchar=true, header=true)
"""

print("\n========== COLUMN INFORMATION ==========")

schema = con.execute(
    f"DESCRIBE SELECT * FROM {query}",
    [str(CSV_PATH)]
).fetchdf()

print(schema.to_string(index=False))

print("\n========== FIRST 10 RECORDS ==========")

sample = con.execute(
    f"SELECT * FROM {query} LIMIT 10",
    [str(CSV_PATH)]
).fetchdf()

print(sample.to_string(index=False))

print("\n========== TOTAL RECORD COUNT ==========")

count = con.execute(
    f"SELECT COUNT(*) FROM {query}",
    [str(CSV_PATH)]
).fetchone()[0]

print(f"Total records: {count:,}")

print("\nInspection completed successfully!")

con.close()
