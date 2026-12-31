# Day 4 – Billing Reconciliation Report

**Project:** FinOpsFlow  
**Date:** 31 December 2026  
**Prepared by:** Naseema  
**Task:** Billing Cost Reconciliation and Validation

## 1. Objective

To verify whether the total net cost in the main cloud billing dataset matches the daily and monthly account summary datasets.

## 2. Datasets Used

| Dataset | File | Records |
|---|---|---:|
| Main billing | cloud_billing.parquet | 54,750 |
| Daily summary | daily_account_summary.parquet | 24,446 |
| Monthly summary | monthly_account_summary.parquet | 360 |

## 3. Cost Reconciliation

The following fields were compared:

- Main billing: `net_cost`
- Daily summary: `total_net_cost`
- Monthly summary: `total_net_cost`

| Dataset | Total Net Cost |
|---|---:|
| Main billing | 407,979.996300 |
| Daily summary | 407,979.996300 |
| Monthly summary | 407,979.996300 |

Grand total differences were approximately zero.

## 4. Grouped Reconciliation

The billing dataset was independently aggregated and compared against the corresponding summary records.

| Comparison | Mismatches |
|---|---:|
| Billing vs Daily Summary | 0 |
| Billing vs Monthly Summary | 0 |

Both comparisons passed within a tolerance of 0.000001.

## 5. Data Quality Checks

| Validation | Main Billing | Daily Summary | Monthly Summary |
|---|---:|---:|---:|
| Records | 54,750 | 24,446 | 360 |
| Rows with null keys | 0 | 0 | 0 |
| Rows with null costs | 0 | 0 | 0 |
| Duplicate grouping-key groups | 14,877 | 0 | 0 |

### Exact Duplicate Check

The complete billing records were checked for exact duplicates.

- Exact duplicate groups: 0
- Extra duplicate rows: 0

The 14,877 repeated combinations of date, account, cloud provider and environment in the billing dataset are not exact duplicates. Multiple detailed billing records can legitimately share these grouping keys.

## 6. Findings

1. All three datasets have matching grand total net costs.
2. Daily grouped reconciliation returned zero mismatches.
3. Monthly grouped reconciliation returned zero mismatches.
4. No null grouping keys or cost values were identified.
5. No exact duplicate billing records were identified.
6. Repeated billing grouping keys are expected at the detailed billing-record level.

## 7. Conclusion

The billing cost reconciliation passed for the tested daily and monthly aggregation levels.

The main billing dataset, daily account summary and monthly account summary contain matching net cost totals.

No reconciliation mismatches were identified.

## 8. Scope and Limitations

This validation covers net cost totals and the tested aggregation keys.

It does not independently establish currency-level reconciliation, FOCUS compliance, or correctness of every other billing metric.

No source datasets or existing dbt models were modified during this validation.

---

**Status:** Reconciliation checks completed successfully.
