# Phase 1 — Dataset Inspection

**Dataset:** `data/raw/cloud_budget_2023_dataset.csv`
**Inspected with:** `inspect_data.py` (pandas)
**Branch:** `dharaniya`
**Date of inspection:** 2026-12-10

> The findings in Sections 1–5 are the actual output of `inspect_data.py`. No values were estimated or assumed.
> The dataset itself is excluded from Git via `.gitignore` (`data/`) and is not committed.
>
> **Additional validation:** the coverage and formula checks in Section 6 were performed separately on 2026-12-11.

---

## 1. Shape

| Metric | Value |
|---|---|
| Rows | 54,750 |
| Columns | 40 |

---

## 2. Columns and data types

### Text (`str`) columns — 15

`date`, `cloud_provider`, `account_id`, `project_id`, `environment`,
`business_unit`, `department`, `cost_center`, `region`, `service`,
`resource_type`, `usage_unit`, `budget_status`, `currency`, `tags`

### Integer (`int64`) columns — 7

`year`, `month`, `day`, `day_of_week`, `is_month_start`, `is_month_end`, `is_anomaly`

### Decimal (`float64`) columns — 18

`usage_quantity`, `list_cost`, `savings_plan_coverage_pct`,
`reserved_instance_coverage_pct`, `discount_rate_pct`, `discount_amount`,
`net_cost`, `on_demand_cost`, `reserved_savings`, `savings_plan_savings`,
`spot_savings`, `amortized_cost`, `forecast_monthly_cost`, `budget_amount`,
`budget_utilization_pct`, `cost_variance_7d_pct`, `cost_variance_30d_pct`,
`anomaly_score`

**Data processing note:** The `date` column is currently stored as text (`str`). It should be converted to a proper date/datetime format during data processing to support date-based analysis and time-series operations.

### Full column order (as reported)

1. `date` — str
2. `year` — int64
3. `month` — int64
4. `day` — int64
5. `day_of_week` — int64
6. `is_month_start` — int64
7. `is_month_end` — int64
8. `cloud_provider` — str
9. `account_id` — str
10. `project_id` — str
11. `environment` — str
12. `business_unit` — str
13. `department` — str
14. `cost_center` — str
15. `region` — str
16. `service` — str
17. `resource_type` — str
18. `usage_quantity` — float64
19. `usage_unit` — str
20. `list_cost` — float64
21. `savings_plan_coverage_pct` — float64
22. `reserved_instance_coverage_pct` — float64
23. `discount_rate_pct` — float64
24. `discount_amount` — float64
25. `net_cost` — float64
26. `on_demand_cost` — float64
27. `reserved_savings` — float64
28. `savings_plan_savings` — float64
29. `spot_savings` — float64
30. `amortized_cost` — float64
31. `forecast_monthly_cost` — float64
32. `budget_amount` — float64
33. `budget_utilization_pct` — float64
34. `budget_status` — str
35. `cost_variance_7d_pct` — float64
36. `cost_variance_30d_pct` — float64
37. `anomaly_score` — float64
38. `is_anomaly` — int64
39. `currency` — str
40. `tags` — str

---

## 3. Missing values

**Zero missing values in every one of the 40 columns.**

| Column | Missing |
|---|---|
| All 40 columns (every column listed in Section 2) | 0 |

---

## 4. Duplicate rows

| Check | Result |
|---|---|
| Duplicate rows (`df.duplicated().sum()`) | 0 |

---

## 5. First 5 rows

`df.head()` was executed and returned 5 rows × 40 columns. The console output is
truncated because the table is 40 columns wide, so the complete rows are not
reproduced here. Values visible in the output include:

- `date` = `2023-01-01` for all 5 displayed rows
- `tags` strings in `key=value;...` form, for example:
  `team=Mobile;bu=Finance;env=staging;provider=AW...`

To see the full table again, run:

```powershell
py -3.14 inspect_data.py
```

---

## 6. Coverage and formula validation

### 6.1 Date coverage

| Check | Result |
|---|---|
| First date | 2023-01-01 |
| Last date | 2023-12-31 |
| Distinct dates | 365 |
| Records per date | 150 (uniform) |

The dataset covers the full calendar year 2023 (365 × 150 = 54,750 rows).

### 6.2 Cloud providers and currency

| Field | Values |
|---|---|
| `cloud_provider` | AWS, Azure, GCP |
| `currency` | USD (all 54,750 rows) |

Provider distribution: AWS 18,250 · Azure 18,122 · GCP 18,378.

### 6.3 Formula validation

The net cost formula was checked using:

`net_cost = list_cost - discount_amount`

| Validation metric | Result |
|---|---:|
| Total records checked | 54,750 |
| Exact matches | 40,940 |
| Records with a difference of $0.0001 | 13,810 |
| Maximum absolute difference | $0.0001 |
| Records within $0.01 tolerance | 54,750 |

All records are within the $0.01 tolerance. The maximum residual difference is $0.0001, which is a small rounding difference in the dataset.

The budget utilization formula was also validated:

`budget_utilization_pct = forecast_monthly_cost / budget_amount`

| Formula | Result |
|---|---|
| Without multiplying by 100 | Holds (maximum difference 0.00005) |
| Multiplying by 100 | Does not hold (maximum difference 3.51) |

`budget_utilization_pct` is stored as a **ratio between 0 and 1**, not as a percentage. Its maximum value in the dataset is 0.0354 (= 3.54% utilisation).

### 6.4 Constant columns

| Column | Observation |
|---|---|
| `is_anomaly` | Always `0` in all 54,750 rows |
| `budget_status` | Always `under` in all 54,750 rows |
| `budget_utilization_pct` | Range 0.0000 – 0.0354, so no record exceeds its budget |

Note: `anomaly_score` still varies (0.0112 – 0.6878) even though `is_anomaly` is `0`
for every row.

---

## 7. Summary

- The dataset is clean on the two basic checks: **no missing values** and **no duplicate rows**.
- It contains **54,750 row-level cloud cost records** across **40 columns**, covering billing,
  discount, savings, budget, and anomaly fields.
- Column typing looks correct for analysis: identifiers and labels are text, calendar
  parts and flags are integers, and monetary and ratio-based measures are decimals.
- `data/` remains excluded from version control; only the inspection script and this
  report are committed.
