ï»¿
import duckdb

con = duckdb.connect("database/finops.duckdb", read_only=True)

print("\n1. PROVIDER-SERVICE-RESOURCE MATRIX")

query = """
SELECT
    cloud_provider,
    service,
    resource_type,
    COUNT(*) AS record_count
FROM cloud_billing
GROUP BY cloud_provider, service, resource_type
ORDER BY cloud_provider, service, resource_type
"""

result = con.execute(query).df()
print(result.to_string(index=False))


print("\n2. MATRIX SUMMARY")

query = """
SELECT
    COUNT(*) AS total_combinations,
    COUNT(DISTINCT cloud_provider) AS providers,
    COUNT(DISTINCT service) AS services,
    COUNT(DISTINCT resource_type) AS resource_types,
    SUM(record_count) AS total_records
FROM (
    SELECT
        cloud_provider,
        service,
        resource_type,
        COUNT(*) AS record_count
    FROM cloud_billing
    GROUP BY cloud_provider, service, resource_type
)
"""

print(con.execute(query).df().to_string(index=False))


print("\n3. LOW RECORD COUNT COMBINATIONS")

query = """
SELECT
    cloud_provider,
    service,
    resource_type,
    COUNT(*) AS record_count
FROM cloud_billing
GROUP BY cloud_provider, service, resource_type
HAVING COUNT(*) < 10
ORDER BY record_count
"""

result = con.execute(query).df()

if result.empty:
    print("No combinations have fewer than 10 records.")
else:
    print(result.to_string(index=False))


con.close()
