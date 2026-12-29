# DAU Integration and Unit Economics Specification

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2026-12-29
**Week:** Week 3 — DAU Integration and Unit Economics
**Document status:** **Provisional specification — DAU source and schema are NOT confirmed; no DAU dataset exists in the repository yet; no implementation performed**
**Cost basis:** Approved FOCUS mapping `ListCost` ← `list_cost` (only)

---

## 1. Objective and scope

This document specifies the proposed integration of Daily Active User (DAU) data with the
FinOpsFlow billing data and the resulting unit-economics measure — **cost per active user**.

**In scope**

- Existing billing schema and the 10 confirmed FOCUS 1.2 mappings.
- A **provisional** DAU table schema (column names, data types, descriptions).
- Possible join keys between billing and DAU data.
- Expected aggregation grain: daily, account-wise and project-wise.
- Proposed cost-per-active-user formula.
- Handling of missing values, absent records and zero DAU.
- Date, timezone, identifier and aggregation mismatch risks.
- Validation required before implementation.

**Out of scope**

- Implementing DAU ingestion, joins, SQL models, dashboards or code.
- Approving any of the 13 pending FOCUS mappings.
- Modifying billing data, production code, tests or completed Week 2 documents.
- Claiming FOCUS 1.2 compliance.

### Source documents and data inspected

| Source | Location | Used for |
|---|---|---|
| Billing schema | `database/schema.sql`, `src/ingestion.py` | Billing columns and types |
| Source dataset (read-only) | `data/raw/cloud_budget_2023_dataset.csv` | Date, key and cost evidence |
| FOCUS mapping registry | `src/fineopsflow/mappings.py` | Confirmed and pending mappings |
| FOCUS documentation | `docs/focus_mapping_review.md`, `docs/focus_pending_mapping_review.md`, `docs/focus_validation_report.md`, `docs/focus_gap_analysis_report.md` | Mapping status and limitations |
| Existing aggregation design | `sql/aggregation_models.sql`, `src/analysis.py`, `src/daily_analysis.py`, `src/customer_analysis.py`, `src/app.py` | Existing aggregation patterns |
| Week 2 audits | `reports/week2_data_audit_report.md`, `reports/account_project_audit.md`, `reports/resource_classification_normalization_audit.md` | Key reuse, tag and dimension findings |
| Project context | `docs/mid_project_review.md` | Planned unit-economics work |

**DAU availability finding (verified):** no DAU dataset, DAU table, user table or file with
`dau` / `active_user` in its name exists in the repository or local project folders. The
Week 2 profiling report also records that no premium-user count or API-call volume field exists.
All DAU columns, identifiers and join keys in this document are therefore **provisional**.

---

## 2. Existing billing schema and confirmed FOCUS mappings

### 2.1 Billing table `cloud_billing` — relevant columns

From `database/schema.sql` (40 columns) and the source CSV (verified, 54,750 rows):

| Column | DuckDB type | Observed values / profile |
|---|---|---|
| `date` | DATE (CSV `YYYY-MM-DD`) | 2023-01-01 → 2023-12-31; 365 distinct dates; 150 rows every day; no gaps |
| `year`, `month`, `day` | INTEGER | Calendar helpers derived from `date` |
| `cloud_provider` | VARCHAR | AWS 18,250 · Azure 18,122 · GCP 18,378 |
| `account_id` | VARCHAR | 10 distinct codes (`acct-001`…`acct-010`); reused across all 3 providers |
| `project_id` | VARCHAR | 15 distinct codes (`project-001`…`project-015`); reused across all 10 accounts and all 3 providers |
| `service` | VARCHAR | 7 values: Analytics, Compute, Container, Database, Networking, Serverless, Storage |
| `resource_type` | VARCHAR | 9 values: BlockStorage, DataWarehouse, KubernetesCluster, LambdaFunction, LoadBalancer, NoSQL, ObjectStorage, RDS, VM |
| `usage_quantity`, `usage_unit` | DOUBLE, VARCHAR | Material consumption; 7 raw unit strings |
| `list_cost` | DOUBLE | Sum 526,500.2138; min 0.2033; max 42.6898 |
| `discount_amount` | DOUBLE | Sum 118,520.2229 |
| `net_cost` | DOUBLE | Sum 407,979.9963; equals `list_cost − discount_amount` within $0.0001 for every row |
| `amortized_cost` | DOUBLE | Sum 354,375.5043; method undocumented; not an approved FOCUS mapping |
| `currency` | VARCHAR | `USD` in all 54,750 rows |
| `tags` | VARCHAR | Semicolon `key=value` string; already mapped to FOCUS `Tags` |

Other columns (environment, business_unit, department, cost_center, region, budget/forecast,
coverage, variance, anomaly, on-demand/savings fields) are billing/analytics attributes and
contain **no user counts**. The `daily_account_summary` (24,446 × 15) and
`monthly_account_summary` (360 × 15) tables referenced by `src/ingestion.py` are aggregated
cost summaries, **not DAU data**; their CSV files are not present in this local checkout.

#### Raw billing data vs daily account summary (important for join design)

| Table | Data level | Contains `project_id`? | Role in DAU integration |
|---|---|---|---|
| `cloud_billing` — **raw billing dataset** (54,750 rows × 40 columns) | Raw row-level billing: one row per `(date, account_id, project_id)` (verified) | **Yes** | **Required for the proposed project-level DAU join** `(date, cloud_provider, account_id, project_id)` |
| `daily_account_summary` (24,446 rows × 15 columns) | **Aggregated account-level cost summary** | **No** | Cannot support project-level matching; may be suitable only for account-level (or coarser) analysis after its schema is confirmed |

- `cloud_billing` is the **raw billing dataset** and contains `project_id`. The proposed
  project-level DAU join must use **raw `cloud_billing`**.
- `daily_account_summary` is an **aggregated account-level cost summary** and does **not**
  contain `project_id`; it cannot support project-level matching of DAU records.
- The summary tables may be suitable for account-level or coarser DAU analysis (e.g. when the
  DAU source is only account-level, provider-level or global, and no project-level result is
  required) — see the fallback keys in §4.
- `monthly_account_summary` is likewise an aggregated cost summary, not DAU data.

### 2.2 Confirmed FOCUS mappings (10 — unchanged)

| # | FOCUS 1.2 field | Source column | FOCUS level |
|---:|---|---|---|
| 1 | `BillingAccountId` | `account_id` | Mandatory |
| 2 | `BillingCurrency` | `currency` | Mandatory |
| 3 | `Provider` | `cloud_provider` | Mandatory |
| 4 | `ServiceName` | `service` | Mandatory |
| 5 | `ListCost` | `list_cost` | Mandatory |
| 6 | `ResourceType` | `resource_type` | Conditional |
| 7 | `RegionId` | `region` | Conditional |
| 8 | `ConsumedQuantity` | `usage_quantity` | Conditional |
| 9 | `ConsumedUnit` | `usage_unit` | Conditional |
| 10 | `Tags` | `tags` | Conditional |

**Pending (13, all still Pending/not approved):** `BilledCost`, `ContractedCost`,
`EffectiveCost`, `ChargeCategory`, `ChargeClass`, `ChargeDescription`, `ChargePeriodStart`,
`ChargePeriodEnd`, `BillingPeriodStart`, `BillingPeriodEnd`, `PricingQuantity`, `PricingUnit`,
`ServiceCategory`.
**Unavailable (3):** `BillingAccountName`, `InvoiceIssuer`, `Publisher`.

**Cost-basis consequence:** the only FOCUS-approved cost metric is **`ListCost` ←
`list_cost`**. The FOCUS projection is a partial projection and not compliant.

### 2.3 Billing grain (verified)

- One row per `(date, account_id, project_id)`: 365 × 10 × 15 = 54,750 rows, all unique
  (verified: 54,750 distinct three-column keys; maximum 1 row per key).
- Adding `cloud_provider` keeps the key unique (verified: 54,750 distinct four-column keys,
  maximum 1 row per key).
- Each date contains all 10 accounts and all 15 projects: **10 accounts × 15 projects =
  150 rows/day**, not 10 × 3 providers × 15 projects. Each row carries exactly one
  `cloud_provider`; the 3 providers are distributed across the 150 daily rows, so the full
  provider dimension is *not* a per-day multiplier.
- The 30 account-provider pairs (`10 accounts × 3 providers`) and 45 project-provider pairs
  (`15 projects × 3 providers`) are dataset-wide counts, not per-day counts. On a given date,
  an account may have only 2 of the 3 providers (observed: 30 of 3,650 date-account pairs) and
  the number of distinct `(account_id, cloud_provider)` pairs per day is 29 or 30.
- No full-row duplicates, no duplicates on `(date, cloud_provider, account_id, project_id)`,
  0 NULL/empty strings in the CSV check; `currency` is USD everywhere.
- Neither `account_id` nor `project_id` is unique on its own: 10 `account_id` values are reused
  across 3 providers (30 account-provider pairs), and 15 `project_id` values are reused across
  10 accounts and 3 providers (150 project-account pairs; 45 project-provider pairs).

---

## 3. Proposed DAU table schema (PROVISIONAL)

> **Status:** No DAU source has been supplied. Every column name, type and description below
> is a **proposed placeholder for design discussion**, not an actual source column. The real
> DAU schema, column names, date format and identifiers must be confirmed from the source
> file before implementation.

### 3.1 Proposed daily aggregate DAU table — `dau_daily` (provisional)

Applies when the DAU source is already aggregated to one row per day and scope.

| Proposed column | Proposed type | Description | Provisional? |
|---|---|---|---|
| `date` | DATE | Proposed date column for daily aggregated DAU records: the calendar day the active-user count refers to; must align with billing `date` | Yes — source name/format to confirm |
| `cloud_provider` | VARCHAR | Provider scope (`AWS`/`Azure`/`GCP`) if the DAU source is provider-specific; nullable/optional if the source is not provider-scoped | Yes — may not exist in source |
| `account_id` | VARCHAR | Account identifier matching billing `account_id`; optional if DAU is project- or global-only | Yes — may not exist in source |
| `project_id` | VARCHAR | Project identifier matching billing `project_id`; optional if DAU is account- or global-only | Yes — may not exist in source |
| `active_users` | BIGINT (or INTEGER) | Count of distinct active users on `date` for the stated scope; non-negative; NULL conveys missing, not zero | Yes — metric name/type to confirm |
| `is_synthetic` | BOOLEAN | Indicates whether the DAU record is synthetic (distinguishes synthetic records from source-derived records) | Yes — actual values/default and interpretation are not assumed or invented; implementation and interpretation remain provisional until the DAU source is confirmed |

**Date column naming (daily aggregate):** use `date` as the proposed date column for daily
aggregated DAU records. It is already a calendar-day field; its actual source name and format
still require confirmation.

**`is_synthetic` (provisional):** proposed type `BOOLEAN`. It indicates whether the DAU record
is **synthetic** (as opposed to **source-derived**). No actual values or default are assumed
or invented here; implementation and interpretation remain provisional until the DAU source is
confirmed.

### 3.2 Proposed event-level DAU source alternative (provisional)

This is a **separate alternative** to the daily aggregate table in §3.1, used only when the
actual source contains user-level activity records rather than pre-aggregated daily counts.

| Proposed column | Proposed type | Description | Provisional? |
|---|---|---|---|
| `activity_timestamp` | TIMESTAMP (or source timestamp type) | Source timestamp of a user activity event — use `activity_timestamp` or an equivalent source timestamp; this is **not** `date` | Yes — actual name/format/type to confirm |
| `user_id` | VARCHAR (or source user key) | Distinct user identifier used for `COUNT(DISTINCT user_id)` | Yes — actual name/type to confirm |
| `cloud_provider` | VARCHAR | Optional provider scope if present in the source | Yes — may not exist in source |
| `account_id` | VARCHAR | Optional account scope if present in the source | Yes — may not exist in source |
| `project_id` | VARCHAR | Optional project scope if present in the source | Yes — may not exist in source |
| `is_synthetic` | BOOLEAN | Indicates whether the DAU record is synthetic (distinguishes synthetic from source-derived records); values/default are not assumed or invented and remain provisional until the DAU source is confirmed | Yes |

**Deriving `date` for event-level records:** event-level records do not provide `date`
directly. Derive `date` (DATE) from `activity_timestamp` only **after the source timezone and
the calendar-day boundary are confirmed**, so that the derived day can align with billing
`date`. Daily DAU is then `COUNT(DISTINCT user_id)` grouped by the derived `date` and the
required scope.

**Daily aggregate vs event-level alternative:** §3.1 is the pre-aggregated daily schema (one
row per date/scope with `active_users`); §3.2 is the event-level alternative (one row per user
activity with `activity_timestamp` and `user_id`). They are alternatives, not columns to be
combined in one table, and both are provisional.

### 3.3 Proposed active-user definition (provisional — not confirmed)

> **Provisional definition (not confirmed):** "An active user is a unique user who performs at least one meaningful project activity during a calendar day."

- This definition is **provisional** and is **not confirmed**; it remains subject to
  confirmation of the actual DAU source and its activity criteria.
- **Meaningful activity** must be clarified against the actual DAU source and its data
  dictionary (which event/action counts, which project scope, and user/session identity rules).
- Keep this definition provisional until the DAU source definition has been reviewed and
  approved. It must not be used in any implementation as an approved definition.

**Explicitly not assumed:** that a DAU file has a `cloud_provider` column; that it uses the
billing `account_id`/`project_id` codes; that it is daily; that it is pre-aggregated; that
`is_synthetic` has any particular values or default; or that any date column is already a
calendar day in the billing timezone.

---

## 4. Possible join keys between billing and DAU data

**Primary candidate (provisional, project-level):**

```
(date, cloud_provider, account_id, project_id)
```

This matches the verified billing row-level unique key: `(date, account_id, project_id)` is
already unique (54,750 distinct keys), and adding `cloud_provider` is also unique because each
row carries one provider (54,750 distinct four-column keys). It is **not** a full per-day
10 accounts × 3 providers × 15 projects cross product, and it is **a candidate only** — it is
subject to confirmation that the DAU source contains all four fields with matching formats and
values. If implemented later, DAU must be unique on this key (one row per key) to prevent
fan-out of billing costs.

**Source table for this join:** the proposed project-level join must use **raw
`cloud_billing`**, because `cloud_billing` is the raw billing dataset and contains
`project_id`. `daily_account_summary` is an aggregated account-level cost summary and does
**not** contain `project_id`, so it cannot support project-level matching. Account-level
summaries may be suitable only when the DAU source is account-level or coarser (provider- or
global-level) and a project-level result is not required — that is, for the fallback keys
`(date, cloud_provider, account_id)`, `(date, account_id)` or `date` below, after confirming
the summary's schema and grain.

**Fallback key candidates (only if the DAU schema lacks some fields):**

| If DAU source contains… | Candidate key | Condition / risk |
|---|---|---|
| date + provider + account | `(date, cloud_provider, account_id)` | Not unique in raw billing (10,920 distinct keys across 54,750 rows; 1–12 rows/key) — aggregate `SUM(list_cost)` by these columns first |
| date + account (no provider) | `(date, account_id)` | Not unique in raw billing (15 rows per date-account). Aggregate `SUM(list_cost)` across all project and provider rows for that account-date first; an account may have only 2 providers on a given date (all 3 over the full year). Provider-agnostic aggregation must be an intentional definition |
| date + project + account (+ provider) | `(date, account_id, project_id)` (+ `cloud_provider`) | Unique in raw billing for the three-key form (54,750 keys; 1 row/key). `project_id` alone is not unique: 15 project IDs are reused across 10 accounts and 3 providers (150 project-account pairs; 45 project-provider pairs, dataset-wide) |
| date only (global) | `date` | Not unique in raw billing (150 rows/day) — aggregate `SUM(list_cost)` by date first; only valid if DAU is a global count with no account/project scope |

**Never join on `project_id` alone or `account_id` alone** without aggregation and explicit
documentation, because both identifiers are reused across providers/accounts in the billing data.

**Required date match:** DAU date must be normalised to the same calendar day as billing
`date` (UTC/date-boundary convention must be documented; billing has no timezone column).

---

## 5. Expected aggregation grain

Billing is additive (sum of `list_cost`). DAU counts are **not additive across days** — daily
active users cannot be summed to obtain a monthly figure; use average DAU or a separately
supplied monthly active-user (MAU) measure. This distinction must be agreed before any
monthly formula is implemented.

**DAU is also not additive across projects, accounts or providers.** If the same user is active
in more than one project, account or provider on the same day, adding the DAU counts of those
scopes overstates active users. The following provisional rules apply:

1. **Project-level DAU** must count **distinct users within each project** — for example
   `COUNT(DISTINCT user_id)` grouped by `(date, cloud_provider, account_id, project_id)`.
2. **Account-level and provider-level DAU** must be **recalculated from user-level records**
   using `COUNT(DISTINCT user_id)` at the required scope (when user-level records are
   available); they must not be derived by adding project-level DAU.
3. **Do not calculate broader-scope DAU by simply summing project-level, account-level or
   provider-level DAU** unless the source explicitly confirms there is **no user overlap**
   between the summed scopes.
4. **If the source provides only pre-aggregated DAU counts**, confirm its aggregation and
   deduplication rules before attempting to calculate broader-scope DAU.

| Grain | Billing aggregation | DAU aggregation | Notes |
|---|---|---|---|
| **Daily × project** | `SUM(list_cost)` grouped by `(date, cloud_provider, account_id, project_id)` | Direct `active_users` for the same key | Matches billing row grain; requires all four DAU identifiers; DAU must be distinct users within the project |
| **Daily × account** | `SUM(list_cost)` grouped by `(date, cloud_provider, account_id)`, or by `(date, account_id)` if provider-agnostic | DAU for the same key | Provider-agnostic option requires explicit approval; account DAU must be distinct users at account scope — not the sum of project DAU unless non-overlap is confirmed |
| **Daily × provider** | `SUM(list_cost)` grouped by `(date, cloud_provider)` | DAU per provider per day | Only if DAU has provider; provider DAU must be distinct users at provider scope — not summed from account/project DAU unless non-overlap is confirmed |
| **Daily (global)** | `SUM(list_cost)` by `date` | DAU for the date | Only if DAU is global; global DAU must be distinct users across all scopes, not a sum of scoped DAU unless non-overlap is confirmed |
| **Monthly × project / account** | `SUM(list_cost)` grouped by month (using `date` truncated to month) and identifiers | Monthly active users (MAU) or average of daily DAU within the month — **not sum of DAU** | Requires an explicit denominator definition; the same cross-scope non-overlap rule applies |

Billing supports daily, account-wise and project-wise aggregation because `date`,
`cloud_provider`, `account_id` and `project_id` are present. The raw row-level key
`(date, account_id, project_id)` — and its four-column form including `cloud_provider` — is
unique; coarser grains are produced by `SUM(list_cost)` (for example `date` alone has 150 rows
per day; `(date, cloud_provider, account_id)` has 1–12 rows per key). DAU grain support cannot
be confirmed until the DAU source is supplied.

---

## 6. Proposed cost-per-active-user formula

**Provisional cost measure:** **`ListCost`** = `list_cost` (the only approved FOCUS cost mapping).
No pending FOCUS cost field (`BilledCost`, `ContractedCost`, `EffectiveCost`) is used.

### 6.1 Daily formula (at any supported grain)

```
CostPerActiveUser(t, g) = SUM(list_cost for billing rows on day t and grain g)
                          ────────────────────────────────────────────────────
                          DAU(t, g)
```

where `g` is the chosen grain — e.g. `(cloud_provider, account_id, project_id)`,
`(cloud_provider, account_id)`, `cloud_provider`, or global — and the DAU table provides a
matching `DAU(t, g)` for the same date and scope. The DAU denominator uses the **proposed
active-user definition in §3.3**, which remains unconfirmed until reviewed against the DAU
source and its data dictionary.

**Definitions**

- Numerator = sum of approved `ListCost` (`list_cost`) over the billing rows matching day `t`
  and grain `g`. Billing `list_cost` is additive.
- Denominator = active-user count from the validated DAU source for the same day `t` and
  grain `g`.
- Result is **USD per active user** and is defined **only when `DAU(t, g) > 0`**.

### 6.2 Monthly formula (only after denominator definition is approved)

```
MonthlyCostPerActiveUser(month, g) =
    SUM(list_cost for the month and grain g) / ActiveUserMeasure(month, g)
```

`ActiveUserMeasure` must be explicitly defined as either **MAU** (distinct users in the month)
or **average DAU** over the days with data. Summing daily DAU is not a valid monthly measure.

### 6.3 Cost-basis limitation (must be stated wherever the metric is shown)

- `ListCost` is the approved project mapping for the FOCUS `ListCost` field. Its **public
  list-price semantics have not been independently verified** (no provider price list exists).
- `ListCost` is a pre-discount list value, **not** the invoiced/billed amount and **not**
  amortised cost. `BilledCost`, `ContractedCost` and `EffectiveCost` remain Pending/not
  approved, so cost per active user under this specification is a provisional **list-cost**
  measure only.
- **`net_cost` must not be treated as FOCUS `BilledCost`.** It is an unapproved candidate for
  `BilledCost` and `ContractedCost` (both Pending, A1/A2). If a raw-source "net cost" view is
  ever needed, it must use the exact source column name and be labelled non-FOCUS/pending.

---

## 7. Handling of missing DAU values, absent DAU records and zero DAU

| Situation | Meaning | Required handling | Formula outcome |
|---|---|---|---|
| `active_users` is NULL or blank | DAU value unknown/incomplete | Flag as `dau_value_missing`; do not impute or treat as zero; report coverage gap | **Not computed (NULL / N/A)** |
| No DAU record exists for a billing `(date, grain)` | DAU not observed for that day/scope | Keep the billing cost (left join from billing to DAU); mark `dau_record_absent`; report unmatched cost and day count | **Not computed (NULL / N/A)** |
| `active_users = 0` | Valid observation of zero active users | Divide is undefined; keep the billing cost visible; flag `zero_active_users` for investigation; never report 0 or infinity | **Undefined / N/A** |
| DAU record exists but no billing rows | Active users with no recorded cost | Report separately as unmatched DAU; confirm whether zero billing is real before treating as 0 cost | — |
| Negative or non-integer `active_users` | Invalid DAU value | Fail validation; quarantine/exclude the row pending source correction | Invalid |
| Duplicate DAU rows for the same join key | Ambiguous denominator | Fail validation; resolve before any join to prevent cost fan-out | Invalid |

General rules:

1. **Missing DAU, absent DAU and zero DAU are three different states.** They must be surfaced
   distinctly in reporting; only `zero` is a valid count of zero users.
2. Never silently convert missing/absent DAU to zero, and never drop billing cost rows just
   because DAU is unavailable; unmatched cost must remain visible.
3. Never compute a ratio with a zero denominator; show the metric as N/A and display the
   numerator (cost) and denominator state separately.
4. For a partial-coverage period, report the percentage of billing cost with validated DAU
   before presenting any aggregate ratio.

---

## 8. Possible date, timezone, identifier and aggregation mismatches

### 8.1 Date and coverage

- Billing covers **2023-01-01 → 2023-12-31** only: 365 days, 150 rows/day, no missing days;
  raw `date` is `YYYY-MM-DD` (DuckDB type DATE).
- DAU date range and format are unknown; DAU may cover a different period, use
  `DD-MM-YYYY`/timestamp text, or lack some days. Any mismatch produces unmatched cost/DAU
  rows and must be measured, not assumed away.

### 8.2 Timezone and day boundary

- Billing `date` carries no timezone or time component; it is treated as a calendar day.
- If DAU is recorded in local time or another timezone, the day boundary can shift by one day
  near midnight. Both sources must use the same documented date convention before joining.

### 8.3 Identifiers

- `account_id` and `project_id` are **reused**: 10 accounts × 3 providers = 30 account-provider
  pairs; 15 projects × 10 accounts = 150 project-account pairs; 15 projects × 3 providers =
  45 project-provider pairs. These are dataset-wide counts (not per-day: each date has 10
  accounts, 15 projects and 150 rows, and 29–30 account-provider pairs). Joining on either
  identifier alone will double-count or mismatch.
- DAU identifiers may use different naming (e.g. internal project names rather than
  `acct-###` / `project-###`) or may omit `cloud_provider` entirely.
- User-level identifiers, if present, are a different grain and must be aggregated to the
  billing grain with `COUNT(DISTINCT user_id)` before joining.

### 8.4 Aggregation

- Billing `list_cost` is additive across rows; DAU is derived from distinct users and is
  **not** additive across days. Do not sum daily DAU into a monthly figure — use average DAU
  or a supplied MAU.
- **Cross-scope overlap:** the same user may be active in multiple projects, accounts or
  providers on the same day. Project-level, account-level and provider-level DAU counts can
  therefore double-count users if added together; do not sum them into a broader scope unless
  the source confirms there is no user overlap (recalculate distinct users from user-level
  records where available).
- A DAU file that is weekly/monthly, or has multiple rows per key, cannot be joined directly
  to daily billing rows without agreeing the aggregation and allocation method.
- A non-unique DAU key causes a many-to-many join and inflates `list_cost`; uniqueness must be
  validated before joining.
- Billing has multiple providers per account and projects under all accounts; account-level or
  provider-agnostic DAU requires an explicit aggregation rule over billing.

---

## 9. Data validation requirements before implementation

No DAU validation has yet been run (no DAU data exists). The following must pass before any
implementation:

### 9.1 DAU source confirmation

1. Locate and supply the DAU source file; document owner and freshness.
2. Confirm actual column names, data types, a data dictionary and 10–20 sample rows.
3. Review the **proposed active-user definition in §3.3** against the DAU source and its data
   dictionary, and confirm the definition of an active user, the metric (DAU / MAU / average
   DAU), what counts as a meaningful project activity, and the counting unit (distinct user,
   session, account, etc.).
4. Confirm the source grain (user-level events vs pre-aggregated daily counts), date range,
   date format, timezone and update frequency.
5. Confirm which identifiers exist (`cloud_provider`, `account_id`, `project_id`) and whether
   their values can be mapped to the billing codes.
6. Confirm whether the same user can be active in multiple projects, accounts or providers on
   the same day, and whether supplied DAU counts are distinct within each scope or intended to
   be summed across scopes.

### 9.2 DAU data-quality tests

| Test | Requirement |
|---|---|
| Required columns present | All columns needed for the agreed join grain exist |
| Data types / date parsing | `date` parses to a valid DATE; `active_users` numeric |
| Date coverage | Compare distinct dates and min/max against billing 2023-01-01 → 2023-12-31; report missing and out-of-range dates |
| Uniqueness | No duplicate rows and no duplicate join keys at the chosen grain |
| Nulls / blanks | Count NULL/blank values in date, keys and `active_users`; no value silently treated as 0 |
| Valid values | `active_users` is non-negative integer; invalid values fail validation |
| Identifier domain | Provider values ⊆ {AWS, Azure, GCP} if present; account/project values match billing domains, or report unmatched codes |
| Metric consistency | Daily counts are internally consistent with any supplied MAU/aggregate definition (no invalid sums) |
| Scope additivity / user overlap | If user-level records exist, test whether the same `user_id` appears in multiple projects, accounts or providers on the same date; record the overlap; confirm each scope's DAU is a distinct-user count |
| Broader-scope derivation | Broader-scope DAU must be recomputed with `COUNT(DISTINCT user_id)` at that scope, or documented proof of zero user overlap must be supplied; a raw sum of pre-aggregated project/account/provider DAU fails validation unless non-overlap is documented |

### 9.3 Billing baseline regression checks (known evidence)

- Row count 54,750; 40 columns; `date` 2023-01-01 → 2023-12-31 (365 days, 150 rows/day).
- 0 SQL NULLs and 0 empty strings in the CSV check (whitespace-only not separately audited).
- 0 full-row duplicates; 0 duplicates on `(date, cloud_provider, account_id, project_id)`.
- `currency` = USD in all rows; `sum(list_cost)` = **526,500.2138**.
- Re-run these checks after any data refresh; do not rely on this document alone.

### 9.4 Join validation

| Check | Requirement |
|---|---|
| Coverage | Report matched vs unmatched billing rows and matched vs unmatched cost; percentage of `list_cost` with validated DAU per day/grain |
| Row-count preservation | A left join from billing to DAU must not change billing row count or `sum(list_cost)` (526,500.2138) |
| Fan-out | No duplicate DAU key at the join grain (otherwise join fails validation) |
| Date alignment | Report days with billing but no DAU, and DAU but no billing |
| Grain consistency | Account/project/provider totals from billing before and after join reconcile |

### 9.5 Formula and edge-case tests

- Missing DAU value → metric is NULL/N/A, no imputation.
- Absent DAU record → billing cost preserved; metric NULL; flag reported.
- Zero DAU → no division; metric N/A; cost and zero-user flag reported separately.
- Monthly aggregation does not sum DAU; use MAU or average DAU as approved.
- Cross-scope DAU non-additivity → do not sum project-, account- or provider-level DAU unless non-overlap is confirmed; recompute with `COUNT(DISTINCT user_id)` at the target scope when user-level records exist, otherwise mark the metric unavailable.
- No divide-by-zero errors; no `NaN`/`Infinity` in any output.

**Implementation gate:** no DAU join, model or dashboard metric is to be built until the DAU
schema, definitions and all validations above are supplied, reviewed and approved.

---

## 10. Provisional conclusion and limitations

### Provisional conclusion

- The billing data supports daily, account-wise and project-wise aggregation and has a clean,
  verified composite grain: `(date, cloud_provider, account_id, project_id)`.
- The proposed project-level join key `(date, cloud_provider, account_id, project_id)` is a
  **candidate only**; the DAU source, schema, date format, identifiers and grain must be
  confirmed before it can be finalised.
- The **only approved cost basis** for unit economics is FOCUS `ListCost` ← `list_cost`.
  The provisional daily formula is `SUM(list_cost) / DAU` at a matching day and grain, with
  zero/missing/absent DAU handled explicitly and never divided.
- DAU counts are **not additive across days or across scopes** (projects, accounts, providers)
  when users overlap; broader-scope DAU requires distinct-user recalculation or confirmed
  non-overlap, not simple summation.
- **Cost per active user cannot be calculated yet** because no DAU dataset or user counts
  exist in the repository or local project data.

### Limitations

1. **No DAU dataset exists** in the repository or on disk; every DAU column, identifier and
   join key in this document is provisional.
2. Billing contains no user identifiers, premium-user counts or API-call volume (verified in
   Week 2 reports); no user metrics can be derived from billing itself.
3. `account_id` (10 values across 3 providers) and `project_id` (15 values across 10 accounts
   and 3 providers) are reused — standalone joins on either are invalid.
4. FOCUS cost coverage is partial: only `ListCost` is approved; `BilledCost`,
   `ContractedCost` and `EffectiveCost` are Pending (13 pending mappings overall), and
   `net_cost`/`amortized_cost` are not approved FOCUS fields.
5. `ListCost` is a pre-discount list price; public list-price semantics are unverified, so
   cost per active user under this spec is a provisional list-cost measure, not billed spend.
6. Billing `date` has no timezone; DAU timezone/day-boundary alignment is unconfirmed.
7. The daily and monthly summary CSVs referenced by the ingestion script are cost summaries,
   not DAU data, and are absent from this local checkout.
8. The dataset is synthetic/unconfirmed in provenance; results are illustrative only.
9. No full FOCUS 1.2 compliance claim is made: 5 of 21 mandatory fields are confirmed, 13
   are Pending and 3 are unavailable.
10. DAU counts may be non-additive across projects, accounts and providers when the same user
    is active in multiple scopes on the same day; broader-scope DAU must be recalculated from
    distinct user IDs or confirmed non-overlapping before summing.

*Prepared 2026-12-29 from `database/schema.sql`, `src/ingestion.py`,
`src/fineopsflow/mappings.py`, the FOCUS review/validation documents, existing aggregation
scripts, the Week 2 audit reports and the read-only raw dataset. DAU source/schema is not yet
available. No billing data, production code, tests, mappings or completed Week 2 documents
were modified to produce this specification.*
