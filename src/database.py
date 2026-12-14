
from pathlib import Path
import duckdb

# Get the project root directory
ROOT = Path(__file__).resolve().parents[1]

# Set the absolute database path
DB_PATH = ROOT / "database" / "finops.duckdb"

# Connect to FinOpsFlow database
connection = duckdb.connect(str(DB_PATH))

try:
    print("FinOpsFlow DuckDB connected successfully!")

    version = connection.execute(
        "SELECT version()"
    ).fetchone()

    print("DuckDB Version:", version[0])

finally:
    connection.close()