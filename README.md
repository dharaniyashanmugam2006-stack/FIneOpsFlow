
# FinOpsFlow

Cloud Cost Intelligence and Unit Economics Engine using FOCUS, DuckDB and Data Analytics.

## Project-Level DAU Cost Analysis

This module calculates exploratory project-level cloud cost metrics using:

- Actual cloud billing data.
- `net_cost` as the cost measure.
- Synthetic daily active-user (DAU) data.
- DuckDB for data loading, validation and aggregation.

**Important:** This is an exploratory metric, not approved FOCUS unit economics. It uses `net_cost`, not FOCUS `ListCost`, and the DAU dataset is synthetic.

## Requirements

- Python 3.10 or later
- Packages listed in `requirements.txt`

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Dataset Setup

The datasets are kept locally and are not committed to GitHub.

Obtain the project datasets from the team's approved shared data source and place them in these locations:

### Raw billing datasets

Place the following files in `data/raw/`:

- `cloud_budget_2023_dataset.csv`
- `cloud_budget_2023_dataset_daily_account_summary.csv`
- `cloud_budget_2023_dataset_monthly_account_summary.csv`

### Synthetic DAU dataset

Place the following file in `data/synthetic/`:

- `dau_daily_synthetic.csv`

The ingestion process validates the expected row and column counts of the three raw billing datasets.

## Run DAU Analysis

From the project root, execute:

```bash
python src/dau_analysis.py
```

The script:

1. Checks that the synthetic DAU dataset exists.
2. Initializes and loads the local DuckDB database using the project ingestion process.
3. Validates currency values and dataset join keys.
4. Keeps different currencies separate during aggregation.
5. Calculates project-level active-user days and net cost.
6. Exports the analysis report.

## Output

The generated report is:

`reports/project_dau_cost_analysis.csv`

The report includes:

- Currency
- Cloud provider
- Account ID
- Project ID
- Active user days
- Total net cost
- Cost per active user day
- Cost basis
- DAU data type

## Metric Definition

Cost per active user day is calculated as:

`SUM(net_cost) / SUM(active_users)`

The metric is grouped by currency, cloud provider, account and project.

This is an exploratory analysis based on synthetic DAU data. It must not be interpreted as approved FOCUS `ListCost`-based unit economics.

## DuckDB Database Setup and Validation

Follow these steps to generate the local DuckDB database and reproduce the Day 4 validation results after a fresh project checkout.

### 1. Install dependencies

From the project root, run:

```powershell
python -m pip install -r requirements.txt
```

### 2. Prepare the datasets

Obtain the approved CSV files from the team's shared data source and place them in `data/raw/`.

Required files:

| Dataset file | Expected rows | Expected columns |
|---|---:|---:|
| `cloud_budget_2023_dataset.csv` | 54,750 | 40 |
| `cloud_budget_2023_dataset_daily_account_summary.csv` | 24,446 | 15 |
| `cloud_budget_2023_dataset_monthly_account_summary.csv` | 360 | 15 |

### 3. Generate the DuckDB database

Run:

```powershell
python .\src\load_data.py
```

The loader validates the CSV files, creates the local database using `database/schema.sql`, and loads the billing and summary tables.

Expected output:

```text
All datasets verified and loaded successfully!
cloud_billing: 54750 rows
daily_account_summary: 24446 rows
monthly_account_summary: 360 rows
```

The database is generated at `database/finops.duckdb`. It is intentionally excluded from GitHub by the `.gitignore` rule `*.duckdb`.

### 4. Run database validation

After generating the database, run:

```powershell
python .\src\duckdb_validation.py
```

The script checks the database connection, table names, row counts, column names, data types, null values, and exact duplicate rows.

### 5. Review the validation report

The report is generated at:

`reports/day4_duckdb_validation.md`

To display it:

```powershell
Get-Content .\reports\day4_duckdb_validation.md
```

Expected validation results:

| Validation item | Expected result |
|---|---|
| Database connection | SUCCESS |
| `cloud_billing` | 54,750 rows |
| `daily_account_summary` | 24,446 rows |
| `monthly_account_summary` | 360 rows |
| Null values | 0 |
| Exact duplicate rows | 0 |
| Overall status | PASS |

### 6. Troubleshooting

- **Dataset not found:** Check that all three CSV files are in `data/raw/` with the correct filenames.
- **Schema not found:** Check that `database/schema.sql` exists.
- **Row or column count mismatch:** Verify the approved datasets.
- **Database not found:** Run `python .\src\load_data.py` before validation.
- **Missing dependency:** Run `python -m pip install -r requirements.txt`.

For a fresh project checkout, generate the database before running validation.
