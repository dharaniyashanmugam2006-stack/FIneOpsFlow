from pathlib import Path
import duckdb
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "finops.duckdb"

st.set_page_config(
    page_title="FinOpsFlow Dashboard",
    page_icon="💰",
    layout="wide"
)

st.title("💰 FinOpsFlow")
st.subheader("Cloud Cost Intelligence Dashboard")

if not DB_PATH.exists():
    st.error("Database not found. Run python src/ingestion.py first.")
    st.stop()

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
        SELECT * FROM cloud_billing
    """).df()

finally:
    connection.close()

if df.empty:
    st.warning("No billing records available.")
    st.stop()

df["date"] = pd.to_datetime(df["date"])

total_cost = df["net_cost"].sum()
total_accounts = df["account_id"].nunique()
total_providers = df["cloud_provider"].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("Total Net Cost", f"${total_cost:,.2f}")
col2.metric("Total Accounts", total_accounts)
col3.metric("Cloud Providers", total_providers)

st.subheader("Cloud Provider Cost Analysis")
provider_cost = df.groupby("cloud_provider")["net_cost"].sum()
st.bar_chart(provider_cost)

st.subheader("Account-wise Cost Analysis")
account_cost = (
    df.groupby("account_id")["net_cost"]
    .sum()
    .sort_values(ascending=False)
)
st.bar_chart(account_cost)

st.subheader("Daily Cloud Cost Trend")
daily_cost = df.groupby("date")["net_cost"].sum()
st.line_chart(daily_cost)

st.subheader("Cloud Billing Records")
st.dataframe(df.head(1000), use_container_width=True)

st.caption(
    f"Showing 1,000 of {len(df):,} actual billing records."
)
