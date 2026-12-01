import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard.data import PARQUET, RAW, REPORTS, ROOT, baseline, csv, labeled_drugs, ranked, report, verified_pairs
from dashboard.ui import BLUE, LABELS, TEAL, bars, cards, chart, class_comparison, compact, concentration, count, money, table

ACTIVITY = ["claims", "expenditure", "npis", "claims_per_npi", "cost_per_claim"]
DRUG_METRICS = ["claims", "expenditure", "cost_per_claim", "cost_per_fill"]
AGE_LABELS = {
    "GE65_Tot_Clms": "Claims", "GE65_Tot_30day_Fills": "30-day fills",
    "GE65_Tot_Day_Suply": "Days supplied", "GE65_Tot_Drug_Cst": "Expenditure",
    "GE65_Tot_Benes": "Beneficiary count",
}


def overview():
    kpi = baseline()
    cards([
        ("Prescription claims", compact(kpi.claims)),
        ("Drug expenditure", "$" + compact(kpi.expenditure)),
        ("Observed prescriber NPIs", count(kpi.unique_npis)),
        ("Distinct drug name pairs", count(kpi.distinct_name_pairs)),
    ])
    cards([
        ("Published records", count(kpi.published_records)),
        ("Standardized 30-day fills", f"{kpi.fills:,.1f}"),
        ("Expenditure per claim", money(kpi.cost_per_claim)),
        ("Expenditure per 30-day fill", money(kpi.cost_per_fill)),
    ], secondary=True)
    st.html('<div class="rx-intro"><strong>Explore prescribing across Medicare Part D</strong>'
            'Compare utilization, expenditure, prescriber activity and mapped therapeutic classes '
            'using the published 2023 CMS Provider and Drug data.</div>')
    claims = labeled_drugs(csv("top_claims"))
    spending = labeled_drugs(csv("top_expenditure"))
    left, right = st.columns(2)
    with left:
        bars(claims, "drug", "claims", "Leading drugs by claims", "overview_claims", 7)
    with right:
        bars(spending, "drug", "expenditure", "Leading drugs by expenditure", "overview_spend", 7)
    left, right = st.columns([3, 2])
    curve = csv("phase_b_concentration")
    with left:
        concentration(curve, dark=True)
    with right:
        st.subheader("What the data shows")
        comparison = csv("ranking_comparison").iloc[0]
        st.markdown(f"- **{claims.iloc[0].brand_name}** led by claims. "
                    f"**{spending.iloc[0].brand_name}** led by spending.\n"
                    f"- **{comparison.overlap:.0f} pair** appeared in both top-15 rankings.\n"
                    f"- The top 20% of observed NPIs accounted for "
                    f"**{curve.set_index('pct').loc[20, 'claims_share']:.1%}** of claims.")
        st.subheader("Data quality")
        age = csv("phase_c_age_national").set_index("metric").loc["GE65_Tot_Clms"]
        st.markdown(f"Age 65+ claims are reported on **{age.reporting_coverage:.1%}** of published rows. "
                    "See Data Quality and Methodology for suppression and validation checks.")
    class_comparison(csv("phase_c_class_totals"))
    st.subheader("Leading drug name pairs by claims")
    table(claims[["drug", "claims", "expenditure", "claims_rank", "expenditure_rank"]])
    st.caption("Claims include original prescriptions and refills. Drug name pairs are reporting labels. "
               "Expenditure reflects published Part D drug costs. Coverage is limited to the CMS release.")


def drugs():
    data = labeled_drugs(csv("drug_metrics"))
    choices = data.set_index("drug", verify_integrity=True)
    chosen = st.selectbox("Find a drug by brand label or generic name", choices.index)
    drug = choices.loc[chosen]
    st.subheader(drug.brand_name)
    st.caption(f"Generic name · {drug.generic_name}")
    cards([
        ("Claims", count(drug.claims)), ("Expenditure", money(drug.expenditure)),
        ("Standardized 30-day fills", f"{drug.fills:,.1f}"),
        ("Expenditure per claim", money(drug.cost_per_claim)),
        ("Expenditure per 30-day fill", money(drug.cost_per_fill)),
    ])
    cards([
        ("National claims rank", f"#{drug.claims_rank:,}"),
        ("National expenditure rank", f"#{drug.expenditure_rank:,}"),
        ("Share of published expenditure", f"{drug.expenditure_share:.2%}"),
    ], secondary=True)

    st.subheader("National rankings")
    left, right = st.columns(2)
    metric = left.selectbox("Ranking metric", DRUG_METRICS, format_func=LABELS.get)
    n = right.slider("Top pairs per chart", min_value=5, max_value=30, value=10, step=5)
    st.caption("Unit-cost rankings require at least 10,000 claims or 10,000 standardized fills "
               "for the corresponding denominator. The selected drug profile uses its published volume.")
    for start in (0, 2):
        columns = st.columns(2)
        for column, measure in zip(columns, DRUG_METRICS[start:start + 2]):
            with column:
                bars(ranked(data, measure), "drug", measure, LABELS[measure], f"drug_{measure}", n)

    points = data.loc[data.claims.gt(0) & data.expenditure.gt(0)].copy()
    points["Selection"] = points.drug.eq(chosen).map({True: "Selected pair", False: "Other pairs"})
    fig = px.scatter(points.sort_values("Selection"), x="claims", y="expenditure", color="Selection",
                     color_discrete_map={"Other pairs": "#638BD0", "Selected pair": "#147E76"},
                     hover_name="drug", opacity=.65, log_x=True, log_y=True, labels=LABELS)
    fig.update_traces(marker_size=11, selector=dict(name="Selected pair"))
    chart(fig, "Claims versus expenditure · log scales", "drug_scatter", height=405)
    if len(points) != len(data):
        st.caption(f"{len(data) - len(points):,} pairs with zero claims or spending are omitted from the log plot.")

    st.subheader("Ranking comparison")
    query = st.text_input("Search the ranking table", placeholder="Brand label or generic name").strip()
    ordered = ranked(data, metric)
    columns = ["drug", "claims", "expenditure", "fills", "cost_per_claim", "cost_per_fill",
               "claims_rank", "expenditure_rank", "expenditure_share"]
    matching = ordered.loc[ordered.drug.str.contains(query, case=False, regex=False), columns]
    st.caption(f"Showing {min(n, len(matching)):,} of {len(matching):,} eligible matching pairs. "
               "Click a column header to sort the displayed rows.")
    if matching.empty:
        st.info("No eligible drug pairs match this search.")
    table(matching.head(n), download="rxlytics_drug_rankings")


def selected_activity(dataset, label):
    data = labeled_drugs(csv(dataset))
    selection = st.selectbox(label, sorted(data.drug.unique()))
    return data.loc[data.drug.eq(selection)].drop(columns=["drug", "brand_name", "generic_name"])


def prescribers():
    summary = csv("phase_b_volume_summary").iloc[0]
    curve = csv("phase_b_concentration")
    cards([
        ("Observed prescriber NPIs", count(summary.npis)),
        ("Mean claims per NPI", f"{summary.mean_claims:,.1f}"),
        ("Median claims per NPI", count(summary.median_claims)),
    ])
    left, right = st.columns(2)
    with left:
        concentration(curve, dark=True)
    with right:
        bins = csv("phase_b_volume_bins")
        ranges = ["11–99", "100–999", "1,000–9,999", "10,000–99,999", "100,000+"]
        fig = go.Figure(go.Bar(x=ranges, y=bins.npis, marker_color=TEAL,
                               hovertemplate="%{x} claims<br>%{y:,} NPIs<extra></extra>"))
        fig.update_xaxes(title="Claims per observed NPI")
        fig.update_yaxes(title="Observed NPIs")
        chart(fig, "Prescribing volume distribution", "provider_distribution")
    selected = curve.set_index("pct").loc[[1, 5, 10, 20], "claims_share"]
    cards([(f"Claims from top {p}% of NPIs", f"{share:.2%}") for p, share in selected.items()])
    st.markdown(f"The top 20% of observed NPIs accounted for **{selected.loc[20]:.1%}** of published "
                "claims. Future segmentation could use prescribing volume to distinguish groups for "
                "further analysis. NPIs can identify individuals or organizations.")
    st.subheader("Provider specialty activity")
    specialty = csv("phase_b_specialties")
    metric = st.selectbox("Specialty metric", ACTIVITY, format_func=LABELS.get)
    bars(specialty, "specialty", metric, f"Leading specialties · {LABELS[metric]}", "specialty_rank")
    table(specialty.sort_values(metric, ascending=False))
    st.subheader("Drug-specific specialty activity")
    grouped = selected_activity("phase_b_drug_specialties", "Phase B drug name pair")
    bars(grouped, "specialty", metric, f"Selected drug · {LABELS[metric]}", "specialty_drug")
    table(grouped.sort_values(metric, ascending=False))


def geography():
    st.markdown("Geography reflects **prescriber location**. Beneficiary geography requires the "
                "separate CMS Geography-by-Drug dataset, which is pending integration.")
    states = csv("phase_b_states")
    codes = csv("phase_b_geography_codes")
    standard = codes.loc[codes.geography_status.eq("state or DC"), "abbreviation"].unique()
    metric = st.selectbox("Geography metric", ACTIVITY, format_func=LABELS.get)
    scope = st.radio("Activity scope", ["All published drug pairs", "Selected Phase B drug pair"],
                     key="geography_scope", horizontal=True)
    if scope == "Selected Phase B drug pair":
        states = selected_activity("phase_b_drug_states", "Geographic drug name pair")
    states = states.sort_values(metric, ascending=False)
    mapped = states.loc[states.state.isin(standard)]
    if not mapped.empty:
        dollar = "$" if metric in {"expenditure", "cost_per_claim"} else ""
        fig = go.Figure(go.Choropleth(
            locations=mapped.state, locationmode="USA-states", z=mapped[metric],
            colorscale=[[0, "#DEF4F2"], [.5, TEAL], [1, "#126973"]],
            marker_line_color="#FFFFFF", marker_line_width=.65,
            colorbar=dict(tickprefix=dollar),
            hovertemplate=f"%{{location}}<br>{LABELS[metric]}<br>{dollar}%{{z:,.2f}}<extra></extra>",
        ))
        fig.update_geos(scope="usa", bgcolor="#FFFFFF")
        tile = ROOT / "dashboard/static/usa_110m.json"
        if tile.is_file():
            chart(fig, LABELS[metric] + " by prescriber location", "state_map",
                  height=470, config={"topojsonURL": "./app/static/"})
        else:
            st.warning("The local map boundary file is missing. Restore dashboard/static/usa_110m.json.")
    st.caption(f"The map covers {len(mapped)} of 51 locations across the 50 states and Washington, DC, representing "
               f"{mapped.claims.sum() / states.claims.sum():.2%} of published claims in this scope. "
               "Island areas and other source codes remain in the full table.")
    location = st.selectbox("Inspect a location code", [None, *sorted(states.state.unique())],
                            format_func=lambda code: "All location codes" if code is None else code)
    if location is not None:
        row = states.set_index("state").loc[location]
        cards([
            ("Claims", count(row.claims)), ("Expenditure", money(row.expenditure)),
            ("Observed NPIs", count(row.npis)), ("Claims per NPI", f"{row.claims_per_npi:,.1f}"),
            ("Expenditure per claim", money(row.cost_per_claim)),
        ])
    st.subheader("Full prescriber location rankings")
    table(states, download="rxlytics_prescriber_locations")
    with st.expander("Geography code coverage in the full release"):
        table(codes)


def classes():
    totals = csv("phase_c_class_totals")
    lookup = totals.set_index("therapeutic_class")
    selected = st.selectbox("Therapeutic class", lookup.index)
    row = lookup.loc[selected]
    cards([
        ("Class claims", count(row.claims)), ("Class expenditure", money(row.expenditure)),
        ("Observed NPIs", count(row.npis)), ("Expenditure per claim", money(row.cost_per_claim)),
        ("Expenditure per 30-day fill", money(row.cost_per_fill)),
    ])
    class_comparison(totals)
    st.markdown(f"Across verified pairs, statins account for **{count(lookup.loc['Statins', 'claims'])} claims**. "
                f"DPP-4 inhibitors average **{money(lookup.loc['DPP-4 inhibitors', 'cost_per_claim'])} "
                f"per claim**, compared with **{money(lookup.loc['Statins', 'cost_per_claim'])}** for statins.")

    def for_class(name):
        data = csv(name)
        return data.loc[data.therapeutic_class.eq(selected)]

    ingredients = for_class("phase_c_class_ingredient_totals")
    shares = ingredients.melt(id_vars="target_ingredient", value_vars=["claims_share", "expenditure_share"],
                              var_name="Measure", value_name="Share")
    shares["Measure"] = shares.Measure.map(LABELS)
    fig = px.bar(shares, x="target_ingredient", y="Share", color="Measure", barmode="group",
                 color_discrete_sequence=[TEAL, BLUE], labels=LABELS)
    fig.update_yaxes(tickformat=".0%")
    fig.update_traces(hovertemplate="%{x}<br>%{y:.1%}")
    product = for_class("phase_c_class_product_types")
    left, right = st.columns([3, 2])
    with left:
        chart(fig, "Ingredient share of selected class", "ingredient_shares")
    with right:
        metric = st.selectbox("Compare product types by", ["claims", "expenditure"], format_func=LABELS.get)
        fig = px.pie(product, names="product_type", values=metric, hole=.63, color_discrete_sequence=[TEAL, BLUE])
        fig.update_traces(textinfo="percent", hovertemplate="%{label}<br>%{value:,.2f}<extra></extra>")
        chart(fig, LABELS[metric] + " by product type", "product_mix", height=245)
    left, right = st.columns(2)
    with left:
        bars(for_class("phase_c_class_states"), "state", "claims", "Leading prescriber locations", "class_states", 7)
    with right:
        bars(for_class("phase_c_class_specialties"), "specialty", "claims", "Leading specialties", "class_specialty", 7)
    st.subheader("Verified drug name pairs")
    pairs = verified_pairs().rename(columns={"Brnd_Name": "brand_name", "Gnrc_Name": "generic_name"})
    pairs = pairs.loc[pairs.therapeutic_class.eq(selected)].sort_values("claims", ascending=False)
    table(pairs.drop(columns=["claims_share", "expenditure_share", "claims_rank", "expenditure_rank"]),
          download="rxlytics_verified_class_pairs")
    st.caption("Each ingredient share uses its selected class total. Expenditure per unit divides "
               "total cost by total claims or fills. Observed NPIs may appear in both classes.")


def quality():
    kpi = baseline()
    sizes = [(label, f"{path.stat().st_size / scale:.2f} {unit}" if path.is_file() else "File unavailable")
             for label, path, scale, unit in [
                 ("Raw CSV", RAW, 1024**3, "GiB"), ("Cleaned Parquet", PARQUET, 1024**2, "MiB"),
             ]]
    cards([*sizes, ("Published records", count(kpi.published_records)),
           ("Verified mapped pairs", count(len(verified_pairs())))])
    st.markdown("DuckDB trimmed source strings, preserved identifier formatting and converted measures "
                "to typed numeric fields. The ZSTD-compressed Parquet retains six reporting-status fields "
                "and preserves row counts and the distinction between reported zeros and missing values.")
    st.markdown("Phase C uses verified brand/generic name pairs, canonical ingredients and product types "
                "reviewed against the WHO ATC/DDD Index and RxNorm. The mapping is versioned.")
    with st.expander("Mapping methodology and verified reference"):
        st.markdown(report("drug_mapping_methodology"))
        table(csv("phase_c_mapping_review"))

    age = csv("phase_c_age_national").assign(
        Measure=lambda data: data.metric.map(AGE_LABELS),
    )
    overall = csv("data_quality_report", REPORTS).iloc[0]
    st.subheader("Age 65+ and beneficiary reporting")
    left, right = st.columns(2)
    fig = go.Figure()
    for field, label, color in [("reported_records", "Reported", TEAL), ("missing_records", "Missing", BLUE)]:
        fig.add_bar(x=age.Measure, y=age[field], name=label, marker_color=color,
                    hovertemplate="%{x}<br>%{y:,} rows<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(title="Published rows")
    with left:
        chart(fig, "Age 65+ reported and missing rows", "age_available")
    fig = go.Figure()
    for field, label, color in [("reporting_coverage", "Row coverage", TEAL),
                                ("overall_volume_coverage", "Overall volume on matched rows", BLUE)]:
        fig.add_bar(x=age.Measure, y=age[field], name=label, marker_color=color,
                    hovertemplate="%{x}<br>%{y:.1%}<extra></extra>")
    fig.update_yaxes(tickformat=".0%", range=[0, 1])
    with right:
        chart(fig, "Age 65+ reporting coverage", "age_coverage")
    left, right = st.columns(2)
    fig = go.Figure()
    for field, label, color in [("hash_flag", "#", "#147E76"), ("star_flag", "*", BLUE),
                                ("other_flag", "Other flag", "#A78CCA"), ("no_flag", "No flag", "#ADB9CC")]:
        fig.add_bar(x=age.Measure, y=age[field], name=label, marker_color=color,
                    hovertemplate="%{x}<br>%{y:,} rows<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(title="Published rows")
    with left:
        chart(fig, "Source suppression flags", "age_flags")
    missing = [overall.Tot_Benes_missing, overall.GE65_Tot_Benes_missing]
    fig = go.Figure()
    for values, label, color in [(overall.total_records - pd.Series(missing), "Reported", TEAL),
                                  (missing, "Missing", BLUE)]:
        fig.add_bar(x=["Overall", "Age 65+"], y=values, name=label, marker_color=color,
                    hovertemplate="%{x}<br>%{y:,} rows<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(title="Published rows")
    with right:
        chart(fig, "Beneficiary count reporting", "bene_available")
    st.caption("Suppression withholds values, so filling blanks with zero would understate activity. "
               "The flag symbols are displayed as recorded. Beneficiaries can recur across rows, "
               "so their counts cannot be summed into unique patients. Matched-row age shares apply "
               "only to rows reporting the age-specific measure.")
    with st.expander("Missing values across source fields"):
        missing_fields = overall.filter(regex="_missing$").rename_axis("Source field").reset_index(name="Missing rows")
        missing_fields["Source field"] = missing_fields["Source field"].str.removesuffix("_missing")
        table(missing_fields.sort_values("Missing rows", ascending=False))
    st.subheader("Validation results")
    for phase in "ABC":
        content = report(f"phase_{phase.lower()}_validation")
        passes = content.count("| PASS |")
        failures = content.count("| FAIL |")
        with st.expander(f"Phase {phase} · {passes} passed · {failures} failed"):
            st.markdown(content)
    with st.expander("Cleaning and audit report"):
        st.markdown(report("provider_drug_2023_cleaning_report", REPORTS))
    st.caption("Published data excludes prescriber–drug combinations with fewer than 11 claims. "
               "It covers Medicare Part D for 2023. Expenditure contains drug costs from multiple payers "
               "and cannot measure pharmaceutical company revenue.")
