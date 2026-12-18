{{ config(materialized='view') }}

SELECT
    date,
    cloud_provider,
    account_id,
    project_id,
    environment,
    business_unit,
    department,
    cost_center,
    region,
    service,
    resource_type,
    usage_quantity,
    usage_unit,
    list_cost,
    net_cost,
    amortized_cost,
    currency,
    tags
FROM {{ source('finopsflow', 'cloud_billing') }}