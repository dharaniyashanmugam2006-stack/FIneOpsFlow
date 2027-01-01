SELECT *
FROM {{ ref('stg_dau') }}
WHERE active_users < 10
   OR active_users > 100
   OR is_synthetic IS DISTINCT FROM TRUE
