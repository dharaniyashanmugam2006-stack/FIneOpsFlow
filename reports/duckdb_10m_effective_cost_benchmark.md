# DuckDB 10 Million Row Cost Aggregation Benchmark

## Configuration

- Database: DuckDB 2.0.1
- Source records: 54,750
- Benchmark records: 10,000,000
- Query: Monthly SUM(amortized_cost), grouped by provider and service
- Warm-up runs: 1
- Measured runs: 5

## Results

| Run | Execution time (seconds) |
|---|---:|
| 1 | 0.1215 |
| 2 | 0.1010 |
| 3 | 0.0957 |
| 4 | 0.0999 |
| 5 | 0.1025 |

- Result groups: 252
- Fastest: 0.0957 seconds
- Average: 0.1041 seconds
- Median: 0.1010 seconds

## Important limitations

- This is a DuckDB benchmark, not a ClickHouse benchmark.
- Rows are synthetically expanded by repeating source records.
- The query uses source `amortized_cost` as a proxy.
- Its equivalence to FOCUS EffectiveCost is not verified.
- Results are specific to this machine and execution environment.
- This benchmark does not establish production-scale performance.

## Conclusion

The benchmark measures DuckDB aggregation performance over
10,000,000 synthetically expanded rows. It does not establish
ClickHouse performance or verified FOCUS EffectiveCost semantics.
