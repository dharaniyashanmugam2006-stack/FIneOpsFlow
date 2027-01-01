{{ config(materialized='view') }}

SELECT
    CAST(date AS DATE) AS date,
    CAST(cloud_provider AS VARCHAR) AS cloud_provider,
    CAST(account_id AS VARCHAR) AS account_id,
    CAST(project_id AS VARCHAR) AS project_id,
    CAST(active_users AS INTEGER) AS active_users,
    CAST(is_synthetic AS BOOLEAN) AS is_synthetic
FROM {{ ref('dau_daily_synthetic') }}
