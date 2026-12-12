-- Validation 1: Check total number of records
SELECT COUNT(*) AS total_records
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');

-- Validation 2: Daily summary row count
SELECT COUNT(*) AS daily_records
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_daily_account_summary.csv');

-- Validation 3: Monthly summary row count
SELECT COUNT(*) AS monthly_records
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_monthly_account_summary.csv');

-- Validation 4: Total net cost in main dataset

SELECT
    ROUND(SUM(net_cost), 4) AS total_net_cost
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');

-- Validation 5: Total net cost in daily summary

SELECT
    ROUND(SUM(total_net_cost), 4) AS daily_total_net_cost
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_daily_account_summary.csv');

-- Validation 6: Total net cost in monthly summary

SELECT
    ROUND(SUM(total_net_cost), 4) AS monthly_total_net_cost
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_monthly_account_summary.csv');

-- Validation 7: Compare total row counts in daily and monthly summaries

SELECT
    (SELECT COUNT(*)
     FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')) AS main_records,

    (SELECT SUM(row_count)
     FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_daily_account_summary.csv')) AS daily_source_records,

    (SELECT SUM(row_count)
     FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_monthly_account_summary.csv')) AS monthly_source_records;

-- Validation 8: Check duplicate records in main dataset

SELECT
    COUNT(*) AS total_records,
    (SELECT COUNT(*)
     FROM (
         SELECT DISTINCT *
         FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
     )) AS unique_records,
    COUNT(*) -
    (SELECT COUNT(*)
     FROM (
         SELECT DISTINCT *
         FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
     )) AS duplicate_records
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');

-- Validation 9: Check missing values in main dataset

SELECT
    COUNT(*) FILTER (WHERE date IS NULL) AS missing_date,
    COUNT(*) FILTER (WHERE cloud_provider IS NULL) AS missing_provider,
    COUNT(*) FILTER (WHERE account_id IS NULL) AS missing_account,
    COUNT(*) FILTER (WHERE service IS NULL) AS missing_service,
    COUNT(*) FILTER (WHERE net_cost IS NULL) AS missing_net_cost,
    COUNT(*) FILTER (WHERE currency IS NULL) AS missing_currency
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');

-- Validation 10: Check negative cost values

SELECT
    COUNT(*) FILTER (WHERE list_cost < 0) AS negative_list_cost,
    COUNT(*) FILTER (WHERE net_cost < 0) AS negative_net_cost,
    COUNT(*) FILTER (WHERE on_demand_cost < 0) AS negative_on_demand_cost,
    COUNT(*) FILTER (WHERE amortized_cost < 0) AS negative_amortized_cost,
    COUNT(*) FILTER (WHERE discount_amount < 0) AS negative_discount_amount,
    COUNT(*) FILTER (WHERE budget_amount < 0) AS negative_budget_amount
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');

-- Validation 11: Validate net cost calculation

SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE ABS((list_cost - discount_amount) - net_cost) <= 0.01
    ) AS matching_records,
    COUNT(*) FILTER (
        WHERE ABS((list_cost - discount_amount) - net_cost) > 0.01
    ) AS mismatched_records
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');

-- Validation 12: Validate budget utilization calculation

SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE ABS(
            budget_utilization_pct -
            (forecast_monthly_cost / NULLIF(budget_amount, 0))
        ) <= 0.0001
    ) AS matching_records,
    COUNT(*) FILTER (
        WHERE ABS(
            budget_utilization_pct -
            (forecast_monthly_cost / NULLIF(budget_amount, 0))
        ) > 0.0001
    ) AS mismatched_records
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');

-- Validation 13: Check anomaly flag distribution

SELECT
    is_anomaly,
    COUNT(*) AS record_count
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
GROUP BY is_anomaly
ORDER BY is_anomaly;

-- Validation 14: Check budget status distribution

SELECT
    budget_status,
    COUNT(*) AS record_count
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
GROUP BY budget_status
ORDER BY budget_status;

-- Validation 15: Check cloud provider distribution

SELECT
    cloud_provider,
    COUNT(*) AS record_count,
    ROUND(SUM(net_cost), 4) AS total_net_cost
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
GROUP BY cloud_provider
ORDER BY cloud_provider;

-- Validation 16: Check currency distribution

SELECT
    currency,
    COUNT(*) AS record_count,
    ROUND(SUM(net_cost), 4) AS total_net_cost
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
GROUP BY currency
ORDER BY currency;

-- Validation 17: Check date coverage

SELECT
    MIN(CAST(date AS DATE)) AS start_date,
    MAX(CAST(date AS DATE)) AS end_date,
    COUNT(DISTINCT CAST(date AS DATE)) AS distinct_dates
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');

-- Validation 18: Check daily record distribution

SELECT
    COUNT(*) AS total_dates,
    MIN(daily_records) AS minimum_daily_records,
    MAX(daily_records) AS maximum_daily_records,
    ROUND(AVG(daily_records), 2) AS average_daily_records
FROM (
    SELECT
        CAST(date AS DATE) AS billing_date,
        COUNT(*) AS daily_records
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
    GROUP BY CAST(date AS DATE)
);

-- Validation 19: Check monthly record distribution

SELECT
    year,
    month,
    COUNT(*) AS record_count,
    ROUND(SUM(net_cost), 4) AS monthly_net_cost
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
GROUP BY year, month
ORDER BY year, month;

-- Validation 20: Check for zero or null budget amounts

SELECT
    COUNT(*) AS total_records,
    COUNT(*) FILTER (WHERE budget_amount = 0) AS zero_budget_records,
    COUNT(*) FILTER (WHERE budget_amount IS NULL) AS null_budget_records
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv');



-- Validation 21: Reconcile main dataset with daily summary

WITH main_daily AS (
    SELECT
        CAST(date AS DATE) AS usage_date,
        account_id,
        cloud_provider,
        environment,
        ROUND(SUM(net_cost), 4) AS calculated_net_cost,
        1 AS main_present
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
    GROUP BY 1, 2, 3, 4
),
summary_daily AS (
    SELECT
        CAST(date AS DATE) AS usage_date,
        account_id,
        cloud_provider,
        environment,
        ROUND(total_net_cost, 4) AS summary_net_cost,
        1 AS summary_present
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_daily_account_summary.csv')
)
SELECT
    COUNT(*) AS total_groups,
    COUNT(*) FILTER (
        WHERE m.main_present = 1
          AND s.summary_present = 1
          AND ABS(m.calculated_net_cost - s.summary_net_cost) <= 0.01
    ) AS matching_groups,
    COUNT(*) FILTER (
        WHERE m.main_present IS NULL
           OR s.summary_present IS NULL
           OR ABS(m.calculated_net_cost - s.summary_net_cost) > 0.01
    ) AS mismatched_groups
FROM main_daily m
FULL OUTER JOIN summary_daily s
    ON m.usage_date = s.usage_date
    AND m.account_id = s.account_id
    AND m.cloud_provider = s.cloud_provider
    AND m.environment = s.environment;


-- Validation 22: Reconcile main dataset with monthly summary

WITH main_monthly AS (
    SELECT
        year,
        month,
        account_id,
        environment,
        ROUND(SUM(net_cost), 4) AS calculated_net_cost,
        1 AS main_present
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
    GROUP BY year, month, account_id, environment
),
summary_monthly AS (
    SELECT
        year,
        month,
        account_id,
        environment,
        ROUND(total_net_cost, 4) AS summary_net_cost,
        1 AS summary_present
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_monthly_account_summary.csv')
)
SELECT
    COUNT(*) AS total_groups,
    COUNT(*) FILTER (
        WHERE m.main_present = 1
          AND s.summary_present = 1
          AND ABS(m.calculated_net_cost - s.summary_net_cost) <= 0.01
    ) AS matching_groups,
    COUNT(*) FILTER (
        WHERE m.main_present IS NULL
           OR s.summary_present IS NULL
           OR ABS(m.calculated_net_cost - s.summary_net_cost) > 0.01
    ) AS mismatched_groups
FROM main_monthly m
FULL OUTER JOIN summary_monthly s
    ON m.year = s.year
    AND m.month = s.month
    AND m.account_id = s.account_id
    AND m.environment = s.environment;


-- Validation 23: Reconcile daily summary row counts

WITH main_daily AS (
    SELECT
        CAST(date AS DATE) AS usage_date,
        account_id,
        cloud_provider,
        environment,
        COUNT(*) AS actual_row_count,
        1 AS main_present
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
    GROUP BY 1, 2, 3, 4
),
summary_daily AS (
    SELECT
        CAST(date AS DATE) AS usage_date,
        account_id,
        cloud_provider,
        environment,
        row_count,
        1 AS summary_present
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_daily_account_summary.csv')
)
SELECT
    COUNT(*) AS total_groups,
    COUNT(*) FILTER (
        WHERE m.main_present = 1
          AND s.summary_present = 1
          AND m.actual_row_count = s.row_count
    ) AS matching_groups,
    COUNT(*) FILTER (
        WHERE m.main_present IS NULL
           OR s.summary_present IS NULL
           OR m.actual_row_count <> s.row_count
    ) AS mismatched_groups
FROM main_daily m
FULL OUTER JOIN summary_daily s
    ON m.usage_date = s.usage_date
    AND m.account_id = s.account_id
    AND m.cloud_provider = s.cloud_provider
    AND m.environment = s.environment;


-- Validation 24: Reconcile monthly summary row counts

WITH main_monthly AS (
    SELECT
        year,
        month,
        account_id,
        environment,
        COUNT(*) AS actual_row_count,
        1 AS main_present
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')
    GROUP BY year, month, account_id, environment
),
summary_monthly AS (
    SELECT
        year,
        month,
        account_id,
        environment,
        row_count,
        1 AS summary_present
    FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_monthly_account_summary.csv')
)
SELECT
    COUNT(*) AS total_groups,
    COUNT(*) FILTER (
        WHERE m.main_present = 1
          AND s.summary_present = 1
          AND m.actual_row_count = s.row_count
    ) AS matching_groups,
    COUNT(*) FILTER (
        WHERE m.main_present IS NULL
           OR s.summary_present IS NULL
           OR m.actual_row_count <> s.row_count
    ) AS mismatched_groups
FROM main_monthly m
FULL OUTER JOIN summary_monthly s
    ON m.year = s.year
    AND m.month = s.month
    AND m.account_id = s.account_id
    AND m.environment = s.environment;

-- Validation 25: Final cost reconciliation across all datasets

SELECT
    'Main Dataset' AS dataset,
    ROUND(SUM(list_cost), 4) AS total_list_cost,
    ROUND(SUM(net_cost), 4) AS total_net_cost,
    ROUND(SUM(amortized_cost), 4) AS total_amortized_cost
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset.csv')

UNION ALL

SELECT
    'Daily Summary',
    ROUND(SUM(total_list_cost), 4),
    ROUND(SUM(total_net_cost), 4),
    ROUND(SUM(total_amortized_cost), 4)
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_daily_account_summary.csv')

UNION ALL

SELECT
    'Monthly Summary',
    ROUND(SUM(total_list_cost), 4),
    ROUND(SUM(total_net_cost), 4),
    ROUND(SUM(total_amortized_cost), 4)
FROM read_csv_auto('data/raw/cloud_budget_2023_dataset_monthly_account_summary.csv');