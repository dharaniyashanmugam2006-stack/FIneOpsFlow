# FinOpsFlow – Dataset Profiling Report

**Project:** Cloud Cost Intelligence & Unit Economics Engine  
**Team:** Group 90 – Batch 24  
**Prepared by:** Naseema Shaik  
**Role:** Team Lead  
**Phase:** Week 1 – Dataset Understanding and Profiling  
**Date:** 11 December 2026

## 1. Objective

The objective of this activity is to understand the available cloud cost datasets and evaluate their structure, completeness, consistency and suitability for the FinOpsFlow project.

Python and Pandas were used to inspect the datasets and perform initial data-quality and formula validation checks.

## 2. Dataset Overview

Three CSV files were provided for initial analysis.

| Dataset | Number of Records | Number of Columns |
|---|---:|---:|
| Main cloud cost dataset | 54,750 | 40 |
| Daily account summary | 24,446 | 15 |
| Monthly account summary | 360 | 15 |

The main dataset contains detailed cloud cost records. The other two datasets contain daily and monthly aggregated summaries.

## 3. Main Dataset Observations

- Date range: 1 January 2023 to 31 December 2023.
- Cloud providers: AWS, Azure and GCP.
- Currency: USD.
- Total records: 54,750.
- Total columns: 40.

The dataset includes information about cloud providers, accounts, projects, environments, services, usage quantities, costs, discounts, budgets and anomaly indicators.

## 4. Data Quality Checks

The following checks were performed on all three datasets.

| Validation | Result |
|---|---|
| Missing values | 0 in all datasets |
| Duplicate rows | 0 in all datasets |
| Negative values in selected cost columns | None found |
| Main dataset date coverage | Full year 2023 |
| Currency | USD |

These checks indicate that the inspected datasets have no missing values or duplicate rows.

## 5. Cost Formula Validation

The following business rule was checked:

`net_cost = list_cost - discount_amount`

All 54,750 records matched this formula.

### Cost Summary

| Metric | Value |
|---|---:|
| Total List Cost | $526,500.2138 |
| Total Net Cost | $407,979.9963 |
| Total Discount Amount | $118,520.2175 |

The total difference between list cost and net cost matches the total discount amount.

## 6. Budget Utilization Validation

The budget utilization formula was checked using:

`budget_utilization_pct = forecast_monthly_cost / budget_amount`

Results after rounding to four decimal places:

- Matching records: 54,750
- Non-matching records: 0
- Maximum absolute difference: approximately 0.00005

Therefore, the existing budget utilization values are consistent with the calculated ratio after rounding.

## 7. Initial Findings and Limitations

The following observations require attention during further project development:

1. All records in the main dataset have `is_anomaly = 0`.
2. All records have `budget_status = under`.
3. The available data contains USD currency only.
4. The dataset covers the year 2023 only.
5. There is no clearly identified premium-user count or API-call volume field. Therefore, cost per premium user or API call cannot currently be calculated.
6. The original dataset source and whether it is synthetic or real-world data have not yet been confirmed.
7. FOCUS standardization requirements still need to be mapped and validated.

These are limitations to consider, not necessarily data-quality errors.

## 8. Conclusion

The initial profiling of the three cloud cost datasets has been completed using Python and Pandas.

The datasets contain no missing values or duplicate rows in the checks performed. The net cost and budget utilization formulas were also validated successfully.

The findings will support the next stages of the FinOpsFlow project, including FOCUS mapping, database development and further data validation.

**Prepared by:** Naseema Shaik  
**Team:** Group 90 – Batch 24