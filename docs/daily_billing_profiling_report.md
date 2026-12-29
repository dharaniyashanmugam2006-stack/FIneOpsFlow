# Daily Billing Summary - Profiling Report

**Project:** FinOpsFlow - Cloud Cost Intelligence & Unit Economics Engine
**Team Member:** Sameera
**Task:** Week 3 - Daily Billing Data Profiling

## 1. Objective

To inspect the existing daily account summary CSV and identify its structure, data quality, date coverage, aggregation level and potential integration identifiers.

## 2. Dataset Information

**File:** `data/raw/cloud_budget_2023_dataset_daily_account_summary.csv`

- Total records: 24,446
- Total columns: 15
- Date coverage: 2023-01-01 to 2023-12-31
- Unique dates: 365

## 3. Dataset Schema

| Column | Data Type |
|---|---|
| date | string |
| account_id | string |
| cloud_provider | string |
| environment | string |
| total_list_cost | float64 |
| total_net_cost | float64 |
| total_on_demand_cost | float64 |
| total_amortized_cost | float64 |
| total_projected_monthly_cost | float64 |
| total_budget_amount | float64 |
| avg_budget_utilization_pct | float64 |
| avg_cost_variance_7d_pct | float64 |
| avg_cost_variance_30d_pct | float64 |
| anomaly_count | int64 |
| row_count | int64 |

## 4. Data Quality Results

- Missing values: 0
- Exact duplicate rows: 0
- Duplicate integration-key groups: 0

The dataset passed the performed missing-value and duplicate checks.

## 5. Dataset Aggregation and Identifiers

The following identifiers are available:

- date
- account_id
- cloud_provider
- environment

The combination of these four columns was tested and no duplicate key groups were found.

The daily summary does not contain `project_id`.

The dataset contains 10 unique accounts, 3 cloud providers and 3 environments.

## 6. Cost-Related Columns

The available cost columns include:

- total_list_cost
- total_net_cost
- total_on_demand_cost
- total_amortized_cost
- total_projected_monthly_cost
- total_budget_amount

These fields can support daily account-level cost analysis.

## 7. Integration Considerations

The daily summary uses an account/provider/environment-level daily structure.

A future DAU dataset should have compatible identifiers and aggregation grain before integration.

The absence of `project_id` means project-level integration cannot be performed directly using this daily summary.

## 8. Repository Limitation

The processed Parquet files `daily_account_summary.parquet` and `cloud_billing.parquet` were not found in the shared team repository's `data/processed/` directory.

Therefore, Parquet verification could not be performed in this inspection.

## 9. Conclusion

The daily billing CSV contains 24,446 records across 365 days, with no missing values, exact duplicate rows or duplicate groups for the tested four-column key.

The available identifiers support daily account-level analysis. Further DAU integration requires confirmation of compatible identifiers and aggregation grain.

No existing datasets were modified and no duplicate datasets were created.

**Status:** Daily billing CSV profiling completed.
