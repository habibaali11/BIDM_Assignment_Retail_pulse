from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(page_title="Retail Pulse | Business Intelligence", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "online_retail_clean.csv.gz"


@st.cache_data(show_spinner="Loading the cleaned retail transactions…")
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["InvoiceDate"])
    df["Revenue"] = df["Quantity"] * df["UnitPrice"]
    df["Month"] = df["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    df["Year"] = df["InvoiceDate"].dt.year
    return df


st.markdown("""
<style>
  .stApp {background: linear-gradient(145deg, #fff8fc 0%, #f4edff 100%);}
  [data-testid="stMetric"] {background:#fff; border:1px solid #eddaf7; padding:16px 18px; border-radius:14px; box-shadow:0 3px 14px #54246d12;}
  [data-testid="stSidebar"] {background:linear-gradient(180deg,#48205f 0%,#792d78 100%);}
  [data-testid="stSidebar"] * {color:#fff7ff;}
  h1, h2, h3 {color:#48205f;}
  .insight {background:#f8eafa;border-left:5px solid #d946a6;padding:15px 18px;border-radius:8px;color:#48205f;}
</style>
""", unsafe_allow_html=True)

st.title("📊 Retail Pulse")
st.caption("A business intelligence view of real UK online retail transactions · 2010–2011 · Revenue in GBP (£)")

if not DATA_PATH.exists():
    st.error("The cleaned dataset is missing. Run `python clean_data.py` from the project folder to create it.")
    st.stop()

data = load_data(str(DATA_PATH))
if data.empty:
    st.warning("The dataset has no rows to display.")
    st.stop()

st.sidebar.header("Explore the data")
min_date, max_date = data["InvoiceDate"].min().date(), data["InvoiceDate"].max().date()
date_range = st.sidebar.date_input("Invoice date", value=(min_date, max_date), min_value=min_date, max_value=max_date)
countries = sorted(data["Country"].dropna().unique().tolist())
country_default = ["United Kingdom"] if "United Kingdom" in countries else countries[:min(5, len(countries))]
selected_countries = st.sidebar.multiselect("Country", countries, default=country_default)
categories = sorted(data["Description"].dropna().unique().tolist())
selected_products = st.sidebar.multiselect("Product description", categories, help="Leave blank to include every product.")
if not selected_countries:
    st.info("Choose at least one country in the sidebar to see results.")
    st.stop()
if not isinstance(date_range, tuple) or len(date_range) != 2:
    st.info("Choose both a start date and an end date to see results.")
    st.stop()

filtered = data.loc[
    data["Country"].isin(selected_countries)
    & data["InvoiceDate"].dt.date.between(date_range[0], date_range[1])
]
if selected_products:
    filtered = filtered.loc[filtered["Description"].isin(selected_products)]
if filtered.empty:
    st.warning("No transactions match these filters. Try a wider date range or different selections.")
    st.stop()

revenue = filtered["Revenue"].sum()
orders = filtered["Invoice"].nunique()
customers = filtered["CustomerID"].nunique()
items = filtered["Quantity"].sum()
previous_start = pd.Timestamp(date_range[0]) - (pd.Timestamp(date_range[1]) - pd.Timestamp(date_range[0])) - pd.Timedelta(days=1)
previous_end = pd.Timestamp(date_range[0]) - pd.Timedelta(days=1)
previous = data.loc[data["Country"].isin(selected_countries) & data["InvoiceDate"].between(previous_start, previous_end)]
if selected_products:
    previous = previous.loc[previous["Description"].isin(selected_products)]
prev_rev = previous["Revenue"].sum()
delta = (revenue - prev_rev) / prev_rev * 100 if prev_rev else None

c1, c2, c3, c4 = st.columns(4)
c1.metric("Net revenue", f"£{revenue:,.0f}", f"{delta:+.1f}% vs prior period" if delta is not None else "No prior period")
c2.metric("Orders", f"{orders:,}", help="Unique invoice numbers after removing cancellations")
c3.metric("Customers", f"{customers:,}")
c4.metric("Items sold", f"{items:,.0f}", help="Total positive item quantities")

st.subheader("Sales over time")
trend = filtered.groupby("Month", as_index=False).agg(Revenue=("Revenue", "sum"), Orders=("Invoice", "nunique"))
fig = px.line(trend, x="Month", y="Revenue", markers=True, template="plotly_white", labels={"Month":"Month", "Revenue":"Revenue (£)"})
fig.update_traces(line_color="#d946a6", fill="tozeroy", fillcolor="rgba(217,70,166,.12)")
st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Country comparison")
    by_country = filtered.groupby("Country", as_index=False).agg(Revenue=("Revenue", "sum"), Orders=("Invoice", "nunique"))
    by_country = by_country.nlargest(12, "Revenue").sort_values("Revenue")
    st.plotly_chart(px.bar(by_country, x="Revenue", y="Country", orientation="h", template="plotly_white", color="Revenue", color_continuous_scale="Purples", labels={"Revenue":"Revenue (£)"}), use_container_width=True)
with right:
    st.subheader("Product revenue mix")
    by_product = filtered.groupby("Description", as_index=False)["Revenue"].sum().nlargest(10, "Revenue")
    st.plotly_chart(px.treemap(by_product, path=["Description"], values="Revenue", color="Revenue", color_continuous_scale="RdPu", template="plotly_white"), use_container_width=True)

top_country = filtered.groupby("Country")["Revenue"].sum().idxmax()
top_product = filtered.groupby("Description")["Revenue"].sum().idxmax()
top_month = trend.loc[trend["Revenue"].idxmax(), "Month"].strftime("%B %Y")
st.markdown(f'<div class="insight"><b>Automated insight</b><br>Across the current selection, <b>{top_country}</b> leads revenue (£{filtered.loc[filtered.Country == top_country, "Revenue"].sum():,.0f}). <b>{top_product}</b> is the top product, and <b>{top_month}</b> is the strongest month.</div>', unsafe_allow_html=True)

st.subheader("Filtered transaction data")
st.caption(f"Showing {len(filtered):,} cleaned transaction lines.")
st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"), "retail_transactions_filtered.csv", "text/csv")
st.dataframe(filtered.head(500), use_container_width=True, hide_index=True)

st.caption("Data: Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning Repository. DOI: 10.24432/C5BW33. Values are transaction-line sales (quantity × unit price); cancellations and invalid rows are excluded.")

