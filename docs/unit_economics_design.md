
# FinOpsFlow — Unit Economics Design

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Naseema Shaik
**Date:** 2027-01-01
**Status:** Design and requirements — pending confirmation of actual DAU source

---

## 1. Purpose

This document defines the proposed unit-economics design for FinOpsFlow.

The objective is to measure cloud spending in relation to Daily Active Users (DAU) at the project level.

The design covers:

- Approved analytical cost basis.
- DAU definition and required data grain.
- Billing and DAU integration requirements.
- Daily and monthly unit-economics calculations.
- Data-quality and validation requirements.
- Proposed dbt architecture.
- Implementation blockers and acceptance criteria.

This is a design document. It does not claim that production DAU integration or a production-ready unit-economics mart has been implemented.

## 2. Current Project Evidence and Limitations

### 2.1 Billing Dataset

The Day 4 Data Quality and FOCUS Review reported:

| Check | Result |
|---|---:|
| Billing records | 54,750 |
| Columns | 40 |
| Date range | 2023-01-01 to 2023-12-31 |
| Calendar days | 365 |
| Records per day | 150 |
| Missing values | 0 |
| Full-row duplicates | 0 |
| Duplicate composite billing keys | 0 |
| Currency | USD |
| Total ListCost | 526,500.2138 |

The reviewed billing key is:

`(date, cloud_provider, account_id, project_id)`

This key was unique across the reviewed billing dataset.

### 2.2 Cost Fields

The approved provisional analytical cost basis is:

`ListCost = list_cost`

Daily project billing cost will use:

`SUM(list_cost)`

Important distinctions:

- `list_cost` is the approved analytical cost basis for this design.
- `net_cost` must not be labelled FOCUS BilledCost without an approved mapping.
- `amortized_cost` must not be labelled FOCUS EffectiveCost without an approved mapping.

Reviewed totals:

| Source column | Total |
|---|---:|
| list_cost | 526,500.2138 |
| net_cost | 407,979.9963 |
| amortized_cost | 354,375.5043 |

The existing FOCUS output is a partial projection, not full FOCUS 1.2 compliance.

### 2.3 Synthetic DAU Test Evidence

The Day 3 synthetic DAU dataset was created for testing because a confirmed production usage dataset was not available.

Reported characteristics:

- 54,750 records.
- Six columns: `date`, `cloud_provider`, `account_id`, `project_id`, `active_users`, `is_synthetic`.
- 365 calendar dates.
- 10 accounts and 15 projects.
- All records marked `is_synthetic = True`.
- No duplicate records at the proposed four-column DAU key.
- No missing values in the supplied synthetic dataset.

Sameera's reported local DuckDB validation found 54,750 matched billing and DAU keys, with no unmatched keys in either direction.

These results demonstrate a successful synthetic test scenario only. They do not confirm that a real application-usage source exists or that production DAU values are available.

The exploratory Day 3 calculation used `net_cost`. It must not be treated as the approved ListCost-based unit-economics calculation.

## 3. Business Definition

### 3.1 Daily Active Users

A Daily Active User is a distinct user who performs at least one meaningful activity within a project during a defined calendar day.

The exact meaningful-activity rule must be approved by the application or data owner.

A user should be counted only once per project per calendar day, even if they perform multiple qualifying activities.

### 3.2 Required Daily Grain

The proposed DAU grain is:

`date + cloud_provider + account_id + project_id`

Candidate key:

`(date, cloud_provider, account_id, project_id)`

This key remains provisional until the actual DAU source, identifier relationships, date semantics and uniqueness have been confirmed.

### 3.3 Identifier Considerations

Account and project identifiers may be reused across providers or account combinations.

Therefore, a project ID alone must not be treated as globally unique.

The full composite key must be retained when validating and joining billing and DAU records.

## 4. Cost and DAU Integration Design

### 4.1 Billing Aggregation

Billing records should first be aggregated to the daily project grain before joining with DAU.

Required aggregation:

- Group by date.
- Group by cloud provider.
- Group by account ID.
- Group by project ID.
- Preserve currency as a separate grouping dimension.
- Calculate `SUM(list_cost)`.
- Retain the billing record count for reconciliation.

Billing aggregation must happen before the DAU join to avoid multiplying billing amounts when multiple billing rows exist for one DAU key.

### 4.2 DAU Aggregation

Two source structures are possible.

**Option A — Daily aggregated DAU**

If the source already provides one daily record per project key, validate its uniqueness and use the supplied active-user count.

**Option B — Event-level activity data**

If the source provides activity events and user identifiers, derive DAU using:

`COUNT(DISTINCT user_id)`

The event timestamp must first be converted according to an approved timezone and calendar-day rule.

These are alternative source paths. The actual source structure must determine which path is implemented.

### 4.3 Join Strategy

After independently aggregating billing and DAU, use a LEFT JOIN from billing to DAU.

Candidate join conditions:

- Billing date = DAU date.
- Billing cloud provider = DAU cloud provider.
- Billing account ID = DAU account ID.
- Billing project ID = DAU project ID.

The LEFT JOIN ensures that billing records remain visible even when DAU is missing.

The integration output should preserve:

- Date and project identifiers.
- Currency.
- Total ListCost.
- Active-user count when available.
- Synthetic-data indicator when supplied.
- DAU record presence.
- Missing DAU value status.
- Zero-active-user status.

Missing DAU values must not silently be replaced with zero.

## 5. Unit-Economics Calculations

### 5.1 Daily Cost per Active User

The proposed daily calculation is:

`Daily Cost per Active User = Daily Project ListCost / Daily Active Users`

Where:

- Daily Project ListCost = `SUM(list_cost)` for the project and date.
- Daily Active Users = approved DAU for the same project and date.

The metric is calculated only when the DAU record exists and the active-user count is greater than zero.

### 5.2 Missing and Zero DAU Handling

The following cases must remain distinct:

| DAU condition | Metric result | Required treatment |
|---|---|---|
| DAU greater than zero | Calculated | Divide ListCost by DAU |
| DAU equals zero | NULL / N/A | Preserve cost and flag zero users |
| DAU value is NULL | NULL | Preserve cost and flag missing value |
| DAU record absent | NULL | Preserve cost and flag absent record |

A missing DAU record must never automatically be interpreted as zero active users.

Division by zero, infinity and invalid numeric results must be prevented.

### 5.3 Monthly Unit Economics

Daily active-user counts must not be summed and labelled as monthly active users.

Possible monthly definitions:

**Monthly cost per unique active user**

`Monthly ListCost / Monthly Unique Active Users`

This requires user-level identity data to calculate distinct users across the month.

**Monthly cost per average daily active user**

`Monthly ListCost / Average Daily Active Users`

The average must follow an approved calendar-day coverage rule.

If daily DAU values are summed over a period, the resulting metric is cost per active-user-day, not cost per unique active user.

The monthly denominator must be agreed before implementation.

## 6. Currency Handling

Currency must be preserved during billing aggregation.

The current reviewed dataset contains USD records only. However, future datasets may contain multiple currencies.

Requirements:

- Group billing amounts by currency.
- Do not add amounts from different currencies directly.
- Do not calculate a combined cost metric across currencies without an approved conversion method.
- Validate currency consistency for each billing-to-DAU join key.
- Avoid multiplying DAU counts when a project has multiple currency rows.

Any future currency conversion must document its exchange-rate source, date and conversion policy.

Before joining billing and DAU, validate that each (date, cloud_provider, account_id, project_id) key has only one billing currency. If multiple currencies exist for the same key, retain separate currency-specific cost rows and do not aggregate or sum the repeated DAU values across currencies. Any broader currency-level unit-economics calculation requires an approved currency conversion policy.

## 7. Proposed dbt Architecture

The following structure is proposed for future implementation.

```text
Raw Billing Source
       |
       v
stg_cloud_billing
       |
       v
int_billing_daily_project
       |
       |-------------------|
                           |
                           v
                   int_billing_dau_daily_project
                           ^
                           |
                   int_dau_daily_project
                           ^
                           |
                     DAU Source
                           |
                           v
                     stg_dau_daily
                           |
                           v
           mart_cost_per_active_user
```

### 7.1 Existing Billing Staging

`stg_cloud_billing`

The existing billing staging model should be reused.

It should not be changed as part of this design without a separate review.

### 7.2 Proposed DAU Staging

`stg_dau_daily`

This model is proposed only if an approved daily aggregated DAU source becomes available.

If the actual source is event-level, the staging and aggregation design must be adjusted accordingly.

Synthetic data must not be used as a replacement for an approved production source.

### 7.3 Proposed Intermediate Models

**`int_billing_daily_project`**

Responsibilities:

- Aggregate billing to the daily project grain.
- Sum the approved `list_cost` field.
- Preserve currency.
- Retain billing record counts.

**`int_dau_daily_project`**

Responsibilities:

- Standardize the approved DAU source.
- Apply the approved active-user definition.
- Validate the proposed project-level grain.
- Preserve source provenance.

**`int_billing_dau_daily_project`**

Responsibilities:

- Join aggregated billing with DAU.
- Preserve all billing rows.
- Retain missing, absent and zero-user conditions.
- Provide validated inputs for the future unit-economics mart.

### 7.4 Proposed Final Mart

`mart_cost_per_active_user`

This mart should be implemented only after the actual DAU source, definitions and cost basis have been approved.

It should contain daily project-level ListCost, DAU, calculated cost per active user and appropriate quality-status flags.

The model must not claim production readiness based only on synthetic validation.

## 8. Data-Quality and Testing Requirements

### 8.1 Billing Checks

- Billing composite key uniqueness.
- Required billing identifiers are not NULL.
- `list_cost` is numeric and valid for aggregation.
- Currency is present and valid.
- Billing aggregation preserves the source ListCost total.
- No unintended row multiplication after aggregation.

### 8.2 DAU Checks

- DAU source and provenance are documented.
- Active-user definition is approved.
- Required identifiers are present.
- Candidate DAU key is unique.
- Active-user counts are non-negative integers.
- Date and timezone semantics are confirmed.
- Synthetic and real records are clearly distinguished.

A NULL DAU value may represent a missing observation and must not be rejected automatically where that state is valid.

### 8.3 Integration Checks

- Join-key data types and formats match.
- Provider, account and project identifiers map correctly.
- Duplicate DAU keys fail validation rather than being silently deduplicated.
- Unmatched billing records remain visible.
- Billing ListCost is preserved before and after the join.
- Missing DAU, absent DAU and zero DAU are distinguishable.
- Currency is preserved.
- No division-by-zero or invalid numeric output occurs.

### 8.4 Suggested Singular dbt Tests

The following tests are proposed:

- `assert_cloud_billing_project_key_unique.sql`
- `assert_dau_project_key_unique.sql`
- `assert_billing_dau_join_preserves_cost.sql`
- `assert_cost_per_active_user_safe.sql`

These are proposed test names, not claims that the tests have already been implemented.

## 9. Implementation Blockers and Risks

The following items must be resolved before production implementation:

1. Actual DAU source has not been confirmed.
2. The application owner's meaningful-activity definition is pending.
3. The actual DAU schema and source grain are unknown.
4. Timezone and calendar-day rules are not approved.
5. Cross-project and cross-account user overlap is unknown.
6. Monthly unique-user calculation requires user-level identity data.
7. FOCUS mapping remains partial; full FOCUS 1.2 compliance must not be claimed.
8. Data provenance and licensing require confirmation.
9. dbt execution dependencies and local environment must be verified before implementation.
10. Synthetic DAU evidence must remain separate from production evidence.

## 10. Implementation Acceptance Criteria

The unit-economics integration should be considered ready for review only when all the following conditions are met:

- [ ] Actual DAU source owner and source location confirmed.
- [ ] Source schema and data types documented.
- [ ] Active-user definition approved.
- [ ] Daily grain and timezone rules approved.
- [ ] Composite identifiers validated.
- [ ] DAU uniqueness checks pass.
- [ ] Billing aggregation reconciliation passes.
- [ ] Billing-to-DAU join coverage is documented.
- [ ] Missing, absent and zero DAU cases are tested.
- [ ] Currency handling is validated.
- [ ] Daily metric calculation is validated against approved cost basis.
- [ ] Monthly denominator is formally defined.
- [ ] dbt tests pass in the documented environment.
- [ ] Actual execution evidence is recorded.
- [ ] Limitations and data provenance are documented.

Passing synthetic tests alone does not satisfy production acceptance criteria.

## 11. Dashboard Requirements

The future dashboard should present unit-economics information only when the relevant data and metric definitions have been approved.

Suggested indicators:

- Daily ListCost.
- Daily Active Users.
- Daily Cost per Active User.
- Project and cloud-provider filters.
- Currency.
- DAU data-quality status.
- Synthetic versus production data indicator.

Missing DAU should be displayed as unavailable rather than zero.

The dashboard must not mix synthetic test results with production metrics without clear labels.

Dashboard scaffolding and actual Superset configuration are separate implementation deliverables.

## 12. Conclusion

FinOpsFlow has a reviewed billing dataset and synthetic DAU test evidence that can support the design of a project-level unit-economics pipeline.

The proposed approach aggregates billing and DAU independently before joining them at the approved daily project grain. It uses `list_cost` as the current analytical cost basis, preserves billing records when DAU is unavailable, and distinguishes missing DAU from zero DAU.

The next implementation phase depends on confirmation of a real DAU source, approval of the active-user definition, and validation of the source identifiers and date semantics.

Until those conditions are met, the unit-economics architecture and final mart remain proposed rather than production-implemented.
