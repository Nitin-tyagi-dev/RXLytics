"""Run from the project root with python -m dashboard.validate."""

import argparse
import csv as csv_reader
import json
from math import isclose
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


def reconcile():
    import pandas as pd

    from dashboard.data import baseline, csv, ranked, verified_pairs

    kpi = baseline()
    drug = csv("drug_metrics")
    assert len(drug) == kpi.distinct_name_pairs
    assert not drug.duplicated(["brand_name", "generic_name"]).any()

    for name in ["drug_metrics", "phase_b_states", "phase_b_specialties"]:
        data = csv(name)
        for metric in ["published_records", "claims", "fills", "expenditure"]:
            assert isclose(data[metric].sum(), kpi[metric], rel_tol=1e-12), (name, metric)
    for metric in ["claims", "expenditure", "cost_per_claim", "cost_per_fill"]:
        expected = csv(f"top_{metric}")[["brand_name", "generic_name"]]
        actual = ranked(drug, metric)[expected.columns].head(len(expected))
        assert actual.reset_index(drop=True).equals(expected), metric

    states = csv("phase_b_states").set_index("state")
    assert "FM" in states.index and "Unknown" in set(csv("phase_b_specialties").specialty)
    assert states.cost_per_claim.sub(states.expenditure / states.claims).abs().max() < 1e-9
    curve = csv("phase_b_concentration").set_index("pct")
    assert curve.loc[100, "cumulative_claims"] == kpi.claims
    assert curve.loc[100, "providers_included"] == kpi.unique_npis
    assert curve.claims_share.is_monotonic_increasing

    pairs = verified_pairs()
    assert len(pairs) == len(csv("therapeutic_class_mapping_v1"))
    totals = csv("phase_c_class_totals").set_index("therapeutic_class")
    for grouped in [pairs, csv("phase_c_class_ingredient_totals"), csv("phase_c_class_product_types")]:
        subtotals = grouped.groupby("therapeutic_class").sum(numeric_only=True)
        for metric in ["claims", "fills", "expenditure"]:
            assert (subtotals[metric] - totals[metric]).abs().max() < 0.01, metric
    age = csv("phase_c_age_national").set_index("metric")
    assert (age.reported_records + age.missing_records == kpi.published_records).all()
    assert (age.hash_flag + age.star_flag + age.other_flag + age.no_flag == kpi.published_records).all()
    assert pd.isna(age.loc["GE65_Tot_Benes", "matched_65plus_share"])
    print("PASS · Phase A, B and C export reconciliations")


def verify_parquet():
    import duckdb

    reports = ROOT / "reports"
    with (reports / "eda/overall_kpis.csv").open(encoding="utf-8", newline="") as file:
        kpi = {row["metric"]: float(row["value"]) for row in csv_reader.DictReader(file)}
    with (reports / "eda/phase_c_age_national.csv").open(encoding="utf-8", newline="") as file:
        age = {row["metric"]: int(row["reported_records"]) for row in csv_reader.DictReader(file)}
    with (reports / "data_quality_report.csv").open(encoding="utf-8", newline="") as file:
        missing = int(next(csv_reader.DictReader(file))["Tot_Benes_missing"])

    with duckdb.connect(":memory:", config={"threads": "2", "memory_limit": "1GB"}) as con:
        row = con.execute("""
            SELECT COUNT(*), SUM(Tot_Clms), FSUM(Tot_Drug_Cst), FSUM(Tot_30day_Fills),
                   COUNT(GE65_Tot_Clms), COUNT(GE65_Tot_Benes), COUNT(Tot_Benes),
                   COUNT(DISTINCT Prscrbr_NPI)
            FROM read_parquet(?)
        """, ["data/processed/provider_drug_2023_clean.parquet"]).fetchone()
    expected = [kpi["published_records"], kpi["claims"], kpi["expenditure"], kpi["fills"],
                age["GE65_Tot_Clms"], age["GE65_Tot_Benes"],
                kpi["published_records"] - missing, kpi["unique_npis"]]
    assert all(isclose(actual, target, rel_tol=1e-12) for actual, target in zip(row, expected))
    print("PASS · Independent DuckDB Parquet totals", row)


def smoke():
    from streamlit.testing.v1 import AppTest

    from dashboard.data import DataUnavailable

    app = AppTest.from_file(str(ROOT / "dashboard/app.py"), default_timeout=30).run()
    assert not app.exception, app.exception
    chart_counts = [5, 5, 4, 1, 6, 4]
    for page, chart_count in zip(app.radio(key="navigation").options, chart_counts, strict=True):
        app.radio(key="navigation").set_value(page).run()
        assert not app.exception and not app.error, (page, app.exception, app.error)
        assert app.title[0].value == page
        assert len(app.get("plotly_chart")) == chart_count, page
        print(f"PASS · {page} ({chart_count} Plotly figures)")

    app.radio(key="navigation").set_value("Drug Intelligence").run()
    app.selectbox[0].set_value("Eliquis / Apixaban").run()
    assert app.subheader[0].value == "Eliquis"
    app.slider[0].set_value(15).run()
    app.text_input[0].set_value("Semaglutide").run()
    assert not app.dataframe[0].value.empty
    assert app.dataframe[0].value.drug.str.contains("Semaglutide").all()
    app.selectbox[1].set_value("cost_per_fill").run()
    assert app.dataframe[0].value.fills.ge(10_000).all()
    app.text_input[0].set_value("no-such-drug-pair").run()
    assert app.dataframe[0].value.empty
    assert app.get("download_button")

    app.radio(key="navigation").set_value("Geographic Intelligence").run()
    assert "FM" in set(app.dataframe[0].value.state)
    app.radio(key="geography_scope").set_value("Selected Phase B drug pair").run()
    app.selectbox[0].set_value("cost_per_claim").run()
    map_spec = json.loads(app.get("plotly_chart")[0].proto.spec)
    assert map_spec["data"][0]["locationmode"] == "USA-states"
    app.selectbox[2].set_value("CA").run()
    assert not app.exception

    app.radio(key="navigation").set_value("Prescriber Intelligence").run()
    app.selectbox[0].set_value("expenditure").run()
    app.selectbox[1].set_value(app.selectbox[1].options[-1]).run()
    assert app.dataframe[1].value.expenditure.is_monotonic_decreasing

    app.radio(key="navigation").set_value("Therapeutic Class Analytics").run()
    app.selectbox[0].set_value("Statins").run()
    app.selectbox[1].set_value("expenditure").run()
    assert app.dataframe[0].value.therapeutic_class.eq("Statins").all()
    assert not app.exception
    print("PASS · Drug search, ranking controls, geography, specialty and class controls")
    with patch("dashboard.views.baseline", side_effect=DataUnavailable("Missing overall_kpis.csv")):
        app.radio(key="navigation").set_value("Market Overview").run()
        assert not app.exception and "overall_kpis.csv" in app.error[0].value
    print("PASS · Missing-export feedback")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--part", choices=["all", "app", "parquet"], default="all")
    args = parser.parse_args()
    if args.part in {"all", "app"}:
        reconcile()
        smoke()
    if args.part in {"all", "parquet"}:
        verify_parquet()
