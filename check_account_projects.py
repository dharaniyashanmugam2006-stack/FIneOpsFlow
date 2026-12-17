
import duckdb

con = duckdb.connect("database/finops.duckdb", read_only=True)

print("\n1. PROJECT COUNT BY PROVIDER AND ACCOUNT")

query = """
SELECT
    cloud_provider,
    account_id,
    COUNT(DISTINCT project_id) AS project_count
FROM cloud_billing
GROUP BY cloud_provider, account_id
ORDER BY cloud_provider, account_id
"""
print(con.execute(query).df().to_string(index=False))


print("\n2. PROJECT IDS SHARED ACROSS ACCOUNTS")

query = """
SELECT
    project_id,
    COUNT(DISTINCT cloud_provider || ':' || account_id) AS account_count
FROM cloud_billing
WHERE project_id IS NOT NULL
GROUP BY project_id
HAVING COUNT(DISTINCT cloud_provider || ':' || account_id) > 1
ORDER BY project_id
"""
print(con.execute(query).df().to_string(index=False))


print("\n3. TOTAL DISTINCT PROJECT IDS")

query = """
SELECT COUNT(DISTINCT project_id) AS total_project_ids
FROM cloud_billing
"""
print(con.execute(query).df().to_string(index=False))


con.close()
