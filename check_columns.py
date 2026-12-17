
import duckdb

con = duckdb.connect("database/finops.duckdb", read_only=True)

print("\n1. TABLE STRUCTURE")

result = con.execute("DESCRIBE cloud_billing").df()
print(result[["column_name", "column_type"]].to_string(index=False))


print("\n2. MISSING VALUES BY COLUMN")

columns = con.execute("DESCRIBE cloud_billing").df()["column_name"].tolist()

checks = []

for column in columns:
    checks.append(
        f'COUNT(*) FILTER (WHERE "{column}" IS NULL) AS "{column}"'
    )

query = f"""
SELECT
    {", ".join(checks)}
FROM cloud_billing
"""

missing = con.execute(query).df().T
missing.columns = ["missing_count"]
missing.index.name = "column_name"

print(missing.to_string())


print("\n3. TOTAL RECORDS AND COLUMNS")

query = """
SELECT
    COUNT(*) AS total_records
FROM cloud_billing
"""

print(con.execute(query).df().to_string(index=False))
print("Total columns:", len(columns))

con.close()
