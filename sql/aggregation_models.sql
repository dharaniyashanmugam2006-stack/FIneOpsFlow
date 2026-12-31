
-- FinOpsFlow: Descriptive OLAP Aggregation Models
-- Database: DuckDB
-- Source table: cloud_billing
-- Currency: USD
-- Dataset period: 2023-01-01 to 2023-12-31

-- =====================================================
-- MODEL 1: DAILY COST AGGREGATION
-- Purpose: Calculate cloud costs for each day and provider.
-- =====================================================

SELECT
    date,
    cloud_provider,
    currency,
    COUNT(*) AS billing_records,
    ROUND(SUM(net_cost), 4) AS total_net_cost,
    ROUND(SUM(amortized_cost), 4) AS total_amortized_cost
FROM cloud_billing
GROUP BY
    date,
    cloud_provider,
    currency
ORDER BY
    date,
    cloud_provider;


-- =====================================================
-- MODEL 2: ACCOUNT COST AGGREGATION
-- Purpose: Compare costs across cloud accounts.
-- =====================================================

SELECT
    cloud_provider,
    account_id,
    currency,
    COUNT(*) AS billing_records,
    ROUND(SUM(net_cost), 4) AS total_net_cost,
    ROUND(SUM(amortized_cost), 4) AS total_amortized_cost
FROM cloud_billing
GROUP BY
    cloud_provider,
    account_id,
    currency
ORDER BY
    cloud_provider,
    account_id;


-- =====================================================
-- MODEL 3: SERVICE COST AGGREGATION
-- Purpose: Compare costs across cloud services.
-- =====================================================

SELECT
    cloud_provider,
    service,
    currency,
    COUNT(*) AS billing_records,
    ROUND(SUM(net_cost), 4) AS total_net_cost,
    ROUND(SUM(amortized_cost), 4) AS total_amortized_cost
FROM cloud_billing
GROUP BY
    cloud_provider,
    service,
    currency
ORDER BY
    cloud_provider,
    service;
