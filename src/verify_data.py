import duckdb

connection = duckdb.connect("database/finops.duckdb")

result = connection.execute("""
SELECT * FROM cloud_billing
""").fetchall()

print("FinOpsFlow Billing Records:")
for row in result:
    print(row)

connection.close()