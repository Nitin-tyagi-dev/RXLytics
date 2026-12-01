from html import escape

import plotly.graph_objects as go
import streamlit as st

TEAL, NAVY, BLUE = "#35BDB4", "#20283F", "#638BD0"
LABELS = {
    "drug": "Drug name pair", "brand_name": "Brand label", "generic_name": "Generic name",
    "claims": "Prescription claims", "expenditure": "Drug expenditure (USD)",
    "fills": "Standardized 30-day fills", "cost_per_claim": "Expenditure per claim (USD)",
    "cost_per_fill": "Expenditure per 30-day fill (USD)", "npis": "Observed NPIs",
    "claims_per_npi": "Claims per observed NPI", "state": "Prescriber location code",
    "specialty": "Provider specialty", "therapeutic_class": "Therapeutic class",
    "claims_rank": "Claims rank", "expenditure_rank": "Expenditure rank",
    "expenditure_share": "Expenditure share", "claims_share": "Claims share",
    "target_ingredient": "Target ingredient", "product_type": "Product type",
}


def count(value):
    return f"{value:,.0f}"


def money(value):
    return f"${value:,.2f}"


def compact(value):
    for scale, suffix in [(1e9, "B"), (1e6, "M"), (1e3, "K")]:
        if abs(value) >= scale:
            return f"{value / scale:.2f}{suffix}"
    return count(value)


def cards(items, secondary=False):
    boxes = "".join(
        f'<div class="rx-stat"><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in items
    )
    style = "rx-grid secondary" if secondary else "rx-grid"
    st.html(f'<div class="{style}">{boxes}</div>')


def chart(fig, title, key, *, dark=False, height=325, config=None):
    background = NAVY if dark else "#FFFFFF"
    ink = "#E7EFFB" if dark else "#253348"
    grid = "#39445E" if dark else "#EDF1F7"
    fig.update_layout(
        template="plotly_white", paper_bgcolor=background, plot_bgcolor=background,
        font=dict(family="Inter, Segoe UI, sans-serif", color=ink, size=13),
        colorway=[TEAL, BLUE, "#A78CCA", "#718096"],
        margin=dict(l=8, r=15, t=12, b=12), height=height,
        legend=dict(orientation="h", y=1.05),
    )
    fig.update_xaxes(gridcolor=grid, zeroline=False, automargin=True)
    fig.update_yaxes(gridcolor=grid, zeroline=False, automargin=True)
    with st.container(key=f"panel_{key}"):
        st.markdown(f"### {title}")
        st.plotly_chart(fig, key=key, theme=None, width="stretch",
                        config={"displaylogo": False, **(config or {})})


def bars(frame, category, metric, title, key, n=10):
    if frame.empty:
        st.info("No rows match this selection.")
        return
    top = frame.sort_values(metric, ascending=False, kind="stable").head(n).iloc[::-1]
    hover = ":$,.2f" if metric in {"expenditure", "cost_per_claim", "cost_per_fill"} else ":,.2f"
    categories = top[category].astype(str)
    fig = go.Figure(go.Bar(
        x=top[metric], y=categories, orientation="h", marker_color=TEAL,
        hovertemplate="%{y}<br>%{x" + hover + "}<extra></extra>",
    ))
    fig.update_xaxes(title=LABELS.get(metric, metric), tickprefix="$" if hover.startswith(":$") else "")
    fig.update_yaxes(type="category", showgrid=False, tickmode="array", tickvals=categories,
                     ticktext=[label if len(label) <= 28 else label[:27] + "…" for label in categories])
    chart(fig, title, key, height=max(305, min(825, 115 + len(top) * 28)))


def concentration(data, *, dark):
    fig = go.Figure()
    fig.add_scatter(x=[0, 1], y=[0, 1], mode="lines", name="Equal contribution",
                    line=dict(color="#8797AD", dash="dot"), hoverinfo="skip")
    fig.add_scatter(x=data.provider_share, y=data.claims_share, mode="lines",
                    name="Observed concentration", line=dict(color=TEAL, width=3),
                    hovertemplate="Top %{x:.1%} of NPIs<br>%{y:.1%} of claims<extra></extra>")
    selected = data.loc[data.pct.isin([1, 5, 10, 20])]
    fig.add_scatter(x=selected.provider_share, y=selected.claims_share, mode="markers",
                    marker=dict(color=TEAL, size=8), showlegend=False,
                    hovertemplate="Top %{x:.1%} of NPIs<br>%{y:.1%} of claims<extra></extra>")
    fig.update_xaxes(range=[0, 1], tickformat=".0%", title="Cumulative share of NPIs, highest volume first")
    fig.update_yaxes(range=[0, 1], tickformat=".0%", title="Cumulative share of claims")
    chart(fig, "Prescribing concentration", "concentration", dark=dark)


def class_comparison(frame):
    left, right = st.columns(2)
    with left:
        bars(frame, "therapeutic_class", "claims", "Claims by mapped class", "class_volume")
    with right:
        bars(frame, "therapeutic_class", "cost_per_claim", "Expenditure per claim by class", "class_cost")


def table(frame, *, download=None):
    st.dataframe(frame, width="stretch", hide_index=True, column_config=LABELS)
    if download:
        st.download_button("Download displayed rows as CSV", frame.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"{download}.csv", mime="text/csv", on_click="ignore")
