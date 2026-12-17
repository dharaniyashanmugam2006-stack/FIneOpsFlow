
import duckdb

con = duckdb.connect("database/finops.duckdb", read_only=True)

print("\n1. REGION DISTRIBUTION")

query = """
SELECT
    cloud_provider,
    region,
    COUNT(*) AS record_count
FROM cloud_billing
GROUP BY cloud_provider, region
ORDER BY cloud_provider, region
"""
print(con.execute(query).df().to_string(index=False))


print("\n2. MISSING REGION VALUES")

query = """
SELECT COUNT(*) AS missing_regions
FROM cloud_billing
WHERE region IS NULL
   OR TRIM(region) = ''
"""
print(con.execute(query).df().to_string(index=False))


print("\n3. REGION VALUES WITH EXTRA SPACES")

query = """
SELECT COUNT(*) AS extra_space_regions
FROM cloud_billing
WHERE region IS NOT NULL
  AND region <> TRIM(region)
"""
print(con.execute(query).df().to_string(index=False))


con.close()
