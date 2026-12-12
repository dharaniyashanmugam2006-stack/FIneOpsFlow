import duckdb

connection = duckdb.connect("database/finops.duckdb")

result = connection.execute("""
SELECT
    cloud_provider,
    SUM(cost) AS total_cost
FROM cloud_billing
GROUP BY cloud_provider
ORDER BY total_cost DESC
""").fetchall()

print("Cloud Provider Cost Analysis:")
for row in result:
    print(f"{row[0]}: ${row[1]:.2f}")

connection.close()