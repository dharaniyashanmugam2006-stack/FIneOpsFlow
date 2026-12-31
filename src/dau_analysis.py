import csv
from pathlib import Path

import duckdb
from ingestion import load_datasets

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "database" / "finops.duckdb"
DAU_PATH = ROOT / "data" / "synthetic" / "dau_daily_synthetic.csv"
REPORT_PATH = ROOT / "reports" / "project_dau_cost_analysis.csv"


def run_dau_analysis():
    print("\nPROJECT-LEVEL DAU COST ANALYSIS")
    print("=" * 65)
    print("Metric basis: net_cost")
    print("DAU source: synthetic daily active-user data")
    print("Status: Exploratory analysis, not approved FOCUS unit economics.")
    print("Note: This analysis does not use FOCUS ListCost.")

    if not DAU_PATH.exists():
        raise FileNotFoundError(
            f"Synthetic DAU dataset not found: {DAU_PATH}\n"
            "Place dau_daily_synthetic.csv in data/synthetic/."
        )

    # Prepare the local database using the existing ingestion process.
    load_datasets()

    if not DB_PATH.is_file():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}. "
            "Prepare the local FinOpsFlow database first."
        )

    connection = duckdb.connect(str(DB_PATH), read_only=True)

    try:
        connection.execute("""
            CREATE TEMP TABLE dau_data AS
            SELECT *
            FROM read_csv_auto(?)
        """, [str(DAU_PATH)])

        dau_rows = connection.execute(
            "SELECT COUNT(*) FROM dau_data"
        ).fetchone()[0]

        billing_rows = connection.execute(
            "SELECT COUNT(*) FROM cloud_billing"
        ).fetchone()[0]

        invalid_currency_rows = connection.execute("""
            SELECT COUNT(*)
            FROM cloud_billing
            WHERE currency IS NULL
               OR TRIM(currency) = ''
               OR NOT regexp_full_match(
                   UPPER(TRIM(currency)),
                   '[A-Z]{3}'
               )
        """).fetchone()[0]

        dau_duplicates = connection.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT date, cloud_provider, account_id, project_id
                FROM dau_data
                GROUP BY ALL
                HAVING COUNT(*) > 1
            )
        """).fetchone()[0]

        # Check duplicates using the exact four DAU-billing join keys.
        billing_duplicates = connection.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT
                    date,
                    cloud_provider,
                    account_id,
                    project_id
                FROM cloud_billing
                GROUP BY ALL
                HAVING COUNT(*) > 1
            )
        """).fetchone()[0]

        unmatched_dau = connection.execute("""
            SELECT COUNT(*)
            FROM dau_data d
            WHERE NOT EXISTS (
                SELECT 1
                FROM cloud_billing b
                WHERE b.date = d.date
                  AND b.cloud_provider = d.cloud_provider
                  AND b.account_id = d.account_id
                  AND b.project_id = d.project_id
            )
        """).fetchone()[0]

        unmatched_billing = connection.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT DISTINCT
                    date, cloud_provider, account_id, project_id
                FROM cloud_billing
            ) b
            WHERE NOT EXISTS (
                SELECT 1
                FROM dau_data d
                WHERE d.date = b.date
                  AND d.cloud_provider = b.cloud_provider
                  AND d.account_id = b.account_id
                  AND d.project_id = b.project_id
            )
        """).fetchone()[0]

        invalid_synthetic_rows = connection.execute("""
            SELECT COUNT(*)
            FROM dau_data
            WHERE is_synthetic IS DISTINCT FROM TRUE
        """).fetchone()[0]

        print("\nDATA VALIDATION")
        print("=" * 45)
        print("DAU records:", dau_rows)
        print("Billing records:", billing_rows)
        print("Invalid currency records:", invalid_currency_rows)
        print("DAU duplicate keys:", dau_duplicates)
        print("Billing duplicate keys:", billing_duplicates)
        print("Unmatched DAU keys:", unmatched_dau)
        print("Unmatched billing keys:", unmatched_billing)
        print("Non-synthetic DAU records:", invalid_synthetic_rows)

        if dau_rows == 0 or billing_rows == 0:
            raise ValueError("DAU or billing dataset is empty.")

        if invalid_currency_rows != 0:
            raise ValueError(
                "Invalid or missing currency values found."
            )

        if (
            dau_duplicates != 0
            or billing_duplicates != 0
            or unmatched_dau != 0
            or unmatched_billing != 0
        ):
            raise ValueError(
                "DAU and billing join validation failed. "
                "Check duplicate keys and unmatched records."
            )

        if invalid_synthetic_rows != 0:
            raise ValueError(
                "The DAU dataset contains records not marked synthetic."
            )

        currencies = connection.execute("""
            SELECT DISTINCT UPPER(TRIM(currency))
            FROM cloud_billing
            ORDER BY 1
        """).fetchall()

        print(
            "\nCurrencies included:",
            ", ".join(row[0] for row in currencies)
        )

        results = connection.execute("""
            SELECT
                UPPER(TRIM(b.currency)) AS currency,
                b.cloud_provider,
                b.account_id,
                b.project_id,
                SUM(d.active_users) AS active_user_days,
                SUM(b.net_cost) AS total_net_cost,
                SUM(b.net_cost) /
                    NULLIF(SUM(d.active_users), 0)
                    AS cost_per_active_user_day
            FROM cloud_billing b
            INNER JOIN dau_data d
                ON b.date = d.date
               AND b.cloud_provider = d.cloud_provider
               AND b.account_id = d.account_id
               AND b.project_id = d.project_id
            GROUP BY
                UPPER(TRIM(b.currency)),
                b.cloud_provider,
                b.account_id,
                b.project_id
            ORDER BY
                currency,
                total_net_cost DESC
        """).fetchall()

        print("\nPROJECT-LEVEL RESULTS")
        print("=" * 100)

        print(
            f"{'Currency':<10} {'Provider':<10} {'Account':<12} "
            f"{'Project':<15} {'User-days':>12} "
            f"{'Net Cost':>14} {'Cost/User-day':>16}"
        )

        for row in results:
            currency, provider, account, project, users, cost, unit_cost = row

            unit_cost_display = (
                f"{unit_cost:,.4f}" if unit_cost is not None else "N/A"
            )

            print(
                f"{currency:<10} {provider:<10} {account:<12} "
                f"{project:<15} {users:>12,.0f} "
                f"{cost:>14,.2f} {unit_cost_display:>16}"
            )

        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

        with open(REPORT_PATH, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow([
                "currency",
                "cloud_provider",
                "account_id",
                "project_id",
                "active_user_days",
                "total_net_cost",
                "cost_per_active_user_day",
                "cost_basis",
                "dau_data_type"
            ])

            for row in results:
                writer.writerow([
                    *row,
                    "net_cost",
                    "synthetic"
                ])

        print("\nCSV report saved:", REPORT_PATH)
        print("\nExploratory analysis completed successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    run_dau_analysis()