
import duckdb

# Connect to FinOpsFlow database
connection = duckdb.connect("database/finops.duckdb")

# Create cloud billing table
connection.execute("""
CREATE TABLE IF NOT EXISTS cloud_billing (
    billing_date DATE,
    cloud_provider VARCHAR,
    service_name VARCHAR,
    customer_name VARCHAR,
    cost DOUBLE
)
""")

print("Cloud billing table created successfully!")

# Display table structure
result = connection.execute(
    "DESCRIBE cloud_billing"
).fetchall()

for column in result:
    print(column)

connection.close()
