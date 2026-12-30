
import csv
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "database" / "finops.duckdb"
DAU_PATH = ROOT / "data" / "synthetic" / "dau_daily_synthetic.csv"
REPORT_PATH = ROOT / "reports" / "project_dau_cost_analysis.csv"


def run_dau_analysis():

    if not DAU_PATH.exists():
        raise FileNotFoundError(f"DAU dataset not found: {DAU_PATH}")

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

        dau_duplicates = connection.execute("""
            SELECT COUNT(*) FROM (
                SELECT date, cloud_provider, account_id, project_id
                FROM dau_data
                GROUP BY ALL
                HAVING COUNT(*) > 1
            )
        """).fetchone()[0]

        billing_duplicates = connection.execute("""
            SELECT COUNT(*) FROM (
                SELECT date, cloud_provider, account_id, project_id
                FROM cloud_billing
                GROUP BY ALL
                HAVING COUNT(*) > 1
            )
        """).fetchone()[0]

        matched = connection.execute("""
            SELECT COUNT(*)
            FROM dau_data d
            INNER JOIN cloud_billing b
            USING (date, cloud_provider, account_id, project_id)
        """).fetchone()[0]

        print("\nDAU DATASET VALIDATION")
        print("=" * 45)
        print("DAU records:", dau_rows)
        print("Billing records:", billing_rows)
        print("DAU duplicate keys:", dau_duplicates)
        print("Billing duplicate keys:", billing_duplicates)
        print("Matched records:", matched)

        if (
            dau_duplicates != 0
            or billing_duplicates != 0
            or matched != dau_rows
            or matched != billing_rows
        ):
            raise ValueError("DAU and billing join validation failed.")

        synthetic_status = connection.execute("""
            SELECT is_synthetic, COUNT(*)
            FROM dau_data
            GROUP BY is_synthetic
        """).fetchall()

        print("\nSynthetic data status:", synthetic_status)

        print("\nPROJECT-LEVEL DAU COST ANALYSIS")
        print("=" * 75)

        results = connection.execute("""
            SELECT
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
            USING (date, cloud_provider, account_id, project_id)
            GROUP BY
                b.cloud_provider,
                b.account_id,
                b.project_id
            ORDER BY total_net_cost DESC
        """).fetchall()

        print(
            f"{'Provider':<12} {'Account':<12} "
            f"{'Project':<15} {'User-days':>12} "
            f"{'Net Cost':>14} {'Cost/User-day':>16}"
        )

        for row in results:
            provider, account, project, users, cost, unit_cost = row

            print(
                f"{provider:<12} {account:<12} "
                f"{project:<15} {users:>12,.0f} "
                f"{cost:>14,.2f} {unit_cost:>16,.4f}"
            )

        # Export project-level analysis to CSV
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

        with open(REPORT_PATH, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow([
                "cloud_provider",
                "account_id",
                "project_id",
                "active_user_days",
                "total_net_cost",
                "cost_per_active_user_day"
            ])

            writer.writerows(results)

        print("\nCSV report saved successfully!")
        print("Report location:", REPORT_PATH)
        print("\nDAU ANALYSIS COMPLETED SUCCESSFULLY")

    finally:
        connection.close()


if __name__ == "__main__":
    run_dau_analysis()
