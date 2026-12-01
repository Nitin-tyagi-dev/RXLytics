"""Load small validated exports and preserve their published units."""

from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
EDA = REPORTS / "eda"
RAW = ROOT / "data/raw/provider_drug/MUP_DPR_RY25_P04_V10_DY23_NPIBN.csv"
PARQUET = ROOT / "data/processed/provider_drug_2023_clean.parquet"
DATABASE = ROOT / "database/rxlitics.db"
DRUG_KEY = ["brand_name", "generic_name"]
MIN_VOLUME = 10_000
UNIT_DENOMINATORS = {"cost_per_claim": "claims", "cost_per_fill": "fills"}


class DataUnavailable(Exception):
    pass


@st.cache_data(show_spinner=False)
def _read_csv(path, modified):
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


def csv(name, folder=EDA):
    path = folder / f"{name}.csv"
    try:
        return _read_csv(path, path.stat().st_mtime_ns)
    except (OSError, ValueError) as error:
        raise DataUnavailable(f"Could not read {path.name} ({error})") from error


def report(name, folder=EDA):
    path = folder / f"{name}.md"
    try:
        return path.read_text(encoding="utf-8")
    except OSError as error:
        raise DataUnavailable(f"Could not read {path.name}") from error


def baseline():
    return csv("overall_kpis").set_index("metric")["value"]


def ranked(frame, metric):
    denominator = UNIT_DENOMINATORS.get(metric)
    if denominator:
        frame = frame.loc[frame[denominator] >= MIN_VOLUME]
    return frame.sort_values([metric, *DRUG_KEY], ascending=[False, True, True])


def labeled_drugs(frame):
    return frame.assign(drug=frame.brand_name + " / " + frame.generic_name)


def verified_pairs():
    keys = ["Brnd_Name", "Gnrc_Name"]
    mapping = csv("therapeutic_class_mapping_v1")
    verified = mapping.loc[mapping.verification_status.eq("verified")]
    return csv("phase_c_class_pairs").merge(
        verified[keys + ["therapeutic_class", "target_ingredient", "product_type"]],
        on=keys, validate="one_to_one",
    )
