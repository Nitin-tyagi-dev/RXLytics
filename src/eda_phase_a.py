"""Build the Phase A tables, charts and reconciliation report from Parquet."""
import json
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import shorten

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/provider_drug/MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
PARQUET = ROOT / "data/processed/provider_drug_2023_clean.parquet"
DATABASE = ROOT / "database/rxlitics.db"
OUTPUT = ROOT / "reports/eda"
TOP = 15
MIN_VOLUME = 10_000
TOLERANCE = 0.001
METRICS = {
    "published_records": ("Published provider-drug records", "count"),
    "unique_npis": ("Distinct prescriber NPIs", "count"),
    "distinct_name_pairs": ("Distinct drug name pairs", "count"),
    "claims": ("Prescription claims", "claims"),
    "fills": ("Standardized 30-day fills", "fills"),
    "days_supplied": ("Days supplied", "days"),
    "expenditure": ("Aggregate drug expenditure", "USD"),
    "cost_per_claim": ("Weighted cost per claim", "USD"),
    "cost_per_fill": ("Weighted cost per standardized fill", "USD"),
}


def snapshot():
    return {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in (RAW, PARQUET, DATABASE)}


def close(a, b, tolerance=TOLERANCE):
    return isclose(a, b, rel_tol=0, abs_tol=tolerance)


def fetch_one(con, sql, params=None):
    cursor = con.execute(sql, params)
    return dict(zip((column[0] for column in cursor.description), cursor.fetchone()))


def analyze(con):
    baseline = fetch_one(con, "SELECT * FROM baseline")
    if baseline["incomplete_rows"] or baseline["invalid_rows"]:
        raise ValueError("Source has missing or invalid Phase A fields. Review before publishing.")
    # Divide totals directly so high-volume rows get their proper weight.
    baseline["cost_per_claim"] = baseline["expenditure"] / baseline["claims"]
    baseline["cost_per_fill"] = baseline["expenditure"] / baseline["fills"]
    grouped = fetch_one(con, """
        SELECT COUNT(*) AS distinct_name_pairs, SUM(published_records) AS published_records,
               SUM(claims) AS claims, FSUM(fills) AS fills, SUM(days_supplied) AS days_supplied,
               FSUM(expenditure) AS expenditure,
               COUNT(*) FILTER (WHERE claims >= ?) AS claim_rank_eligible,
               COUNT(*) FILTER (WHERE fills >= ?) AS fill_rank_eligible
        FROM drugs
    """, [MIN_VOLUME, MIN_VOLUME])
    tables = {"drug_metrics": con.execute("""
        SELECT * FROM drug_metrics ORDER BY claims_rank
    """).fetchdf()}
    # Compare the two national top lists using all published activity as the denominator.
    tables["ranking_comparison"] = con.execute("""
        SELECT COUNT(*) FILTER (WHERE claims_rank <= $top AND expenditure_rank <= $top) AS overlap,
               SUM(claims) FILTER (WHERE claims_rank <= $top) / NULLIF(SUM(claims), 0)
                   AS top_claims_share_of_claims,
               FSUM(expenditure_share) FILTER (WHERE claims_rank <= $top)
                   AS top_claims_share_of_expenditure,
               FSUM(expenditure_share) FILTER (WHERE expenditure_rank <= $top)
                   AS top_expenditure_share_of_expenditure
        FROM drug_metrics
    """, {"top": TOP}).fetchdf()
    for name, order, denominator in (
        ("top_claims", "claims_rank", None),
        ("top_expenditure", "expenditure_rank", None),
        ("top_cost_per_claim", "cost_per_claim DESC, brand_name, generic_name", "claims"),
        ("top_cost_per_fill", "cost_per_fill DESC, brand_name, generic_name", "fills"),
    ):
        # Apply each threshold to its own denominator before taking the top 15.
        where = f"WHERE {denominator} >= ?" if denominator else ""
        params = [MIN_VOLUME, TOP] if denominator else [TOP]
        tables[name] = con.execute(
            f"SELECT * FROM drug_metrics {where} ORDER BY {order} LIMIT ?", params
        ).fetchdf()
    return baseline, grouped, tables


def validate(baseline, grouped, tables, files_unchanged):
    audit = json.loads((ROOT / "reports/provider_drug_2023_audit.json").read_text(encoding="utf-8"))
    checks = []

    def add(label, actual, expected, tolerance=0):
        passed = close(actual, expected, tolerance) if tolerance else actual == expected
        checks.append((label, str(actual), str(expected), bool(passed)))

    for key, target in {
        "published_records": audit["raw_rows"],
        "unique_npis": audit["identifiers"]["npis"],
        "distinct_brand_labels": audit["identifiers"]["brands"],
    }.items():
        add(f"Audit baseline {key}", baseline[key], target)
    for key in ("published_records", "distinct_name_pairs", "claims", "fills", "days_supplied", "expenditure"):
        add(f"Grouped versus source {key}", grouped[key], baseline[key],
            TOLERANCE if key in {"fills", "expenditure"} else 0)
    for key in ("incomplete_rows", "invalid_rows"):
        add(key, baseline[key], 0)

    drug = tables["drug_metrics"]
    add("Duplicate drug name pairs", int(drug.duplicated(["brand_name", "generic_name"]).sum()), 0)
    add("Expenditure shares sum to one", float(drug.expenditure_share.sum()), 1, 1e-10)
    for key, numerator, denominator in (
        ("cost_per_claim", "expenditure", "claims"),
        ("cost_per_fill", "expenditure", "fills"),
        ("expenditure_share", "expenditure", None),
    ):
        expected = drug[numerator] / (drug[denominator] if denominator else baseline["expenditure"])
        add(f"Maximum absolute error for {key}", float((drug[key] - expected).abs().max()), 0, 1e-8)
    for key in ("claims", "fills"):
        weighted = float((drug[f"cost_per_{'claim' if key == 'claims' else 'fill'}"] * drug[key]).sum()
                         / grouped[key])
        add(f"Weighted drug-level ratio versus overall {key}", weighted,
            baseline[f"cost_per_{'claim' if key == 'claims' else 'fill'}"], 1e-8)

    keys = ["brand_name", "generic_name"]
    for metric, rank in (("claims", "claims_rank"), ("expenditure", "expenditure_rank")):
        ordered = drug.sort_values([metric, *keys], ascending=[False, True, True])
        add(f"Full {metric} rank sequence", ordered[rank].tolist() == list(range(1, len(drug) + 1)), True)
    for name, metric, denominator in (
        ("top_claims", "claims", None), ("top_expenditure", "expenditure", None),
        ("top_cost_per_claim", "cost_per_claim", "claims"), ("top_cost_per_fill", "cost_per_fill", "fills"),
    ):
        eligible = drug[drug[denominator] >= MIN_VOLUME] if denominator else drug
        expected = eligible.sort_values([metric, *keys], ascending=[False, True, True]).head(TOP)
        add(f"{name} matches independently sorted eligible pairs",
            tables[name][keys].values.tolist() == expected[keys].values.tolist(), True)
        if denominator:
            add(f"{name} threshold violations", int((tables[name][denominator] < MIN_VOLUME).sum()), 0)
    add("Source and existing database size and modification time unchanged", files_unchanged, True)
    return checks


def charts(baseline, tables):
    fig, ax = plt.subplots(figsize=(10, 4.3))
    ax.axis("off")
    cells = []
    for key, (label, unit) in METRICS.items():
        value = baseline[key]
        display = f"${value:,.2f}" if unit == "USD" else f"{value:,.1f}" if unit == "fills" else f"{value:,}"
        cells.append([label, display])
    table = ax.table(cellText=cells, colLabels=["Measure", "2023 published total or average"],
                     colWidths=[0.55, 0.45], cellLoc="left", loc="center")
    table.scale(1, 1.55)
    for (row, _), cell in table.get_celld().items():
        cell.set_edgecolor("white")
        cell.set_facecolor("#dceeea" if row == 0 else "#f2f6f7" if row % 2 else "white")
    ax.set_title("Published Medicare Part D activity", loc="left", weight="bold")
    fig.savefig(OUTPUT / "overall_kpis.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    configs = (
        ("top_claims", "claims", 1e6, "Prescription claims (millions)", "Leading drug name pairs by claims"),
        ("top_expenditure", "expenditure", 1e6, "Aggregate drug expenditure (USD millions)", "Leading drug name pairs by expenditure"),
        ("top_cost_per_claim", "cost_per_claim", 1, "USD per claim", f"Highest costs per claim among pairs with at least {MIN_VOLUME:,} claims"),
        ("top_cost_per_fill", "cost_per_fill", 1, "USD per standardized 30-day fill", f"Highest costs per fill among pairs with at least {MIN_VOLUME:,} fills"),
    )
    for name, metric, divisor, xlabel, title in configs:
        df = tables[name].iloc[::-1]
        labels = [
            shorten(f"{row.brand_name} / {row.generic_name}" if row.brand_name != row.generic_name
                    else row.brand_name, width=53, placeholder="...")
            for row in df.itertuples()
        ]
        fig, ax = plt.subplots(figsize=(12, 7))
        bars = ax.barh(range(len(df)), df[metric] / divisor, color="#146e68")
        ax.set_yticks(range(len(df)), labels)
        ax.set_xlabel(xlabel)
        ax.set_title(title, loc="left", weight="bold")
        ax.bar_label(bars, fmt="{:,.1f}" if divisor > 1 else "{:,.0f}", padding=4)
        ax.margins(x=0.16)
        ax.set_axisbelow(True)
        ax.grid(axis="x", alpha=0.18)
        ax.spines[["top", "right", "left"]].set_visible(False)
        fig.text(0.01, 0.01, "2023 CMS Medicare Part D Provider and Drug. Full names and ranking figures are in the companion CSV.", fontsize=8)
        fig.tight_layout(rect=(0, 0.035, 1, 1))
        fig.savefig(OUTPUT / f"{name}.png", dpi=160)
        plt.close(fig)


def main():
    before = snapshot()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUTPUT, prefix="duckdb-spill-") as scratch, duckdb.connect() as con:
        con.execute("SET threads = 4")
        con.execute("SET memory_limit = '4GB'")
        con.execute("SET temp_directory = ?", [scratch])
        con.read_parquet(str(PARQUET)).create_view("published")
        con.execute((ROOT / "src/sql/eda_phase_a.sql").read_text(encoding="utf-8-sig"))
        baseline, grouped, tables = analyze(con)
    checks = validate(baseline, grouped, tables, before == snapshot())
    lines = [
        "# Phase A validation", "",
        "The comparison uses direct Parquet totals and totals rolled up from the drug-name-pair table.",
        "Integer comparisons are exact. The absolute tolerance for grouped expenditure and fills is 0.001.",
        "The source file check compares sizes and modification times before and after the DuckDB run.", "",
        "| Check | Observed | Expected | Result |", "|---|---|---|---|",
    ]
    lines.extend(f"| {name} | {actual} | {expected} | {'PASS' if passed else 'FAIL'} |"
                 for name, actual, expected, passed in checks)
    lines.extend(["", "## Unit-cost ranking exclusions", "",
                  f"- Claims minimum of {MIN_VOLUME:,} excludes "
                  f"{len(tables['drug_metrics']) - grouped['claim_rank_eligible']:,} name pairs.",
                  f"- Fill minimum of {MIN_VOLUME:,} excludes "
                  f"{len(tables['drug_metrics']) - grouped['fill_rank_eligible']:,} name pairs.",
                  "- Thresholds apply only to the unit-cost rankings. The overall and top-15 volume and expenditure analyses use the full source."])
    (OUTPUT / "phase_a_validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not all(row[-1] for row in checks):
        raise RuntimeError("Phase A validation failed. See phase_a_validation.md.")

    pd.DataFrame([{"metric": key, "value": str(baseline[key]), "unit": unit}
                  for key, (_, unit) in METRICS.items()]).to_csv(OUTPUT / "overall_kpis.csv", index=False)
    for name, table in tables.items():
        table.to_csv(OUTPUT / f"{name}.csv", index=False)
    charts(baseline, tables)
    print(f"{len(checks)} checks passed. Outputs saved to {OUTPUT}")


if __name__ == "__main__":
    main()
