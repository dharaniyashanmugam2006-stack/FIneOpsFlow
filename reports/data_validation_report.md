# SQL Data Validation and Reconciliation Report

**Project:** FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine  
**Group:** 90  
**Batch:** 24  
**Prepared by:** Naseema Shaik  
**Role:** Team Lead  
**Phase:** Week 1 – Data Engineering and Data Validation  
**Date:** 12 December 2026

## 1. Objective

The objective of this validation activity was to verify the quality, consistency and reliability of the main cloud billing dataset and its daily and monthly summary datasets.

DuckDB SQL queries were used to perform record-level checks, cost calculations, formula validation and summary reconciliation.

## 2. Datasets Used

| Dataset | Records |
|---|---:|
| Main cloud billing dataset | 54,750 |
| Daily account summary | 24,446 |
| Monthly account summary | 360 |

## 3. Validation Activities

The following checks were performed:

1. Verified record counts across all three datasets.
2. Reconciled total net cost across all datasets.
3. Reconciled total record counts between the main dataset and summaries.
4. Checked duplicate records in the main dataset.
5. Checked missing values in important columns.
6. Checked for negative cost and budget values.
7. Validated the net cost calculation against list cost minus discount amount.
8. Validated the budget utilization calculation.
9. Checked anomaly flag distribution.
10. Checked budget status distribution.
11. Verified cloud provider distribution.
12. Verified currency distribution.
13. Checked date coverage.
14. Verified daily record distribution.
15. Checked monthly record distribution.
16. Checked for zero and null budget amounts.
17. Reconciled daily net cost by date, account, provider and environment.
18. Reconciled monthly net cost by year, month, account and environment.
19. Verified daily summary row counts against the main dataset.
20. Verified monthly summary row counts against the main dataset.
21. Compared list cost, net cost and amortized cost across all three datasets.

*Note: The validation SQL script contains 25 numbered checks, including individual count and cost checks that are grouped in this report.*

## 4. Key Validation Results

### Record and data quality

- Main dataset contains 54,750 records.
- Daily summary contains 24,446 records.
- Monthly summary contains 360 records.
- No duplicate records were found in the main dataset.
- No missing values were found in the selected critical columns: date, cloud_provider, account_id, service, net_cost and currency.
- No negative values were found in the inspected cost and budget columns.
- No zero or null budget amounts were found.

### Cost formula validation

- All 54,750 records passed the net cost formula check within a $0.01 tolerance.
- Exact decimal comparison showed 40,940 exact matches and 13,810 differences of $0.0001.
- Maximum observed difference was $0.0001.
- All 54,750 records passed the budget utilization formula check within the configured tolerance.

### Dataset distribution

- Date coverage: 1 January 2023 to 31 December 2023.
- Distinct dates: 365.
- Daily records: 150 per day.
- Cloud providers: AWS, Azure and GCP.
- Currency: USD across all 54,750 records.


### Summary reconciliation

The daily and monthly summary datasets were reconciled against the main billing dataset using FULL OUTER JOIN operations and explicit dataset-presence checks.

- Daily cost reconciliation: all 24,446 groups matched within $0.01 tolerance; 0 mismatches or missing groups.
- Monthly cost reconciliation: all 360 groups matched within $0.01 tolerance; 0 mismatches or missing groups.
- Daily row-count reconciliation: all 24,446 groups matched; 0 mismatches or missing groups.
- Monthly row-count reconciliation: all 360 groups matched; 0 mismatches or missing groups.

These checks verify both matching values and the presence of corresponding groups in both datasets.


## 5. Final Cost Reconciliation

| Cost metric | Main dataset | Daily summary | Monthly summary |
|---|---:|---:|---:|
| List Cost | $526,500.2138 | $526,500.2138 | $526,500.2138 |
| Net Cost | $407,979.9963 | $407,979.9963 | $407,979.9963 |
| Amortized Cost | $354,375.5043 | $354,375.5043 | $354,375.5043 |

All three cost metrics reconciled successfully across the three datasets.

## 6. Observations and Limitations

- All records have `is_anomaly = 0`; therefore, the dataset does not contain positive anomaly labels for supervised anomaly evaluation.
- All records have `budget_status = 'under'`; no at-budget or over-budget examples are present.
- The dataset covers AWS, Azure and GCP, but its source and whether it represents actual cloud billing exports or synthetic data have not yet been independently verified.
- The current data does not clearly provide premium-user counts or API-call counts required to calculate cost per premium user or cost per API call.
- The date column is stored as text and should be converted to a date type during processing.

These observations should be considered during the next project phases.

## 7. Conclusion

The SQL validation activity confirmed that the supplied main cloud billing dataset and its daily and monthly summary datasets are consistent across the tested record counts, cost calculations and aggregation levels.

All 25 numbered SQL validation checks were executed. The four group-level reconciliation checks were strengthened using FULL OUTER JOIN and explicit presence markers, and all four passed with zero mismatches.

**Prepared by:** Naseema Shaik  
**Group:** 90 – Batch 24