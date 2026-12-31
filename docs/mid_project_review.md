# FinOpsFlow — Mid-Project Review

**Project:** Cloud Cost Intelligence & Unit Economics Engine  
**Review Stage:** End of Week 2 / Mid-Project Review  
**Date:** 20 December 2026  
**Developer:** Naseema Shaik

---

## 1. Project Overview

FinOpsFlow is a cloud cost intelligence and analytics project designed to standardize cloud billing data from AWS, Azure and GCP using the FinOps Open Cost and Usage Specification (FOCUS).

The objective is to build a unified cloud cost analytics pipeline that supports cost comparison, resource classification, cost aggregation and unit economics.

### Technology Stack

- Python
- DuckDB
- dbt
- SQL
- Parquet
- Git and GitHub

---

## 2. Week 1 — Data Ingestion and Database Setup

### Completed Work

- Ingested synthetic cloud billing data covering AWS, Azure and GCP.
- Inspected the source dataset and its schema.
- Stored and queried billing data using DuckDB.
- Worked with Parquet files for processed data.
- Established the local project structure and database environment.

### Dataset Overview

| Metric | Result |
|---|---:|
| Total records | 54,750 |
| Columns | 40 |
| Cloud providers | 3 |
| Accounts | 10 |
| Projects | 15 |
| Services | 7 |
| Date range | Jan–Dec 2023 |
| Currency | USD |

---

## 3. Week 2 — Data Quality and FOCUS Mapping

### 3.1 Data Quality Audit

Completed an audit of the source billing dataset.

Key findings:

- 54,750 records inspected.
- No duplicate rows identified.
- No SQL NULL values identified in the 40 source columns.
- Full calendar-year coverage for 2023.
- AWS, Azure and GCP records verified.
- Cost and usage fields inspected.
- Provider, account, project and resource combinations audited.

The relationship between net cost and list cost was also checked.

`net_cost = list_cost - discount_amount`

All 54,750 records matched within a tolerance of $0.01.

### 3.2 FOCUS Mapping Review

Reviewed source fields against the FOCUS 1.2 mapping documentation.

**Approved mappings:**

- BillingAccountId
- BillingCurrency
- Provider
- ServiceName
- ListCost

Additional conditional mappings include ResourceType, RegionId, ConsumedQuantity, ConsumedUnit and Tags.

**Pending mappings:**

13 fields remain pending approval or semantic verification, including:

- BilledCost
- ContractedCost
- EffectiveCost
- ChargeCategory
- ChargeClass
- ChargeDescription
- ChargePeriodStart and ChargePeriodEnd
- BillingPeriodStart and BillingPeriodEnd
- PricingQuantity and PricingUnit
- ServiceCategory

Three additional fields are unavailable in the source dataset:

- BillingAccountName
- InvoiceIssuer
- Publisher

**Important limitation:** The current output is a partial FOCUS projection, not a fully FOCUS-compliant implementation. Cost semantics and several derived fields require additional evidence and team approval.

---

## 4. Resource Classification Normalization

Implemented a resource classification normalization module.

### Implemented candidate mappings

| Provider | Source Resource | Candidate Classification |
|---|---|---|
| AWS | VM + Compute | Amazon EC2 |
| Azure | VM + Compute | Azure Virtual Machines |

### Audit Results

| Metric | Result |
|---|---:|
| Input records | 54,750 |
| Synthetic candidate mappings | 579 |
| Unmapped records | 54,171 |
| Output columns | 44 |

The implementation preserves original source fields and adds normalization information and candidate status.

**Limitation:** These classifications are synthetic candidates. Provider-native resource identifiers, instance types and VM sizes were not available to verify actual resource identities. GCP VM classification remains unmapped.

---

## 5. dbt Transformation Pipeline

Created and executed dbt models using DuckDB.

### Models

1. `stg_cloud_billing`
2. `mart_account_cost`
3. `mart_daily_cost`
4. `mart_service_cost`

### Validation Results

| Validation | Result |
|---|---:|
| dbt models executed | 4/4 passed |
| dbt data tests | 16/16 passed |
| Warnings | 0 |
| Errors | 0 |

The models provide transformed billing data for account-level, daily and service-level cost analysis.

The current data tests primarily validate non-null fields; additional uniqueness and financial reconciliation tests remain potential improvements.

---

## 6. Performance Benchmark

A separate DuckDB benchmark was implemented to evaluate aggregation performance on 10 million synthetic billing records.

### Benchmark Configuration

- Database: DuckDB
- Target records: 10,000,000
- Measured runs: 5
- Aggregation: Monthly cost by cloud provider and service
- Cost column: `amortized_cost`

### Results

| Metric | Result |
|---|---:|
| Records processed | 10,000,000 |
| Result groups | 252 |
| Fastest run | 0.0957 seconds |
| Average runtime | 0.1041 seconds |
| Median runtime | 0.1010 seconds |

The benchmark database was independently reopened and verified to contain 10 million records.

**Limitations:**

- This benchmark uses DuckDB, not ClickHouse.
- Source rows are repeated to generate the 10-million-row dataset.
- `amortized_cost` is used as a benchmark cost field, but its equivalence to FOCUS EffectiveCost has not been established.
- Results are machine-specific and do not establish production-scale performance.

The original ClickHouse performance requirement therefore remains unverified.

---

## 7. Automated Testing

Executed Python tests using the project source path.

**Result: 47 tests passed.**

Python compilation checks also passed for the newly created benchmark script.

The existing normalization tests cover candidate mappings, preservation of source data, mapping validation and expected record counts.

---

## 8. Dashboard Review

Reviewed the available Cloud Cost Intelligence Dashboard exports and documented dashboard improvement recommendations.

The dashboard review covered:

- Total Net Cost KPI
- Total Accounts KPI
- Cloud Providers KPI
- Cloud Provider Cost Analysis
- Account-wise Cost Analysis
- Daily Cloud Cost Trend
- Monthly Cloud Cost Trend
- Cloud Billing Records

The dashboard review recommendations include:

- Chronological sorting of monthly trends.
- Highlighting top-spending accounts.
- Adding service-level cost analysis.
- Adding average daily cost and highest-cost month/provider KPIs.
- Providing date, provider and account filters.

The dashboard review and recommendations are documented separately.

**Scope limitation:** The review documentation records recommendations; it does not establish that every recommended enhancement has been implemented or tested.

---

## 9. Git and Project Collaboration

- Maintained a personal development branch named `naseema`.
- Worked with the team repository and personal GitHub repository.
- Merged the Week 2 work through PR #12.
- Merged the resource normalization tests and implementation through PR #14.
- Synchronized the local development branch with the team main branch.

PR #14 added resource normalization implementation and automated tests.

---

## 10. Current Project Status

| Work Area | Status |
|---|---|
| Week 1 ingestion and database setup | Completed |
| Dataset quality audit | Completed |
| FOCUS mapping and gap analysis | Completed as partial mapping review |
| Resource classification normalization | Implemented and tested |
| dbt models | Completed and executed |
| dbt data tests | Passed |
| 10-million-row DuckDB benchmark | Completed |
| ClickHouse benchmark | Pending |
| Dashboard review | Reviewed and documented |
| Consolidated Mid-Project Review | Prepared for review |

---

## 11. Known Limitations and Risks

1. Full FOCUS compliance has not been established.
2. The project plan originally refers to FOCUS 1.0, while the current mapping review documentation refers to FOCUS 1.2. The target version needs team confirmation.
3. BilledCost, ContractedCost and EffectiveCost require semantic validation.
4. Synthetic resource classifications are not verified provider-native identities.
5. The 10-million-row benchmark is performed using DuckDB rather than ClickHouse.
6. Additional dbt uniqueness and financial reconciliation tests may be required.
7. Dashboard enhancement recommendations need implementation verification.

These limitations are documented rather than treated as completed functionality.

---

## 12. Conclusion

The first two weeks established the foundation of FinOpsFlow through cloud billing data ingestion, dataset auditing, FOCUS mapping analysis, resource classification normalization, dbt transformations, automated testing and performance benchmarking.

The project currently supports local cloud billing analytics across AWS, Azure and GCP using DuckDB.

The Mid-Project Review consolidates the completed implementation, test evidence, benchmark results and remaining technical limitations.

The next development phase will focus on integrating application usage data and calculating cloud cost per user, followed by dashboard integration and anomaly detection.

**End of Mid-Project Review.**