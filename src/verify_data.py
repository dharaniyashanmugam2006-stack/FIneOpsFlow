from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "finops.duckdb"

EXPECTED_ROWS = {
    "cloud_billing": 54750,
    "daily_account_summary": 24446,
    "monthly_account_summary": 360,
}


def verify_database():

    connection = duckdb.connect(str(DB_PATH), read_only=True)

    try:
        print("FINOPSFLOW DATABASE VERIFICATION")
        print("=" * 40)

        existing_tables = {
            row[0] for row in
            connection.execute("SHOW TABLES").fetchall()
        }

        all_passed = True

        for table, expected in EXPECTED_ROWS.items():

            if table not in existing_tables:
                print(f"\n{table}: TABLE NOT FOUND")
                all_passed = False
                continue

            actual = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            if actual == expected:
                print(f"\n{table}: PASS")
            else:
                print(f"\n{table}: FAIL")
                all_passed = False

            print("Expected rows:", expected)
            print("Actual rows:", actual)

            print("Sample records:")
            samples = connection.execute(
                f"SELECT * FROM {table} LIMIT 3"
            ).fetchall()

            for row in samples:
                print(row)

        print("\n" + "=" * 40)

        if all_passed:
            print("FINAL RESULT: ALL CHECKS PASSED")
        else:
            print("FINAL RESULT: VERIFICATION FAILED")

    finally:
        connection.close()


if __name__ == "__main__":
    verify_database()