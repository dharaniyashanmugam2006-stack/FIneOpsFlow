# FinOpsFlow — Day 5 Apache Superset Setup Guide

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2027-01-02
**Week:** Day 5 — Apache Superset Dashboard Scaffolding
**Branch:** `dharaniya-day5-superset-dashboard` (base: `origin/main` at `dbb50ba`)
**Document status:** **Planning/scaffolding documentation only — no packages installed, no services started, no Superset connection tested**

> **Important:** This guide describes how to configure Apache Superset with the FinOpsFlow
> DuckDB database in a future, approved setup. **No Superset installation, no Superset
> connection test, and no dashboard deployment has been performed in the inspected
> environment.** Do not represent the steps below as completed setup or verified connection
> results.

---

## 1. Purpose and scope

This document explains how Apache Superset can be integrated with the FinOpsFlow DuckDB
database for the Day 5 dashboard scaffolding assignment. It covers:

- how Superset connects to DuckDB;
- required Python packages, including `duckdb-engine`;
- the DuckDB SQLAlchemy connection URI format;
- local Python environment setup steps and the Docker alternative;
- required database and dataset configuration;
- how to test the connection when the environment is ready; and
- the verified limitations of the current inspected environment.

It does **not** install anything, start services, modify data, or claim that any connection
has succeeded.

**Related documents:**

- `docs/unit_economics_design.md` — approved analytical cost basis, DAU grain/join rules and
  dashboard requirements.
- `reports/day5_dashboard_scaffolding_report.md` — inspection findings, dashboard wireframe,
  KPI rules and recommendations.
- `docs/dau_integration_unit_economics_specification.md` — provisional DAU specification and
  synthetic-data caveats.
- `reports/day4_duckdb_validation.md` — historical local-environment DuckDB validation
  evidence (not evidence of availability in this checkout).
- `reports/day4_data_quality_focus_review.md` — billing data-quality and FOCUS review.
- `reports/day5_dbt_setup_report.md` — Day 5 dbt setup/integration evidence (dbt Core 1.12.8,
  dbt-duckdb 1.12.0; 38/38 resources passed in that documented setup environment; structural
  join only, no cost allocation per active user).

---

## 2. How Apache Superset and DuckDB integrate

Apache Superset is a web-based business-intelligence layer for exploring data through SQL
Lab, datasets, charts and dashboards. It does not store the billing data itself; it connects
to an external database through SQLAlchemy and queries tables or views in that database.

DuckDB is an embedded analytical database. In the Superset architecture:

```text
Apache Superset (web UI / SQL Lab / charts)
        |
        | SQLAlchemy + duckdb-engine
        v
DuckDB database file
  e.g. database/finops.duckdb
        |
        +-- cloud_billing (source table)
        +-- Day 5 dbt assets when built in an approved environment:
        |     +-- dau_daily_synthetic (seed, 54,750 synthetic rows)
        |     +-- stg_cloud_billing
        |     +-- stg_dau (view over the synthetic seed)
        |     +-- int_billing_dau (row-level structural LEFT JOIN view;
        |         NOT an aggregated unit-economics model)
        |     +-- mart_daily_cost / mart_account_cost / mart_service_cost
        |         (existing summaries using net_cost/amortized_cost)
        +-- daily_account_summary / monthly_account_summary (if present)
        +-- dashboard-friendly views (PROPOSED, e.g. ListCost daily project view
            and a clearly labelled synthetic DAU demo view)
```

**Existing Day 5 dbt assets now on `origin/main`:**

- `finopsflow_dbt/seeds/dau_daily_synthetic.csv` — `dau_daily_synthetic` seed with 54,750
  synthetic rows (`date`, `cloud_provider`, `account_id`, `project_id`, `active_users`,
  `is_synthetic`).
- `finopsflow_dbt/models/staging/stg_dau.sql` — `stg_dau` view; casts the seed columns to
  `DATE`/`VARCHAR`/`INTEGER`/`BOOLEAN`.
- `finopsflow_dbt/models/intermediate/int_billing_dau.sql` — `int_billing_dau` view; a
  **row-level structural LEFT JOIN** from `stg_cloud_billing` to `stg_dau` on
  `(date, cloud_provider, account_id, project_id)`. It carries billing dimensions plus
  `net_cost`, `list_cost`, `amortized_cost`, `currency`, `active_users` and `is_synthetic`,
  and performs **no daily aggregation and no cost allocation per active user**. It is **not**
  an approved unit-economics mart; see Section 7.2 for the fan-out risk.
- `reports/day5_dbt_setup_report.md` documents dbt Core 1.12.8, dbt-duckdb 1.12.0 and a
  `dbt build` with **38/38 resources passing** (6 models, 1 seed, 31 data tests) in that
  documented setup environment. That is evidence from that setup environment only; it does
  not make `database/finops.duckdb` available in this checkout or establish a Superset
  connection, and the report explicitly states the intermediate model is a structural join
  only with no cost allocation per active user calculated.

Integration requirements:

1. **Superset runtime** with `apache-superset` installed or a Superset container running.
2. **DuckDB SQLAlchemy driver**: `duckdb-engine` (plus the `duckdb` Python package it uses).
3. **A readable DuckDB database file** available to the Superset process. The file expected
   by FinOpsFlow scripts is `database/finops.duckdb`. If Superset runs in Docker, the host
   database file must be mounted into the container at a known path.
4. **Superset metadata database** (Superset's own application state, users, dashboards) —
   separate from the DuckDB analytics database. For local development Superset commonly uses
   SQLite; production-style setups use PostgreSQL/MySQL with appropriate drivers. This
   metadata database is not the FinOpsFlow billing data.
5. **DuckDB data tables/views** registered as Superset datasets. Superset charts should query
   dashboard-oriented views or tables rather than edit raw source data.

> **Current environment status:** the inspected environment has **no Superset installation**,
> **no `duckdb` Python package**, **no `duckdb-engine`**, **no Docker**, and **no
> `database/finops.duckdb`**. Consequently, integration has not been performed or tested here.

---

## 3. Required packages and dependencies

The exact versions must be selected for compatibility with the selected Superset and Python
releases and reviewed before installation. The following are the required dependency roles:

| Package / component | Purpose | Status in inspected environment |
|---|---|---|
| `apache-superset` | Superset application, CLI and web server | **Not installed** (`superset` CLI/module not found) |
| `duckdb` | DuckDB Python engine used to open/query the DuckDB database file | **Not installed** |
| `duckdb-engine` | SQLAlchemy dialect/driver that allows Superset to connect to DuckDB | **Not installed** |
| Superset metadata database driver | Required driver for Superset's own metadata DB (e.g., PostgreSQL driver if PostgreSQL is chosen; SQLite is self-contained for local exploration) | Depends on chosen metadata DB; not configured |
| Compatible Python | Runtime supported by the selected Superset release | Only Python **3.14** found; compatibility with the chosen Superset release must be verified before install |
| Docker (alternative only) | Container runtime for the Docker-based Superset approach | **Not installed/available** (`docker` CLI/service not found) |

**Important:** `duckdb` alone is not sufficient for Superset — Superset connects through
SQLAlchemy, so **`duckdb-engine` is required**.

The repository's `requirements.txt` currently lists only Streamlit, DuckDB and pandas; it does
not install Superset. No dependency file has been changed by this scaffolding document.

**Day 5 dbt assets present in the repository:** `finopsflow_dbt/` now contains Day 5 dbt
assets (`dau_daily_synthetic` seed, `stg_dau`, `int_billing_dau` and tests), and
`reports/day5_dbt_setup_report.md` documents a successful `dbt build` of 38/38 resources using
dbt Core 1.12.8 and dbt-duckdb 1.12.0 in that documented setup environment. That report is
evidence from that setup environment only; `dbt`/`duckdb` CLIs remain not found in the
current inspected environment and `database/finops.duckdb` is still absent from this local checkout.

---

## 4. DuckDB SQLAlchemy connection URI format

Superset's database connection uses a SQLAlchemy URI. The DuckDB dialect supplied by
`duckdb-engine` uses the `duckdb://` scheme.

**Generic format:**

```text
duckdb:///<absolute-or-relative-path-to-database-file>
```

**FinOpsFlow examples (path must be adjusted to the real environment):**

```text
# POSIX absolute path
duckdb:////absolute/path/to/FinOpsFlow/database/finops.duckdb

# Windows absolute path example
duckdb:///C:/path/to/FinOpsFlow/database/finops.duckdb

# Path inside a Docker container (if the host database file is mounted there)
duckdb:////app/data/finops.duckdb
```

For the Docker example, the host file `database/finops.duckdb` would need to be mounted at
`/app/data/finops.duckdb` inside the Superset container. The exact URI/path escaping must be
validated against the installed `duckdb-engine` and Superset versions before use.

**Notes:**

- This data-source URI is **not** Superset's `SQLALCHEMY_DATABASE_URI` (which configures
  Superset's own metadata database, such as SQLite or PostgreSQL). Keep the two separate.
- Prefer read-only access for dashboard queries. Use an approved snapshot/copy of the database
  or mounted read-only file; do not allow dashboard queries to overwrite the raw billing
  database. DuckDB's file-locking/concurrency behavior with Superset must be verified in the
  actual environment.
- Never embed production credentials or secrets in this file or commit a configured
  `superset_config.py`, connection secrets or database files to Git.

---

## 5. Setup steps — local Python environment (future approved execution)

> These are proposed instructions for a future approved setup. **Do not run them as part of
> the documentation-only Day 5 scaffold until dependencies and environment access are
> approved.** No package has been installed in the current environment.

1. **Confirm prerequisites**
   - Select a Python version supported by the chosen Superset release (the inspected machine
     currently has Python 3.14; verify compatibility).
   - Confirm `database/finops.duckdb` exists and contains the expected FinOpsFlow tables/views.
     It is **absent in this checkout**.
   - Confirm network/package-index access and approval to install dependencies.

2. **Create an isolated virtual environment** (example name):
   ```text
   python -m venv .venv-superset
   .venv-superset\Scripts\Activate.ps1        # Windows PowerShell
   ```

3. **Install Superset and DuckDB driver packages** (pin compatible versions in practice):
   ```text
   python -m pip install --upgrade pip
   python -m pip install apache-superset duckdb duckdb-engine
   ```
   Add a metadata-database driver (for example PostgreSQL) if Superset's metadata database is
   not SQLite.

4. **Configure Superset** using a local `superset_config.py` or environment variables. At a
   minimum, set a strong `SECRET_KEY` via a secure local setting or environment variable and
   configure the metadata database URI. Do not commit secrets or the config file.

5. **Initialise Superset metadata** (propagates schema/auth roles):
   ```text
   superset db upgrade
   superset fab create-admin
   superset init
   ```
   Create the admin user interactively/through secure environment configuration; do not
   record a real password in documentation.

6. **Start Superset** for local exploration (development server example):
   ```text
   superset run -p 8088 --with-threads --reload --debugger
   ```
   Open the local Superset UI after start and complete the database and dataset configuration
   in Section 7. Use a production-grade server/configuration if deploying beyond local use.

---

## 6. Setup steps — alternative Docker approach (future approved execution)

Docker is **not available** in the inspected environment, so this path cannot be executed or
verified until Docker is installed/enabled and approved. When available:

1. **Use a pinned Superset image tag** (for example a specific `apache/superset:<tag>` release;
   verify the release notes and compatible Python/package versions rather than using
   `latest` blindly).

2. **Ensure the DuckDB database file exists** at `database/finops.duckdb` in the project and
   is readable. It is **absent in this checkout** and must be materialised separately.

3. **Mount the database file read-only** into the container, for example:
   ```text
   docker run -d --name finopsflow-superset -p 8088:8088 ^
     -v "<absolute-path-to-project>\database\finops.duckdb:/app/data/finops.duckdb:ro" ^
     <pinned-superset-image>
   ```
   For a development environment, Superset's metadata database (SQLite/PostgreSQL) and
   required configuration must also be provisioned. For repeatable setups, prefer a reviewed
   Docker Compose definition with persistent volumes and explicit environment variables.

4. **Install the DuckDB driver inside the container** (Superset images do not automatically
   include `duckdb-engine`):
   ```text
   docker exec -it finopsflow-superset pip install duckdb duckdb-engine
   ```
   If the image is rebuilt, include these packages in a reviewed custom image instead of
   installing interactively.

5. **Initialise Superset inside the container**:
   ```text
   docker exec -it finopsflow-superset superset db upgrade
   docker exec -it finopsflow-superset superset fab create-admin
   docker exec -it finopsflow-superset superset init
   ```

6. **Configure the DuckDB connection** in Superset using the mounted container path, e.g.
   `duckdb:////app/data/finops.duckdb`.

**No Docker container currently exists or was checked**, because Docker is unavailable.
Do not claim a container was started or that Superset is connected.

---

## 7. Required database and dataset configuration

### 7.1 Database prerequisite

- Expected FinOpsFlow path: `database/finops.duckdb` (used by `src/app.py`,
  `src/ingestion.py`, `src/duckdb_validation.py`, `src/dau_analysis.py`, etc.).
- **Current status:** `database/finops.duckdb` is **not present**. `database/` contains only
  `schema.sql`; no `.duckdb`/`.db` files exist in the repository working tree.
- The Day 4 local-validation report (`reports/day4_duckdb_validation.md`) documents a
  successful DuckDB validation in another local environment with:
  - `cloud_billing` — 54,750 rows × 40 columns
  - `daily_account_summary` — 24,446 rows × 15 columns
  - `monthly_account_summary` — 360 rows × 15 columns
- That validated database is **not** present in this checkout and must not be assumed
  available. Obtain/materialise an approved local copy before configuring Superset.

### 7.2 Existing dbt models and proposed dashboard data views

**Existing Day 5 dbt models on `origin/main` (not built in this checkout):**

- `finopsflow_dbt/seeds/dau_daily_synthetic.csv` — `dau_daily_synthetic` seed; 54,750
  synthetic rows × 6 columns (`date`, `cloud_provider`, `account_id`, `project_id`,
  `active_users`, `is_synthetic`). All rows are synthetic.
- `finopsflow_dbt/models/staging/stg_dau.sql` — `stg_dau` view selecting/casting
  `date`, `cloud_provider`, `account_id`, `project_id`, `active_users`, `is_synthetic`
  from the seed.
- `finopsflow_dbt/models/intermediate/int_billing_dau.sql` — `int_billing_dau` view: a
  **row-level structural LEFT JOIN** from `stg_cloud_billing` to `stg_dau` on
  `(date, cloud_provider, account_id, project_id)`. It selects billing dimensions plus
  `net_cost`, `list_cost`, `amortized_cost`, `currency`, `active_users` and `is_synthetic`.
  It performs **no daily project aggregation and no cost allocation per active user**; it is
  **not** a `mart_cost_per_active_user` or approved unit-economics model.
- Existing marts `mart_daily_cost`, `mart_account_cost` and `mart_service_cost` remain
  net-cost/amortized-cost billing summaries; they are not approved FOCUS `BilledCost` /
  `EffectiveCost` metrics or `ListCost` unit-economics marts.
- `reports/day5_dbt_setup_report.md` documents dbt Core 1.12.8 / dbt-duckdb 1.12.0 and a
  `dbt build` with **38/38 resources passing** (6 models, 1 seed, 31 data tests) in that
  documented setup environment only. It explicitly notes the intermediate model is a
  structural join only and no cost allocation per active user has been calculated.
- In this local checkout, `database/finops.duckdb` is still absent, so these models are
  not materialized or queryable here.

**Aggregation / fan-out risk with `int_billing_dau`:** the view is at billing-row level. In
the validated synthetic data both billing and DAU currently have one row per
`(date, cloud_provider, account_id, project_id)` key (54,750 distinct keys each), so the
current join is 1:1. That must not be assumed for future data or downstream joins. If
multiple billing rows ever share a DAU key, summing `active_users` over the row-level
`int_billing_dau` output would repeat (fan out) the DAU count, overstating active-user-days
and understating cost per active user. For dashboard KPIs, aggregate billing to the daily
project grain first (`SUM(list_cost)`, billing record count) and join to one row per DAU key
(or otherwise guarantee DAU is counted once per key).

**Proposed dashboard-facing views (not implemented; require review/approval):**

1. **`vw_billing_daily_project` (PROPOSED)**
   - Aggregate raw billing to daily project grain:
     `date`, `cloud_provider`, `account_id`, `project_id`, `currency`,
     `billing_record_count`, `total_list_cost = SUM(list_cost)`.
   - Use approved `list_cost` / FOCUS `ListCost` as the cost basis.
   - Aggregate billing **before** joining to DAU to prevent cost/DAU fan-out.

2. **`vw_billing_dau_daily_synthetic_demo` (PROPOSED, synthetic/test only)**
   - Start from `vw_billing_daily_project` and **LEFT JOIN** the synthetic DAU source
     (`stg_dau` / validated `dau_daily_synthetic` rows) on
     `(date, cloud_provider, account_id, project_id)`, ensuring one DAU row per key.
   - Preserve unmatched billing cost.
   - Include `active_users`, `is_synthetic`, and explicit missing/absent/zero flags.
   - Keep `dau_data_type = 'synthetic'` / demo labels on all DAU-derived output.
   - All current DAU records have `is_synthetic = true`; do not present these as real
     application usage or production-ready unit economics.
   - The synthetic CSV `data/synthetic/dau_daily_synthetic.csv` (and its matching dbt seed
     `finopsflow_dbt/seeds/dau_daily_synthetic.csv`) has 54,750 rows × 6 columns and matches
     the billing four-column key in a read-only CSV comparison (54,750 matched, 0 unmatched,
     0 duplicate keys).

3. **Existing raw tables for non-DAU billing views**
   - `cloud_billing` (or the daily project view above) supports Total Cloud Cost, Cost by
     Cloud Provider, Cost by Account and Project, Daily Cost Trend and Monthly Cost Trend.
   - Do not use `net_cost` as approved FOCUS `BilledCost` or `amortized_cost` as approved
     FOCUS `EffectiveCost`. Existing exploratory `reports/project_dau_cost_analysis.csv` uses
     `net_cost` and is not the approved `ListCost` unit-economics basis.

### 7.3 Superset database configuration

In Superset → Settings → Database Connections → **+ Database**:

| Field | Proposed value |
|---|---|
| Database name | `FinOpsFlow DuckDB` (example display name) |
| SQLAlchemy URI | `duckdb:////absolute/path/to/database/finops.duckdb` (adjusted to actual path; container path if Docker) |
| Expose in SQL Lab | Enabled |
| Read-only / access policy | Prefer read-only file access; restrict database access to approved users |
| Test connection | Use Superset's **Test Connection** action only when the prerequisite packages and database file exist |

### 7.4 Superset dataset configuration

After the database connection is configured and tested, register datasets based on the views
above:

| Proposed dataset | Source view/table | Purpose |
|---|---|---|
| Billing Daily Project | `vw_billing_daily_project` | Total Cloud Cost, Cost by Cloud Provider, Cost by Account and Project, Daily/Monthly Cost Trends |
| Billing + Synthetic DAU (Demo) | `vw_billing_dau_daily_synthetic_demo` | Total Active User Days, Cost per Active User Day (synthetic/demo-labelled only) |

Suggested dataset metric definitions (proposed; not yet configured):

- **Total Cloud Cost:** `SUM(total_list_cost)` (from approved `list_cost`).
- **Total Active User Days (synthetic/demo):** `SUM(active_users)` for current daily
  synthetic rows, labelled as active-user-days — **not** unique monthly active users.
- **Cost per Active User Day (synthetic/demo):**
  `SUM(total_list_cost) / NULLIF(SUM(active_users), 0)` with explicit NULL/N/A output when the
  denominator is zero or missing; label synthetic/demo and never divide by zero.
- Filter columns: `date`, `cloud_provider`, `account_id`, `project_id`, `currency`.
- Keep currency separate: validate one billing currency per four-column key before joining;
  the DAU source has no currency dimension. All current billing records are USD.

See `reports/day5_dashboard_scaffolding_report.md` for the dashboard wireframe, KPI rules
and verified limitations.

---

## 8. How to test the connection (future approved execution)

Only run these checks after Superset, `duckdb`, `duckdb-engine` and the DuckDB database file
are available in the target environment.

1. **Pre-check from Python** (in the Superset environment):
   ```text
   python -c "import duckdb, duckdb_engine; print(duckdb.__version__)"
   ```
   Confirm both packages import successfully.

2. **Superset UI connection test**
   - Go to **Settings → Database Connections**.
   - Open the `FinOpsFlow DuckDB` database.
   - Click **Test Connection**.
   - Record the actual result, timestamp and environment; do not infer success from package
     installation alone.

3. **SQL Lab smoke tests**
   Run and record results:
   ```sql
   SELECT 1 AS connection_test;
   SELECT COUNT(*) AS billing_rows FROM cloud_billing;
   SELECT COUNT(*) AS daily_summary_rows FROM daily_account_summary;
   SELECT COUNT(*) AS monthly_summary_rows FROM monthly_account_summary;
   ```
   Expected table counts when the Day 4 validated database is used: `cloud_billing` 54,750;
   `daily_account_summary` 24,446; `monthly_account_summary` 360.

4. **Dataset checks**
   - Confirm datasets resolve and chart queries run.
   - Verify `vw_billing_dau_daily_synthetic_demo` preserves billing rows and `list_cost` total
     (`SUM(list_cost) = 526,500.2138` baseline) and labels all DAU output synthetic.
   - Verify zero-denominator handling returns NULL/N/A for Cost per Active User Day.
   - Capture screenshots/exported evidence **only after** a real test succeeds.

**Current status:** **No Superset–DuckDB connection has been tested or established.** The required Superset
packages, `duckdb`, `duckdb-engine`, and `database/finops.duckdb` are absent; no Docker is
available; no Superset service is running. No connection result or screenshot is claimed.

---

## 9. Current limitations (verified)

| Limitation | Verified status in inspected environment |
|---|---|
| Apache Superset | **Not installed** (`superset` CLI/module not found; no `~/.superset` config, no `superset_config.py`, no processes) |
| DuckDB Python package | **Not installed** (`import duckdb` fails; `pip show duckdb` not found) |
| `duckdb-engine` | **Not installed** (`import duckdb_engine` fails; `pip show duckdb-engine` not found) |
| Docker | **Not available** (`docker` CLI not found; common Docker paths absent; no Docker service/process) |
| Superset container | **Cannot be verified/does not exist** in this environment (Docker unavailable) |
| `database/finops.duckdb` | **Absent from this local checkout**; `database/` contains only `schema.sql` |
| Summary CSVs | Local `data/raw/` has only `cloud_budget_2023_dataset.csv`; daily/monthly summary files are not present |
| Actual DAU source | **Unconfirmed**; only synthetic `data/synthetic/dau_daily_synthetic.csv` exists (`is_synthetic = true` for all 54,750 rows) |
| Connection evidence | **None** for Superset–DuckDB; existing PDFs in `screenshots/` are for the Streamlit dashboard, not Superset |
| dbt / DuckDB CLI and dbt assets | `dbt`/`duckdb` CLIs are not found in the current inspected environment and no local built target or `database/finops.duckdb` is present. Day 5 dbt assets (`dau_daily_synthetic` seed, `stg_dau`, `int_billing_dau`, tests) and `reports/day5_dbt_setup_report.md` now exist on `origin/main`; the report's 38/38 `dbt build` result is evidence from that documented setup environment only, not from this checkout. `int_billing_dau` is a row-level structural LEFT JOIN, not an aggregated unit-economics model. |

### Non-negotiable data labelling rules

- Use **`list_cost` / FOCUS `ListCost`** as the proposed unit-economics cost basis.
- Do **not** label `net_cost` as approved FOCUS `BilledCost`, or `amortized_cost` as approved
  FOCUS `EffectiveCost`.
- Label all DAU-based dashboards/results as **synthetic/demo** while every DAU record has
  `is_synthetic = true`.
- Do not claim production-ready unit economics or full FOCUS 1.2 compliance.
- Preserve the candidate join key `(date, cloud_provider, account_id, project_id)` and use a
  billing-left join only after billing is aggregated to that grain.

---

## 10. Recommended next steps

1. Approve the installation/environment plan and select compatible versions of Python,
   `apache-superset`, `duckdb` and `duckdb-engine` (or approve Docker availability).
2. Materialise or obtain an approved `database/finops.duckdb` in the target environment;
   verify it matches the Day 4 validated table/schema evidence. Do not commit the database.
   Review the existing Day 5 dbt assets and `reports/day5_dbt_setup_report.md`; the 38/38
   dbt build result there is evidence from that documented setup environment only.
3. Review/reuse the existing Day 5 dbt models (`dau_daily_synthetic` seed, `stg_dau`,
   `int_billing_dau`) before creating new dashboard views. Treat `int_billing_dau` as a
   row-level structural LEFT JOIN, not an aggregated unit-economics model. Implement and
   validate the proposed DuckDB dashboard views (`vw_billing_daily_project`,
   `vw_billing_dau_daily_synthetic_demo`) using `list_cost` and synthetic labels; aggregate
   billing to daily project grain first and ensure one DAU row per key to avoid fan-out.
4. Install/configure Superset, add the DuckDB database connection, and run the actual
   connection test and SQL Lab checks in Section 8; record real results and screenshots.
5. Build the Superset datasets, charts and dashboard according to the wireframe in
   `reports/day5_dashboard_scaffolding_report.md`.
6. Keep all synthetic-data labels, FOCUS limitations and missing-DAU/zero-DAU handling visible;
   do not treat synthetic validation as production readiness. No Superset–DuckDB connection
   has been tested or established and no working Superset dashboard exists yet.
