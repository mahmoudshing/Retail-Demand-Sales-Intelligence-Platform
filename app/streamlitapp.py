import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import matplotlib

matplotlib.use("Agg")  # Must come BEFORE importing project

import import_ipynb  # noqa: F401
import pandas as pd
import plotly.express as px
import streamlit as st

from Src import project as p

st.set_page_config(page_title="Retail Sales Intelligence", page_icon="🛒", layout="wide")

RED, GREY, BLUE = "#ff2b2b", "#9aa0a6", "#7cc4ff"
LINE_COLORS = ["#4aa3ff", "#ff6b6b", "#ffd166", "#06d6a0", "#c77dff", "#ff9f43", "#8ecae6"]


# ------------------------------------------------------------------ helpers
@st.cache_data
def load_data() -> pd.DataFrame:
    df = p.df.copy()
    df["transaction_date"] = pd.to_datetime(df["transaction_date"])
    # derived columns used by the KPIs / discount analysis
    df["gross_amount"] = df["quantity"] * df["unit_price"]
    df["discount_amount"] = df["gross_amount"] * df["discount_pct"] / 100
    return df


def style(fig, height=300, legend=True):
    """Transparent background, small fonts -> follows the Streamlit theme."""
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=11),
        showlegend=legend,
        legend=dict(orientation="h", y=-0.25 ,title=None)
    )
    fig.update_xaxes(showgrid=False)
    return fig
   


def fmt_money(x: float) -> str:
    if abs(x) >= 1e6:
        return f"${x / 1e6:,.2f}M"
    if abs(x) >= 1e3:
        return f"${x / 1e3:,.1f}K"
    return f"${x:,.2f}"


def delta_pct(cur: float, prev: float):
    """% change vs previous period (None if there is nothing to compare to)."""
    if prev in (0, None) or pd.isna(prev):
        return None
    return f"{(cur - prev) / prev * 100:+.1f}%"


def kpis(d: pd.DataFrame) -> dict:
    return {
        "revenue": d["sales_amount"].sum(),
        "txns": len(d),
        "aov": d["sales_amount"].mean() if len(d) else 0,
        "units": d["quantity"].sum(),
        "disc": d["discount_pct"].mean() if len(d) else 0,
        "customers": d["customer_id"].nunique(),
    }


def top_share(d: pd.DataFrame, col: str):
    s = d.groupby(col)["sales_amount"].sum().sort_values(ascending=False)
    return s.index[0], s.iloc[0] / s.sum() * 100


# ------------------------------------------------------------------ header
st.title(":material/shopping_cart: Retail Sales Intelligence")
st.caption("Analyze retail sales performance, customer segments, channels and discounts.")

raw = load_data()

# ------------------------------------------------------------------ sidebar filters
st.sidebar.title("Dashboard filters")
st.sidebar.caption("Customize your analysis here")

dmin, dmax = raw["transaction_date"].min().date(), raw["transaction_date"].max().date()
date_range = st.sidebar.date_input("Date range", (dmin, dmax), min_value=dmin, max_value=dmax)


def multi(label: str, col: str):
    opts = sorted(raw[col].dropna().unique())
    return st.sidebar.multiselect(label, opts, default=opts)


categories = multi("Category", "category")
channels = multi("Sales channel", "sales_channel")
regions = multi("Region", "region")
segments = multi("Customer segment", "customer_segment")

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start, end = pd.Timestamp(dmin), pd.Timestamp(dmax)

mask = (
    raw["category"].isin(categories)
    & raw["sales_channel"].isin(channels)
    & raw["region"].isin(regions)
    & raw["customer_segment"].isin(segments)
)
df = raw[mask & raw["transaction_date"].between(start, end)]

# previous period of the same length (for the KPI deltas)
span = end - start
prev = raw[mask & raw["transaction_date"].between(start - span - pd.Timedelta(days=1), start - pd.Timedelta(days=1))]

if df.empty:
    st.info("No data for the selected filters.", icon=":material/info:")
    st.stop()

# ------------------------------------------------------------------ KPIs
cur, old = kpis(df), kpis(prev)
has_prev = not prev.empty

k = st.columns(6)
k[0].metric("Total sales revenue", fmt_money(cur["revenue"]), delta_pct(cur["revenue"], old["revenue"]) if has_prev else None)
k[1].metric("Transactions", f"{cur['txns']:,}", delta_pct(cur["txns"], old["txns"]) if has_prev else None)
k[2].metric("Avg order value", f"${cur['aov']:,.2f}", delta_pct(cur["aov"], old["aov"]) if has_prev else None)
k[3].metric("Units sold", f"{cur['units']:,}", delta_pct(cur["units"], old["units"]) if has_prev else None)
k[4].metric("Unique customers", f"{cur['customers']:,}", delta_pct(cur["customers"], old["customers"]) if has_prev else None)
k[5].metric("Avg discount", f"{cur['disc']:.2f}%")

best_cat, best_cat_share = top_share(df, "category")
best_region, best_region_share = top_share(df, "region")
best_channel, best_channel_share = top_share(df, "sales_channel")
best_segment, best_segment_share = top_share(df, "customer_segment")

k2 = st.columns(4)
k2[0].metric("Top category", best_cat, f"{best_cat_share:.1f}% of revenue", delta_color="off")
k2[1].metric("Top region", best_region, f"{best_region_share:.1f}% of revenue", delta_color="off")
k2[2].metric("Top channel", best_channel, f"{best_channel_share:.1f}% of revenue", delta_color="off")
k2[3].metric("Top segment", best_segment, f"{best_segment_share:.1f}% of revenue", delta_color="off")
if has_prev:
    st.caption("Deltas compare against the previous period of the same length.")

# ------------------------------------------------------------------ sales over time
st.subheader("Sales performance over time")

left, right = st.columns([3, 2])
with left:
    with st.container(border=True):
        st.markdown("**Monthly revenue & transactions**")
        monthly = (
            df.groupby(pd.Grouper(key="transaction_date", freq="MS"))
            .agg(revenue=("sales_amount", "sum"), transactions=("transaction_id", "count"))
            .reset_index()
        )
        fig = px.line(monthly, x="transaction_date", y="revenue", markers=True,
                      labels={"transaction_date": "", "revenue": "Revenue ($)"})
        fig.update_traces(line_color=BLUE)
        st.plotly_chart(style(fig, 320, legend=False), width="stretch")
with right:
    with st.container(border=True):
        st.markdown("**Revenue by day of week**")
        dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        dow = (
            df.assign(dow=df["transaction_date"].dt.day_name())
            .groupby("dow")["sales_amount"].sum().reindex(dow_order).reset_index()
        )
        fig = px.bar(dow, x="dow", y="sales_amount", labels={"dow": "", "sales_amount": "Revenue ($)"})
        fig.update_traces(marker_color=BLUE)
        st.plotly_chart(style(fig, 320, legend=False), width="stretch")

# product sales over time (your original chart)
with st.container(border=True):
    st.markdown("**Product sales over time**")
    products = sorted(df["product_name"].unique())
    chosen = st.multiselect("Select products", products, default=products[:5])
    if chosen:
        prod_monthly = (
            df[df["product_name"].isin(chosen)]
            .groupby([pd.Grouper(key="transaction_date", freq="MS"), "product_name"])["sales_amount"]
            .sum().reset_index()
        )
        fig = px.line(prod_monthly, x="transaction_date", y="sales_amount", color="product_name",
                      color_discrete_sequence=LINE_COLORS,
                      labels={"transaction_date": "", "sales_amount": "Revenue ($)", "product_name": "Product"})
        st.plotly_chart(style(fig, 340), width="stretch")
    else:
        st.info("Pick at least one product.", icon=":material/info:")

# ------------------------------------------------------------------ products & regions
st.subheader("Product & regional performance")
a, b, c = st.columns(3)
with a:
    with st.container(border=True):
        st.markdown("**Revenue by category**")
        cat = df.groupby("category")["sales_amount"].sum().sort_values().reset_index()
        fig = px.bar(cat, x="sales_amount", y="category", orientation="h",
                     labels={"sales_amount": "Revenue ($)", "category": ""})
        fig.update_traces(marker_color=BLUE)
        st.plotly_chart(style(fig, 320, legend=False), width="stretch")
with b:
    with st.container(border=True):
        st.markdown("**Top 10 / bottom 5 products**")
        prod = df.groupby("product_name")["sales_amount"].sum().sort_values(ascending=False)
        show = pd.concat([prod.head(10), prod.tail(5)]).reset_index()
        show["group"] = ["Top 10"] * 10 + ["Bottom 5"] * 5
        fig = px.bar(show.iloc[::-1], x="sales_amount", y="product_name", orientation="h", color="group",
                     color_discrete_map={"Top 10": BLUE, "Bottom 5": RED},
                     labels={"sales_amount": "Revenue ($)", "product_name": ""})
        st.plotly_chart(style(fig, 320), width="stretch")
with c:
    with st.container(border=True):
        st.markdown("**Revenue by region**")
        reg = df.groupby("region")["sales_amount"].sum().sort_values(ascending=False).reset_index()
        fig = px.bar(reg, x="region", y="sales_amount", labels={"region": "", "sales_amount": "Revenue ($)"})
        fig.update_traces(marker_color=BLUE)
        st.plotly_chart(style(fig, 320, legend=False), width="stretch")

# ------------------------------------------------------------------ channels, segments, payments
st.subheader("Channels, customers & payments")
a, b, c = st.columns(3)
with a:
    with st.container(border=True):
        st.markdown("**Revenue by sales channel**")
        ch = df.groupby("sales_channel")["sales_amount"].sum().reset_index()
        fig = px.pie(ch, names="sales_channel", values="sales_amount", hole=0.5,
                     color_discrete_sequence=LINE_COLORS)
        st.plotly_chart(style(fig, 300), width="stretch")
with b:
    with st.container(border=True):
        st.markdown("**Customer segments: revenue & avg order value**")
        seg = (
            df.groupby("customer_segment")
            .agg(revenue=("sales_amount", "sum"), aov=("sales_amount", "mean"))
            .reset_index()
        )
        fig = px.bar(seg, x="customer_segment", y="revenue", text=seg["aov"].map(lambda v: f"AOV ${v:,.0f}"),
                     labels={"customer_segment": "", "revenue": "Revenue ($)"})
        fig.update_traces(marker_color=BLUE, textposition="outside")
        st.plotly_chart(style(fig, 300, legend=False), width="stretch")
with c:
    with st.container(border=True):
        st.markdown("**Payment methods (share of transactions)**")
        pay = df["payment_method"].value_counts().reset_index()
        pay.columns = ["payment_method", "count"]
        fig = px.bar(pay, x="payment_method", y="count", labels={"payment_method": "", "count": "Transactions"})
        fig.update_traces(marker_color=BLUE)
        st.plotly_chart(style(fig, 300, legend=False), width="stretch")

# ------------------------------------------------------------------ discounts
st.subheader("Discount analysis")
a, b = st.columns(2)
disc = (
    df.groupby("discount_pct")
    .agg(transactions=("transaction_id", "count"), avg_qty=("quantity", "mean"),
         revenue=("sales_amount", "sum"), avg_sales=("sales_amount", "mean"))
    .reset_index()
)
with a:
    with st.container(border=True):
        st.markdown("**Transactions by discount level**")
        fig = px.bar(disc, x=disc["discount_pct"].astype(str) + "%", y="transactions",
                     labels={"x": "Discount", "transactions": "Transactions"})
        fig.update_traces(marker_color=BLUE)
        st.plotly_chart(style(fig, 300, legend=False), width="stretch")
with b:
    with st.container(border=True):
        st.markdown("**Does a bigger discount sell more units? (avg quantity per order)**")
        fig = px.line(disc, x=disc["discount_pct"].astype(str) + "%", y="avg_qty", markers=True,
                      labels={"x": "Discount", "avg_qty": "Avg units per transaction"})
        fig.update_traces(line_color=RED)
        fig.update_yaxes(rangemode="tozero")
        st.plotly_chart(style(fig, 300, legend=False), width="stretch")

# ------------------------------------------------------------------ data
with st.expander("Show dataset"):
    st.dataframe(df, width="stretch")
