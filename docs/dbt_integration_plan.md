# FinOpsFlow — dbt Integration Preparation Plan

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2026-12-30
**Week:** Week 4 — dbt Integration Preparation
**Document status:** **Planning only — no dbt models, SQL, Python, tests, mappings, datasets or existing documentation were modified; actual DAU/application-usage source remains unconfirmed; Day 3 synthetic DAU data is test-only**
**Cost basis:** Approved FOCUS mapping `ListCost` ← `list_cost` only (provisional unit-economics cost basis)

**Legend:** **[EXISTING]** = already present in the repository; **[PROPOSED]** = future work described for planning only and not implemented.

**Synthetic-test label:** Day 3 synthetic DAU data and validation results are test-only, not confirmed actual application-usage data and not proof of production readiness.

---

## 1. Objective and scope

### 1.1 Objective

Prepare a safe, reviewable dbt integration plan for combining the existing FinOpsFlow billing
models with a future Daily Active User (DAU) source so that project-level and daily cost-per-
active-user analysis can be implemented later **without inventing DAU data, changing approved
FOCUS mappings, or using unapproved cost fields**.

### 1.2 In scope

- Review the two core DAU-related documents identified in the repository and Git history,
  together with the later Day 3 DAU data requirements, synthetic test dataset and local
  validation evidence.
- Document the existing dbt project structure, models, sources and tests.
- Identify where billing staging, DAU staging, intermediate billing–DAU integration and a
  future unit-economics mart should live.
- Propose conceptual SQL logic for each model, clearly labelled provisional.
- Define the candidate project-level join key and the conditions that must be satisfied before
  it can be implemented.
- Record missing DAU source/schema requirements, testing recommendations, blockers and next
  steps.

### 1.3 Out of scope

- Implementing or executing any DAU ingestion, dbt model, SQL, macro, seed, snapshot or test.
- Generating, modifying or inferring any DAU dataset or DAU schema values.
- Treating synthetic Day 3 DAU test data as confirmed actual application-usage data or as
  proof of production readiness.
- Calculating actual cost per active user in any model, report or dashboard.
- Changing existing approved FOCUS mappings, existing models, SQL, Python, tests, raw billing
  data or completed Week 2 documents.
- Treating `net_cost` as approved FOCUS `BilledCost` or `amortized_cost` as approved FOCUS
  `EffectiveCost`.
- Claiming full FOCUS 1.2 compliance.
- Touching `docs/docs/` or creating branches, commits, pushes or pull requests.

---

## 2. Summary of the two DAU-related documents reviewed

### 2.1 DAU Integration and Unit Economics Specification

**Path:** `docs/dau_integration_unit_economics_specification.md`
**Git state observed:** present on the current branch base `origin/main` (`525db13`), merged
through PR #16 (`9eaa3a1`); originally finalized at `59344b7`.
**Document status:** provisional specification; the actual DAU/application-usage source and
schema remain unconfirmed. A separate synthetic Day 3 test dataset exists for local validation
only (see §2.3); it does not establish an actual application-usage source.

Key findings relevant to dbt preparation:

- **Approved cost basis:** the only approved FOCUS cost mapping for unit economics is
  `ListCost` ← `list_cost`. Unit-economics logic must use `list_cost` / `SUM(list_cost)` only.
- **Unapproved cost fields:** `BilledCost`, `ContractedCost` and `EffectiveCost` remain
  pending; `net_cost` must **not** be treated as FOCUS `BilledCost`, and `amortized_cost` is
  not an approved FOCUS `EffectiveCost`.
- **Provisional daily DAU table `dau_daily`:**
  - `date` (`DATE`) — proposed calendar-day column for daily aggregated DAU records.
  - `cloud_provider` (`VARCHAR`) — optional/provisional provider scope.
  - `account_id` (`VARCHAR`) — optional/provisional account scope.
  - `project_id` (`VARCHAR`) — optional/provisional project scope.
  - `active_users` (`BIGINT` or `INTEGER`) — count of distinct active users; NULL conveys
    missing, not zero.
  - `is_synthetic` (`BOOLEAN`) — proposed to indicate whether the DAU record is synthetic;
    actual values/default/interpretation are not assumed and remain provisional.
- **Event-level alternative:** if the source contains user activity events rather than
  pre-aggregated counts, proposed columns are `activity_timestamp`, `user_id`, optional scope
  identifiers and `is_synthetic`; `date` is derived from `activity_timestamp` only after the
  source timezone and calendar-day boundary are confirmed.
- **Active-user definition (provisional, not confirmed):** *"An active user is a unique user
  who performs at least one meaningful project activity during a calendar day."* Meaningful
  activity must be clarified against the actual DAU source and its data dictionary; the
  definition must remain provisional until reviewed and approved.
- **Join key:** `(date, cloud_provider, account_id, project_id)` is a candidate project-level
  key only. Raw `cloud_billing` has one row per `(date, account_id, project_id)` (and remains
  unique when `cloud_provider` is added), but the DAU source must be confirmed to contain all
  four fields with matching formats/values and one row per key.
- **Raw vs summary table distinction:** `cloud_billing` is the raw billing dataset and contains
  `project_id`; `daily_account_summary` is an aggregated account-level cost summary and does
  not contain `project_id`, so it cannot support project-level DAU matching. Account-level
  summaries may be suitable only for account-level or coarser analysis after schema
  confirmation.
- **Additivity rules:** billing costs are additive; DAU counts are not additive across days or
  across projects/accounts/providers when the same user is active in multiple scopes. Broader-
  scope DAU must be recomputed with `COUNT(DISTINCT user_id)` from user-level records or
  supported by confirmed non-overlap; do not sum scoped DAU blindly.
- **Provisional formula:** daily `SUM(list_cost) / DAU` defined only when `DAU > 0`; monthly
  uses an explicitly approved MAU or average-DAU denominator, never a sum of daily DAU.
- **Missing/absent/zero states:** `active_users` NULL/blank, no DAU record, and `active_users = 0`
  are three distinct states. Missing or absent DAU must not be imputed to zero; zero DAU must
  not be divided by; unmatched billing cost must remain visible.
- **Implementation gate:** no DAU join, model or dashboard metric should be built until the DAU
  source, schema, definitions and required validations are supplied, reviewed and approved.

### 2.2 Mid-Project Review

**Path:** `docs/mid_project_review.md`
**Git state observed:** merged to `origin/main` through PR #15 (`7b282b0`), added in commit
`d726f38` (`Add mid-project review and 10M DuckDB benchmark`); present on the current branch.
**DAU relevance:** roadmap context rather than a DAU schema source.

Key findings relevant to dbt preparation:

- §5 records the existing dbt pipeline as `stg_cloud_billing`, `mart_account_cost`,
  `mart_daily_cost` and `mart_service_cost`; the report states 4/4 models and 16/16 tests
  passed, with additional uniqueness/financial reconciliation tests noted as potential
  improvements.
- §3 records FOCUS work as partial: 10 confirmed mappings, 13 pending and 3 unavailable, with
  no full FOCUS compliance claim.
- §12 states the next phase: **"integrating application usage data and calculating cloud cost
  per user, followed by dashboard integration and anomaly detection."**
- The document contains no DAU dataset, DAU schema, user-count fields or implemented
  cost-per-user calculation.

**Additional Day 3 documentation reviewed:**

- `docs/dau_data_requirements.md` (merged on `origin/main` via PR #17): documents that no
  actual DAU dataset was identified, that synthetic simulated counts may be used when real
  data is unavailable, the proposed six-column synthetic schema, the project-level grain and
  the active-user definition as a project-level definition. It states that actual synthetic
  dataset generation and billing integration are separate work.
- `docs/daily_billing_profiling_report.md` (merged on `origin/main` via PR #18): profiles the
  24,446-row daily account summary and confirms it has no `project_id`, so it cannot support
  the project-level DAU join.
- No DAU dbt model or DAU table in `database/schema.sql` exists.

### 2.3 Day 3 synthetic DAU dataset and local validation evidence (supplementary)

> **Synthetic/test data only:** the Day 3 DAU dataset is simulated test data, not a confirmed
> actual application-usage source. It must not be presented as actual customer activity or
> used to claim production readiness.

**Synthetic dataset path:** `data/synthetic/dau_daily_synthetic.csv` (under the gitignored
`data/` tree; not committed to Git). The gitignored working-tree path was not present in this
inspected checkout; verification was performed on the supplied CSV attachment.

**Verified from the supplied CSV file:**

- **54,750 records × 6 columns:** `date`, `cloud_provider`, `account_id`, `project_id`,
  `active_users`, `is_synthetic`.
- **Zero duplicate join keys** on `(date, cloud_provider, account_id, project_id)`.
- **Zero missing values** across all cells.
- **All 54,750 records have `is_synthetic = True`** (synthetic/test data).
- **Date range:** 2023-01-01 → 2023-12-31 (365 distinct dates), matching the billing period.
- **Scope values:** providers `AWS`, `Azure`, `GCP`; 10 accounts; 15 projects.
- `active_users` values are integers in the range 10–100 (total active-user-days 3,009,721).

**Sameera's reported local DuckDB join-validation results — synthetic data only, reported
from a local environment and not independently reproduced in the current inspected checkout:**

| Validation check | Reported result |
|---|---|
| DAU records | 54,750 |
| Billing records | 54,750 |
| Duplicate join keys `(date, cloud_provider, account_id, project_id)` | 0 |
| Matched records | 54,750 |
| Unmatched DAU records | 0 |
| Unmatched billing records | 0 |

- **Evidence located:** `src/dau_analysis.py` and `reports/project_dau_cost_analysis.csv` on
  branch `origin/sameera-to-naseema` at commit `149bb8f` (`Add project-level DAU cost
  analysis`). The script checks duplicate keys and full inner-join matching before writing the
  report; the committed report contains 450 aggregated provider/account/project rows.
- **Evidence limitation:** the committed files are the validation script and aggregated
  output report, not a captured validation log. The synthetic CSV was supplied and verified
  separately; `database/finops.duckdb` was available in Naseema's local working environment
  for the Day 3 validation but is not available in the current inspected checkout.
- **Not production validation:** these results validate only synthetic test data against the
  synthetic test key shape. They do **not** validate a real application-usage source, actual
  active-user semantics, user overlap, or production readiness.
- **Not the approved unit-economics formula:** the Day 3 analysis script's illustrative
  `SUM(net_cost) / SUM(active_users)` calculation is a local analysis artifact only; it is
  not the approved FOCUS `ListCost` basis and must not be adopted into dbt models. Actual
  cost-per-active-user calculations remain pending.

---

## 3. Existing dbt project structure

### 3.1 Directory tree **[EXISTING]**

```text
finopsflow_dbt/
├── .gitignore
├── README.md
├── dbt_project.yml
├── analyses/
│   └── .gitkeep
├── macros/
│   └── .gitkeep
├── seeds/
│   └── .gitkeep
├── snapshots/
│   └── .gitkeep
├── tests/
│   └── .gitkeep
└── models/
    ├── schema.yml
    ├── staging/
    │   ├── sources.yml
    │   └── stg_cloud_billing.sql
    └── marts/
        ├── mart_account_cost.sql
        ├── mart_daily_cost.sql
        └── mart_service_cost.sql
```

### 3.2 Configuration and supporting files **[EXISTING]**

- `finopsflow_dbt/dbt_project.yml`
  - `name: 'finopsflow_dbt'`, `version: '1.0.0'`, `profile: 'finopsflow_dbt'`.
  - Uses standard default paths: `model-paths: ["models"]`, `analysis-paths: ["analyses"]`,
    `test-paths: ["tests"]`, `seed-paths: ["seeds"]`, `macro-paths: ["macros"]`,
    `snapshot-paths: ["snapshots"]`.
  - `clean-targets: ["target", "dbt_packages"]`.
  - No project-level `models:` materialization configuration; materializations are set inline
    in the model SQL files.
- `finopsflow_dbt/.gitignore`: ignores `target/`, `dbt_packages/`, `logs/`, `.env` and
  `dev.duckdb`.
- `finopsflow_dbt/README.md`: documents `dbt-core` + `dbt-duckdb`, local
  `~/.dbt/profiles.yml` setup pointing at a local DuckDB database with schema `main`, and
  reports the historical validation result of 4 models and 16 tests passed.
- **No tracked `profiles.yml`:** the profile is local-only per README.
- **No `packages.yml`:** no dbt packages (for example `dbt_utils`) are currently declared.
- **No populated seeds, macros, snapshots, analyses, or custom tests:** these directories
  contain only `.gitkeep`.
- `requirements.txt` lists `streamlit`, `duckdb` and `pandas`; dbt dependencies are not
  pinned there.
- **No DAU dbt model or DAU source declaration exists** in the project; the synthetic Day 3
  CSV is test data only and is not yet declared as a dbt source (see §2.3).

---

## 4. Existing billing models and dependency chain

### 4.1 Source declaration **[EXISTING]**

`finopsflow_dbt/models/staging/sources.yml` declares:

```yaml
version: 2

sources:
  - name: finopsflow
    schema: main
    tables:
      - name: cloud_billing
```

The source is `finopsflow.cloud_billing` (schema `main`). The raw source table is not modified
by dbt.

### 4.2 Staging model **[EXISTING]**

`finopsflow_dbt/models/staging/stg_cloud_billing.sql` is a view that selects these 18 columns
from `source('finopsflow', 'cloud_billing')`:

`date`, `cloud_provider`, `account_id`, `project_id`, `environment`, `business_unit`,
`department`, `cost_center`, `region`, `service`, `resource_type`, `usage_quantity`,
`usage_unit`, `list_cost`, `net_cost`, `amortized_cost`, `currency`, `tags`.

Relevant observations for DAU integration:

- It already carries `date`, `cloud_provider`, `account_id`, `project_id`, `list_cost` and
  `currency`, so it can feed a future daily project-level billing aggregate without changing
  the raw billing table.
- It preserves `net_cost` and `amortized_cost` as raw source columns; these are not approved
  FOCUS `BilledCost`/`EffectiveCost`.

### 4.3 Mart models **[EXISTING]**

| Model | Materialization | Grain / columns | Cost metrics |
|---|---|---|---|
| `mart_daily_cost` | table | `date, cloud_provider, currency` | `COUNT(*)`, `ROUND(SUM(net_cost),4)`, `ROUND(SUM(amortized_cost),4)` |
| `mart_account_cost` | table | `cloud_provider, account_id, currency` | `COUNT(*)`, `ROUND(SUM(net_cost),4)`, `ROUND(SUM(amortized_cost),4)` |
| `mart_service_cost` | table | `cloud_provider, service, currency` | `COUNT(*)`, `ROUND(SUM(net_cost),4)`, `ROUND(SUM(amortized_cost),4)` |

None of the existing marts aggregates `list_cost`, and none retains `project_id`. They are
existing billing cost summaries and should be left unchanged by the DAU integration work.

### 4.4 Dependency chain **[EXISTING]**

```text
source finopsflow.cloud_billing (schema: main)
        └── stg_cloud_billing (view)
                ├── mart_daily_cost (table)
                ├── mart_account_cost (table)
                └── mart_service_cost (table)
```

There are no cross-mart dependencies, and no intermediate layer currently exists.

### 4.5 Existing schema tests **[EXISTING]**

`finopsflow_dbt/models/schema.yml` defines 16 `not_null` tests:

- `stg_cloud_billing`: 7 tests — `date`, `cloud_provider`, `account_id`, `service`,
  `currency`, `net_cost`, `amortized_cost`.
- `mart_daily_cost`: 3 tests — `date`, `cloud_provider`, `currency`.
- `mart_account_cost`: 3 tests — `cloud_provider`, `account_id`, `currency`.
- `mart_service_cost`: 3 tests — `cloud_provider`, `service`, `currency`.

There are no uniqueness, relationships, accepted-values or reconciliation tests, and no test
on `list_cost`. The README and Mid-Project Review report 16 tests passed, consistent with these
16 `not_null` tests.

### 4.6 Related non-dbt billing dependencies **[EXISTING]**

- `database/schema.sql` defines only `cloud_billing` (40 columns), one row per
  `(date, account_id, project_id)`; adding `cloud_provider` keeps the key unique.
- `sql/aggregation_models.sql` contains three descriptive SQL aggregations using
  `net_cost` and `amortized_cost`; it is not a dbt model.
- `src/ingestion.py` loads `cloud_billing`, `daily_account_summary` (24,446 × 15) and
  `monthly_account_summary` (360 × 15); the two summary CSVs are not present in the local
  `data/raw/` directory.
- `data/processed/focus_confirmed_partial.csv` contains 10 confirmed FOCUS columns across
  54,750 rows, but it lacks `date`, `account_id` and `project_id`; it cannot support the
  candidate daily project-level join.
- `data/raw/cloud_budget_2023_dataset.csv` is the 54,750-row × 40-column raw billing dataset.
- `data/synthetic/dau_daily_synthetic.csv` is the Day 3 synthetic DAU test dataset (gitignored
  under `data/`; not committed). See §2.3 for verified characteristics.
- `database/finops.duckdb` was available in Naseema's local working environment for the Day 3
  validation, but it is **not available in the current inspected checkout** (the file is
  ignored by Git and is not committed).

---

## 5. Proposed staging, intermediate and mart model structure

All entries marked **[PROPOSED]** are planning placeholders only and are **not created**.
They must not be built or enabled until the DAU source/schema and implementation gate are
approved.

```text
finopsflow_dbt/
├── dbt_project.yml                                      # [EXISTING] unchanged
├── README.md                                            # [EXISTING] unchanged
├── models/
│   ├── schema.yml                                       # [EXISTING] extend after approval
│   ├── staging/
│   │   ├── sources.yml                                  # [EXISTING] add DAU source only after confirmation
│   │   ├── stg_cloud_billing.sql                        # [EXISTING] billing staging
│   │   ├── stg_dau_daily.sql                            # [PROPOSED] provisional daily-aggregate DAU staging
│   │   └── stg_dau_event.sql                            # [PROPOSED ALTERNATIVE] only if event-level source confirmed
│   ├── intermediate/                                    # [PROPOSED] new folder
│   │   ├── int_billing_daily_project.sql                # [PROPOSED] daily billing aggregate at candidate grain
│   │   ├── int_dau_daily_project.sql                    # [PROPOSED] daily DAU aggregate at candidate grain
│   │   └── int_billing_dau_daily_project.sql            # [PROPOSED] candidate left join, flags only
│   └── marts/
│       ├── mart_account_cost.sql                        # [EXISTING] unchanged
│       ├── mart_daily_cost.sql                          # [EXISTING] unchanged
│       ├── mart_service_cost.sql                        # [EXISTING] unchanged
│       └── unit_economics/                              # [PROPOSED] new folder
│           └── mart_cost_per_active_user.sql            # [PROPOSED] future unit-economics output
└── tests/                                               # [PROPOSED] singular tests when approved
    ├── assert_cloud_billing_project_key_unique.sql
    ├── assert_dau_project_key_unique.sql
    ├── assert_billing_dau_join_preserves_cost.sql
    └── assert_cost_per_active_user_safe.sql
```

**Placement decisions:**

| Model purpose | Proposed location | Notes |
|---|---|---|
| Billing staging | `models/staging/stg_cloud_billing.sql` | **[EXISTING]** Keep existing model; reuse rather than duplicate. |
| DAU staging | `models/staging/stg_dau_daily.sql` | **[PROPOSED]** Only after source confirmation; use `stg_dau_event.sql` instead if the confirmed source is event-level. |
| Daily billing aggregation | `models/intermediate/int_billing_daily_project.sql` | **[PROPOSED]** New intermediate layer; uses `stg_cloud_billing` and `SUM(list_cost)`. |
| DAU aggregation | `models/intermediate/int_dau_daily_project.sql` | **[PROPOSED]** Produces provisional daily DAU at the confirmed project grain; distinct-user rules enforced. |
| Candidate billing–DAU join | `models/intermediate/int_billing_dau_daily_project.sql` | **[PROPOSED]** Left join from billing to DAU, with coverage/state flags only; no ratio. |
| Future unit-economics mart | `models/marts/unit_economics/mart_cost_per_active_user.sql` | **[PROPOSED]** Gated; outputs cost-per-active-user only when DAU > 0 and definitions are approved. |

`stg_dau_daily.sql` and `stg_dau_event.sql` are **alternative staging paths**, not both
required: choose one after confirming whether the actual source is pre-aggregated daily counts
or user-level activity events. Existing marts remain in `models/marts/` and are not renamed or
altered by this plan.

---

## 6. Proposed SQL approach for each model

> **All SQL below is illustrative/provisional planning material and is not implemented.** No
> confirmed actual DAU/application-usage source exists; only the synthetic Day 3 test file is
> available (see §2.3). The actual source column names, types, date format, timezone and
> identifiers must be confirmed before any of these models are created.

### 6.1 Billing staging — `stg_cloud_billing.sql` **[EXISTING]**

The existing staging view already selects the required billing columns from
`source('finopsflow', 'cloud_billing')`. The proposed approach is to **reuse it unchanged**
for the DAU path:

```sql
-- Existing model; shown for context only.
select
    date,
    cloud_provider,
    account_id,
    project_id,
    currency,
    list_cost,
    net_cost,
    amortized_cost
    -- plus other existing staging columns as currently selected
from {{ source('finopsflow', 'cloud_billing') }}
```

Rules:

- Preserve `list_cost` as the approved FOCUS `ListCost` source; do not rename it to an
  unapproved FOCUS cost field.
- Preserve `net_cost` and `amortized_cost` as raw source columns only; do not alias them as
  FOCUS `BilledCost` or `EffectiveCost`.
- Do not filter, aggregate or change the grain at staging level.
- The raw billing grain is one row per `(date, account_id, project_id)` (and remains unique
  with `cloud_provider` added): 54,750 rows across 365 dates (150 rows/day).

### 6.2 DAU staging — `stg_dau_daily.sql` **[PROPOSED, provisional]**

Applies only if the confirmed actual DAU source is already one row per day and scope. The
Day 3 synthetic test CSV has the six columns named in §2.3, but it is not a confirmed actual
application-usage source; the select list below remains a provisional target shape from the
specification and must be mapped to the real source only after confirmation.

```sql
-- PROPOSED / PROVISIONAL — do not create or enable until the DAU source is confirmed.
{{ config(materialized='view', enabled=false) }}

select
    date,               -- proposed canonical daily DAU date; confirm actual source column/format
    cloud_provider,     -- only if present in the actual source
    account_id,         -- only if present in the actual source
    project_id,         -- only if present in the actual source
    active_users,       -- non-negative count; preserve NULL as missing, never zero-fill
    is_synthetic        -- provisional BOOLEAN; actual values/default not assumed
from {{ source('finopsflow', 'dau_daily') }}
```

Alternative event-level path **[PROPOSED ALTERNATIVE]** — `stg_dau_event.sql` only if the
confirmed source contains raw user activity:

```sql
-- PROPOSED / PROVISIONAL — only if event-level source is confirmed.
{{ config(materialized='view', enabled=false) }}

select
    activity_timestamp, -- source event timestamp; not the daily `date` column
    user_id,            -- confirmed distinct user identifier
    cloud_provider,     -- only if present in the actual source
    account_id,         -- only if present in the actual source
    project_id,         -- only if present in the actual source
    is_synthetic        -- provisional; values/default not assumed
from {{ source('finopsflow', 'dau_event') }}
```

Rules:

- Derive `date` from `activity_timestamp` only after the source timezone and calendar-day
  boundary are confirmed and documented. Do not silently cast timestamps to dates before that
  decision.
- Do not add a DAU `sources.yml` entry until the actual source table/file location is known
  and can be confirmed against a real schema.
- Do not filter on `is_synthetic` or assume its values/default until the source is reviewed.
- Preserve `NULL` for missing active-user values; do not convert to zero.

### 6.3 Daily billing aggregation — `int_billing_daily_project.sql` **[PROPOSED]**

Purpose: aggregate raw billing cost to the candidate daily project grain using the approved
`ListCost` source column.

```sql
-- PROPOSED — uses only approved FOCUS ListCost source (list_cost).
select
    date,
    cloud_provider,
    account_id,
    project_id,
    currency,
    count(*)        as billing_record_count,
    sum(list_cost)  as total_list_cost
from {{ ref('stg_cloud_billing') }}
group by
    date,
    cloud_provider,
    account_id,
    project_id,
    currency
```

Rules:

- Billing `list_cost` is additive; `SUM(list_cost)` is the only approved cost aggregation for
  unit economics.
- Include `currency` in the grouping/output for consistency. **Currency handling:**
  - The current billing dataset contains USD only.
  - The candidate join key does not include currency because DAU is not expected to have a
    currency dimension.
  - Before implementation, validate that each `(date, cloud_provider, account_id, project_id)`
    key has only one billing currency.
  - If multiple currencies occur, keep their costs separate and do not aggregate different
    currencies together.
- Do not compute cost per active user here.
- Baseline validation before any join: 54,750 billing rows; `sum(list_cost)` = `526,500.2138`;
  one row per `(date, cloud_provider, account_id, project_id)`.
- Existing marts continue to use `net_cost`/`amortized_cost` for their existing summaries and
  are not replaced or altered.

### 6.4 DAU aggregation — `int_dau_daily_project.sql` **[PROPOSED, provisional]**

Purpose: produce a validated daily DAU table at the candidate project grain.

**If event-level source is confirmed:**

```sql
-- PROPOSED / PROVISIONAL — requires confirmed timezone/calendar-day rule and user_id.
select
    date, -- derived from activity_timestamp using the approved timezone/day-boundary rule
    cloud_provider,
    account_id,
    project_id,
    count(distinct user_id) as active_users
from {{ ref('stg_dau_event') }}
group by
    date,
    cloud_provider,
    account_id,
    project_id
```

**If pre-aggregated daily source is confirmed:**

```sql
-- PROPOSED / PROVISIONAL — no summation of duplicate or scoped rows.
select
    date,
    cloud_provider,
    account_id,
    project_id,
    active_users,
    is_synthetic
from {{ ref('stg_dau_daily') }}
```

Rules:

- Project-level DAU must count distinct users within each project. If only pre-aggregated
  counts exist, confirm the source's aggregation and deduplication rules first.
- Do not calculate broader-scope DAU by summing project-, account- or provider-level DAU
  unless the source explicitly confirms zero user overlap. Account-level and provider-level
  DAU must be recalculated from user-level records with `COUNT(DISTINCT user_id)` when
  available.
- Duplicate DAU rows at the chosen grain must fail validation, not be summed or silently
  deduplicated.
- Preserve `is_synthetic` and any DAU missing-value state; never treat NULL as zero.

### 6.5 Candidate integration join — `int_billing_dau_daily_project.sql` **[PROPOSED, gated]**

Purpose: test coverage and expose DAU state against billing cost at the project grain without
calculating a ratio.

```sql
-- PROPOSED / PROVISIONAL — candidate key subject to DAU schema confirmation.
select
    b.date,
    b.cloud_provider,
    b.account_id,
    b.project_id,
    b.currency,
    b.total_list_cost,
    d.active_users,
    d.is_synthetic,
    case when d.date is null then true else false end as dau_record_absent,
    case when d.date is not null and d.active_users is null then true else false end as dau_value_missing,
    case when d.active_users = 0 then true else false end as zero_active_users
from {{ ref('int_billing_daily_project') }} b
left join {{ ref('int_dau_daily_project') }} d
    on  b.date           = d.date
    and b.cloud_provider = d.cloud_provider
    and b.account_id     = d.account_id
    and b.project_id     = d.project_id
```

Rules:

- Left join from billing to DAU keeps all billing cost rows and unmatched cost visible.
- **Currency handling:**
  - The current billing dataset contains USD only.
  - The candidate join key does not include currency because DAU is not expected to have a
    currency dimension.
  - Before implementation, validate that each `(date, cloud_provider, account_id, project_id)`
    key has only one billing currency.
  - If multiple currencies occur, keep their costs separate and do not aggregate different
    currencies together.
- Do not filter out unmatched billing rows.
- Do not compute `total_list_cost / active_users` in this model.
- Do not treat `active_users = 0` as valid denominator input; flag it separately.
- Validate row-count and cost preservation before exposing any downstream metric.

### 6.6 Future unit-economics mart — `mart_cost_per_active_user.sql` **[PROPOSED, gated]**

Purpose: produce the future daily cost-per-active-user output only after all gates are
approved.

```sql
-- PROPOSED / GATED — do not create or enable until the DAU source and definitions are approved.
select
    date,
    cloud_provider,
    account_id,
    project_id,
    currency,
    total_list_cost,
    active_users,
    dau_record_absent,
    dau_value_missing,
    zero_active_users,
    case
        when dau_record_absent = false
         and dau_value_missing = false
         and active_users > 0
        then total_list_cost / active_users
        else null
    end as cost_per_active_user
from {{ ref('int_billing_dau_daily_project') }}
```

Rules:

- Daily formula is `SUM(list_cost) / DAU` at the matching day/grain; result is computed only
  when a valid DAU record exists and `DAU > 0`; otherwise the metric is NULL/N/A.
- The provisional active-user definition in §2.1 must be confirmed before this mart is built.
- Monthly cost per active user must use an explicitly approved **MAU** or **average DAU**
  denominator; never sum daily DAU.
- Missing, absent and zero DAU must remain distinct in output and reporting.
- Never emit `NaN`/`Infinity` or divide by zero; keep `total_list_cost` visible alongside the
  N/A state.
- This mart is **not implemented** and must not run until the implementation gate clears.

---

## 7. Candidate project-level join key and its conditions

### 7.1 Candidate key

```text
(date, cloud_provider, account_id, project_id)
```

This is a **candidate** project-level key for the future daily billing–DAU join. It is not
approved for implementation until the actual DAU source schema is confirmed.

### 7.2 Billing-side evidence (verified)

- Raw `cloud_billing` has 54,750 rows.
- `(date, account_id, project_id)` has 54,750 distinct keys (one row per key).
- `(date, cloud_provider, account_id, project_id)` has 54,750 distinct keys (one row per key).
- Billing covers 2023-01-01 → 2023-12-31, 365 days, 150 rows/day.
- The 30 account-provider pairs and 45 project-provider pairs are dataset-wide counts; per-day
  distinct `(account_id, cloud_provider)` pairs are 29–30. The billing date grain is not
  10 accounts × 3 providers × 15 projects.
- Raw `date` is `YYYY-MM-DD` / DuckDB `DATE` with no timezone column.

**Synthetic-side evidence (test data only):** the supplied Day 3 synthetic CSV contains all
four candidate key columns with 54,750 unique keys, zero missing values, 365 dates
(2023-01-01 → 2023-12-31) and all rows marked `is_synthetic = True`. Sameera's reported local
DuckDB join validation reports 54,750 matched records, zero duplicate join keys and zero
unmatched DAU or billing records (§2.3). This confirms the synthetic test file's key shape and
join coverage only; it does **not** confirm the actual application-usage source or production
readiness.

### 7.3 Conditions that must be satisfied before using the key

1. **Source presence:** the DAU source must contain all four fields (`date`, `cloud_provider`,
   `account_id`, `project_id`) with matching names/formats/values (or a confirmed mapping to
   the billing domains).
2. **Uniqueness:** DAU must be unique on the four-column key (one row per key) to prevent
   billing cost fan-out; if the source is event-level, it must be aggregated by distinct user
   to produce that uniqueness before joining.
3. **Date equivalence:** DAU `date` must be normalised to the same calendar day as billing
   `date`; source timezone and day-boundary convention must be documented before deriving
   dates from `activity_timestamp`.
4. **Identifier domains:** `cloud_provider` values must match `{AWS, Azure, GCP}`; account and
   project codes must map to billing `account_id`/`project_id` domains or report unmatched
   codes.
5. **Source table:** the project-level join must use raw `cloud_billing` (or its staging view
   over raw `cloud_billing`), because `daily_account_summary` is aggregated account-level and
   lacks `project_id`.
6. **No silent imputation:** NULL/missing/zero DAU states must remain distinct; unmatched
   billing cost stays visible via left join from billing.
7. **Non-additivity:** account-level, provider-level or global DAU must not be derived by
   summing project-level DAU unless confirmed there is no user overlap; use distinct-user
   recomputation from user-level records where available.
8. **Fallback keys only if fields are absent:** if the confirmed DAU schema lacks fields, the
   fallback candidates in the specification apply — for example `(date, cloud_provider,
   account_id)`, `(date, account_id)`, `(date, account_id, project_id)` (+ provider), or
   global `date` — but each requires aggregation of raw billing first and explicit definition
   approval. Never join on `account_id` or `project_id` alone.

### 7.4 Why existing summary/marts cannot replace this join

- `daily_account_summary` has no `project_id` and its CSV is absent from the local checkout.
- Existing `mart_daily_cost` lacks account/project dimensions; `mart_account_cost` lacks date
  and project; `mart_service_cost` lacks date/account/project. They cannot serve the proposed
  project-level daily join as-is.
- Existing marts aggregate `net_cost`/`amortized_cost`, not the approved `list_cost` cost basis.

---

## 8. Missing DAU source and schema requirements

No confirmed actual DAU/application-usage source or schema is available. The supplied Day 3
synthetic test CSV (`data/synthetic/dau_daily_synthetic.csv`) has been verified for test
purposes (§2.3), but it does not satisfy the actual-source requirements below. Before any DAU
staging, aggregation, join or unit-economics mart is implemented against real usage data, the
following must be supplied and confirmed:

| Requirement area | Needed confirmation |
|---|---|
| Source location and ownership | Actual DAU file/table location, owner, update frequency and freshness; sample rows and data dictionary |
| Column names and types | Actual column names/types for date, optional scope dimensions, active-user count and `is_synthetic`; do not assume `dau_daily` names exist in source |
| Date and timezone | Source date/timestamp column, format, data range, timezone and calendar-day boundary used to derive daily `date` |
| Grain | Whether the source is pre-aggregated daily counts or event-level user activity; expected number of rows per key/day |
| Active-user definition | Confirmation of *"An active user is a unique user who performs at least one meaningful project activity during a calendar day."*; what counts as meaningful activity |
| Metric and counting unit | DAU / MAU / average DAU; distinct user/session/account; user identity and deduplication rules |
| Identifiers | Whether `cloud_provider`, `account_id`, `project_id` exist; value domains and mapping to billing codes; whether IDs are reused across scopes |
| Cross-scope overlap | Whether the same user can be active in multiple projects, accounts or providers on one day; whether supplied counts are distinct per scope or intended to be summed |
| `is_synthetic` | For the Day 3 synthetic file, all 54,750 values are `True` (verified). For the actual source, values/default/interpretation remain unconfirmed; synthetic records must not be represented as actual activity. |
| Monthly denominator | Approved definition of MAU or average DAU; rule for days with missing data |
| Validation evidence | DAU row counts, null/blank counts, duplicates, invalid values, date coverage and identifier-domain checks before implementation |
| Source availability | Confirmation that the source can be added to the local dbt/DuckDB environment (e.g., `database/finops.duckdb` or an approved external source) |

All DAU columns and model names in §5–§6 are therefore placeholders and must not be treated
as actual source schema.

---

## 9. Data-quality and dbt testing recommendations

### 9.1 Day 3 synthetic DAU dataset checks **[SYNTHETIC TEST DATA]**

- **File:** `data/synthetic/dau_daily_synthetic.csv` (gitignored under `data/`; not committed).
- Verified: 54,750 records × 6 columns; zero duplicate `(date, cloud_provider, account_id,
  project_id)` keys; zero missing values; all 54,750 records have `is_synthetic = True`; date
  range 2023-01-01 → 2023-12-31 (365 distinct dates).
- **Sameera's reported local DuckDB join-validation results (synthetic only):** 54,750 DAU
  records, 54,750 billing records, zero duplicate join keys, 54,750 matched records, zero
  unmatched DAU records and zero unmatched billing records. See §2.3 for the supporting
  script/report and limitations.
- These checks apply to synthetic test data only and do not establish actual application-usage
  validity or production readiness. The dbt tests recommended below remain proposed until the
  actual source is confirmed.

### 9.2 Baseline billing checks to preserve **[EXISTING evidence; add tests later]**

- Row count 54,750; 40 columns; `date` 2023-01-01 → 2023-12-31; 365 days; 150 rows/day.
- 0 full-row duplicates; 0 duplicates on `(date, cloud_provider, account_id, project_id)`.
- `currency` = USD everywhere; `sum(list_cost)` = `526,500.2138`; `sum(net_cost)` =
  `407,979.9963`; `sum(amortized_cost)` = `354,375.5043`.
- Existing 16 dbt tests are all `not_null`; add stronger tests only after review, without
  altering existing mart behavior.

### 9.3 Recommended dbt schema tests **[PROPOSED]**

- `not_null` for confirmed required keys and metrics: `date`, `cloud_provider`, `account_id`,
  `project_id` where present, `list_cost`/`total_list_cost`, `active_users` (for present
  non-missing DAU records).
- `accepted_values` for `cloud_provider` (`AWS`, `Azure`, `GCP`) on billing and, if present,
  DAU; for `is_synthetic` only after its confirmed domain is documented.
- `relationships` only after a confirmed DAU/source identifier mapping exists.
- `not_null` for `active_users` requires care: NULL is a valid missing-value state and must be
  surfaced as missing, not rejected blindly; define tests around the intended missing-state
  reporting.

### 9.4 Recommended singular tests **[PROPOSED]**

Because no `packages.yml` or `dbt_utils` is currently declared, composite-key and
reconciliation checks should be proposed as singular SQL tests in `finopsflow_dbt/tests/` (or
a reviewed package can be added later):

- **Billing key uniqueness:** `assert_cloud_billing_project_key_unique.sql` — no duplicate
  `(date, cloud_provider, account_id, project_id)` in `stg_cloud_billing` /
  `int_billing_daily_project`.
- **DAU key uniqueness:** `assert_dau_project_key_unique.sql` — no duplicate key at the chosen
  DAU grain; fail validation on duplicates rather than summing.
- **DAU value validity:** non-negative integer `active_users`; invalid/negative/non-integer
  values fail validation.
- **Date coverage:** compare DAU date coverage with billing 2023-01-01 → 2023-12-31; report
  missing, duplicate and out-of-range dates.
- **Identifier domain / mapping:** report unmatched provider/account/project codes.
- **Join cost preservation:** `assert_billing_dau_join_preserves_cost.sql` — left join must
  preserve 54,750 billing rows and `sum(list_cost)` = `526,500.2138`; no fan-out.
- **Join coverage:** report matched vs unmatched billing rows/cost, and matched vs unmatched
  DAU rows; surface coverage percentage.
- **Edge-case tests:** missing `active_users` → metric NULL/N/A; absent DAU record → cost
  preserved and metric NULL; `active_users = 0` → no division, metric N/A, zero flag;
  duplicate DAU key → fail; no `NaN`/`Infinity`.
- **Monthly non-additivity test:** monthly denominator is MAU or average DAU, never
  `SUM(daily_dau)`.

### 9.5 Source freshness and run checks **[PROPOSED]**

- Add source freshness only after the DAU source has a confirmed owner, update cadence and
  timestamp/date semantics.
- Run `dbt debug`, `dbt run` and `dbt test` in a local environment only after source/DB setup
  is verified; record actual outputs rather than relying on historical README claims.

---

## 10. Implementation blockers and recommended next steps

### 10.1 Blockers

1. **No confirmed actual DAU/application-usage source or schema:** the Day 3 CSV is synthetic
   test data (`is_synthetic = True` for all records), not real application-usage data. Actual
   source location, schema, data dictionary, owner, freshness, sample rows and confirmed
   identifiers remain unavailable; all actual DAU columns/models remain provisional.
2. **Unconfirmed active-user definition and activity criteria:** the proposed definition is
   not approved; "meaningful project activity" and counting unit are undefined. Synthetic
   `active_users` values do not confirm the definition.
3. **Unknown actual DAU grain and overlap:** the synthetic test file is one row per
   `(date, cloud_provider, account_id, project_id)` with simulated counts, but it does not
   establish the real source's grain or user-overlap rules; distinct-user recomputation for
   broader scopes remains unconfirmed.
4. **Unconfirmed actual source date/timezone rules:** the synthetic file spans 2023-01-01 →
   2023-12-31, but real-source timezone, format and calendar-day boundary must be confirmed
   before deriving `date`.
5. **FOCUS cost mappings incomplete:** only `ListCost` ← `list_cost` is approved for unit
   economics; 13 FOCUS mappings are pending and 3 are unavailable. `net_cost` must not be used
   as FOCUS `BilledCost`; `amortized_cost` is not approved FOCUS `EffectiveCost`.
6. **Local data/DB not ready in current checkout:** `database/finops.duckdb` was available in
   Naseema's local working environment for the Day 3 validation but is not available in the
   current inspected checkout; the synthetic CSV is gitignored and not committed;
   `src/ingestion.py` expects two summary CSVs absent from `data/raw/`; no tracked dbt profile
   and dbt packages are not pinned in `requirements.txt`.
7. **Existing dbt coverage is shallow:** 16 tests are all `not_null`; no composite uniqueness,
   fan-out or financial reconciliation tests exist. Existing marts do not carry `project_id`
   or `list_cost` aggregations.
8. **Day 3 evidence is unmerged/test-only:** validation code and report live on
   `origin/sameera-to-naseema` at `149bb8f`; the synthetic CSV and `database/finops.duckdb`
   are not persisted in the current checkout. Reported local validation results are
   synthetic-data validation only and do not establish production readiness.
9. **No cost-per-active-user calculation is authorized:** the specification's implementation
   gate applies; actual unit-economics values must remain pending even after synthetic
   validation.

### 10.2 Recommended next steps (in order)

1. **Synchronize planning inputs through review:** align the implementation branch with the
   approved DAU specification, `docs/dau_data_requirements.md`,
   `docs/daily_billing_profiling_report.md`, `docs/mid_project_review.md` and the Day 3
   synthetic validation evidence using normal team workflow; do not rewrite those documents
   or commit synthetic/DuckDB assets as part of dbt work.
2. **Obtain and approve the actual DAU/application-usage source contract:** confirm source
   location, schema/data dictionary, sample rows, owner/freshness, activity definition,
   metric/counting unit, date/timezone rules, identifiers and domain mapping, `is_synthetic`
   semantics and overlap rules; do not treat the synthetic Day 3 CSV as that source.
3. **Approve the active-user definition and denominator rules:** confirm the provisional
   definition against the real source and decide whether the source is daily aggregate or
   event-level; approve MAU/average-DAU monthly denominator before any monthly metric.
4. **Prepare the local execution environment:** obtain the missing summary CSVs or confirm the
   ingestion path; obtain approved access to the local `database/finops.duckdb` (available in
   Naseema's local environment for Day 3 validation but absent in this checkout) or rebuild it
   locally; create local `~/.dbt/profiles.yml`; install `dbt-core`/`dbt-duckdb` in an isolated
   environment; do not commit profiles, synthetic CSVs or database files.
5. **Add tests around existing baseline first:** verify row counts, key uniqueness and cost
   reconciliation on the current billing path before introducing DAU models; leave existing
   marts and mappings unchanged.
6. **Implement DAU staging only after actual source confirmation:** create the chosen staging
   model (`stg_dau_daily` or `stg_dau_event`), with explicit date/timezone handling, type
   casts, NULL preservation and provisional `is_synthetic`; declare the actual source in
   `sources.yml`. The synthetic Day 3 CSV may be used for local-only testing once approved,
   never as confirmed actual application-usage data.
7. **Implement billing and DAU daily project intermediates:** `int_billing_daily_project`
   using `SUM(list_cost)` at the candidate grain; `int_dau_daily_project` using confirmed
   distinct-user rules and uniqueness validation.
8. **Implement the candidate join as flags only:** left join from billing to DAU; preserve
   unmatched cost; validate row/cost preservation and coverage; do **not** compute a ratio.
9. **After implementation gate approval, add the unit-economics mart:** guarded
   `SUM(list_cost) / DAU` only when the DAU record is valid and `DAU > 0`; add missing/absent/
   zero flags and edge-case tests; add monthly output only after denominator approval.
10. **Document results and review:** record actual dbt run/test evidence, remaining
    limitations and FOCUS status; keep the work clearly labelled provisional and never claim
    full FOCUS 1.2 compliance.

---

*Prepared 2026-12-30 from the read-only repository inspection of the existing
`finopsflow_dbt/` project, billing schema/source, dbt models and tests, the finalized DAU
specification, the Mid-Project Review in Git history, the Day 3 DAU data requirements and
synthetic validation evidence, the FOCUS mapping registry and the supplied synthetic DAU CSV.
This plan is documentation only; no dbt model, SQL, Python, test, dataset, database, FOCUS
mapping or Week 2 document was modified.*
