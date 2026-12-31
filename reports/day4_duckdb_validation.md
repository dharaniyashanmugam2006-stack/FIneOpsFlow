# Day 4 - DuckDB Validation Report

## 1. Database connection
- Connection: SUCCESS
- DuckDB version: `v2.0.1`

## 2. Table names and row counts

| Table | Actual rows | Expected rows | Result |
|---|---:|---:|---|
| `cloud_billing` | 54,750 | 54,750 | PASS |
| `daily_account_summary` | 24,446 | 24,446 | PASS |
| `monthly_account_summary` | 360 | 360 | PASS |

## 3. Column and schema verification

## 3. Expected schema comparison

Column names and data types are compared against the expected schema.

### `cloud_billing`

| Check | Result |
|---|---|
| Expected columns | 40 |
| Actual columns | 40 |
| Missing columns | None |
| Unexpected columns | None |
| Data type mismatches | 0 |
| Schema comparison | PASS |

### `daily_account_summary`

| Check | Result |
|---|---|
| Expected columns | 15 |
| Actual columns | 15 |
| Missing columns | None |
| Unexpected columns | None |
| Data type mismatches | 0 |
| Schema comparison | PASS |

### `monthly_account_summary`

| Check | Result |
|---|---|
| Expected columns | 15 |
| Actual columns | 15 |
| Missing columns | None |
| Unexpected columns | None |
| Data type mismatches | 0 |
| Schema comparison | PASS |

### `cloud_billing`

| Column | Data type | Nullable |
|---|---|---|
| `date` | `DATE` | YES |
| `year` | `INTEGER` | YES |
| `month` | `INTEGER` | YES |
| `day` | `INTEGER` | YES |
| `day_of_week` | `VARCHAR` | YES |
| `is_month_start` | `BOOLEAN` | YES |
| `is_month_end` | `BOOLEAN` | YES |
| `cloud_provider` | `VARCHAR` | YES |
| `account_id` | `VARCHAR` | YES |
| `project_id` | `VARCHAR` | YES |
| `environment` | `VARCHAR` | YES |
| `business_unit` | `VARCHAR` | YES |
| `department` | `VARCHAR` | YES |
| `cost_center` | `VARCHAR` | YES |
| `region` | `VARCHAR` | YES |
| `service` | `VARCHAR` | YES |
| `resource_type` | `VARCHAR` | YES |
| `usage_quantity` | `DOUBLE` | YES |
| `usage_unit` | `VARCHAR` | YES |
| `list_cost` | `DOUBLE` | YES |
| `savings_plan_coverage_pct` | `DOUBLE` | YES |
| `reserved_instance_coverage_pct` | `DOUBLE` | YES |
| `discount_rate_pct` | `DOUBLE` | YES |
| `discount_amount` | `DOUBLE` | YES |
| `net_cost` | `DOUBLE` | YES |
| `on_demand_cost` | `DOUBLE` | YES |
| `reserved_savings` | `DOUBLE` | YES |
| `savings_plan_savings` | `DOUBLE` | YES |
| `spot_savings` | `DOUBLE` | YES |
| `amortized_cost` | `DOUBLE` | YES |
| `forecast_monthly_cost` | `DOUBLE` | YES |
| `budget_amount` | `DOUBLE` | YES |
| `budget_utilization_pct` | `DOUBLE` | YES |
| `budget_status` | `VARCHAR` | YES |
| `cost_variance_7d_pct` | `DOUBLE` | YES |
| `cost_variance_30d_pct` | `DOUBLE` | YES |
| `anomaly_score` | `DOUBLE` | YES |
| `is_anomaly` | `INTEGER` | YES |
| `currency` | `VARCHAR` | YES |
| `tags` | `VARCHAR` | YES |

### `daily_account_summary`

| Column | Data type | Nullable |
|---|---|---|
| `date` | `DATE` | YES |
| `account_id` | `VARCHAR` | YES |
| `cloud_provider` | `VARCHAR` | YES |
| `environment` | `VARCHAR` | YES |
| `total_list_cost` | `DOUBLE` | YES |
| `total_net_cost` | `DOUBLE` | YES |
| `total_on_demand_cost` | `DOUBLE` | YES |
| `total_amortized_cost` | `DOUBLE` | YES |
| `total_projected_monthly_cost` | `DOUBLE` | YES |
| `total_budget_amount` | `DOUBLE` | YES |
| `avg_budget_utilization_pct` | `DOUBLE` | YES |
| `avg_cost_variance_7d_pct` | `DOUBLE` | YES |
| `avg_cost_variance_30d_pct` | `DOUBLE` | YES |
| `anomaly_count` | `BIGINT` | YES |
| `row_count` | `BIGINT` | YES |

### `monthly_account_summary`

| Column | Data type | Nullable |
|---|---|---|
| `year` | `BIGINT` | YES |
| `month` | `BIGINT` | YES |
| `account_id` | `VARCHAR` | YES |
| `environment` | `VARCHAR` | YES |
| `total_list_cost` | `DOUBLE` | YES |
| `total_net_cost` | `DOUBLE` | YES |
| `total_on_demand_cost` | `DOUBLE` | YES |
| `total_amortized_cost` | `DOUBLE` | YES |
| `total_projected_monthly_cost` | `DOUBLE` | YES |
| `total_budget_amount` | `DOUBLE` | YES |
| `avg_budget_utilization_pct` | `DOUBLE` | YES |
| `avg_cost_variance_7d_pct` | `DOUBLE` | YES |
| `avg_cost_variance_30d_pct` | `DOUBLE` | YES |
| `anomaly_count` | `BIGINT` | YES |
| `row_count` | `BIGINT` | YES |

## 4. Null-value checks

### `cloud_billing`

| Column | Null count | Result |
|---|---:|---|
| `date` | 0 | PASS |
| `year` | 0 | PASS |
| `month` | 0 | PASS |
| `day` | 0 | PASS |
| `day_of_week` | 0 | PASS |
| `is_month_start` | 0 | PASS |
| `is_month_end` | 0 | PASS |
| `cloud_provider` | 0 | PASS |
| `account_id` | 0 | PASS |
| `project_id` | 0 | PASS |
| `environment` | 0 | PASS |
| `business_unit` | 0 | PASS |
| `department` | 0 | PASS |
| `cost_center` | 0 | PASS |
| `region` | 0 | PASS |
| `service` | 0 | PASS |
| `resource_type` | 0 | PASS |
| `usage_quantity` | 0 | PASS |
| `usage_unit` | 0 | PASS |
| `list_cost` | 0 | PASS |
| `savings_plan_coverage_pct` | 0 | PASS |
| `reserved_instance_coverage_pct` | 0 | PASS |
| `discount_rate_pct` | 0 | PASS |
| `discount_amount` | 0 | PASS |
| `net_cost` | 0 | PASS |
| `on_demand_cost` | 0 | PASS |
| `reserved_savings` | 0 | PASS |
| `savings_plan_savings` | 0 | PASS |
| `spot_savings` | 0 | PASS |
| `amortized_cost` | 0 | PASS |
| `forecast_monthly_cost` | 0 | PASS |
| `budget_amount` | 0 | PASS |
| `budget_utilization_pct` | 0 | PASS |
| `budget_status` | 0 | PASS |
| `cost_variance_7d_pct` | 0 | PASS |
| `cost_variance_30d_pct` | 0 | PASS |
| `anomaly_score` | 0 | PASS |
| `is_anomaly` | 0 | PASS |
| `currency` | 0 | PASS |
| `tags` | 0 | PASS |

### `daily_account_summary`

| Column | Null count | Result |
|---|---:|---|
| `date` | 0 | PASS |
| `account_id` | 0 | PASS |
| `cloud_provider` | 0 | PASS |
| `environment` | 0 | PASS |
| `total_list_cost` | 0 | PASS |
| `total_net_cost` | 0 | PASS |
| `total_on_demand_cost` | 0 | PASS |
| `total_amortized_cost` | 0 | PASS |
| `total_projected_monthly_cost` | 0 | PASS |
| `total_budget_amount` | 0 | PASS |
| `avg_budget_utilization_pct` | 0 | PASS |
| `avg_cost_variance_7d_pct` | 0 | PASS |
| `avg_cost_variance_30d_pct` | 0 | PASS |
| `anomaly_count` | 0 | PASS |
| `row_count` | 0 | PASS |

### `monthly_account_summary`

| Column | Null count | Result |
|---|---:|---|
| `year` | 0 | PASS |
| `month` | 0 | PASS |
| `account_id` | 0 | PASS |
| `environment` | 0 | PASS |
| `total_list_cost` | 0 | PASS |
| `total_net_cost` | 0 | PASS |
| `total_on_demand_cost` | 0 | PASS |
| `total_amortized_cost` | 0 | PASS |
| `total_projected_monthly_cost` | 0 | PASS |
| `total_budget_amount` | 0 | PASS |
| `avg_budget_utilization_pct` | 0 | PASS |
| `avg_cost_variance_7d_pct` | 0 | PASS |
| `avg_cost_variance_30d_pct` | 0 | PASS |
| `anomaly_count` | 0 | PASS |
| `row_count` | 0 | PASS |

## 5. Exact duplicate-row checks

Duplicate rows are counted as extra occurrences beyond the first occurrence of each identical row.

| Table | Duplicate rows | Result |
|---|---:|---|
| `cloud_billing` | 0 | PASS |
| `daily_account_summary` | 0 | PASS |
| `monthly_account_summary` | 0 | PASS |

## 6. Issues discovered

- No issues detected by the checks performed.

## 7. Overall status

**PASS - All validation checks passed.**

Note: Duplicate checks compare complete rows. Null checks inspect every column. Results are generated from the local DuckDB database.
