
import duckdb

con = duckdb.connect("database/finops.duckdb", read_only=True)

print("\n1. PROVIDER DIMENSION COUNTS")

query = """
SELECT
    cloud_provider,
    COUNT(DISTINCT account_id) AS accounts,
    COUNT(DISTINCT project_id) AS projects,
    COUNT(DISTINCT region) AS regions,
    COUNT(DISTINCT resource_type) AS resource_types
FROM cloud_billing
GROUP BY cloud_provider
ORDER BY cloud_provider
"""
print(con.execute(query).df().to_string(index=False))


print("\n2. MISSING DIMENSION VALUES")

query = """
SELECT
    COUNT(*) FILTER (WHERE cloud_provider IS NULL OR TRIM(cloud_provider) = '') AS missing_provider,
    COUNT(*) FILTER (WHERE account_id IS NULL OR TRIM(account_id) = '') AS missing_account,
    COUNT(*) FILTER (WHERE project_id IS NULL OR TRIM(project_id) = '') AS missing_project,
    COUNT(*) FILTER (WHERE region IS NULL OR TRIM(region) = '') AS missing_region,
    COUNT(*) FILTER (WHERE resource_type IS NULL OR TRIM(resource_type) = '') AS missing_resource_type
FROM cloud_billing
"""
print(con.execute(query).df().to_string(index=False))


print("\n3. DIMENSION VALUES WITH EXTRA SPACES")

query = """
SELECT
    COUNT(*) FILTER (WHERE cloud_provider IS NOT NULL AND cloud_provider <> TRIM(cloud_provider)) AS provider_spaces,
    COUNT(*) FILTER (WHERE account_id IS NOT NULL AND account_id <> TRIM(account_id)) AS account_spaces,
    COUNT(*) FILTER (WHERE project_id IS NOT NULL AND project_id <> TRIM(project_id)) AS project_spaces
FROM cloud_billing
"""
print(con.execute(query).df().to_string(index=False))


print("\n4. ACCOUNT IDS SHARED ACROSS PROVIDERS")

query = """
SELECT
    account_id,
    COUNT(DISTINCT cloud_provider) AS provider_count
FROM cloud_billing
WHERE account_id IS NOT NULL
GROUP BY account_id
HAVING COUNT(DISTINCT cloud_provider) > 1
ORDER BY account_id
"""
print(con.execute(query).df().to_string(index=False))


con.close()
