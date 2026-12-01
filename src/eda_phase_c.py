"""Run Phase C age reporting and exact-match therapeutic class analysis."""
import json
from tempfile import TemporaryDirectory

from audit_data import status_for
from eda_phase_a import OUTPUT, PARQUET, ROOT, TOLERANCE, close, duckdb, pd, plt, snapshot

MAPPING = ROOT / "reports/eda/therapeutic_class_mapping_v1.csv"
AGE_METRICS = ("Clms", "30day_Fills", "Day_Suply", "Drug_Cst", "Benes")
INGREDIENTS = (
    "atorvas|rosuvas|simvas|pravasta|lovasta|fluvasta|pitavasta|"
    "sitaglip|linaglip|saxaglip|aloglip|trijardy|advicor|simcor|juvisync|roszet"
)
SELECTED = ("Atorvastatin Calcium", "Eliquis", "Ozempic", "Jardiance")
MAPPING_FIELDS = [
    "Brnd_Name", "Gnrc_Name", "canonical_ingredient_set", "target_ingredient",
    "therapeutic_class", "atc_code", "product_type", "mapping_source", "verification_status",
    "rxcui", "reference_version", "mapping_version",
]


def age_analysis(con):
    outputs = {}
    for name, scope, group in (
        ("age_national", "published", ""),
        ("age_specialties", "age_specialty_source", "specialty"),
        ("age_drugs", "selected_age", "Brnd_Name, Gnrc_Name"),
    ):
        frames = []
        for suffix in AGE_METRICS:
            metric = f"GE65_Tot_{suffix}"
            flag = "GE65_Bene_Sprsn_Flag" if suffix == "Benes" else "GE65_Sprsn_Flag"
            fields = f"{group}, " if group else ""
            group_clause = "GROUP BY ALL" if group else ""
            additive = "FALSE" if suffix == "Benes" else "TRUE"
            # The macro skips additive results for the beneficiary metric.
            frame = con.execute(f"""
                WITH grouped AS (
                    SELECT {fields} age_totals({metric}, Tot_{suffix}, {flag}, {metric}_Status,
                                               ({status_for(metric)}), {additive}) AS totals
                    FROM {scope} {group_clause}
                )
                SELECT {fields} '{metric}' AS metric, totals.*,
                       totals.reported_records / NULLIF(totals.published_records, 0) AS reporting_coverage,
                       totals.reported_65plus / NULLIF(totals.matched_overall, 0) AS matched_65plus_share,
                       totals.matched_overall / NULLIF(totals.all_overall, 0) AS overall_volume_coverage
                FROM grouped ORDER BY {fields} metric
            """).fetchdf()
            frames.append(frame)
        outputs[name] = pd.concat(frames, ignore_index=True)
    return outputs


def class_analysis(con, tables, check):
    candidates = con.execute("""
        SELECT DISTINCT Brnd_Name, Gnrc_Name FROM published
        WHERE regexp_matches(lower(Gnrc_Name || ' ' || Brnd_Name), ?) ORDER BY 1, 2
    """, [INGREDIENTS]).fetchdf()
    mapping = pd.read_csv(MAPPING, dtype=str).fillna("") if MAPPING.exists() else pd.DataFrame(columns=MAPPING_FIELDS)
    keys = ["Brnd_Name", "Gnrc_Name"]
    eligible = mapping[mapping.verification_status == "verified"]
    check("Unique verified pair/class keys", int(eligible.duplicated(keys + ["therapeutic_class"]).sum()), 0)
    check("Overlapping verified class keys", int(eligible.duplicated(keys).sum()), 0)
    check("Verified rows with missing required evidence", int(
        (eligible[MAPPING_FIELDS].eq("").any(axis=1)).sum()), 0)
    if eligible.duplicated(keys).any() or eligible[MAPPING_FIELDS].eq("").any(axis=None):
        raise ValueError("Resolve mapping cardinality and evidence before joining.")
    tables["mapping_review"] = candidates.merge(mapping, on=keys, how="left")
    tables["mapping_review"]["verification_status"] = tables["mapping_review"].verification_status.fillna("manual review")
    tables["mapping_unresolved"] = tables["mapping_review"].query("verification_status != 'verified'").copy()
    if eligible.empty:
        return 0

    phase_a = pd.read_csv(OUTPUT / "drug_metrics.csv").rename(columns={
        "brand_name": "Brnd_Name", "generic_name": "Gnrc_Name",
    })
    check("Verified keys present in Phase A", len(eligible.merge(phase_a, on=keys)), len(eligible))
    con.register("verified_mapping", eligible)
    con.execute("""
        CREATE TEMP VIEW mapped AS
        SELECT p.*, m.therapeutic_class, m.product_type, m.target_ingredient, m.canonical_ingredient_set,
               COALESCE(p.Prscrbr_Type, 'Unknown') AS specialty,
               COALESCE(p.Prscrbr_State_Abrvtn, 'Unknown') AS state
        FROM published p JOIN verified_mapping m USING (Brnd_Name, Gnrc_Name)
    """)
    check("Repeated published NPI and drug key after join", con.execute("""
        SELECT COUNT(*) - COUNT(DISTINCT (Prscrbr_NPI, Brnd_Name, Gnrc_Name))
        FROM mapped
    """).fetchone()[0], 0)
    for name, group in (
        ("class_totals", "therapeutic_class"),
        ("class_product_types", "therapeutic_class, product_type"),
        ("class_ingredients", "therapeutic_class, product_type, target_ingredient"),
        ("class_ingredient_totals", "therapeutic_class, target_ingredient"),
        ("class_ingredient_sets", "therapeutic_class, product_type, canonical_ingredient_set"),
        ("class_states", "therapeutic_class, state"),
        ("class_specialties", "therapeutic_class, specialty"),
        ("class_pairs", "Brnd_Name, Gnrc_Name"),
    ):
        partition = "PARTITION BY therapeutic_class" if group.startswith("therapeutic_class,") else ""
        tables[name] = con.execute(f"""
            WITH grouped AS (
                SELECT {group}, class_totals(Prscrbr_NPI, Tot_Clms, Tot_30day_Fills, Tot_Drug_Cst) AS totals
                FROM mapped GROUP BY {group}
            ), flat AS (SELECT {group}, totals.* FROM grouped)
            SELECT *,
                   claims / NULLIF(SUM(claims) OVER ({partition}), 0) AS claims_share,
                   expenditure / NULLIF(FSUM(expenditure) OVER ({partition}), 0) AS expenditure_share,
                   ROW_NUMBER() OVER ({partition} ORDER BY claims DESC, {group}) AS claims_rank,
                   ROW_NUMBER() OVER ({partition} ORDER BY expenditure DESC, {group}) AS expenditure_rank
            FROM flat ORDER BY {group}
        """).fetchdf()
    reconciled = tables["class_pairs"].merge(phase_a, on=keys, suffixes=("", "_a"), validate="one_to_one")
    check("Mapped pairs present after join", len(reconciled), len(eligible))
    for metric in ("published_records", "claims", "fills", "expenditure"):
        check(f"Maximum per-pair Phase A delta for {metric}",
              float((reconciled[metric] - reconciled[f"{metric}_a"]).abs().max()), 0,
              TOLERANCE if metric in {"expenditure", "fills"} else 0)
    for name in ("class_product_types", "class_ingredients", "class_ingredient_totals",
                 "class_ingredient_sets", "class_states", "class_specialties"):
        for cls, group in tables[name].groupby("therapeutic_class"):
            total = tables["class_totals"].set_index("therapeutic_class").loc[cls]
            for metric in ("claims", "expenditure"):
                check(f"{name} {cls} {metric} reconciles", float(group[metric].sum()), float(total[metric]),
                      TOLERANCE if metric == "expenditure" else 0)
                check(f"{name} {cls} {metric} share error",
                      float((group[f"{metric}_share"] - group[metric] / total[metric]).abs().max()), 0, 1e-10)
    for name in ("class_totals", "class_product_types", "class_pairs"):
        t = tables[name]
        for denom, unit in (("claims", "claim"), ("fills", "fill")):
            check(f"{name} cost per {unit} maximum error",
                  float((t[f"cost_per_{unit}"] - t.expenditure / t[denom]).abs().max()), 0, 1e-8)
    return len(eligible)


def validate_age(tables, selected, check):
    audit = json.loads((ROOT / "reports/provider_drug_2023_audit.json").read_text(encoding="utf-8"))
    national = tables["age_national"].set_index("metric")
    for metric, row in national.iterrows():
        availability = audit["availability"][metric]
        check(f"{metric} source rows", row.published_records, audit["raw_rows"])
        for col, flag in (("hash_flag", "#"), ("star_flag", "*"), ("no_flag", None)):
            check(f"{metric} audit {col}", row[col],
                  sum(a["reported"] + a["nulls"] for a in availability if a["flag"] == flag))
        check(f"{metric} audit reports", row.reported_records, sum(a["reported"] for a in availability))
        check(f"{metric} audit blanks", row.missing_records, sum(a["nulls"] for a in availability))
        specialties = tables["age_specialties"].query("metric == @metric")
        for col in ("published_records", "reported_records", "missing_records", "reported_65plus",
                    "matched_overall", "all_overall"):
            if pd.notna(row[col]):
                check(f"{metric} specialties reconcile {col}", float(specialties[col].sum()), float(row[col]),
                      TOLERANCE if col.endswith("overall") or col == "reported_65plus" else 0)
    for name in ("age_national", "age_specialties", "age_drugs"):
        t = tables[name]
        check(f"{name} mask completeness", bool((t.reported_records + t.missing_records == t.published_records).all()), True)
        check(f"{name} flag completeness", bool((t.hash_flag + t.star_flag + t.other_flag + t.no_flag == t.published_records).all()), True)
        check(f"{name} coverage maximum error",
              float((t.reporting_coverage - t.reported_records / t.published_records).abs().max()), 0, 1e-12)
        check(f"{name} blank flag partition", bool((t.flagged_missing + t.unflagged_missing == t.missing_records).all()), True)
        for col in ("status_mismatches", "flagged_reported", "exceeds_overall", "missing_overall_on_reported"):
            check(f"{name} {col}", int(t[col].sum()), 0)
        check(f"{name} all-blank groups keep NULL sums",
              bool(t.loc[t.reported_records == 0, ["reported_65plus", "matched_overall"]].isna().all(axis=None)), True)
        check(f"{name} beneficiaries used for coverage only",
              bool(t.loc[t.metric == "GE65_Tot_Benes", ["reported_65plus", "matched_65plus_share"]].isna().all(axis=None)), True)
        matched = t[t.matched_overall > 0]
        check(f"{name} matched-share maximum error",
              float((matched.matched_65plus_share - matched.reported_65plus / matched.matched_overall).abs().max()), 0, 1e-12)
    groups = tables["age_drugs"].merge(selected, on=["Brnd_Name", "Gnrc_Name"], validate="many_to_one")
    check("Selected pairs have every age metric", len(groups), len(selected) * len(AGE_METRICS))
    check("Selected pair row count maximum error", int((groups.published_records - groups.published_records_a).abs().max()), 0)


def figures(tables):
    def save(fig, filename):
        fig.tight_layout()
        fig.savefig(OUTPUT / filename, dpi=160, bbox_inches="tight")
        plt.close(fig)

    age = tables["age_national"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(["Claims", "Standardized fills", "Days supplied", "Drug expenditure", "Beneficiaries"],
            age.reporting_coverage * 100, color="#146e68")
    ax.invert_yaxis()
    ax.set(xlim=(0, 100), xlabel="Published rows reporting the metric (%)", title="Age 65+ reporting coverage")
    save(fig, "phase_c_age_coverage.png")

    drug = tables["age_drugs"].query("metric == 'GE65_Tot_Clms'").set_index("Brnd_Name")
    fig, ax = plt.subplots(figsize=(9, 4))
    drug[["reporting_coverage", "matched_65plus_share"]].mul(100).rename(columns={
        "reporting_coverage": "Reporting rows", "matched_65plus_share": "65+ share on reporting rows",
    }).plot.barh(ax=ax, color=["#286b85", "#146e68"])
    ax.set(xlim=(0, 100), xlabel="Percent", ylabel="", title="Selected drugs and age 65+ claims")
    save(fig, "phase_c_age_selected_drugs.png")
    if "class_ingredients" in tables:
        fig, axes = plt.subplots(1, 2, figsize=(11, 7), sharey=True)
        data = tables["class_ingredients"].copy()
        data["label"] = data.target_ingredient + " (" + data.product_type + ")"
        for ax, metric, label in zip(axes, ("claims", "expenditure"), ("Claims (millions)", "Expenditure (USD millions)")):
            ax.barh(data.label, data[metric] / 1e6, color=[
                "#146e68" if cls == "Statins" else "#286b85" for cls in data.therapeutic_class
            ])
            ax.set_xlabel(label)
        fig.suptitle("Verified statin and DPP-4 inhibitor activity")
        save(fig, "phase_c_class_activity.png")


def main():
    before = snapshot()
    checks = []

    def check(label, actual, expected, tolerance=0):
        passed = close(actual, expected, tolerance) if tolerance else actual == expected
        checks.append((label, actual, expected, passed))

    phase_a = pd.read_csv(OUTPUT / "drug_metrics.csv").rename(columns={
        "brand_name": "Brnd_Name", "generic_name": "Gnrc_Name", "published_records": "published_records_a",
    })
    selected = phase_a.loc[phase_a.Brnd_Name.isin(SELECTED), ["Brnd_Name", "Gnrc_Name", "published_records_a"]]
    if set(selected.Brnd_Name) != set(SELECTED) or selected.Brnd_Name.duplicated().any():
        raise ValueError("Phase A must resolve the four selected drug labels uniquely.")
    with TemporaryDirectory(dir=OUTPUT, prefix="duckdb-spill-") as scratch, duckdb.connect() as con:
        con.execute("SET threads = 4")
        con.execute("SET memory_limit = '4GB'")
        con.execute("SET temp_directory = ?", [scratch])
        con.read_parquet(str(PARQUET)).create_view("published")
        con.register("selected_pairs", selected)
        con.execute("""
            CREATE TEMP VIEW selected_age AS SELECT p.* FROM published p
            SEMI JOIN selected_pairs USING (Brnd_Name, Gnrc_Name)
        """)
        con.execute((ROOT / "src/sql/eda_phase_c.sql").read_text(encoding="utf-8-sig"))
        # Expose a readable specialty label while preserving unknown rows.
        con.execute("""CREATE TEMP VIEW age_specialty_source AS SELECT *,
            COALESCE(Prscrbr_Type, 'Unknown') AS specialty FROM published""")
        tables = age_analysis(con)
        count = class_analysis(con, tables, check)
    validate_age(tables, selected, check)
    check("Raw, Parquet and database metadata unchanged", snapshot() == before, True)
    review = tables["mapping_review"]
    unresolved = int((review.verification_status != "verified").sum())
    lines = [
        "# Phase C validation", "",
        f"Verified mapped pairs joined: {count}. Candidate pairs awaiting verification: {unresolved}.",
        "Age reporting masks use metric-specific non-NULL values. Beneficiary fields are used only for coverage and consistency checks.",
        "Class claim counts and matched source row counts reconcile exactly. Floating-point fills and expenditure use an absolute tolerance of 0.001.", "",
        "| Check | Observed | Expected | Result |", "|---|---:|---:|---|",
        *(f"| {label} | {actual} | {expected} | {'PASS' if passed else 'FAIL'} |"
          for label, actual, expected, passed in checks),
    ]
    (OUTPUT / "phase_c_validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    if not all(c[-1] for c in checks):
        raise RuntimeError("Phase C validation failed. See phase_c_validation.md.")
    for name, table in tables.items():
        table.to_csv(OUTPUT / f"phase_c_{name}.csv", index=False)
    figures(tables)
    print(f"{len(checks)} checks passed. {count} verified pairs. {unresolved} pending.")


if __name__ == "__main__":
    main()

