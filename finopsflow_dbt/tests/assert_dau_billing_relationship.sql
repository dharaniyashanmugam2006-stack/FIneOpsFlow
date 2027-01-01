SELECT
    d.date,
    d.cloud_provider,
    d.account_id,
    d.project_id
FROM {{ ref('stg_dau') }} AS d
WHERE NOT EXISTS (
    SELECT 1
    FROM {{ ref('stg_cloud_billing') }} AS b
    WHERE b.date = d.date
      AND b.cloud_provider = d.cloud_provider
      AND b.account_id = d.account_id
      AND b.project_id = d.project_id
)
