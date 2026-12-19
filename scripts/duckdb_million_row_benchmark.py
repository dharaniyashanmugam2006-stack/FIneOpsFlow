
from pathlib import Path
import statistics
import time

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_DB = PROJECT_ROOT / "database" / "finops.duckdb"
BENCHMARK_DB = PROJECT_ROOT / "data" / "processed" / "finops_benchmark_reproduced.duckdb"

TARGET_ROWS = 1_000_000
MEASURED_RUNS = 5


def main():
    if not SOURCE_DB.exists():
        raise FileNotFoundError(f"Source database not found: {SOURCE_DB}")

    BENCHMARK_DB.parent.mkdir(parents=True, exist_ok=True)

    benchmark = duckdb.connect(str(BENCHMARK_DB))

    try:
        # Attach the original database in read-only mode.
        source_path = str(SOURCE_DB).replace("'", "''")
        benchmark.execute(
            f"ATTACH '{source_path}' AS source (READ_ONLY)"
        )

        source_count = benchmark.execute(
            "SELECT COUNT(*) FROM source.main.cloud_billing"
        ).fetchone()[0]

        if source_count == 0:
            raise ValueError("Source table is empty.")

        print(f"Source records: {source_count:,}")

        # Recreate exactly one million synthetic records.
        benchmark.execute("DROP TABLE IF EXISTS benchmark_billing")

        benchmark.execute(
            """
            CREATE TABLE benchmark_billing AS
            WITH source_rows AS (
                SELECT
                    date,
                    cloud_provider,
                    service,
                    net_cost,
                    amortized_cost,
                    usage_quantity,
                    usage_unit,
                    ROW_NUMBER() OVER (
                        ORDER BY
                            date,
                            cloud_provider,
                            service,
                            net_cost,
                            amortized_cost,
                            usage_quantity,
                            usage_unit
                    ) - 1 AS source_row_num
                FROM source.main.cloud_billing
            )
            SELECT
                s.date,
                s.cloud_provider,
                s.service,
                s.net_cost,
                s.amortized_cost,
                s.usage_quantity,
                s.usage_unit
            FROM range(?) AS generated(row_num)
            JOIN source_rows AS s
              ON s.source_row_num = generated.row_num % ?
            """,
            [TARGET_ROWS, source_count],
        )

        row_count = benchmark.execute(
            "SELECT COUNT(*) FROM benchmark_billing"
        ).fetchone()[0]

        if row_count != TARGET_ROWS:
            raise RuntimeError(
                f"Expected {TARGET_ROWS:,} rows, found {row_count:,}"
            )

        print(f"Benchmark records: {row_count:,}")

        query = """
            SELECT
                DATE_TRUNC('month', date) AS billing_month,
                cloud_provider,
                service,
                SUM(net_cost) AS total_net_cost
            FROM benchmark_billing
            GROUP BY 1, 2, 3
            ORDER BY 1, 2, 3
        """

        # One warm-up execution.
        benchmark.execute(query).fetchall()
        print("Warm-up completed.")

        timings = []

        # Five measured executions.
        for run in range(1, MEASURED_RUNS + 1):
            start = time.perf_counter()
            results = benchmark.execute(query).fetchall()
            elapsed = time.perf_counter() - start

            timings.append(elapsed)
            print(f"Run {run}: {elapsed:.4f} seconds")

        print(f"\nResult groups: {len(results)}")
        print(f"Fastest: {min(timings):.4f} seconds")
        print(f"Average: {statistics.mean(timings):.4f} seconds")
        print(f"Median: {statistics.median(timings):.4f} seconds")

        print("\nBenchmark completed successfully.")

    finally:
        benchmark.close()


if __name__ == "__main__":
    main()
