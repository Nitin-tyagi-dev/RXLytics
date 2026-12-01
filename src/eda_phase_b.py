"""Build Phase B aggregate tables, figures and validation from audited Parquet."""
from math import fsum
from tempfile import TemporaryDirectory
from textwrap import shorten

from eda_phase_a import OUTPUT, PARQUET, ROOT, TOLERANCE, close, duckdb, fetch_one, pd, plt, snapshot

DRUG_LABELS = ("Atorvastatin Calcium", "Eliquis", "Ozempic", "Jardiance")
TOTALS = ("published_records", "claims", "expenditure", "fills")


def rollup(con, scope, dimension, by_drug=False):
    """Calculate shares against the full population of each rollup."""
    keys = f"brand_name, generic_name, {dimension}" if by_drug else dimension
    partition = "PARTITION BY brand_name, generic_name" if by_drug else ""
    return con.execute(f"""
        WITH grouped AS (
            SELECT {keys}, COUNT(*) AS published_records,
                   COUNT(DISTINCT npi) AS npis, SUM(claims)::BIGINT AS claims,
                   FSUM(expenditure) AS expenditure, FSUM(fills) AS fills
            FROM {scope} GROUP BY {keys}
        )
        SELECT *, claims / NULLIF(npis, 0) AS claims_per_npi,
               expenditure / NULLIF(npis, 0) AS expenditure_per_npi,
               expenditure / NULLIF(claims, 0) AS cost_per_claim,
               claims / NULLIF(SUM(claims) OVER ({partition}), 0) AS claims_share,
               expenditure / NULLIF(FSUM(expenditure) OVER ({partition}), 0) AS expenditure_share,
               ROW_NUMBER() OVER ({partition} ORDER BY claims DESC, {dimension}) AS claims_rank,
               ROW_NUMBER() OVER ({partition} ORDER BY expenditure DESC, {dimension}) AS expenditure_rank
        FROM grouped ORDER BY {keys}
    """).fetchdf()


def analyze(con, selected):
    con.register("phase_a_selection", selected)
    con.execute("""
        CREATE TEMP VIEW selected_activity AS
        SELECT a.* FROM activity a SEMI JOIN phase_a_selection s USING (brand_name, generic_name)
    """)
    tables = {
        "states": rollup(con, "activity", "state"),
        "specialties": rollup(con, "activity", "specialty"),
        "specialty_sources": rollup(con, "activity", "specialty_source"),
        "drug_states": rollup(con, "selected_activity", "state", True),
        "drug_specialties": rollup(con, "selected_activity", "specialty", True),
        "geography_codes": con.execute("SELECT * FROM geography ORDER BY abbreviation, fips").fetchdf(),
        "concentration": con.execute("SELECT * FROM concentration ORDER BY pct").fetchdf(),
        "volume_bins": con.execute("""
            SELECT FLOOR(LOG10(claims))::INTEGER AS bin, COUNT(*) AS npis,
                   MIN(claims) AS min_observed, MAX(claims) AS max_observed
            FROM providers WHERE claims > 0 GROUP BY 1 ORDER BY 1
        """).fetchdf(),
        "npi_coverage": con.execute("""
            SELECT state_count, specialty_count, COUNT(*) AS npis,
                   SUM(claims)::BIGINT AS claims
            FROM providers GROUP BY ALL ORDER BY ALL
        """).fetchdf(),
        "volume_summary": con.execute("""
            SELECT COUNT(*) AS npis, COUNT(npi) AS non_null_npis,
                   SUM(drug_pairs)::BIGINT AS published_records,
                   SUM(claims)::BIGINT AS claims, FSUM(expenditure) AS expenditure, FSUM(fills) AS fills,
                   AVG(claims) AS mean_claims, MEDIAN(claims) AS median_claims,
                   QUANTILE_CONT(claims, 0.25) AS p25, QUANTILE_CONT(claims, 0.75) AS p75,
                   QUANTILE_CONT(claims, 0.90) AS p90, QUANTILE_CONT(claims, 0.99) AS p99,
                   MAX(claims) AS max_claims, AVG(expenditure) AS mean_expenditure,
                   MEDIAN(expenditure) AS median_expenditure,
                   AVG(drug_pairs) AS mean_drug_pairs, MEDIAN(drug_pairs) AS median_drug_pairs
            FROM providers
        """).fetchdf(),
    }
    quality = fetch_one(con, """
        SELECT COUNT(*) FILTER (WHERE Prscrbr_NPI IS NULL OR Tot_Clms IS NULL OR Tot_Clms <= 0
                  OR Tot_Drug_Cst IS NULL OR Tot_Drug_Cst < 0 OR NOT isfinite(Tot_Drug_Cst)
                  OR Tot_30day_Fills IS NULL OR Tot_30day_Fills <= 0
                  OR NOT isfinite(Tot_30day_Fills)) AS invalid_rows,
               COUNT(*) FILTER (WHERE Prscrbr_State_Abrvtn IS NULL) AS unknown_state_rows,
               COUNT(*) FILTER (WHERE Prscrbr_Type IS NULL) AS unknown_specialty_rows,
               COUNT(*) FILTER (WHERE Prscrbr_Type_Src IS NULL) AS unknown_source_rows
        FROM published
    """)
    # Independent top-k calculations use a limited sorted scan and sum its claims.
    reference = {}
    for pct in (1, 5, 10, 20):
        n = (int(tables["volume_summary"].iloc[0].npis) * pct + 99) // 100
        reference[pct] = con.execute("""
            SELECT SUM(claims) FROM (SELECT claims FROM providers ORDER BY claims DESC, npi LIMIT ?)
        """, [n]).fetchone()[0]
    return tables, quality, reference


def validate(tables, quality, reference, baseline, selected, untouched):
    checks = []

    def check(label, observed, expected, tolerance=0):
        ok = close(observed, expected, tolerance) if tolerance else observed == expected
        checks.append((label, observed, expected, ok))

    def reconcile(label, table, expected):
        for metric in TOTALS:
            integral = metric in {"published_records", "claims"}
            actual = int(table[metric].sum()) if integral else fsum(table[metric])
            check(f"{label} {metric}", actual, expected[metric], 0 if integral else TOLERANCE)

    for name in ("states", "specialties", "specialty_sources", "geography_codes", "volume_summary"):
        reconcile(name, tables[name], baseline)
    summary = tables["volume_summary"].iloc[0]
    for value, count in (("provider groups", summary.npis), ("non-NULL provider groups", summary.non_null_npis),
                         ("histogram NPIs", tables["volume_bins"].npis.sum()),
                         ("coverage NPIs", tables["npi_coverage"].npis.sum())):
        check(value, int(count), baseline["unique_npis"])
    check("Coverage claims", int(tables["npi_coverage"].claims.sum()), baseline["claims"])
    for name, count in (("states", "state_count"), ("specialties", "specialty_count")):
        coverage = tables["npi_coverage"]
        check(f"{name} NPI memberships", int(tables[name].npis.sum()),
              int((coverage[count] * coverage.npis).sum()))
    check("Source invalid denominator or measure rows", quality["invalid_rows"], 0)
    for name, field, source in (("states", "state", "state"), ("specialties", "specialty", "specialty"),
                                 ("specialty_sources", "specialty_source", "source")):
        table = tables[name]
        check(f"{name} unknown rows retained", int(table.loc[table[field] == "Unknown", "published_records"].sum()),
              quality[f"unknown_{source}_rows"])

    for name, dimension in (("states", "state"), ("specialties", "specialty"),
                            ("specialty_sources", "specialty_source"), ("drug_states", "state"),
                            ("drug_specialties", "specialty")):
        table = tables[name]
        check(f"{name} positive denominators", bool(((table.npis > 0) & (table.claims > 0)).all()), True)
        for label, expected in (("claims_per_npi", table.claims / table.npis),
                                ("expenditure_per_npi", table.expenditure / table.npis),
                                ("cost_per_claim", table.expenditure / table.claims)):
            check(f"{name} {label} maximum error", float((table[label] - expected).abs().max()), 0, 1e-8)
        groups = [(None, table)] if not name.startswith("drug_") else table.groupby(["brand_name", "generic_name"])
        for key, group in groups:
            label = f"{name} {key[0]}" if key else name
            if key:
                row = selected.loc[(selected.brand_name == key[0]) & (selected.generic_name == key[1])].iloc[0]
                reconcile(label, group, row)
            for metric in ("claims", "expenditure"):
                check(f"{label} {metric} share maximum error",
                      float((group[f"{metric}_share"] - group[metric] / group[metric].sum()).abs().max()),
                      0, 1e-10)
                ranked = group.sort_values([metric, dimension], ascending=[False, True])
                check(f"{label} {metric} ranking", ranked[f"{metric}_rank"].tolist() ==
                      list(range(1, len(group) + 1)), True)
        if name.startswith("drug_"):
            check(f"{name} number of matched name pairs", table[["brand_name", "generic_name"]].drop_duplicates().shape[0],
                  len(selected))

    curve = tables["concentration"]
    expected_counts = (curve.pct * baseline["unique_npis"] + 99) // 100
    check("Curve percentile selection", bool(curve.providers_included.eq(expected_counts).all()), True)
    check("Curve claims monotonic", bool(curve.cumulative_claims.is_monotonic_increasing), True)
    check("Curve starts at zero", int(curve.iloc[0].cumulative_claims), 0)
    check("Curve ends at published national claims", int(curve.iloc[-1].cumulative_claims), baseline["claims"])
    check("Curve share maximum error", float((curve.claims_share - curve.cumulative_claims / baseline["claims"]).abs().max()), 0, 1e-12)
    for pct, claims in reference.items():
        check(f"Independent top {pct}% claims", int(curve.loc[curve.pct == pct, "cumulative_claims"].iloc[0]), claims)
    check("Raw, Parquet and database file size and modification time unchanged", untouched, True)
    return checks


def save(fig, name):
    fig.text(0.01, 0.01, "2023 CMS Medicare Part D Provider and Drug", fontsize=8)
    fig.tight_layout(rect=(0, 0.035, 1, 1))
    fig.savefig(OUTPUT / f"phase_b_{name}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot(tables, mapped):
    fig, axes = plt.subplots(2, 2, figsize=(13, 10))
    for axis, (table, key, metric) in zip(axes.flat, (
        (tables["states"].query("state in @mapped"), "state", "claims"),
        (tables["states"].query("state in @mapped"), "state", "expenditure"),
        (tables["specialties"], "specialty", "claims"),
        (tables["specialties"], "specialty", "expenditure"),
    )):
        top = table.sort_values(f"{metric}_rank").head(12).iloc[::-1]
        axis.barh([shorten(x, 33) for x in top[key]], top[metric] / 1e6, color="#146e68")
        axis.set_title(f"Leading {'prescriber locations' if key == 'state' else 'specialties'}")
        axis.set_xlabel("Claims (millions)" if metric == "claims" else "Expenditure (USD millions)")
    save(fig, "ranked_groups")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    bins = tables["volume_bins"]
    axes[0].bar([f"{10**b:,}–<{10**(b+1):,}" for b in bins.bin], bins.npis, color="#146e68")
    axes[0].tick_params(axis="x", rotation=30)
    axes[0].set(xlabel="Published claims per NPI", ylabel="Observed NPIs", title="Prescriber volume distribution")
    curve = tables["concentration"]
    axes[1].plot(curve.provider_share * 100, curve.claims_share * 100, color="#146e68")
    axes[1].plot([0, 100], [0, 100], "--", color="gray", linewidth=1)
    axes[1].set(xlabel="Highest-volume NPIs included (%)", ylabel="Published claims included (%)",
                title="Cumulative prescribing concentration")
    save(fig, "volume_concentration")

    fig, axes = plt.subplots(2, 4, figsize=(16, 7))
    for row, (name, key) in enumerate((("drug_states", "state"), ("drug_specialties", "specialty"))):
        table = tables[name]
        if key == "state":
            table = table[table.state.isin(mapped)]
        maximum_share = table.claims_share.max() * 110
        for column, drug in enumerate(DRUG_LABELS):
            axis = axes[row, column]
            subset = table[table.brand_name == drug].sort_values("claims_rank").head(5).iloc[::-1]
            axis.barh([shorten(x, 24) for x in subset[key]], subset.claims_share * 100, color="#146e68")
            axis.set(title=drug, xlabel=f"Share of drug claims by {key} (%)", xlim=(0, maximum_share))
    save(fig, "selected_drugs")


def main():
    before = snapshot()
    kpis = pd.read_csv(OUTPUT / "overall_kpis.csv").set_index("metric").value
    baseline = {key: int(kpis[key]) for key in ("unique_npis", "published_records", "claims")}
    baseline.update({key: float(kpis[key]) for key in ("fills", "expenditure")})
    phase_a = pd.read_csv(OUTPUT / "drug_metrics.csv")
    selected = phase_a.loc[phase_a.brand_name.isin(DRUG_LABELS)]
    if set(selected.brand_name) != set(DRUG_LABELS) or selected.brand_name.duplicated().any():
        raise ValueError("The Phase A drug labels do not resolve to four unique name pairs.")
    with TemporaryDirectory(dir=OUTPUT, prefix="duckdb-spill-") as scratch, duckdb.connect() as con:
        con.execute("SET threads = 4")
        con.execute("SET memory_limit = '4GB'")
        con.execute("SET temp_directory = ?", [scratch])
        con.read_parquet(str(PARQUET)).create_view("published")
        con.execute((ROOT / "src/sql/eda_phase_b.sql").read_text(encoding="utf-8-sig"))
        tables, quality, reference = analyze(con, selected)
    checks = validate(tables, quality, reference, baseline, selected, snapshot() == before)
    geo = tables["geography_codes"]
    mapped = set(geo.loc[geo.geography_status == "state or DC", "abbreviation"])
    # Exclude any abbreviation that also has an unmatched code from state-only charts.
    mapped -= set(geo.loc[geo.geography_status != "state or DC", "abbreviation"])
    excluded = tables["states"].loc[~tables["states"].state.isin(mapped)]
    lines = [
        "# Phase B validation", "",
        "Additive totals reconcile to Phase A. Counts are exact and the absolute tolerance for expenditure and fills is 0.001.",
        "Grouped NPI memberships are verified against the national provider aggregation and membership diagnostics.", "",
        "| Check | Observed | Expected | Result |", "|---|---:|---:|---|",
        *(f"| {label} | {actual} | {expected} | {'PASS' if ok else 'FAIL'} |" for label, actual, expected, ok in checks),
        "", "## Geographic chart scope", "",
        f"The eligible chart universe is {len(mapped)} verified state or DC abbreviations. Charts show only the leading eligible groups.",
        f"Outside that universe are {len(excluded)} geography categories with {excluded.published_records.sum():,} rows, "
        f"{excluded.claims.sum():,} claims and ${excluded.expenditure.sum():,.2f} in expenditure. "
        "All categories remain in the tables and national or drug-level share denominators. See the geography code inventory for each abbreviation and FIPS combination.",
    ]
    (OUTPUT / "phase_b_validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not all(row[-1] for row in checks):
        raise RuntimeError("Phase B checks failed. See phase_b_validation.md.")
    for name, table in tables.items():
        table.to_csv(OUTPUT / f"phase_b_{name}.csv", index=False)
    plot(tables, mapped)
    print(f"{len(checks)} checks passed.")


if __name__ == "__main__":
    main()
