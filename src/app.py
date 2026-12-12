
import os
import streamlit as st
import duckdb
import pandas as pd

st.set_page_config(
    page_title="FinOpsFlow Dashboard",
    page_icon="☁️",
    layout="wide"
)

st.title("☁️ FinOpsFlow")
st.subheader("Cloud Cost Analytics Dashboard")

# Create database folder if it does not exist
os.makedirs("database", exist_ok=True)

# Connect to DuckDB
connection = duckdb.connect("database/finops.duckdb")

# Create billing table
connection.execute("""
CREATE TABLE IF NOT EXISTS cloud_billing (
    billing_date DATE,
    cloud_provider VARCHAR,
    service_name VARCHAR,
    customer_name VARCHAR,
    cost DOUBLE
)
""")

# Insert sample data only if the table is empty
count = connection.execute(
    "SELECT COUNT(*) FROM cloud_billing"
).fetchone()[0]

if count == 0:
    connection.execute("""
    INSERT INTO cloud_billing VALUES
    ('2026-12-01', 'AWS', 'EC2', 'Customer A', 120.50),
    ('2026-12-01', 'Azure', 'Storage', 'Customer B', 80.00),
    ('2026-12-02', 'GCP', 'Compute Engine', 'Customer A', 150.75),
    ('2026-12-02', 'AWS', 'S3', 'Customer C', 45.25),
    ('2026-12-03', 'Azure', 'Virtual Machines', 'Customer A', 200.00)
    """)

# Read billing data
df = connection.execute(
    "SELECT * FROM cloud_billing"
).df()

connection.close()

# Dashboard metrics
total_cost = df["cost"].sum()
total_customers = df["customer_name"].nunique()
total_providers = df["cloud_provider"].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("Total Cloud Cost", f"${total_cost:,.2f}")
col2.metric("Total Customers", total_customers)
col3.metric("Cloud Providers", total_providers)

# Provider cost analysis
st.subheader("Cloud Provider Cost Analysis")
provider_cost = df.groupby("cloud_provider")["cost"].sum()
st.bar_chart(provider_cost)

# Customer cost analysis
st.subheader("Customer Cost Analysis")
customer_cost = df.groupby("customer_name")["cost"].sum()
st.bar_chart(customer_cost)

# Daily cost analysis
st.subheader("Daily Cloud Cost Trend")
daily_cost = df.groupby("billing_date")["cost"].sum()
st.line_chart(daily_cost)

# Billing records
st.subheader("Billing Records")
st.dataframe(df, use_container_width=True)
