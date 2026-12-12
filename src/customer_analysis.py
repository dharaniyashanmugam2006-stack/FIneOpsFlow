import duckdb

connection = duckdb.connect("database/finops.duckdb")

result = connection.execute("""
SELECT
    customer_name,
    SUM(cost) AS total_cost
FROM cloud_billing
GROUP BY customer_name
ORDER BY total_cost DESC
""").fetchall()

print("Customer-wise Cloud Cost Analysis:")
for row in result:
    print(f"{row[0]}: ${row[1]:.2f}")

connection.close()