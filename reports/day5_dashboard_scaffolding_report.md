# FinOpsFlow — Day 5 Dashboard Scaffolding Report

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2027-01-02
**Week:** Day 5 — Apache Superset Dashboard Scaffolding
**Branch:** `dharaniya-day5-superset-dashboard` (base: `origin/main` at `dbb50ba`)
**Document status:** **Inspection and documentation-only scaffolding — no packages installed, no Superset services started, no connection tested, no database or existing files modified**

> **Synthetic-data and readiness warning:** all current DAU records are synthetic
> (`is_synthetic = true` for all 54,750 records). Any DAU-based dashboard output is a
> **synthetic/demo** view only and must not be presented as production usage or
> production-ready unit economics.

---

## 1. Scope and evidence reviewed

This report records the verified Day 5 dashboard-scaffolding inspection and proposes a
dashboard wireframe and KPI rules. Documentation-only deliverables for this assignment:

- `docs/day5_superset_setup.md`
- `reports/day5_dashboard_scaffolding_report.md`

Evidence inspected:

| Evidence | Location | Relevant finding |
|---|---|---|
| Unit economics design | `docs/unit_economics_design.md` | Approved provisional cost basis `ListCost = list_cost`; DAU grain/join rules; dashboard requirements in §11 |
| Day 4 data-quality/FOCUS review | `reports/day4_data_quality_focus_review.md` | Billing dataset verified clean; FOCUS partial; 5/21 mandatory fields available |
| Day 4 DuckDB validation report | `reports/day4_duckdb_validation.md` | Local-environment validation succeeded there for `cloud_billing` (54,750), `daily_account_summary` (24,446), `monthly_account_summary` (360) |
| Day 4 reconciliation report | `reports/day4_reconciliation_report.md` | Net-cost reconciliation passed in that local environment; files not present in this checkout |
| Synthetic DAU dataset | `data/synthetic/dau_daily_synthetic.csv` | 54,750 rows × 6 columns; all records `is_synthetic = true` |
| Day 5 dbt setup report | `reports/day5_dbt_setup_report.md` | Documents dbt Core 1.12.8, dbt-duckdb 1.12.0 and a `dbt build` with **38/38 resources passed** (6 models, 1 seed, 31 data tests) in that documented setup environment only; intermediate model is a structural join only with no cost allocation |
| Day 5 dbt models and seed | `finopsflow_dbt/seeds/dau_daily_synthetic.csv`, `finopsflow_dbt/models/staging/stg_dau.sql`, `finopsflow_dbt/models/intermediate/int_billing_dau.sql`, `finopsflow_dbt/models/schema.yml`, `finopsflow_dbt/tests/*.sql` | Existing synthetic DAU seed (54,750 rows), `stg_dau` staging view, `int_billing_dau` row-level structural LEFT JOIN view, and Day 5 tests; no unit-economics mart |
| Existing DAU analysis CSV | `reports/project_dau_cost_analysis.csv` | 450 synthetic rows using `net_cost` and `active_user_days`; exploratory only |
| Existing dashboard | `src/app.py`, `screenshots/*.pdf` | Existing dashboard is **Streamlit**, not Superset |
| Day 5 setup guide | `docs/day5_superset_setup.md` | Proposed Superset–DuckDB setup, dependency and connection-test guidance |

**Latest remote context:** the Day 5 branch has been fast-forwarded to `origin/main` at
`dbb50ba`, which includes the Day 5 dbt seed/models/tests and `reports/day5_dbt_setup_report.md`.
The Day 4 branch and its merged PR #24 are already represented in `origin/main`.

---

## 2. Available billing and DAU outputs

### 2.1 Billing data present in this checkout

| Dataset | Rows × columns | Status / notes |
|---|---:|---|
| `data/raw/cloud_budget_2023_dataset.csv` | 54,750 × 40 | Primary billing CSV; present; SHA-256 `b5c3c9d4…5defe8359` |
| `data/processed/focus_confirmed_partial.csv` | 54,750 × 10 | Partial confirmed FOCUS projection; lacks `date`/`project_id` for daily project dashboards; not FOCUS-compliant |
| Daily account summary CSV | 24,446 × 15 (per reports) | **Not present in local `data/raw/`** |
| Monthly account summary CSV | 360 × 15 (per reports) | **Not present in local `data/raw/`** |

Verified billing baseline from Day 4 evidence: date range 2023-01-01 → 2023-12-31, 365 dates
at 150 rows/day; USD only; providers AWS 18,250 / Azure 18,122 / GCP 18,378; 0 missing/null,
empty, whitespace-only or duplicate rows; approved analytical cost basis `list_cost`
(sum 526,500.2138). `net_cost` and `amortized_cost` are raw source measures and are not
approved FOCUS `BilledCost` / `EffectiveCost`.

### 2.2 Synthetic DAU output present in this checkout

- **File:** `data/synthetic/dau_daily_synthetic.csv`
- **Rows × columns:** 54,750 × 6
- **Columns:** `date`, `cloud_provider`, `account_id`, `project_id`, `active_users`,
  `is_synthetic`
- **Synthetic flag:** all **54,750** rows have `is_synthetic = True`
- **dbt seed:** the same synthetic dataset is committed as
  `finopsflow_dbt/seeds/dau_daily_synthetic.csv` (54,750 rows × 6 columns), configured as
  seed `dau_daily_synthetic` in `finopsflow_dbt/dbt_project.yml`.
- **Dates:** 2023-01-01 → 2023-12-31 (365 distinct dates)
- **Scope:** 3 providers, 10 accounts, 15 projects
- **Duplicate four-column keys:** 0; distinct keys 54,750
- **`active_users` range:** 10–100; total 3,009,721 active-user-days
- **Billing-to-DAU key comparison (read-only CSV verification):**
  - Billing rows: 54,750
  - DAU rows: 54,750
  - **Matched records: 54,750**
  - **Unmatched DAU records: 0**
  - **Unmatched billing records: 0**
  - **Duplicate join keys: 0** (both sides unique on
    `(date, cloud_provider, account_id, project_id)`)
  - This is consistent with Sameera's reported local DuckDB synthetic validation in the Day 4
    report; it is **synthetic-data validation only**, not validation of real application
    usage.

### 2.3 Existing exploratory DAU analysis output

`reports/project_dau_cost_analysis.csv` has 450 rows and columns:

`currency, cloud_provider, account_id, project_id, active_user_days, total_net_cost, cost_per_active_user_day, cost_basis, dau_data_type`

- `cost_basis = net_cost` and `dau_data_type = synthetic`.
- It is a Day 3 exploratory synthetic calculation using `net_cost`; **it must not be used as
  the approved `ListCost` unit-economics result or a production-ready dashboard KPI**.
- It is useful only as historical/synthetic context and must be clearly labelled if shown at
  all.

### 2.4 Existing Day 5 dbt models on `origin/main`

The latest `origin/main` includes the Day 5 dbt assets created in `finopsflow_dbt/`:

| Asset | Type / grain | Key columns / semantics |
|---|---|---|
| `dau_daily_synthetic` (`finopsflow_dbt/seeds/dau_daily_synthetic.csv`) | Seed; 54,750 synthetic rows × 6 columns | `date`, `cloud_provider`, `account_id`, `project_id`, `active_users`, `is_synthetic`; all rows synthetic |
| `stg_dau` (`finopsflow_dbt/models/staging/stg_dau.sql`) | View | Selects and casts seed columns to `DATE`, `VARCHAR`, `INTEGER`, `BOOLEAN` |
| `int_billing_dau` (`finopsflow_dbt/models/intermediate/int_billing_dau.sql`) | View; **row-level structural LEFT JOIN** | `stg_cloud_billing` LEFT JOIN `stg_dau` on `(date, cloud_provider, account_id, project_id)`; selected columns include `date`, `cloud_provider`, `account_id`, `project_id`, `environment`, `business_unit`, `department`, `cost_center`, `region`, `service`, `resource_type`, `net_cost`, `list_cost`, `amortized_cost`, `currency`, `active_users`, `is_synthetic` |
| `mart_daily_cost`, `mart_account_cost`, `mart_service_cost` | Existing dbt tables (unchanged) | Billing summaries using `net_cost` and `amortized_cost`; not approved FOCUS `BilledCost`/`EffectiveCost` and not `ListCost` unit-economics marts |

**Model limitations:**

- `int_billing_dau` is a **row-level structural LEFT JOIN**, not an aggregated daily
  unit-economics model. It performs no cost allocation per active user, preserves billing
  rows, and does not define an approved unit-economics methodology.
- **Aggregation/fan-out risk:** do not compute dashboard KPIs such as `SUM(active_users)` or
  `SUM(list_cost) / SUM(active_users)` directly over row-level `int_billing_dau` without
  checking grain. In the current validated synthetic data both billing and DAU are unique on
  the four-column key (54,750 distinct keys each), so the current join is 1:1; if multiple
  billing rows ever share a DAU key, repeated `active_users` values would fan out and
  overstate active-user-days. Billing must be aggregated to daily project grain first and
  joined to one DAU row per key (or DAU must otherwise be counted once).
- `reports/day5_dbt_setup_report.md` documents dbt Core 1.12.8 and dbt-duckdb 1.12.0 with a
  `dbt build` of **38/38 resources passed** (6 models, 1 seed, 31 data tests) in that
  documented setup environment only. It explicitly notes no cost allocation per active user
  has been calculated. This is evidence from the documented setup environment, **not**
  evidence that `database/finops.duckdb` exists in this checkout or that any Superset
  dashboard/connection exists.
- No approved `mart_cost_per_active_user` model exists.

---

## 3. Missing local database and dependencies

| Item | Verified status in this checkout |
|---|---|
| `database/finops.duckdb` | **Absent from this local checkout**; `database/` contains only `schema.sql`; no `.duckdb`/`.db` files in repository working tree |
| Local daily/monthly summary files | **Absent** in `data/raw/`; only raw billing CSV is present there |
| Apache Superset | **Not installed/configured**; `superset` CLI/module not found; no `~/.superset`, `superset_config.py`, env config or running process |
| `duckdb` Python package | **Not installed** in the inspected Python 3.14 environment |
| `duckdb-engine` | **Not installed** |
| Docker | **Not available**; `docker` CLI not found, common Docker paths absent, no Docker service/process |
| Superset container | **Cannot be verified** because Docker is unavailable; no Superset container exists in this environment |
| `dbt` / `duckdb` CLI | Not found in the current inspected environment; Day 5 dbt files exist in the repository, but no local dbt target or built models are present |

The Day 4 DuckDB validation and reconciliation reports describe a local database and Parquet
outputs validated in another working environment. They are useful evidence of prior
validation but **do not make `database/finops.duckdb` available in this checkout**.
Likewise, `reports/day5_dbt_setup_report.md` and the Day 5 dbt assets are repository evidence
from a documented setup environment; they do not resolve the missing local
`database/finops.duckdb` or missing Superset/DuckDB packages.

---

## 4. Existing Streamlit dashboards vs Apache Superset

| Aspect | Existing dashboard | Day 5 target |
|---|---|---|
| Framework | **Streamlit** (`src/app.py` imports `streamlit`, `duckdb`, `pandas`) | **Apache Superset** (not installed) |
| Data dependency | Requires `database/finops.duckdb`; stops with an error if missing | Would require Superset + `duckdb-engine` + readable `database/finops.duckdb` |
| Existing screenshots | `screenshots/Cloud Cost Intelligence Dashboard.pdf`, `Account-wise Cost Analysis.pdf`, `Cloud Billing Records.pdf`, `Daily Cloud Cost Trend.pdf`, `Monthly Cloud Cost Trend.pdf` — existing Streamlit exports | **No Superset screenshots exist** |
| Recommendations doc | `reports/dashboard_review_recommendations.md` (Streamlit dashboard review) | Superset dashboard scaffolding is a new, separate deliverable |
| Verified Superset–DuckDB connection | **Not applicable** — Streamlit DB, if available, is not a Superset connection | **No Superset–DuckDB connection has been tested or established** |

**No existing screenshot, report or configuration demonstrates a successful
Superset–DuckDB connection.** Actual Superset connection evidence is unavailable. **No
working Superset dashboard exists** in this repository or inspected environment; only
documentation scaffolding has been prepared.

---

## 5. Proposed dashboard structure (Markdown wireframe)

```text
+--------------------------------------------------------------------------------------+
|  FinOpsFlow — Cloud Cost & Active User Dashboard                                     |
|  [ SYNTHETIC / DEMO DAU LABEL: all current DAU records have is_synthetic = true ]    |
|                                                                                      |
|  Filters: [Date range v] [Cloud Provider v] [Account v] [Project v] [Currency v]    |
|           [Apply] [Reset]                                                            |
+--------------------------------------------------------------------------------------+
|  KPI: Total Cloud Cost       |  KPI: Total Active User Days* |  KPI: Cost per       |
|  SUM(list_cost)              |  SUM(active_users) [DEMO]      |  Active User Day*    |
|  [currency: USD]             |  synthetic daily rows only     |  SUM(list_cost) /    |
|                              |                                |  SUM(active_users)   |
|                              |                                |  [DEMO — N/A if <=0] |
+--------------------------------------------------------------------------------------+
|  Cost by Cloud Provider                     |  Cost by Account and Project            |
|  (bar chart: SUM(list_cost) by provider)    |  (bar/table: provider, account, project, |
|                                             |   SUM(list_cost), currency; sortable)   |
+--------------------------------------------------------------------------------------+
|  Daily Cost Trend                           |  Monthly Cost Trend                     |
|  (line: date x SUM(list_cost), by provider) |  (line: month x SUM(list_cost),          |
|                                             |   month = date truncated to month)       |
+--------------------------------------------------------------------------------------+
|  Footer / data notice:                                                               |
|  • Cost basis: approved FOCUS ListCost = list_cost (provisional analytical basis).   |
|  • *DAU-based metrics are SYNTHETIC/DEMO ONLY: all 54,750 DAU rows have              |
|    is_synthetic = true; not actual application usage; not production-ready.          |
|  • net_cost is not approved FOCUS BilledCost; amortized_cost is not approved          |
|    FOCUS EffectiveCost. FOCUS output remains a partial projection.                   |
|  • Missing/absent/zero DAU is never treated as zero cost or silently imputed.        |
+--------------------------------------------------------------------------------------+
```

### 5.1 KPI and chart rules

1. **Total Cloud Cost**
   - Metric: `SUM(list_cost)` over the filtered billing rows.
   - Uses approved `list_cost` / FOCUS `ListCost` as the proposed unit-economics cost basis.
   - Currency is preserved; current data is USD only. If multiple currencies ever occur, keep
     them separate — do not sum different currencies without an approved conversion method.

2. **Total Active User Days (synthetic/demo only)**
   - Metric: `SUM(active_users)` over the current daily synthetic DAU rows matching the filter
     grain; this is **active-user-days**, not monthly unique active users.
   - Must carry a visible **SYNTHETIC / DEMO** label because all current DAU records have
     `is_synthetic = true`.
   - Missing or absent DAU must be shown as unavailable/missing, not converted to zero.
   - Do not present this as production MAU or production usage.

3. **Cost per Active User Day (synthetic/demo only)**
   - Proposed formula:
     `SUM(list_cost) / SUM(active_users)` at the matching filtered grain.
   - Zero-denominator protection is mandatory: return NULL/N/A when total active-user-days
     is zero or missing (e.g., `NULLIF(SUM(active_users), 0)` or equivalent CASE guard); never
     divide by zero or emit infinity/NaN.
   - Label **synthetic/demo**; do not claim production-ready unit economics.
   - Do not use `net_cost` or `amortized_cost` as substitutes for the approved `list_cost`
     basis.
   - Monthly unique active user cost is not defined here; monthly cost trends show cost only.
     Do not sum daily DAU and call it monthly unique active users.

4. **Cost by Cloud Provider**
   - Bar chart: `SUM(list_cost)` grouped by `cloud_provider` (respect Date/Account/Project/
     Currency filters).

5. **Cost by Account and Project**
   - Bar chart or table: `cloud_provider`, `account_id`, `project_id`, `SUM(list_cost)`,
     currency; preserve project-level detail using `project_id` from raw billing
     (`daily_account_summary` lacks `project_id`).

6. **Daily Cost Trend**
   - Line chart: `date` × `SUM(list_cost)` (optionally split by provider).
   - Cost only; do not include unsupported DAU metrics without the synthetic/demo label.

7. **Monthly Cost Trend**
   - Line chart: calendar month derived from `date` × `SUM(list_cost)`.
   - This is a cost trend; monthly unit economics requires an approved MAU/average-DAU
     definition and is out of scope for this scaffold.

8. **Filters**
   - Required global filters: **Date**, **Provider**, **Account**, **Project**, **Currency**.
   - Apply consistently across all KPI cards and charts; keep currency-specific costs
     separate if multiple currencies ever exist.
   - DAU source has no currency dimension; currency filter applies to billing rows and the
     candidate join key remains `(date, cloud_provider, account_id, project_id)`.

### 5.2 Required data/join rules for the dashboard

- **Candidate join key:** `(date, cloud_provider, account_id, project_id)` — preserved from
  the Day 3/Day 4 design; validated as unique in the synthetic billing/DAU test data.
- **Existing `int_billing_dau` is row-level and structural:** it is a LEFT JOIN of
  `stg_cloud_billing` to `stg_dau` on the four-column key, not an aggregated daily
  unit-economics model. It performs no cost allocation and does not establish an approved
  unit-economics method.
- **Aggregation/fan-out risk:** do not sum `active_users` over a row-level billing join
  (including `int_billing_dau`) if multiple billing rows can share a key — repeated DAU
  values would overstate active-user-days and understate cost per active user. Current
  validated data happens to be one row per four-column key on both sides (54,750 keys each);
  future data/grain must be revalidated. Aggregate billing to daily project grain
  (`SUM(list_cost)` + billing record count) **before** joining to one DAU row per key.
- Use a **LEFT JOIN from billing to DAU** so unmatched billing cost remains visible.
- Distinguish **missing DAU value**, **absent DAU record**, and **zero active users**; do not
  silently impute zero or divide by zero.
- Keep billing `currency`; validate one billing currency per four-column key before joining.
- All current DAU data is synthetic (`is_synthetic = true`); keep synthetic/demo labels on all
  DAU-derived KPIs and charts.
- No production-ready unit economics or full FOCUS 1.2 compliance is claimed.

---

## 6. Data-quality and evidence limitations

1. **DuckDB file unavailable here:** `database/finops.duckdb` is absent from this local
   checkout, so no local database query or dashboard dataset can be built/validated in this
   environment. Day 4 validation evidence documents another local environment only.
2. **Superset unavailable:** no Superset package, CLI, configuration, server or process is
   installed/configured here. **No Superset–DuckDB connection has been tested or established.**
3. **Driver unavailable:** `duckdb` and `duckdb-engine` are not installed; Superset requires
   `duckdb-engine` for SQLAlchemy connectivity.
4. **Docker unavailable:** no Docker CLI/service/container; the Docker Superset path cannot be
   used or verified here.
5. **No synthetic screenshot/connection evidence:** existing screenshots are Streamlit
   exports; no Superset screenshot or connection result exists. No screenshot or result is
   fabricated in this report.
6. **Synthetic DAU only:** real application-usage source, active-user definition, date/timezone
   semantics, cross-scope overlap and production identifiers remain unconfirmed; synthetic
   validation is not proof of production readiness.
7. **Cost basis caution:** approved analytical cost basis is `list_cost` (`ListCost`);
   `net_cost` is not approved FOCUS `BilledCost` and `amortized_cost` is not approved FOCUS
   `EffectiveCost`. Existing `reports/project_dau_cost_analysis.csv` uses `net_cost` and is
   exploratory only.
8. **FOCUS remains partial:** only 5 of 21 mandatory FOCUS fields are available; do not claim
   full FOCUS 1.2 compliance.
9. **Local summary datasets absent:** daily (24,446 rows) and monthly (360 rows) summaries are
   documented but not present as CSV/Parquet in this checkout.
10. **Day 5 dbt assets are present but structural only:** `dau_daily_synthetic` seed,
    `stg_dau` and `int_billing_dau` now exist on `main`, and
    `reports/day5_dbt_setup_report.md` records a 38/38 `dbt build` result in the documented
    setup environment only. `database/finops.duckdb` is still absent from this local checkout,
    `int_billing_dau` is a row-level structural LEFT JOIN with no cost allocation or
    unit-economics mart, and no Superset–DuckDB connection or working Superset dashboard
    exists.

---

## 7. Recommendations and next steps

1. **Approve and prepare the execution environment** (future step): compatible Python
   environment with `apache-superset`, `duckdb`, and `duckdb-engine`, or an approved Docker
   setup after Docker is made available. Pin/review versions before installing.
2. **Materialise or obtain an approved `database/finops.duckdb`** in the working environment
   (do not commit the database file). Validate it against the Day 4 table/schema evidence
   (`cloud_billing` 54,750 rows; summaries 24,446 and 360 rows when present). The 38/38 dbt
   build in `reports/day5_dbt_setup_report.md` is evidence from that documented setup
   environment only, not proof of this checkout's DB availability.
3. **Review existing Day 5 dbt models before creating dashboard views:** use/review
   `dau_daily_synthetic`, `stg_dau` and `int_billing_dau`; treat `int_billing_dau` as a
   row-level structural LEFT JOIN, not an aggregated unit-economics mart. Create reviewed
   dashboard SQL views (once approved): `vw_billing_daily_project` using `SUM(list_cost)` at
   the candidate grain; and a clearly labelled synthetic DAU demo view using a billing-left
   join on `(date, cloud_provider, account_id, project_id)`, with billing aggregated first
   and one DAU row per key to prevent fan-out.
4. **Configure the Superset DuckDB connection** using the SQLAlchemy URI documented in
   `docs/day5_superset_setup.md`; install/verify `duckdb-engine`; run Superset's Test
   Connection and SQL Lab sanity queries (`SELECT 1`, table row counts).
5. **Build Superset datasets and dashboard** according to the wireframe and KPI rules above,
   with Date/Provider/Account/Project/Currency filters and clear synthetic/demo labels.
6. **Capture real evidence** only after an actual successful connection test and dashboard
   load (result text, screenshots/exports) and update the report with verified facts.
7. **Keep governance and approvals:** preserve FOCUS mappings, do not treat `net_cost` as
   `BilledCost` or `amortized_cost` as `EffectiveCost`, and keep actual DAU/application-usage
   integration and production unit economics pending until the real source and definitions
   are approved. No Superset–DuckDB connection has been tested or established.

---

*Prepared 2027-01-02 for Day 5 dashboard scaffolding. This report is documentation-only; no
packages were installed, no services were started, no database/SQL/Python/datasets/mappings
or existing reports were modified, and no Superset connection test was performed.*
