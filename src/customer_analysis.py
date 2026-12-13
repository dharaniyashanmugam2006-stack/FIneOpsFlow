from pathlib import Path
import duckdb

DB_PATH = Path(__file__).resolve().parents[1] / "database" / "finops.duckdb"

connection = duckdb.connect(str(DB_PATH), read_only=True)

try:
    result = connection.execute("""
        SELECT account_id, SUM(net_cost) AS total_cost
        FROM cloud_billing
        GROUP BY account_id
        ORDER BY total_cost DESC
    """).fetchall()

    print("Account-wise Cloud Cost Analysis:")
    for row in result:
        print(f"{row[0]}: {row[1]:,.2f}")

finally:
    connection.close()
