# Week 1 Team Progress Report

**Project:** FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine  
**Group:** 90  
**Batch:** 24  
**Team Lead:** Naseema Shaik  
**Reporting Date:** 12 December 2026

## 1. Team Task Allocation and Progress

| Team Member | Assigned Responsibility | Current Progress |
|---|---|---|
| Naseema Shaik | Team coordination, billing ingestion, SQL validation, cost reconciliation, PR reviews and integration | SQL validation and reconciliation completed; reports and queries committed and pushed. Coordinating remaining Phase 1 activities. |
| Dharaniya S | Dataset profiling and data quality analysis | Completed and merged into main |
| Sushma Telagamsetty | FOCUS column mapping and missing fields analysis | Completed and merged into main |
| Shaik Sameera Begum | DuckDB database setup, schema and CSV loading | In progress |

*Note: Shahina Kathun S has left the project team. Her previously assigned SQL validation and reconciliation responsibilities were taken over and completed by the team lead.*

## 2. Completed Team Deliverables

- Dataset profiling and data quality report.
- FOCUS mapping document and mandatory field gap analysis.
- SQL data validation queries covering dataset quality, cost calculations and summary reconciliation.
- SQL data validation and reconciliation report.
- Initial GitHub project structure and documentation.
- Team coordination, pull request reviews and integration of completed deliverables.

## 3. Key Findings

- Three cloud cost datasets are being used: main, daily summary and monthly summary.
- The main dataset contains 54,750 rows and 40 columns.
- No missing values or duplicate rows were found in the three datasets.
- Cost and budget utilization calculations were validated.
- Main, daily and monthly total net costs reconcile to $407,979.9963.
- FOCUS mapping gaps and unavailable mandatory fields have been documented.
- The dataset contains no positive anomaly labels; independent anomaly detection will require further analysis.

## 4. Pending Activities

- Complete DuckDB database creation and CSV loading.
- Review and integrate the DuckDB database deliverables.
- Correct and verify the remaining group-level SQL reconciliation checks.
- Complete Phase 1 integration and review.

## 5. Next Steps

- Follow up on the pending DuckDB setup.
- Verify SQL reconciliation results after correcting the group-level checks.
- Validate the integrated Phase 1 outputs.
- Prepare for the mid-project review.

**Prepared by:** Naseema Shaik  
**Role:** Team Lead – Group 90