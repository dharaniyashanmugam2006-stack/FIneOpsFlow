SELECT
    date,
    cloud_provider,
    account_id,
    project_id,
    COUNT(*) AS duplicate_count
FROM {{ ref('int_billing_dau') }}
GROUP BY
    date,
    cloud_provider,
    account_id,
    project_id
HAVING COUNT(*) > 1
