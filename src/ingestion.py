from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "database" / "finops.duckdb"
SCHEMA_PATH = ROOT / "database" / "schema.sql"

DATASETS = {
    "cloud_billing": {
        "file": "cloud_budget_2023_dataset.csv",
        "rows": 54750,
        "columns": 40,
    },
    "daily_account_summary": {
        "file": "cloud_budget_2023_dataset_daily_account_summary.csv",
        "rows": 24446,
        "columns": 15,
    },
    "monthly_account_summary": {
        "file": "cloud_budget_2023_dataset_monthly_account_summary.csv",
        "rows": 360,
        "columns": 15,
    },
}


def load_datasets():

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Schema not found: {SCHEMA_PATH}"
        )

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(str(DB_PATH))

    try:
        # Step 1: Validate all three CSV datasets.

        for table_name, details in DATASETS.items():

            csv_path = ROOT / "data" / "raw" / details["file"]

            if not csv_path.exists():
                raise FileNotFoundError(
                    f"Dataset not found: {csv_path}"
                )

            staging_table = f"staging_{table_name}"

            connection.execute(
                f"""
                CREATE OR REPLACE TEMP TABLE {staging_table} AS
                SELECT * FROM read_csv_auto(?)
                """,
                [str(csv_path)]
            )

            actual_rows = connection.execute(
                f"SELECT COUNT(*) FROM {staging_table}"
            ).fetchone()[0]

            actual_columns = len(
                connection.execute(
                    f"DESCRIBE {staging_table}"
                ).fetchall()
            )

            if actual_rows != details["rows"]:
                raise ValueError(
                    f"{table_name}: Expected {details['rows']} rows, "
                    f"found {actual_rows}"
                )

            if actual_columns != details["columns"]:
                raise ValueError(
                    f"{table_name}: Expected {details['columns']} columns, "
                    f"found {actual_columns}"
                )

        # Step 2: Create the main billing table if it does not exist.

        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.execute(schema_sql)

        # Step 3: Load the datasets inside a transaction.

        connection.execute("BEGIN TRANSACTION")

        try:

            for table_name, details in DATASETS.items():

                if table_name == "cloud_billing":

                    existing_rows = connection.execute(
                        "SELECT COUNT(*) FROM cloud_billing"
                    ).fetchone()[0]

                    if existing_rows == 0:

                        connection.execute("""
                            INSERT INTO cloud_billing BY NAME
                            SELECT * FROM staging_cloud_billing
                        """)

                    elif existing_rows != details["rows"]:

                        raise ValueError(
                            f"cloud_billing has {existing_rows} rows; "
                            f"expected {details['rows']}"
                        )

                else:

                    connection.execute(f"""
                        CREATE OR REPLACE TABLE {table_name} AS
                        SELECT * FROM staging_{table_name}
                    """)

            connection.execute("COMMIT")

        except Exception:
            connection.execute("ROLLBACK")
            raise

        # Step 4: Display final row counts.

        print("\nAll datasets verified and loaded successfully!")

        for table_name, details in DATASETS.items():

            count = connection.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            ).fetchone()[0]

            print(f"{table_name}: {count} rows")

    finally:
        connection.close()


if __name__ == "__main__":
    load_datasets()