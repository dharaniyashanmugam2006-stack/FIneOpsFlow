# Week 2 â€“ Data Quality and Dimension Audit Report

**Project:** FinOpsFlow â€“ Cloud Cost Intelligence & Unit Economics Engine
**Internship:** Infotact Data Analytics
**Group:** 90 | **Batch:** 24
**Audit Date:** 17 December 2026

## 1. Audit Overview

The purpose of this audit was to inspect the `cloud_billing` dataset, validate data quality, examine relationships between cloud dimensions, and identify inconsistencies in resource and tag information.

**Source:** `database/finops.duckdb`
**Table:** `cloud_billing`
**Total Records:** 54,750
**Total Columns:** 40

## 2. Region Audit

- Cloud providers inspected: AWS, Azure, GCP.
- Provider-region combinations: 18.
- Missing region values: 0.
- Region values with leading or trailing spaces: 0.
- Each provider contains 6 distinct region values.

**Finding:** No missing or extra-whitespace region values were detected. Official provider-specific region validity was not verified.

## 3. Resource and Service Audit

- Provider-resource combinations: 27.
- Each combination contained 7 distinct service values.
- Missing service values: 0.
- Service values with extra spaces: 0.

**Finding:** All inspected provider-resource combinations contained the same seven service names. This describes the dataset structure; it does not establish that every combination is a valid real-world cloud mapping.

## 4. Provider Dimension Audit

Each cloud provider contained:

| Dimension | Count per provider |
|---|---:|
| Accounts | 10 |
| Projects | 15 |
| Regions | 6 |
| Resource types | 9 |

Additional checks:
- Missing dimension values: 0.
- Extra spaces in checked provider, account, and project identifiers: 0.
- Account IDs `acct-001` through `acct-010` are reused across all three providers.

**Finding:** `account_id` is not globally unique. Use `(cloud_provider, account_id)` to identify an account within this dataset.

## 5. Accountâ€“Project Relationship Audit

- Total provider-account combinations: 30.
- Distinct project IDs: 15.
- Each project ID appears across all 30 provider-account combinations.
- Each provider-account combination contains 15 distinct project IDs.

**Finding:** Neither `account_id` nor `project_id` is globally unique in this dataset. Use the composite identifier:

`(cloud_provider, account_id, project_id)`

This is an observed dataset identifier, not a formally verified real-world uniqueness rule.

## 6. Table Schema and Missing Value Audit

- Total columns inspected: 40.
- Total records inspected: 54,750.
- NULL values detected across all columns: 0.

**Finding:** No SQL NULL values were detected in the 40 columns. Empty strings and whitespace-only values require separate checks.

## 7. Service Tag Consistency Audit

The service value extracted from the `tags` column was compared with the `service` column.

| Check | Result |
|---|---:|
| Total records | 54,750 |
| Missing service tags | 0 |
| Service tag mismatches | 0 |
| Matching service tags | 54,750 |

**Finding:** All extracted service tags matched the corresponding `service` column values.

## 8. Tag Quality Audit

The tag structure was inspected using sample records and quality checks.

Expected tag keys observed:
- `team`
- `bu`
- `env`
- `provider`
- `service`

| Check | Result |
|---|---:|
| Total records | 54,750 |
| Missing or empty tags | 0 |
| Records with service tags | 54,750 |
| Records with environment tags (`env`) | 54,750 |
| Records with malformed tag entries | 0 |

**Finding:** No missing or malformed tag records were detected by these checks. Duplicate tag keys and consistency of every tag against its corresponding source column were not fully audited.

## 9. Providerâ€“Serviceâ€“Resource Matrix Audit

The matrix grouped records by cloud provider, service, and resource type.

| Metric | Result |
|---|---:|
| Cloud providers | 3 |
| Services | 7 |
| Resource types | 9 |
| Total combinations | 189 |
| Total records in matrix | 54,750 |
| Combinations with fewer than 10 records | 0 |

Each provider had 63 combinations:

- AWS: 63
- Azure: 63
- GCP: 63

The lowest observed combination count was 241 records.

**Finding:** All 189 observed combinations contained records. The sum of the grouped counts reconciled with the original table total of 54,750.

## 10. Overall Audit Summary

The following audit scripts were executed:

1. `check_regions.py`
2. `check_resource_services.py`
3. `check_provider_dimensions.py`
4. `check_account_projects.py`
5. `check_columns.py`
6. `check_tag_consistency.py`
7. `check_tags.py`
8. `resource_service_matrix.py`

### Key Findings

- No missing values were detected in the 40-column schema check.
- No missing or extra-whitespace region values were detected.
- No missing service values or service-tag mismatches were detected.
- Account and project IDs are reused across providers and accounts.
- All 189 observed provider-service-resource combinations contained records.
- Matrix record totals reconciled to 54,750.

### Limitations

These audits primarily check structural consistency and completeness within the available dataset. They do not independently verify official cloud-provider region lists, real-world service-resource compatibility, or all possible tag-value business rules.

## 11. Data Safety

All audit scripts connected to the DuckDB database using read-only mode.

No changes to the original `cloud_billing` dataset were made during these audits.

**Status:** Week 2 data quality and dimension audits documented. Further validation and review items remain subject to the project plan.
