{{ config(materialized='table') }}

SELECT
    date,
    cloud_provider,
    currency,
    COUNT(*) AS billing_record_count,
    ROUND(SUM(net_cost), 4) AS total_net_cost,
    ROUND(SUM(amortized_cost), 4) AS total_amortized_cost
FROM {{ ref('stg_cloud_billing') }}
GROUP BY
    date,
    cloud_provider,
    currency