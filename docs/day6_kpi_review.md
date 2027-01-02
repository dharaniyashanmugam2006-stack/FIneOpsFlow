# Day 6 - Dashboard KPI Review

## 1. Objective

Review the proposed FinOps dashboard KPIs against the approved Unit Economics Design and the actual dbt models available in the repository.

The review covers KPI definitions, source models, required fields, aggregation considerations, validation, and unresolved business requirements.

## 2. KPI Review

| KPI | Recommended Source | Required Fields | Current Status |
|---|---|---|---|
| Daily List Cost | stg_cloud_billing | date, cloud_provider, currency, list_cost | Field available; existing daily mart does not aggregate it |
| Daily Active Users | stg_dau | date, cloud_provider, account_id, project_id, active_users, is_synthetic | Synthetic data only |
| Daily Cost per Active User | Requires aligned billing and DAU aggregations | list_cost, active_users, currency, is_synthetic | Pending production approval |
| Daily Net Cost | mart_daily_cost | date, cloud_provider, currency, total_net_cost | Available |
| Daily Amortized Cost | mart_daily_cost | date, cloud_provider, currency, total_amortized_cost | Available |
| DAU Data Quality | stg_dau | active_users, is_synthetic | Synthetic validation available |

## 3. Existing dbt Model Review

### 3.1 stg_cloud_billing

The billing staging model is the source for billing records.

The intermediate model confirms that the following fields are available:

- date
- cloud_provider
- account_id
- project_id
- environment
- business_unit
- department
- cost_center
- region
- service
- resource_type
- net_cost
- list_cost
- amortized_cost
- currency

### 3.2 stg_dau

The DAU staging model reads from the dau_daily_synthetic seed.

It casts:

- date to DATE
- cloud_provider to VARCHAR
- account_id to VARCHAR
- project_id to VARCHAR
- active_users to INTEGER
- is_synthetic to BOOLEAN

The current source is synthetic and does not represent actual customer activity.

### 3.3 int_billing_dau

The intermediate model joins stg_cloud_billing with stg_dau using a LEFT JOIN.

Join keys:

- date
- cloud_provider
- account_id
- project_id

The model includes billing fields such as list_cost, net_cost, amortized_cost, and currency, together with active_users and is_synthetic.

The model description confirms that no cost allocation is performed.

Important aggregation consideration:

If multiple billing records match one DAU record, active_users can be repeated in the joined output. Therefore, directly summing active_users from this model could overcount DAU.

The DAU denominator must be aggregated independently or otherwise deduplicated at the approved DAU grain before combining it with billing costs.

### 3.4 mart_daily_cost

The existing daily cost mart groups by:

- date
- cloud_provider
- currency

It currently calculates:

- billing_record_count
- total_net_cost
- total_amortized_cost

It does not currently calculate total_list_cost.

Daily List Cost can be calculated from stg_cloud_billing using SUM(list_cost), grouped by the required reporting dimensions, while preserving currency.

Any change to the existing mart should be separately reviewed and approved.

## 4. KPI Calculation Considerations

### Daily List Cost

Proposed calculation:

SUM(list_cost)

Use billing staging records and aggregate at the required dashboard grain.

Keep currencies separate. Do not combine different currencies without an approved conversion policy.

### Daily Active Users

Use active_users from stg_dau at the approved DAU grain.

Current DAU values are synthetic and must be labelled as test data.

Do not sum repeated DAU values from the billing-to-DAU joined model.

### Daily Cost per Active User

Proposed calculation:

Aggregated Daily List Cost / Valid Daily Active Users

Before implementation:

- Aggregate billing costs and DAU independently.
- Align both datasets to the same date and reporting dimensions.
- Confirm the approved DAU grain.
- Require a valid DAU record and active_users greater than zero.
- Keep missing DAU distinct from zero DAU.
- Obtain production methodology approval.

This KPI must not be presented as an approved production metric.

## 5. Existing Validation and Tests

### DAU validation

assert_dau_data_valid.sql checks:

- active_users is not below 10.
- active_users is not above 100.
- is_synthetic is TRUE.

These checks are specific to the current synthetic dataset.

### Intermediate model uniqueness

assert_int_billing_dau_unique.sql groups the intermediate output by:

- date
- cloud_provider
- account_id
- project_id

It flags combinations with more than one output row.

This checks uniqueness of the intermediate model output. It does not independently establish uniqueness of the original DAU staging source.

### Schema tests

The schema configuration includes NOT NULL tests for the DAU staging columns and the four intermediate join-key columns.

The reviewed schema does not show a NOT NULL test for list_cost in int_billing_dau.

## 6. Data Quality and Reporting Considerations

- Preserve billing records even when DAU data is missing.
- Do not silently replace missing DAU values with zero.
- Clearly distinguish synthetic and production DAU.
- Avoid double-counting active_users after joins.
- Preserve currency during cost aggregation.
- Do not label net_cost as FOCUS BilledCost without an approved mapping.
- Do not label amortized_cost as FOCUS EffectiveCost without an approved mapping.

## 7. Monthly KPI Considerations

Daily DAU values must not be summed to calculate monthly unique active users.

A monthly denominator requires either:

1. User-level identifiers to calculate distinct monthly active users; or
2. An explicitly approved average DAU methodology with a defined coverage rule.

The monthly methodology remains unresolved.

## 8. Dashboard Recommendations

Recommended dashboard components:

- Daily List Cost
- Daily Net Cost
- Daily Amortized Cost
- Daily Active Users, clearly labelled synthetic while applicable
- Daily Cost per Active User, only after approval
- Date filter
- Cloud provider filter
- Account and project filters, where supported by the selected model
- Currency information
- DAU data quality indicator
- Synthetic versus production data indicator

The existing mart_daily_cost can support daily net and amortized cost reporting. Daily List Cost requires an additional aggregation or approved mart update.

## 9. Pending Confirmations

1. What is the actual production DAU source?
2. Who owns and maintains the DAU source?
3. What is the official definition of an active user?
4. Is the proposed composite DAU grain correct?
5. What timezone should be used for daily aggregation?
6. What is the approved monthly DAU methodology?
7. What currency conversion policy applies to multiple currencies?
8. Should total_list_cost be added to mart_daily_cost?
9. What is the approved production cost-per-active-user methodology?

## 10. Conclusion

The current dbt project provides billing staging, synthetic DAU staging, a billing-to-DAU intermediate model, and daily cost aggregation for net and amortized costs.

The list_cost field is available in the billing and intermediate models, but the existing daily cost mart does not yet aggregate it.

Synthetic DAU supports technical testing only.

Production DAU reporting and cost-per-active-user calculations remain pending until actual DAU data, reporting grain, aggregation methodology, and business definitions are approved.

This review documents the current implementation and recommendations. It does not authorize new production KPI calculations.
