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
