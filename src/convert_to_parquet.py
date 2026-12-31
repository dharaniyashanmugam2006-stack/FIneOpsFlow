from pathlib import Path
import duckdb


# Find the project folders automatically
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"


# CSV files and their expected row counts
DATASETS = {
    "cloud_billing": {
        "file": "cloud_budget_2023_dataset.csv",
        "rows": 54750,
    },
    "daily_account_summary": {
        "file": "cloud_budget_2023_dataset_daily_account_summary.csv",
        "rows": 24446,
    },
    "monthly_account_summary": {
        "file": "cloud_budget_2023_dataset_monthly_account_summary.csv",
        "rows": 360,
    },
}


def convert_to_parquet():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect()

    try:
        for table_name, details in DATASETS.items():
            csv_path = RAW_DIR / details["file"]
            parquet_path = PROCESSED_DIR / f"{table_name}.parquet"
            expected_rows = details["rows"]

            print(f"\nProcessing: {details['file']}")

            if not csv_path.exists():
                raise FileNotFoundError(f"CSV file not found: {csv_path}")

            # Do not overwrite an existing Parquet file
            if parquet_path.exists():
                raise FileExistsError(
                    f"Parquet file already exists: {parquet_path}"
                )

            # Read the CSV file
            data = connection.read_csv(str(csv_path), auto_detect=True)

            # Check the original CSV row count
            csv_rows = data.count("*").fetchall()[0][0]

            if csv_rows != expected_rows:
                raise ValueError(
                    f"Expected {expected_rows} rows, but found {csv_rows}"
                )

            # Convert CSV data into Parquet format
            data.write_parquet(
                str(parquet_path),
                compression="zstd"
            )

            # Verify the converted Parquet file
            parquet_data = connection.read_parquet(str(parquet_path))
            parquet_rows = parquet_data.count("*").fetchall()[0][0]

            if parquet_rows != expected_rows:
                raise ValueError(
                    f"Parquet verification failed for {table_name}"
                )

            print(f"CSV rows: {csv_rows}")
            print(f"Parquet rows: {parquet_rows}")
            print(f"Saved successfully: {parquet_path.name}")

        print("\nAll three datasets converted and verified successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    convert_to_parquet()