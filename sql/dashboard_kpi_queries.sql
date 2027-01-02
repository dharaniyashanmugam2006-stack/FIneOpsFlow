-- FinOpsFlow: Dashboard KPI Queries
-- Database: database/finops.duckdb
-- Currency: Keep results grouped by currency.

-- 1. Total cloud cost by currency
SELECT
    currency,
    ROUND(SUM(net_cost), 2) AS total_net_cost,
    ROUND(SUM(amortized_cost), 2) AS total_amortized_cost
FROM stg_cloud_billing
GROUP BY currency;

-- 2. Cloud provider cost
SELECT
    cloud_provider,
    currency,
    ROUND(SUM(total_net_cost), 2) AS total_net_cost
FROM mart_daily_cost
GROUP BY cloud_provider, currency
ORDER BY total_net_cost DESC;

-- 3. Daily cloud cost trend
SELECT
    date,
    cloud_provider,
    currency,
    total_net_cost
FROM mart_daily_cost
ORDER BY date, cloud_provider;

-- 4. Top 10 accounts by net cost
SELECT
    cloud_provider,
    account_id,
    currency,
    total_net_cost
FROM mart_account_cost
ORDER BY total_net_cost DESC
LIMIT 10;

-- 5. Service cost breakdown
SELECT
    cloud_provider,
    service,
    currency,
    total_net_cost
FROM mart_service_cost
ORDER BY total_net_cost DESC;

-- 6. Reconciliation by currency
SELECT 'daily' AS mart, currency, ROUND(SUM(total_net_cost), 2) AS total_net_cost
FROM mart_daily_cost
GROUP BY currency

UNION ALL

SELECT 'account', currency, ROUND(SUM(total_net_cost), 2)
FROM mart_account_cost
GROUP BY currency

UNION ALL

SELECT 'service', currency, ROUND(SUM(total_net_cost), 2)
FROM mart_service_cost
GROUP BY currency;
