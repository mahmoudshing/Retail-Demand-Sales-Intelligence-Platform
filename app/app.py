import os

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(APP_DIR, "Sales_transactions_2022_2025.csv")

st.set_page_config(page_title="Retail Sales Intelligence", page_icon="🛒", layout="wide")


RED, GREY, BLUE = "#ff2b2b", "#9aa0a6", "#7cc4ff"
LINE_COLORS = ["#4aa3ff", "#ff6b6b", "#ffd166", "#06d6a0", "#c77dff", "#ff9f43", "#8ecae6"]


# ------------------------------------------------------------------ helpers
def canonical(s: pd.Series) -> pd.Series:
    """Merge spelling variants ('credit card', 'CreditCard', ' PayPal ') into the most frequent spelling."""
    s = s.astype("string").str.strip()
    key = s.str.lower().str.replace(r"[\s_\-]+", "", regex=True)
    best = s.groupby(key).agg(lambda x: x.value_counts().index[0])
    return key.map(best)


@st.cache_data
def load_data(path) -> pd.DataFrame:
    df = pd.read_csv(path)

    # --- cleaning (the raw file has duplicates, inconsistent spelling and a few invalid values)
    df = df.drop_duplicates("Transaction_ID").copy()
    df["Region"] = df["Region"].replace({"NRW": "North Rhine-Westphalia", "North East": "Northeast"})
    for c in ["Customer_Gender", "Product_Category", "Payment_Method", "Order_Status",
              "Region", "City", "Customer_Segment", "Sales_Channel", "Country",
              "Product_Name", "Product_Subcategory", "Store_Name", "Shipping_Method"]:
        df[c] = canonical(df[c]).fillna("Unknown")

    df = df[df["Quantity"] > 0]
    df.loc[~df["Discount_Percentage"].between(0, 100), "Discount_Percentage"] = np.nan
    df.loc[~df["Customer_Age"].between(16, 90), "Customer_Age"] = np.nan

    # --- derived columns
    df["Order_Date"] = pd.to_datetime(df["Order_Date"])
    df["Margin_Pct"] = df["Profit"] / df["Sales_Amount"] * 100
    df["Age_Group"] = pd.cut(df["Customer_Age"], [15, 24, 34, 44, 54, 64, 90],
                             labels=["16-24", "25-34", "35-44", "45-54", "55-64", "65+"])
    df["Returned"] = df["Return_Flag"].eq("Yes")
    return df


def style(fig, height=300, legend=True):
    """Transparent background, small fonts -> follows the Streamlit theme (light/dark/custom)."""
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=11),
        showlegend=legend,
        legend=dict(orientation="h", y=-0.25, title=None),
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


def delta_pts(cur: float, prev: float):
    """Change in percentage points (for rates / margins)."""
    if prev is None or pd.isna(prev):
        return None
    return f"{cur - prev:+.1f} pts"


def kpis(d: pd.DataFrame) -> dict:
    rev = d["Sales_Amount"].sum()
    return {
        "revenue": rev,
        "profit": d["Profit"].sum(),
        "margin": d["Profit"].sum() / rev * 100 if rev else 0,
        "txns": len(d),
        "aov": d["Sales_Amount"].mean() if len(d) else 0,
        "units": d["Quantity"].sum(),
        "customers": d["Customer_ID"].nunique(),
        "disc": d["Discount_Percentage"].mean() if len(d) else 0,
        "return_rate": d["Returned"].mean() * 100 if len(d) else 0,
        "rating": d["Customer_Rating"].mean() if len(d) else 0,
    }


def top_share(d: pd.DataFrame, col: str):
    s = d.groupby(col)["Sales_Amount"].sum().sort_values(ascending=False)
    return s.index[0], s.iloc[0] / s.sum() * 100


def bar(data, x, y, height=300, horizontal=False, color=None, **kw):
    fig = px.bar(data, x=x, y=y, orientation="h" if horizontal else "v", color=color, **kw)
    if color is None:
        fig.update_traces(marker_color=BLUE)
    return style(fig, height, legend=color is not None)


# ------------------------------------------------------------------ header
st.title(":material/shopping_cart: Retail Sales Intelligence")
st.caption("Analyze sales performance, profitability, customers, channels, discounts and returns (2022-2025).")
raw=load_data(DATA_PATH)

# ------------------------------------------------------------------ sidebar filters
st.sidebar.title("Dashboard filters")
st.sidebar.caption("Customize your analysis here")

dmin, dmax = raw["Order_Date"].min().date(), raw["Order_Date"].max().date()
date_range = st.sidebar.date_input("Date range", (dmin, dmax), min_value=dmin, max_value=dmax)


def multi(label: str, col: str, default=None):
    opts = sorted(raw[col].dropna().unique())
    return st.sidebar.multiselect(label, opts, default=opts if default is None else default)


statuses = multi("Order status", "Order_Status",
                 default=[s for s in sorted(raw["Order_Status"].unique()) if s != "Cancelled"])
categories = multi("Category", "Product_Category")
channels = multi("Sales channel", "Sales_Channel")
countries = multi("Country", "Country")
segments = multi("Customer segment", "Customer_Segment")
st.sidebar.caption("Cancelled orders are excluded by default.")

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
else:
    start, end = pd.Timestamp(dmin), pd.Timestamp(dmax)

mask = (
    raw["Order_Status"].isin(statuses)
    & raw["Product_Category"].isin(categories)
    & raw["Sales_Channel"].isin(channels)
    & raw["Country"].isin(countries)
    & raw["Customer_Segment"].isin(segments)
)
df = raw[mask & raw["Order_Date"].between(start, end)]

# previous period of the same length (for the KPI deltas)
span = end - start
prev = raw[mask & raw["Order_Date"].between(start - span - pd.Timedelta(days=1), start - pd.Timedelta(days=1))]

if df.empty:
    st.info("No data for the selected filters.", icon=":material/info:")
    st.stop()

# ------------------------------------------------------------------ KPIs
cur, old = kpis(df), kpis(prev)
has_prev = not prev.empty


def d(fn, key):
    return fn(cur[key], old[key]) if has_prev else None


k = st.columns(6)
k[0].metric("Total sales revenue", fmt_money(cur["revenue"]), d(delta_pct, "revenue"))
k[1].metric("Total profit", fmt_money(cur["profit"]), d(delta_pct, "profit"))
k[2].metric("Profit margin", f"{cur['margin']:.1f}%", d(delta_pts, "margin"))
k[3].metric("Transactions", f"{cur['txns']:,}", d(delta_pct, "txns"))
k[4].metric("Avg order value", f"${cur['aov']:,.2f}", d(delta_pct, "aov"))
k[5].metric("Units sold", f"{cur['units']:,}", d(delta_pct, "units"))

best_cat, best_cat_share = top_share(df, "Product_Category")
best_ch, best_ch_share = top_share(df, "Sales_Channel")

k2 = st.columns(6)
k2[0].metric("Unique customers", f"{cur['customers']:,}", d(delta_pct, "customers"))
k2[1].metric("Avg discount", f"{cur['disc']:.2f}%")
k2[2].metric("Return rate", f"{cur['return_rate']:.1f}%", d(delta_pts, "return_rate"), delta_color="inverse")
k2[3].metric("Avg customer rating", f"{cur['rating']:.2f} / 5")
k2[4].metric("Top category", best_cat, f"{best_cat_share:.1f}% of revenue", delta_color="off")
k2[5].metric("Top channel", best_ch, f"{best_ch_share:.1f}% of revenue", delta_color="off")
if has_prev:
    st.caption("Deltas compare against the previous period of the same length.")

tab_over, tab_prod, tab_cust, tab_disc = st.tabs(
    ["Sales overview", "Products", "Customers & channels", "Discounts & returns"]
)

# ================================================================== SALES OVERVIEW
with tab_over:
    left, right = st.columns([3, 2])
    with left:
        with st.container(border=True):
            st.markdown("**Monthly revenue & profit**")
            monthly = (
                df.groupby(pd.Grouper(key="Order_Date", freq="MS"))
                .agg(Revenue=("Sales_Amount", "sum"), Profit=("Profit", "sum"))
                .reset_index().melt("Order_Date", var_name="Metric", value_name="USD")
            )
            fig = px.line(monthly, x="Order_Date", y="USD", color="Metric", markers=True,
                          color_discrete_sequence=[BLUE, RED], labels={"Order_Date": ""})
            st.plotly_chart(style(fig, 330), width="stretch")
    with right:
        with st.container(border=True):
            st.markdown("**Year-over-year revenue by month**")
            yoy = df.assign(Year=df["Order_Date"].dt.year.astype(str), Month=df["Order_Date"].dt.month)
            yoy = yoy.groupby(["Year", "Month"])["Sales_Amount"].sum().reset_index()
            fig = px.line(yoy, x="Month", y="Sales_Amount", color="Year", markers=True,
                          color_discrete_sequence=LINE_COLORS, labels={"Sales_Amount": "Revenue ($)"})
            fig.update_xaxes(dtick=1)
            st.plotly_chart(style(fig, 330), width="stretch")

    with st.container(border=True):
        st.markdown("**Product sales over time**")
        products = sorted(df["Product_Name"].unique())
        top5 = df.groupby("Product_Name")["Sales_Amount"].sum().nlargest(5).index.tolist()
        chosen = st.multiselect("Select products", products, default=top5)
        if chosen:
            pm = (
                df[df["Product_Name"].isin(chosen)]
                .groupby([pd.Grouper(key="Order_Date", freq="MS"), "Product_Name"])["Sales_Amount"]
                .sum().reset_index()
            )
            fig = px.line(pm, x="Order_Date", y="Sales_Amount", color="Product_Name",
                          color_discrete_sequence=LINE_COLORS,
                          labels={"Order_Date": "", "Sales_Amount": "Revenue ($)", "Product_Name": "Product"})
            st.plotly_chart(style(fig, 340), width="stretch")
        else:
            st.info("Pick at least one product.", icon=":material/info:")

    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            st.markdown("**Revenue by country**")
            ct = df.groupby("Country")["Sales_Amount"].sum().sort_values().reset_index()
            st.plotly_chart(bar(ct, "Sales_Amount", "Country", horizontal=True,
                                labels={"Sales_Amount": "Revenue ($)", "Country": ""}), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Revenue by day of week**")
            order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            dow = (df.assign(Day=df["Order_Date"].dt.day_name())
                   .groupby("Day")["Sales_Amount"].sum().reindex(order).reset_index())
            st.plotly_chart(bar(dow, "Day", "Sales_Amount",
                                labels={"Day": "", "Sales_Amount": "Revenue ($)"}), width="stretch")

# ================================================================== PRODUCTS
with tab_prod:
    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            st.markdown("**Revenue by category (label = profit margin)**")
            cat = (df.groupby("Product_Category")
                   .agg(Revenue=("Sales_Amount", "sum"), Profit=("Profit", "sum")).reset_index())
            cat["Margin"] = cat["Profit"] / cat["Revenue"] * 100
            cat = cat.sort_values("Revenue")
            fig = px.bar(cat, x="Revenue", y="Product_Category", orientation="h",
                         text=cat["Margin"].map(lambda v: f"{v:.1f}%"),
                         labels={"Revenue": "Revenue ($)", "Product_Category": ""})
            fig.update_traces(marker_color=BLUE, textposition="outside")
            st.plotly_chart(style(fig, 320, legend=False), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Revenue by subcategory**")
            sub = df.groupby("Product_Subcategory")["Sales_Amount"].sum().sort_values().reset_index()
            st.plotly_chart(bar(sub, "Sales_Amount", "Product_Subcategory", 320, horizontal=True,
                                labels={"Sales_Amount": "Revenue ($)", "Product_Subcategory": ""}), width="stretch")

    a, b = st.columns(2)
    prod = df.groupby("Product_Name").agg(Revenue=("Sales_Amount", "sum"), Profit=("Profit", "sum"),
                                          Units=("Quantity", "sum")).reset_index()
    prod["Margin"] = prod["Profit"] / prod["Revenue"] * 100
    with a:
        with st.container(border=True):
            st.markdown("**Top 10 and bottom 5 products by revenue**")
            ranked = prod.sort_values("Revenue", ascending=False)
            show = pd.concat([ranked.head(10).assign(Group="Top 10"), ranked.tail(5).assign(Group="Bottom 5")])
            fig = px.bar(show.iloc[::-1], x="Revenue", y="Product_Name", orientation="h", color="Group",
                         color_discrete_map={"Top 10": BLUE, "Bottom 5": RED},
                         labels={"Revenue": "Revenue ($)", "Product_Name": ""})
            st.plotly_chart(style(fig, 420), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Revenue vs profit margin per product**")
            fig = px.scatter(prod, x="Revenue", y="Margin", size="Units", hover_name="Product_Name",
                             labels={"Revenue": "Revenue ($)", "Margin": "Profit margin (%)"})
            fig.update_traces(marker_color=BLUE)
            st.plotly_chart(style(fig, 420, legend=False), width="stretch")

# ================================================================== CUSTOMERS & CHANNELS
with tab_cust:
    a, b, c = st.columns(3)
    with a:
        with st.container(border=True):
            st.markdown("**Revenue by sales channel**")
            ch = df.groupby("Sales_Channel")["Sales_Amount"].sum().reset_index()
            fig = px.pie(ch, names="Sales_Channel", values="Sales_Amount", hole=0.5,
                         color_discrete_sequence=LINE_COLORS)
            st.plotly_chart(style(fig, 300), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Customer segments (label = avg order value)**")
            seg = (df.groupby("Customer_Segment")
                   .agg(Revenue=("Sales_Amount", "sum"), AOV=("Sales_Amount", "mean")).reset_index())
            fig = px.bar(seg, x="Customer_Segment", y="Revenue", text=seg["AOV"].map(lambda v: f"AOV ${v:,.0f}"),
                         labels={"Customer_Segment": "", "Revenue": "Revenue ($)"})
            fig.update_traces(marker_color=BLUE, textposition="outside")
            st.plotly_chart(style(fig, 300, legend=False), width="stretch")
    with c:
        with st.container(border=True):
            st.markdown("**Payment methods (share of transactions)**")
            pay = df["Payment_Method"].value_counts().reset_index()
            pay.columns = ["Payment_Method", "Transactions"]
            st.plotly_chart(bar(pay, "Payment_Method", "Transactions",
                                labels={"Payment_Method": ""}), width="stretch")

    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            st.markdown("**Monthly revenue by channel**")
            cm = (df.groupby([pd.Grouper(key="Order_Date", freq="MS"), "Sales_Channel"])["Sales_Amount"]
                  .sum().reset_index())
            fig = px.line(cm, x="Order_Date", y="Sales_Amount", color="Sales_Channel",
                          color_discrete_sequence=LINE_COLORS, labels={"Order_Date": "", "Sales_Amount": "Revenue ($)"})
            st.plotly_chart(style(fig, 320), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Store performance**")
            st_perf = df.groupby("Store_Name")["Sales_Amount"].sum().sort_values().reset_index()
            st.plotly_chart(bar(st_perf, "Sales_Amount", "Store_Name", 320, horizontal=True,
                                labels={"Sales_Amount": "Revenue ($)", "Store_Name": ""}), width="stretch")

    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            st.markdown("**Revenue by age group**")
            age = df.groupby("Age_Group", observed=True)["Sales_Amount"].sum().reset_index()
            st.plotly_chart(bar(age, "Age_Group", "Sales_Amount",
                                labels={"Age_Group": "", "Sales_Amount": "Revenue ($)"}), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Revenue by gender**")
            gen = df.groupby("Customer_Gender")["Sales_Amount"].sum().reset_index()
            fig = px.pie(gen, names="Customer_Gender", values="Sales_Amount", hole=0.5,
                         color_discrete_sequence=LINE_COLORS)
            st.plotly_chart(style(fig, 300), width="stretch")

# ================================================================== DISCOUNTS & RETURNS
with tab_disc:
    disc = (df.dropna(subset=["Discount_Percentage"]).groupby("Discount_Percentage")
            .agg(Transactions=("Transaction_ID", "count"), AvgQty=("Quantity", "mean"),
                 Revenue=("Sales_Amount", "sum"), Profit=("Profit", "sum")).reset_index())
    disc["Margin"] = disc["Profit"] / disc["Revenue"] * 100
    disc["Level"] = disc["Discount_Percentage"].astype(int).astype(str) + "%"

    a, b, c = st.columns(3)
    with a:
        with st.container(border=True):
            st.markdown("**Transactions by discount level**")
            st.plotly_chart(bar(disc, "Level", "Transactions", labels={"Level": "Discount"}), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Avg units per order by discount**")
            fig = px.line(disc, x="Level", y="AvgQty", markers=True,
                          labels={"Level": "Discount", "AvgQty": "Avg units per transaction"})
            fig.update_traces(line_color=RED)
            fig.update_yaxes(rangemode="tozero")
            st.plotly_chart(style(fig, 300, legend=False), width="stretch")
    with c:
        with st.container(border=True):
            st.markdown("**Profit margin by discount**")
            fig = px.line(disc, x="Level", y="Margin", markers=True,
                          labels={"Level": "Discount", "Margin": "Profit margin (%)"})
            fig.update_traces(line_color=BLUE)
            st.plotly_chart(style(fig, 300, legend=False), width="stretch")

    a, b = st.columns(2)
    with a:
        with st.container(border=True):
            st.markdown("**Revenue by promotion code**")
            promo = df["Promotion_Code"].fillna("No promotion")
            pr = df.assign(Promo=promo).groupby("Promo")["Sales_Amount"].sum().sort_values().reset_index()
            st.plotly_chart(bar(pr, "Sales_Amount", "Promo", 320, horizontal=True,
                                labels={"Sales_Amount": "Revenue ($)", "Promo": ""}), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Return rate by category**")
            rr = (df.groupby("Product_Category")["Returned"].mean() * 100).sort_values().reset_index()
            st.plotly_chart(bar(rr, "Returned", "Product_Category", 320, horizontal=True,
                                labels={"Returned": "Return rate (%)", "Product_Category": ""}), width="stretch")

    a, b, c = st.columns(3)
    with a:
        with st.container(border=True):
            st.markdown("**Return reasons**")
            rs = df.loc[df["Returned"], "Return_Reason"].fillna("Not specified").value_counts().reset_index()
            rs.columns = ["Reason", "Returns"]
            st.plotly_chart(bar(rs, "Reason", "Returns", labels={"Reason": ""}), width="stretch")
    with b:
        with st.container(border=True):
            st.markdown("**Order status (all orders in range)**")
            ost = raw[raw["Order_Date"].between(start, end)]["Order_Status"].value_counts().reset_index()
            ost.columns = ["Status", "Orders"]
            st.plotly_chart(bar(ost, "Status", "Orders", labels={"Status": ""}), width="stretch")
    with c:
        with st.container(border=True):
            st.markdown("**Avg delivery days by shipping method**")
            dl = df.groupby("Shipping_Method")["Delivery_Days"].mean().reset_index()
            st.plotly_chart(bar(dl, "Shipping_Method", "Delivery_Days",
                                labels={"Shipping_Method": "", "Delivery_Days": "Avg days"}), width="stretch")

# ------------------------------------------------------------------ data
with st.expander("Show dataset"):
    st.dataframe(df, width="stretch")
