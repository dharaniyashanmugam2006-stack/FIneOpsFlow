SELECT * FROM {{ ref('stg_dau') }} WHERE active_users < 0 OR is_synthetic IS DISTINCT FROM TRUE
