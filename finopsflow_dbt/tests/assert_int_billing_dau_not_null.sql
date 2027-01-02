SELECT *
FROM {{ ref('int_billing_dau') }}
WHERE date IS NULL
   OR cloud_provider IS NULL
   OR account_id IS NULL
   OR project_id IS NULL
