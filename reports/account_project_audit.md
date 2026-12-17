
# Account–Project Relationship Audit

## Audit Results

- Total cloud providers: 3
- Total provider-account combinations: 30
- Distinct project IDs: 15
- Distinct projects per provider-account combination: 15
- Each project ID is reused across all 30 provider-account combinations.

## Finding

Neither `account_id` nor `project_id` is globally unique across providers and accounts.

Use the composite identifier:

`(cloud_provider, account_id, project_id)`

when identifying projects in this dataset.

## Status

Audit completed. Original dataset was not modified.
