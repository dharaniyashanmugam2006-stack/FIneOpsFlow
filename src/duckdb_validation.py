from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "finops.duckdb"
REPORT_PATH = ROOT / "reports" / "day4_duckdb_validation.md"

EXPECTED_TABLES = {
    "cloud_billing": 54750,
    "daily_account_summary": 24446,
    "monthly_account_summary": 360,
}
EXPECTED_SCHEMAS = {
    "cloud_billing": {
        "date": "DATE",
        "year": "INTEGER",
        "month": "INTEGER",
        "day": "INTEGER",
        "day_of_week": "VARCHAR",
        "is_month_start": "BOOLEAN",
        "is_month_end": "BOOLEAN",
        "cloud_provider": "VARCHAR",
        "account_id": "VARCHAR",
        "project_id": "VARCHAR",
        "environment": "VARCHAR",
        "business_unit": "VARCHAR",
        "department": "VARCHAR",
        "cost_center": "VARCHAR",
        "region": "VARCHAR",
        "service": "VARCHAR",
        "resource_type": "VARCHAR",
        "usage_quantity": "DOUBLE",
        "usage_unit": "VARCHAR",
        "list_cost": "DOUBLE",
        "savings_plan_coverage_pct": "DOUBLE",
        "reserved_instance_coverage_pct": "DOUBLE",
        "discount_rate_pct": "DOUBLE",
        "discount_amount": "DOUBLE",
        "net_cost": "DOUBLE",
        "on_demand_cost": "DOUBLE",
        "reserved_savings": "DOUBLE",
        "savings_plan_savings": "DOUBLE",
        "spot_savings": "DOUBLE",
        "amortized_cost": "DOUBLE",
        "forecast_monthly_cost": "DOUBLE",
        "budget_amount": "DOUBLE",
        "budget_utilization_pct": "DOUBLE",
        "budget_status": "VARCHAR",
        "cost_variance_7d_pct": "DOUBLE",
        "cost_variance_30d_pct": "DOUBLE",
        "anomaly_score": "DOUBLE",
        "is_anomaly": "INTEGER",
        "currency": "VARCHAR",
        "tags": "VARCHAR",
    },
    "daily_account_summary": {
        "date": "DATE",
        "account_id": "VARCHAR",
        "cloud_provider": "VARCHAR",
        "environment": "VARCHAR",
        "total_list_cost": "DOUBLE",
        "total_net_cost": "DOUBLE",
        "total_on_demand_cost": "DOUBLE",
        "total_amortized_cost": "DOUBLE",
        "total_projected_monthly_cost": "DOUBLE",
        "total_budget_amount": "DOUBLE",
        "avg_budget_utilization_pct": "DOUBLE",
        "avg_cost_variance_7d_pct": "DOUBLE",
        "avg_cost_variance_30d_pct": "DOUBLE",
        "anomaly_count": "BIGINT",
        "row_count": "BIGINT",
    },
    "monthly_account_summary": {
        "year": "BIGINT",
        "month": "BIGINT",
        "account_id": "VARCHAR",
        "environment": "VARCHAR",
        "total_list_cost": "DOUBLE",
        "total_net_cost": "DOUBLE",
        "total_on_demand_cost": "DOUBLE",
        "total_amortized_cost": "DOUBLE",
        "total_projected_monthly_cost": "DOUBLE",
        "total_budget_amount": "DOUBLE",
        "avg_budget_utilization_pct": "DOUBLE",
        "avg_cost_variance_7d_pct": "DOUBLE",
        "avg_cost_variance_30d_pct": "DOUBLE",
        "anomaly_count": "BIGINT",
        "row_count": "BIGINT",
    },
}


def qi(name):
    return '"' + name.replace('"', '""') + '"'

def run_validation():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found: {DB_PATH}")

    lines = [
        "# Day 4 - DuckDB Validation Report",
        "",
        "## 1. Database connection",
    ]
    all_checks_passed = True
    issues = []

    con = duckdb.connect(str(DB_PATH), read_only=True)

    try:
        version = con.execute("SELECT version()").fetchone()[0]
        lines += [
            "- Connection: SUCCESS",
            f"- DuckDB version: `{version}`",
            "",
            "## 2. Table names and row counts",
            "",
            "| Table | Actual rows | Expected rows | Result |",
            "|---|---:|---:|---|",
        ]

        existing = {
            row[0] for row in con.execute("SHOW TABLES").fetchall()
        }

        for table, expected in EXPECTED_TABLES.items():
            if table not in existing:
                lines.append(f"| `{table}` | Not found | {expected:,} | FAIL |")
                issues.append(f"Missing table: {table}")
                all_checks_passed = False
                continue

            actual = con.execute(
                f"SELECT COUNT(*) FROM {qi(table)}"
            ).fetchone()[0]

            passed = actual == expected
            lines.append(
                f"| `{table}` | {actual:,} | {expected:,} | "
                f"{'PASS' if passed else 'FAIL'} |"
            )

            if not passed:
                issues.append(
                    f"{table}: expected {expected} rows, found {actual}"
                )
                all_checks_passed = False

        lines += [
            "",
            "## 3. Column and schema verification",
        ]

        lines += [
            "",
            "## 3. Expected schema comparison",
            "",
            "Column names and data types are compared "
            "against the expected schema.",
        ]

        for table, expected_schema in EXPECTED_SCHEMAS.items():
            if table not in existing:
                continue

            actual_rows = con.execute(
                f"DESCRIBE {qi(table)}"
            ).fetchall()

            actual_schema = {
                col[0]: col[1].upper()
                for col in actual_rows
            }

            missing_columns = sorted(
                set(expected_schema) - set(actual_schema)
            )

            unexpected_columns = sorted(
                set(actual_schema) - set(expected_schema)
            )

            type_mismatches = []

            for column in expected_schema:
                if column in actual_schema:
                    expected_type = expected_schema[column].upper()
                    actual_type = actual_schema[column]

                    if expected_type != actual_type:
                        type_mismatches.append(
                            f"{column}: expected {expected_type}, "
                            f"found {actual_type}"
                        )

            passed = (
                not missing_columns
                and not unexpected_columns
                and not type_mismatches
            )

            lines += [
                "",
                f"### `{table}`",
                "",
                "| Check | Result |",
                "|---|---|",
                f"| Expected columns | {len(expected_schema)} |",
                f"| Actual columns | {len(actual_schema)} |",
                f"| Missing columns | "
                f"{', '.join(missing_columns) if missing_columns else 'None'} |",
                f"| Unexpected columns | "
                f"{', '.join(unexpected_columns) if unexpected_columns else 'None'} |",
                f"| Data type mismatches | "
                f"{len(type_mismatches)} |",
                f"| Schema comparison | "
                f"{'PASS' if passed else 'FAIL'} |",
            ]

            if type_mismatches:
                lines.extend(
                    f"- {mismatch}" for mismatch in type_mismatches
                )

            if not passed:
                issues.append(
                    f"{table}: expected schema comparison failed"
                )
                all_checks_passed = False


        for table in EXPECTED_TABLES:
            if table not in existing:
                continue

            schema = con.execute(
                f"DESCRIBE {qi(table)}"
            ).fetchall()

            lines += [
                "",
                f"### `{table}`",
                "",
                "| Column | Data type | Nullable |",
                "|---|---|---|",
            ]

            for col in schema:
                lines.append(
                    f"| `{col[0]}` | `{col[1]}` | {col[2]} |"
                )

        lines += [
            "",
            "## 4. Null-value checks",
        ]

        for table in EXPECTED_TABLES:
            if table not in existing:
                continue

            schema = con.execute(
                f"DESCRIBE {qi(table)}"
            ).fetchall()

            lines += [
                "",
                f"### `{table}`",
                "",
                "| Column | Null count | Result |",
                "|---|---:|---|",
            ]

            for col in schema:
                column = qi(col[0])
                null_count = con.execute(
                    f"SELECT COUNT(*) FROM {qi(table)} "
                    f"WHERE {column} IS NULL"
                ).fetchone()[0]

                passed = null_count == 0
                lines.append(
                    f"| `{col[0]}` | {null_count:,} | "
                    f"{'PASS' if passed else 'FAIL'} |"
                )

                if not passed:
                    issues.append(
                        f"{table}.{col[0]} contains {null_count} null values"
                    )
                    all_checks_passed = False

        lines += [
            "",
            "## 5. Exact duplicate-row checks",
            "",
            "Duplicate rows are counted as extra occurrences beyond the first "
            "occurrence of each identical row.",
            "",
            "| Table | Duplicate rows | Result |",
            "|---|---:|---|",
        ]

        for table in EXPECTED_TABLES:
            if table not in existing:
                continue

            schema = con.execute(
                f"DESCRIBE {qi(table)}"
            ).fetchall()

            columns = ", ".join(qi(col[0]) for col in schema)

            duplicate_count = con.execute(
                f"""
                SELECT COALESCE(SUM(duplicate_count - 1), 0)
                FROM (
                    SELECT COUNT(*) AS duplicate_count
                    FROM {qi(table)}
                    GROUP BY {columns}
                    HAVING COUNT(*) > 1
                ) duplicate_groups
                """
            ).fetchone()[0]

            passed = duplicate_count == 0
            lines.append(
                f"| `{table}` | {duplicate_count:,} | "
                f"{'PASS' if passed else 'FAIL'} |"
            )

            if not passed:
                issues.append(
                    f"{table} contains {duplicate_count} extra exact duplicate rows"
                )
                all_checks_passed = False

        lines += [
            "",
            "## 6. Issues discovered",
            "",
        ]

        if issues:
            lines.extend(f"- {issue}" for issue in issues)
        else:
            lines.append("- No issues detected by the checks performed.")

        lines += [
            "",
            "## 7. Overall status",
            "",
            (
                "**PASS - All validation checks passed.**"
                if all_checks_passed
                else "**FAIL - One or more validation checks need attention.**"
            ),
            "",
            "Note: Duplicate checks compare complete rows. Null checks inspect "
            "every column. Results are generated from the local DuckDB database.",
        ]

    finally:
        con.close()

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print("DuckDB validation report created:", REPORT_PATH)
    print("Overall status:", "PASS" if all_checks_passed else "FAIL")
    print("Report generation completed.")

if __name__ == "__main__":
    run_validation()
