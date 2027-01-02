{{ config(materialized='view') }}

SELECT
    b.date,
    b.cloud_provider,
    b.account_id,
    b.project_id,
    b.environment,
    b.business_unit,
    b.department,
    b.cost_center,
    b.region,
    b.service,
    b.resource_type,
    b.net_cost,
    b.list_cost,
    b.amortized_cost,
    b.currency,
    d.active_users,
    d.is_synthetic

FROM {{ ref('stg_cloud_billing') }} AS b

LEFT JOIN {{ ref('stg_dau') }} AS d
    ON b.date = d.date
    AND b.cloud_provider = d.cloud_provider
    AND b.account_id = d.account_id
    AND b.project_id = d.project_id
