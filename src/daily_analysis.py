import duckdb

connection = duckdb.connect("database/finops.duckdb")

result = connection.execute("""
SELECT
    billing_date,
    SUM(cost) AS daily_cost
FROM cloud_billing
GROUP BY billing_date
ORDER BY billing_date
""").fetchall()

print("Daily Cloud Cost Analysis:")
for row in result:
    print(f"{row[0]}: ${row[1]:.2f}")

connection.close()