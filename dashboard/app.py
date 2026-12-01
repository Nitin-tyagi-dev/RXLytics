from pathlib import Path

import streamlit as st

from dashboard.data import ROOT, DataUnavailable
from dashboard.views import classes, drugs, geography, overview, prescribers, quality

st.set_page_config(page_title="RXLytics | Medicare Part D", page_icon="✚", layout="wide")
st.html(Path(__file__).with_name("styles.css"))

PAGES = {
    "Market Overview": overview,
    "Drug Intelligence": drugs,
    "Prescriber Intelligence": prescribers,
    "Geographic Intelligence": geography,
    "Therapeutic Class Analytics": classes,
    "Data Quality and Methodology": quality,
}

with st.sidebar:
    st.html('<div class="brand"><span>✚</span> RXLytics</div>')
    page = st.radio("Analytics pages", list(PAGES), key="navigation", label_visibility="collapsed")
    st.divider()
    st.caption("DATA SOURCE")
    st.markdown("**CMS Medicare Part D**")
    st.caption("Provider and Drug · Reporting year 2023")

st.caption("RXLytics  /  " + page)
st.title(page)
st.markdown("**CMS Medicare Part D** · Reporting year 2023")
try:
    PAGES[page]()
except DataUnavailable as error:
    st.error(f"{error}. Restore the project export under {ROOT / 'reports'} and reload.")
