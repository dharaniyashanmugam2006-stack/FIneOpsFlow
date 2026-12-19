

# FinOpsFlow – dbt Transformation Layer

## Overview

This dbt project transforms cloud billing data stored in DuckDB into structured datasets for cost analysis.

It contains one staging model and three aggregation models for daily, account-wise, and service-wise cost analysis.

## Technologies

- dbt Core
- dbt-duckdb
- DuckDB
- SQL

## Data Source

The project reads billing records from the existing `main.cloud_billing` table.

The original source table is not modified.

## Models

### Staging

- `stg_cloud_billing`: Creates a staging view using selected columns from the source billing table.

### Marts

- `mart_daily_cost`: Aggregates costs by date, cloud provider, and currency.
- `mart_account_cost`: Aggregates costs by cloud provider, account, and currency.
- `mart_service_cost`: Aggregates costs by cloud provider, service, and currency.

## Data Quality Tests

The project includes `not_null` tests for important columns in the staging and mart models.

## Setup and Execution

### 1. Install dependencies

Install dbt Core and the DuckDB adapter:

```bash
pip install dbt-core dbt-duckdb
```

### 2. Configure the dbt profile

Create the file `~/.dbt/profiles.yml` (on Windows, `%USERPROFILE%\.dbt\profiles.yml`).

Add the following configuration and update the database path to match your local DuckDB database:

```yaml
finopsflow_dbt:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: C:/path/to/FinOpsFlow/database/finops.duckdb
      schema: main
      threads: 4
```

### 3. Open the dbt project directory

```bash
cd finopsflow_dbt
```

### 4. Validate the connection

```bash
dbt debug
```

### 5. Run the models

```bash
dbt run
```

### 6. Run data quality tests

```bash
dbt test
```

## Validation Results

- 4 dbt models built successfully.
- 16 data quality tests passed.
- Aggregated record counts and cost totals reconciled with the source data.

## Important Notes

- Cost aggregations are grouped by currency.
- These models provide analytical cost summaries.
- They do not represent approved FOCUS EffectiveCost calculations.
- The ClickHouse 10-million-row performance benchmark is a separate project requirement.


