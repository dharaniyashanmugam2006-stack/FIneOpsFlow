from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "raw" / "cloud_budget_2023_dataset.csv"
DB_PATH = ROOT / "database" / "finops.duckdb"

REQUIRED_COLUMNS = {
    "date",
    "cloud_provider",
    "service",
    "account_id",
    "net_cost"
}


def load_billing_data():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {CSV_PATH}")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(DB_PATH))

    try:
        connection.execute("""
            CREATE OR REPLACE TEMP TABLE staging_billing AS
            SELECT * FROM read_csv_auto(?)
        """, [str(CSV_PATH)])

        columns = {
            row[0]
            for row in connection.execute(
                "DESCRIBE staging_billing"
            ).fetchall()
        }

        missing = REQUIRED_COLUMNS - columns
        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        row_count = connection.execute(
            "SELECT COUNT(*) FROM staging_billing"
        ).fetchone()[0]

        if row_count == 0:
            raise ValueError("The CSV dataset is empty.")

        connection.execute("""
            CREATE OR REPLACE TABLE cloud_billing AS
            SELECT * FROM staging_billing
        """)

        print("Actual cloud billing dataset loaded successfully!")
        print("Total records:", row_count)
        print("Total columns:", len(columns))

    finally:
        connection.close()


if __name__ == "__main__":
    load_billing_data()
