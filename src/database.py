
import duckdb

# Connect to FinOpsFlow database
connection = duckdb.connect("database/finops.duckdb")

print("FinOpsFlow DuckDB connected successfully!")

# Check DuckDB version
version = connection.execute(
    "SELECT version()"
).fetchone()

print("DuckDB Version:", version[0])

connection.close()
