\# FinOpsFlow – dbt Transformation Layer



\## Overview

This dbt project transforms cloud billing data stored in DuckDB into structured datasets for cost analysis.



It uses a staging model and three aggregation models to support daily, account-wise, and service-wise cost analysis.



\## Technologies

\- dbt Core

\- dbt-duckdb

\- DuckDB

\- SQL



\## Data Source

The project reads billing records from the existing `main.cloud\_billing` table in the FinOpsFlow DuckDB database.



The original source table is not modified.



\## Models



\### Staging

\- `stg\_cloud\_billing`: Creates a staging view using selected columns from the source billing table.



\### Marts

\- `mart\_daily\_cost`: Aggregates billing records by date, cloud provider, and currency.

\- `mart\_account\_cost`: Aggregates billing records by cloud provider, account, and currency.

\- `mart\_service\_cost`: Aggregates billing records by cloud provider, service, and currency.



\## Data Quality Tests

The project includes `not\_null` tests for important columns in the staging and mart models.



\## Run the Project



From the project root directory:



```bash

dbt debug

dbt run

dbt test

```



\## Validation Results

\- 4 dbt models built successfully.

\- 16 data quality tests passed.

\- Aggregated record counts and cost totals reconciled with the source data.



\## Important Notes

\- The models use the existing cloud billing data.

\- Cost aggregations are grouped by currency.

\- These models provide analytical cost summaries; they do not represent approved FOCUS EffectiveCost calculations.

\- The ClickHouse 10-million-row performance benchmark is a separate project requirement.

