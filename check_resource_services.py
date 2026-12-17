ï»¿
import duckdb

con = duckdb.connect("database/finops.duckdb", read_only=True)

print("\n1. DISTINCT SERVICES BY PROVIDER AND RESOURCE TYPE")

query = """
SELECT
    cloud_provider,
    resource_type,
    COUNT(DISTINCT service) AS service_count,
    STRING_AGG(DISTINCT service, ', ' ORDER BY service) AS services
FROM cloud_billing
GROUP BY cloud_provider, resource_type
ORDER BY cloud_provider, resource_type
"""
print(con.execute(query).df().to_string(index=False))


print("\n2. MISSING SERVICE VALUES")

query = """
SELECT COUNT(*) AS missing_services
FROM cloud_billing
WHERE service IS NULL
   OR TRIM(service) = ''
"""
print(con.execute(query).df().to_string(index=False))


print("\n3. SERVICE VALUES WITH EXTRA SPACES")

query = """
SELECT COUNT(*) AS extra_space_services
FROM cloud_billing
WHERE service IS NOT NULL
  AND service <> TRIM(service)
"""
print(con.execute(query).df().to_string(index=False))


con.close()
