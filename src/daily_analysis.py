from pathlib import Path
import duckdb

DB_PATH = Path(__file__).resolve().parents[1] / "database" / "finops.duckdb"

connection = duckdb.connect(str(DB_PATH), read_only=True)

try:
    result = connection.execute("""
        SELECT date, SUM(net_cost) AS daily_cost
        FROM cloud_billing
        GROUP BY date
        ORDER BY date
    """).fetchall()

    print("Daily Cloud Cost Analysis:")
    for row in result:
        print(f"{row[0]}: {row[1]:,.2f}")

finally:
    connection.close()
