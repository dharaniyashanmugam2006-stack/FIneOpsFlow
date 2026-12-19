{{ config(materialized='table') }}

SELECT
    cloud_provider,
    account_id,
    currency,
    COUNT(*) AS billing_record_count,
    ROUND(SUM(net_cost), 4) AS total_net_cost,
    ROUND(SUM(amortized_cost), 4) AS total_amortized_cost
FROM {{ ref('stg_cloud_billing') }}
GROUP BY
    cloud_provider,
    account_id,
    currency