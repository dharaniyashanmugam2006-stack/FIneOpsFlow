from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

# Project and database paths
ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "finops.duckdb"

# Page configuration
st.set_page_config(
    page_title="FinOpsFlow Dashboard",
    page_icon="💰",
    layout="wide"
)

st.title("💰 FinOpsFlow")
st.subheader("Cloud Cost Intelligence Dashboard")

# Check database
if not DB_PATH.exists():
    st.error("Database not found. Run python src/ingestion.py first.")
    st.stop()

# Connect to DuckDB
connection = duckdb.connect(str(DB_PATH), read_only=True)

try:
    table_exists = connection.execute("""
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_name = 'cloud_billing'
    """).fetchone()[0]

    if not table_exists:
        st.error("Billing table not found. Run ingestion first.")
        st.stop()

    df = connection.execute("""
        SELECT *
        FROM cloud_billing
        ORDER BY date
    """).df()

finally:
    connection.close()

if df.empty:
    st.warning("No billing records available.")
    st.stop()

# Convert date column
df["date"] = pd.to_datetime(df["date"])

# KPI calculations
total_cost = df["net_cost"].sum()
total_accounts = df["account_id"].nunique()
total_providers = df["cloud_provider"].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("Total Net Cost", f"${total_cost:,.2f}")
col2.metric("Total Accounts", total_accounts)
col3.metric("Cloud Providers", total_providers)

# Cloud provider analysis
st.subheader("Cloud Provider Cost Analysis")

provider_cost = (
    df.groupby("cloud_provider")["net_cost"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(provider_cost)

# Account-wise analysis
st.subheader("Account-wise Cost Analysis")

account_cost = (
    df.groupby("account_id")["net_cost"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(account_cost)

# Daily cloud cost trend
st.subheader("Daily Cloud Cost Trend")

daily_cost = (
    df.groupby("date")["net_cost"]
    .sum()
    .sort_index()
)

st.caption(
    f"Daily data covers "
    f"{daily_cost.index.min().strftime('%d %b %Y')} "
    f"to {daily_cost.index.max().strftime('%d %b %Y')} "
    f"({len(daily_cost)} days)."
)

st.line_chart(
    daily_cost,
    x_label="Date",
    y_label="Daily Net Cost (USD)",
    height=400
)

# Monthly cloud cost trend
st.subheader("Monthly Cloud Cost Trend")

monthly_cost = daily_cost.resample("MS").sum()

monthly_cost.index = monthly_cost.index.strftime("%b %Y")

st.bar_chart(
    monthly_cost,
    x_label="Month",
    y_label="Monthly Net Cost (USD)",
    height=350
)

# Cloud billing records
st.subheader("Cloud Billing Records")

st.dataframe(
    df.head(1000),
    use_container_width=True
)

st.caption(
    f"Showing 1,000 of {len(df):,} actual billing records."
)