from pathlib import Path
import statistics
import time

import duckdb


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_DB = PROJECT_ROOT / "database" / "finops.duckdb"
BENCHMARK_DB = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "finops_benchmark_10m.duckdb"
)
REPORT_FILE = (
    PROJECT_ROOT
    / "reports"
    / "duckdb_10m_effective_cost_benchmark.md"
)

TARGET_ROWS = 10_000_000
MEASURED_RUNS = 5


def main():
    if not SOURCE_DB.exists():
        raise FileNotFoundError(f"Source database not found: {SOURCE_DB}")

    if BENCHMARK_DB.exists():
        raise FileExistsError(
            f"Benchmark database already exists: {BENCHMARK_DB}"
        )

    BENCHMARK_DB.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

    benchmark = duckdb.connect(str(BENCHMARK_DB))

    try:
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
        print(f"Target records: {TARGET_ROWS:,}")

        benchmark.execute(
            """
            CREATE TABLE benchmark_billing AS
            WITH source_rows AS (
                SELECT
                    date,
                    cloud_provider,
                    service,
                    amortized_cost,
                    ROW_NUMBER() OVER (
                        ORDER BY
                            date,
                            cloud_provider,
                            service,
                            amortized_cost
                    ) - 1 AS source_row_num
                FROM source.main.cloud_billing
            )
            SELECT
                s.date,
                s.cloud_provider,
                s.service,
                s.amortized_cost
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

        print(f"Benchmark records verified: {row_count:,}")

        query = """
            SELECT
                DATE_TRUNC('month', date) AS billing_month,
                cloud_provider,
                service,
                SUM(amortized_cost) AS total_amortized_cost
            FROM benchmark_billing
            GROUP BY 1, 2, 3
            ORDER BY 1, 2, 3
        """

        benchmark.execute(query).fetchall()
        print("Warm-up completed.")

        timings = []
        results = []

        for run in range(1, MEASURED_RUNS + 1):
            start = time.perf_counter()
            results = benchmark.execute(query).fetchall()
            elapsed = time.perf_counter() - start

            timings.append(elapsed)
            print(f"Run {run}: {elapsed:.4f} seconds")

        fastest = min(timings)
        average = statistics.mean(timings)
        median = statistics.median(timings)

        print(f"\nResult groups: {len(results)}")
        print(f"Fastest: {fastest:.4f} seconds")
        print(f"Average: {average:.4f} seconds")
        print(f"Median: {median:.4f} seconds")

        report = f"""# DuckDB 10 Million Row Cost Aggregation Benchmark

## Configuration

- Database: DuckDB {duckdb.__version__}
- Source records: {source_count:,}
- Benchmark records: {row_count:,}
- Query: Monthly SUM(amortized_cost), grouped by provider and service
- Warm-up runs: 1
- Measured runs: {MEASURED_RUNS}

## Results

| Run | Execution time (seconds) |
|---|---:|
{chr(10).join(f"| {i} | {t:.4f} |" for i, t in enumerate(timings, 1))}

- Result groups: {len(results)}
- Fastest: {fastest:.4f} seconds
- Average: {average:.4f} seconds
- Median: {median:.4f} seconds

## Important limitations

- This is a DuckDB benchmark, not a ClickHouse benchmark.
- Rows are synthetically expanded by repeating source records.
- The query uses source `amortized_cost` as a proxy.
- Its equivalence to FOCUS EffectiveCost is not verified.
- Results are specific to this machine and execution environment.
- This benchmark does not establish production-scale performance.

## Conclusion

The benchmark measures DuckDB aggregation performance over
{row_count:,} synthetically expanded rows. It does not establish
ClickHouse performance or verified FOCUS EffectiveCost semantics.
"""

        REPORT_FILE.write_text(report, encoding="utf-8")
        print(f"\nReport saved: {REPORT_FILE}")

    finally:
        benchmark.close()


if __name__ == "__main__":
    main()