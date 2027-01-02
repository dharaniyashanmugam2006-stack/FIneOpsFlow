# Day 6 – dbt Output Readiness Report

## 1. Objective

Review the available dbt models and output tables, identify dashboard-ready fields, prepare sample SQL queries for approved dashboard KPIs, and document validation results and pending confirmations.

## 2. Available dbt Models and Output Tables

| dbt Model | Materialization | Output Rows | Purpose |
|---|---|---:|---|
| stg_cloud_billing | View | 54,750 | Standardized cloud billing data |
| stg_dau | View | 54,750 | Synthetic daily active-user data |
| int_billing_dau | View | 54,750 | Billing data joined with synthetic DAU |
| mart_daily_cost | Table | 1,095 | Daily cloud cost aggregation |
| mart_account_cost | Table | 30 | Account-level cost aggregation |
| mart_service_cost | Table | 21 | Service-level cost aggregation |

Database: database/finops.duckdb

Schema: main

## 3. Important Columns Available for Dashboard Use

### stg_cloud_billing

- date
- cloud_provider
- account_id
- project_id
- environment
- business_unit
- department
- cost_center
- region
- service
- resource_type
- usage_quantity
- usage_unit
- list_cost
- net_cost
- amortized_cost
- currency
- tags

### stg_dau

- date
- cloud_provider
- account_id
- project_id
- active_users
- is_synthetic

### int_billing_dau

- date
- cloud_provider
- account_id
- project_id
- environment
- business_unit
- department
- cost_center
- region
- service
- resource_type
- net_cost
- list_cost
- amortized_cost
- currency
- active_users
- is_synthetic

### mart_daily_cost

- date
- cloud_provider
- currency
- billing_record_count
- total_net_cost
- total_amortized_cost

### mart_account_cost

- cloud_provider
- account_id
- currency
- billing_record_count
- total_net_cost
- total_amortized_cost

### mart_service_cost

- cloud_provider
- service
- currency
- billing_record_count
- total_net_cost
- total_amortized_cost

## 4. Dashboard KPI Readiness and Sample SQL

The following cost KPIs are supported by the available billing models.

### KPI 1: Total Cloud Net Cost by Currency

SELECT
    currency,
    ROUND(SUM(net_cost), 2) AS total_net_cost
FROM stg_cloud_billing
GROUP BY currency;

### KPI 2: Cloud Provider Cost Comparison

SELECT
    cloud_provider,
    currency,
    ROUND(SUM(total_net_cost), 2) AS total_net_cost
FROM mart_daily_cost
GROUP BY cloud_provider, currency
ORDER BY total_net_cost DESC;

### KPI 3: Daily Cloud Cost Trend

SELECT
    date,
    cloud_provider,
    currency,
    total_net_cost
FROM mart_daily_cost
ORDER BY date, cloud_provider;

### KPI 4: Top 10 Accounts by Net Cost

SELECT
    cloud_provider,
    account_id,
    currency,
    total_net_cost
FROM mart_account_cost
ORDER BY total_net_cost DESC
LIMIT 10;

### KPI 5: Service Cost Breakdown

SELECT
    cloud_provider,
    service,
    currency,
    total_net_cost
FROM mart_service_cost
ORDER BY total_net_cost DESC;

### KPI 6: Net Cost and Amortized Cost Comparison

SELECT
    date,
    cloud_provider,
    currency,
    total_net_cost,
    total_amortized_cost
FROM mart_daily_cost
ORDER BY date, cloud_provider;

## 5. Validation Results

### Dataset and Model Validation

- Billing staging records: 54,750
- Synthetic DAU records: 54,750
- Billing and DAU join output records: 54,750
- Daily cost mart records: 1,095
- Account cost mart records: 30
- Service cost mart records: 21

### Verified KPI Results

Total billing net cost: USD 407,980.00

| Cloud Provider | Net Cost (USD) |
|---|---:|
| AWS | 143,328.96 |
| Azure | 134,175.77 |
| GCP | 130,475.27 |
| Total | 407,980.00 |

Highest account in the validated top-10 query:

- Account: acct-007
- Provider: AWS
- Net cost: USD 14,734.11

Highest service/provider combination:

- Service: Analytics
- Provider: AWS
- Net cost: USD 26,554.98

### Reconciliation

| Model | Total Net Cost (USD) |
|---|---:|
| mart_daily_cost | 407,980.00 |
| mart_account_cost | 407,980.00 |
| mart_service_cost | 407,980.00 |

Result: PASS. All three mart totals match the staging billing total when rounded to two decimal places.

The sample dashboard KPI queries executed successfully against the DuckDB database.

## 6. Issues and Limitations

1. All verified billing costs are in USD. Queries should retain currency grouping to prevent incorrect aggregation if additional currencies are introduced.
2. mart_account_cost and mart_service_cost do not contain a date column. They cannot directly support historical account-level or service-level trends.
3. The DAU dataset is synthetic. It must not be treated as actual customer activity.
4. Cost-per-active-user metrics are not approved as production KPIs.
5. billing_record_count represents billing records, not necessarily unique customers or resources.
6. No currency conversion or cost allocation logic has been validated in this review.

## 7. Fields and Definitions Requiring Confirmation

The following items require confirmation from the project mentor or data owner:

- Whether net_cost or amortized_cost is the official cost measure for each dashboard KPI.
- The business definition and intended use of list_cost, net_cost and amortized_cost.
- Whether billing_record_count is the correct label for dashboard record counts.
- Whether account_id represents a customer, cloud account or another business entity.
- Whether account and service dashboards require date-level historical trends.
- Whether the synthetic DAU dataset may be used for exploratory demonstrations.
- Whether production DAU definitions and cost-per-user calculations will be approved.
- Whether the current currency and billing data coverage meet reporting requirements.

## 8. Final Readiness Assessment

Ready for dashboard consumption:
- Daily cloud cost
- Cloud provider cost comparison
- Account cost ranking
- Service cost breakdown
- Net and amortized cost comparison

Requires further confirmation:
- Production active-user metrics
- Cost-per-user metrics
- Business definitions of cost fields
- Historical account and service trends

Conclusion:

The reviewed dbt billing models and three cost marts provide a validated foundation for the listed cloud cost dashboard KPIs. The three cost marts reconcile to USD 407,980.00. Synthetic DAU outputs and the definitions listed above require further confirmation before production use.

