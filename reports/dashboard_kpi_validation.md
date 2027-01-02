# FinOpsFlow – Dashboard KPI Validation Report

## 1. Objective

Review merged dbt models, verify output tables, identify dashboard-ready datasets, and validate sample SQL queries for dashboard KPIs.

## 2. Database and Dataset

- Database: database/finops.duckdb
- Billing records: 54,750
- Currency verified: USD
- Total net cost: $407,980.00

## 3. dbt Model Output Summary

| Model | Rows | Dashboard readiness |
|---|---:|---|
| stg_cloud_billing | 54,750 | Ready for detailed billing analysis |
| stg_dau | 54,750 | Exploratory only; synthetic data |
| int_billing_dau | 54,750 | Exploratory only; contains synthetic DAU |
| mart_daily_cost | 1,095 | Ready for daily cost KPIs |
| mart_account_cost | 30 | Ready for account cost ranking |
| mart_service_cost | 21 | Ready for service cost breakdown |

## 4. Validated Dashboard KPIs

### Total Cloud Cost

USD 407,980.00

### Cloud Provider Cost

| Provider | Net Cost (USD) |
|---|---:|
| AWS | 143,328.96 |
| Azure | 134,175.77 |
| GCP | 130,475.27 |
| Total | 407,980.00 |

### Top Account

- Provider: AWS
- Account: acct-007
- Net cost: USD 14,734.11

### Highest Service/Provider Combination

- Provider: AWS
- Service: Analytics
- Net cost: USD 26,554.98

## 5. Reconciliation Results

| Model | Total Net Cost (USD) |
|---|---:|
| mart_daily_cost | 407,980.00 |
| mart_account_cost | 407,980.00 |
| mart_service_cost | 407,980.00 |

Status: PASS. All three mart totals match the staging billing total at two decimal places.

## 6. Dashboard Readiness

Ready:
- Total cloud cost
- Cloud provider cost comparison
- Daily cost trend
- Account cost ranking
- Service cost breakdown
- Net and amortized cost measures

Limitations:
- Keep currency in all cost aggregations.
- Account and service marts do not contain dates and cannot directly support historical trends.
- DAU data is synthetic and must not be represented as actual customer activity.
- Production cost-per-user metrics are not approved by this validation.

## 7. SQL Validation

SQL file: sql/dashboard_kpi_queries.sql

Queries prepared for:
1. Total cloud cost by currency
2. Cloud provider cost
3. Daily cloud cost trend
4. Top 10 accounts
5. Service cost breakdown
6. Reconciliation by currency

Status: All sample KPI queries executed successfully. Reconciliation passed.

## 8. Conclusion

The three cost marts are ready for the validated dashboard use cases. Their total net costs reconcile to USD 407,980.00. Synthetic DAU models remain exploratory and are excluded from production dashboard KPIs.
