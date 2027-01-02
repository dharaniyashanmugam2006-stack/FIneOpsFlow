# FinOpsFlow — Day 6 Superset–DuckDB Connection Report

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2027-01-02
**Week:** Day 6 — Superset–DuckDB Connection Investigation
**Branch:** `dharaniya-day6-superset-duckdb-connection` (fresh branch from latest `origin/main` at `0f08373`)
**Report status:** **Read-only investigation complete — no packages installed, no services started, no configuration changed, no database created, and NO live Superset–DuckDB connection test performed**

> **Critical distinction:** this report does **not** report a successful or failed connection
> test. A live connection test was **not performed** because the required components were
> unavailable in the inspected local environment. No Superset dashboard or connection is
> claimed to exist.

---

## 1. Objective and investigation scope

### 1.1 Objective

Determine whether Apache Superset could be connected to the FinOpsFlow DuckDB database in
the currently available local environment, inspect the relevant dependencies and services,
review the Day 5 proposed setup procedure, and identify the safest path for a future
approved connection test.

### 1.2 Scope of this investigation

The investigation was **read-only**:

- checked current branch and working-tree state;
- checked PR #28 status and fetched latest `origin/main` without switching branches;
- inspected Python, Apache Superset, DuckDB, `duckdb-engine`, SQLAlchemy, Superset CLI and
  Docker availability;
- searched for existing DuckDB database files, especially `database/finops.duckdb`;
- checked for a running Superset server/service/listener;
- reviewed `docs/day5_superset_setup.md` for the proposed connection procedure; and
- checked for existing screenshots/connection evidence.

**Out of scope / not performed:**

- No package installation.
- No service or Superset server start.
- No configuration changes or credential creation.
- No DuckDB database creation or modification.
- No connection attempt or SQL query execution.
- No file, stage, commit, push or PR creation as part of the investigation.

### 1.3 Git/PR context observed

| Item | Verified value |
|---|---|
| Current branch at review | `dharaniya-day5-superset-dashboard` |
| Current HEAD at review | `83cabcf` (`Docs: add Day 5 Superset dashboard scaffolding`) |
| PR #28 | **Closed / merged: true** at `2027-01-02T16:04:23Z`; merge commit `0f08373` |
| PR #28 head/base | `dharaniya-day5-superset-dashboard` → `main`; 2 files |
| Latest `origin/main` after fetch | `0f08373` — `Merge pull request #28 ...` |
| Working tree | Only pre-existing untracked `docs/docs/` |
| Open PR observed | `#27 docs: Add Day 6 KPI Review and Dashboard Readiness Analysis` (`naseema` → `main`) |

The Day 6 branch was then created from `origin/main` at `0f08373` as
`dharaniya-day6-superset-duckdb-connection`.

---

## 2. Superset and DuckDB environment details

### 2.1 Available versions and components

| Component | Verified status in current environment |
|---|---|
| Python | **3.14.7** via `py -3.14` (`C:\Users\Dharaniya\AppData\Local\Python\pythoncore-3.14-64\python.exe`); only interpreter listed by `py -0p` |
| `python` command | Not functional — Windows Microsoft Store app-execution alias error; see Section 5 |
| SQLAlchemy | **2.0.51** (installed; location `C:\Users\Dharaniya\AppData\Local\Python\pythoncore-3.14-64\Lib\site-packages`) |
| Flask | **3.1.3** (installed; not Superset) |
| pandas | **3.1.2** (installed) |
| Apache Superset | **Not installed** — `superset` module not found; no version available |
| Superset CLI | **Not found** — `superset` command not recognized |
| Superset configuration | No `~/.superset` directory; no `superset_config.py` in user home or repository; no Superset/Flask/duckdb environment variable names found |
| DuckDB Python package | **Not installed** — `import duckdb` fails; `pip show duckdb` reports not found; no version available |
| `duckdb-engine` | **Not installed** — `import duckdb_engine` fails; `pip show duckdb-engine` reports not found; no version available |
| DuckDB CLI | **Not found** — `duckdb` command not recognized |
| Docker | **Not available** — `docker` command not recognized; common Docker Desktop executable paths absent; no Docker service or process found |
| Virtual environments | None found in repository root (no `.venv`/env directory) |
| Running Superset process/service | **None** — no Superset or Docker process found; no Superset Windows service found; no listener on port **8088** or **8080** |

### 2.2 DuckDB database files

| Path / search | Verified result |
|---|---|
| `database/finops.duckdb` | **Absent** (`Test-Path` returned `False`) |
| `database/` directory contents | Only `schema.sql` (1,131 bytes) |
| Any `*.duckdb` or `*.db` file in repository working tree | **0 found** |
| `*.duckdb` files under `C:\Users\Dharaniya` | **None found** |

**The reviewed checkout has raw/synthetic data files but no local DuckDB database file.**
Presence of CSV data does not make `database/finops.duckdb` available.

---

## 3. Environment inspection commands and setup steps reviewed

### 3.1 Read-only inspection commands used

The following read-only checks were executed (or equivalent PowerShell cmdlets/API reads):

```text
git branch --show-current
git status --short --branch
git fetch origin
git log -1 --oneline --decorate origin/main
git rev-list --left-right --count HEAD...origin/main
git ls-remote origin refs/heads/dharaniya-day5-superset-dashboard

py -0p
py -3.14 --version
python --version

py -3.14 -m pip show apache-superset duckdb duckdb-engine SQLAlchemy
py -3.14 -m pip list
py -3.14 -c "import importlib.util as u; print(bool(u.find_spec('superset')), bool(u.find_spec('duckdb')), bool(u.find_spec('duckdb_engine')), bool(u.find_spec('sqlalchemy')))"

where.exe superset
where.exe docker
where.exe duckdb
docker --version

Test-Path database\finops.duckdb
Get-ChildItem database -Force
Get-ChildItem -Recurse -Force -File -Include *.duckdb,*.db
Get-ChildItem C:\Users\Dharaniya -Recurse -Force -File -Filter *.duckdb
Get-Process | Where-Object { $_.ProcessName -match 'superset|docker' }
Get-Service | Where-Object { $_.Name -match 'superset|docker' }
Get-NetTCPConnection -LocalPort 8088 -State Listen
Get-NetTCPConnection -State Listen | Where-Object { $_.LocalPort -in 8080,8088 }
```

A GitHub API read was also used to verify PR #28 state and changed files. No installation,
startup, database connection or write command was run.

### 3.2 Day 5 setup procedure reviewed

`docs/day5_superset_setup.md` (merged via PR #28) documents the proposed future procedure:

1. **Required packages:** `apache-superset`, `duckdb`, **`duckdb-engine`**, compatible
   Python and a Superset metadata-database driver (SQLite for local development or an
   appropriate PostgreSQL/MySQL driver).
2. **DuckDB SQLAlchemy URI format:**
   - Generic: `duckdb:///<absolute-or-relative-path-to-database-file>`
   - POSIX example: `duckdb:////absolute/path/to/FinOpsFlow/database/finops.duckdb`
   - Windows example: `duckdb:///C:/path/to/FinOpsFlow/database/finops.duckdb`
   - Docker-mounted path example: `duckdb:////app/data/finops.duckdb`
   - Clearly distinct from Superset's own `SQLALCHEMY_DATABASE_URI` metadata database.
3. **Local Python setup (proposed):** create isolated venv → install Superset + DuckDB
   packages → configure `superset_config.py`/`SECRET_KEY` → `superset db upgrade` →
   `superset fab create-admin` → `superset init` → `superset run`.
4. **Docker alternative (proposed):** pinned Superset image, read-only mount of the DuckDB
   file, install `duckdb`/`duckdb-engine` inside container, initialise Superset, use
   container-path URI.
5. **Database prerequisite:** `database/finops.duckdb` must exist and be readable; it is
   absent here.
6. **Connection-test procedure (future approved execution):** Python import pre-check,
   Superset UI **Test Connection**, then SQL Lab smoke tests (`SELECT 1` and expected table
   row counts).
7. **Day 5 documented current status:** **no Superset–DuckDB connection has been tested or
   established**; no Superset service is running; required packages/DB are absent.

The procedure remains a proposal; none of its setup or test steps was executed in the
current environment.

---

## 4. Actual connection test result

### 4.1 Result: NO live connection test was performed

**No live Superset–DuckDB connection test was performed. The connection status is neither
“successful” nor “failed” — it is untested.**

Why no test was performed:

- Apache Superset is **not installed**, and no Superset server/service is running;
- the `duckdb` Python package is **not installed**;
- `duckdb-engine` (required SQLAlchemy driver for Superset → DuckDB) is **not installed**;
- `database/finops.duckdb` is **absent** from this local checkout, and no `.duckdb`/`.db`
  file exists in the repository;
- Docker is **not available**, so the container-based path cannot be used; and
- no Superset database connection or configuration exists.

Because the prerequisites are missing, no `Test Connection` action, no SQL Lab query and
no programmatic DuckDB connection were attempted. **This report does not describe the
connection as successful or failed and does not claim Superset connectivity.**

### 4.2 Evidence provenance — do not conflate environments

| Evidence | What it proves | What it does NOT prove |
|---|---|---|
| **Previous Day 4 DuckDB validation** — `reports/day4_duckdb_validation.md` | In **another documented local environment**, a DuckDB connection succeeded (DuckDB v2.0.1) with `cloud_billing` 54,750 rows, `daily_account_summary` 24,446 rows, `monthly_account_summary` 360 rows; schema/null/duplicate checks passed | Does **not** make `database/finops.duckdb` available in this checkout; does **not** test or prove Superset connectivity |
| **Day 5 dbt build result** — `reports/day5_dbt_setup_report.md` | In that **documented setup environment**, dbt Core 1.12.8 / dbt-duckdb 1.12.0 completed `dbt build` with **38/38 resources passing** (6 models, 1 seed, 31 data tests); `int_billing_dau` is a structural join only with no cost allocation per active user | Does **not** prove the current local environment has DuckDB or dbt installed; does **not** prove `database/finops.duckdb` exists here; does **not** prove Superset–DuckDB connectivity |
| **Current Day 6 local inspection (today)** | Python 3.14.7 and SQLAlchemy 2.0.51 are installed; Superset, `duckdb`, `duckdb-engine`, Docker, Superset CLI, a running Superset service and `database/finops.duckdb` are all absent | No connection test was run; no Superset–DuckDB connection exists or is verified in this environment |

**Neither the prior DuckDB validation nor the 38/38 dbt build result proves Superset
connectivity.** They are separate evidence from separate documented environments.

---

## 5. Actual command errors and missing-component evidence

### 5.1 Observed command errors/messages

| Command | Observed output/error |
|---|---|
| `python --version` | `python : Python was not found; run without arguments to install from the Microsoft Store, or disable this shortcut from Settings > Apps > Advanced app settings > App execution aliases.` (Windows app-execution alias; use `py -3.14` instead) |
| `py -3.14 -m pip show apache-superset duckdb duckdb-engine` | `WARNING: Package(s) not found: apache-superset, duckdb, duckdb-engine`; SQLAlchemy was found separately at version `2.0.51` |
| `where.exe superset` | No result — command not found |
| `where.exe duckdb` | No result — DuckDB CLI not found |
| `where.exe docker` | No result — Docker CLI not found |
| `docker --version` | `docker : The term 'docker' is not recognized as the name of a cmdlet, function, script file, or operable program...` |
| Docker common-path checks | `C:\Program Files\Docker\Docker\resources\bin\docker.exe`: False; `C:\Users\Dharaniya\AppData\Local\Docker\Docker\resources\bin\docker.exe`: False |

### 5.2 Missing-component evidence

| Component/check | Evidence |
|---|---|
| Superset module | `importlib.util.find_spec('superset')` → `False` |
| DuckDB module | `importlib.util.find_spec('duckdb')` → `False` |
| `duckdb_engine` module | `importlib.util.find_spec('duckdb_engine')` → `False` |
| SQLAlchemy module | `importlib.util.find_spec('sqlalchemy')` → `True`; version `2.0.51` |
| Superset config files | `~/.superset` exists: False; `~/superset_config.py`: False; repo `superset_config.py`: False |
| Environment variables | No `SUPERSET*`, `FLASK_APP` or `DUCKDB*` environment variable names found |
| Superset/Docker processes/services | None found |
| Superset listener ports | No listeners on port 8088 or 8080 |
| `database/finops.duckdb` | `Test-Path` → `False` |
| Repository DuckDB files | 0 `.duckdb`/`.db` files |
| User-profile DuckDB files | No `*.duckdb` files found under `C:\Users\Dharaniya` |
| Repository dependencies file | `requirements.txt` contains Streamlit, DuckDB and pandas only (no Superset); no dependency installation was performed |

---

## 6. Screenshots and evidence availability

### 6.1 Existing screenshots

The repository `screenshots/` folder contains five existing PDF exports:

- `Cloud Cost Intelligence Dashboard.pdf`
- `Account-wise Cost Analysis.pdf`
- `Cloud Billing Records.pdf`
- `Daily Cloud Cost Trend.pdf`
- `Monthly Cloud Cost Trend.pdf`

These correspond to the existing **Streamlit** dashboard (`src/app.py`), **not Apache
Superset**.

### 6.2 Superset connection evidence

- **No Superset screenshots exist.**
- **No Superset–DuckDB connection test result, log, export or screenshot exists.**
- No screenshot or connection evidence has been fabricated.
- Actual Superset connection evidence is **unavailable** in the repository and in this
  inspected environment.

---

## 7. Remaining blockers

1. **Apache Superset absent:** not installed, no CLI, no `~/.superset` or
   `superset_config.py`, no Superset process/service/listener.
2. **DuckDB Python package absent:** cannot open/query a DuckDB database from Python in
   this environment.
3. **`duckdb-engine` absent:** Superset requires this SQLAlchemy dialect to connect to
   DuckDB.
4. **`database/finops.duckdb` absent:** no local DuckDB database file exists in this
   checkout; the database validated in another documented environment is not present here.
5. **Summary tables/files absent locally:** only raw billing CSV is in `data/raw/`; the
   daily/monthly summary files referenced by prior reports are not present.
6. **Docker unavailable:** the container-based Superset alternative cannot be run or
   verified here; no Superset container exists.
7. **Python compatibility not verified for Superset:** only Python 3.14.7 is installed;
   compatibility of a chosen Superset release with Python 3.14 must be checked before any
   installation approval request.
8. **No credentials/configuration or security review performed:** no Superset secrets,
   admin credentials, or metadata database configuration were created or inspected beyond
   confirming configuration files/processes do not exist.
9. **No connection evidence yet:** the only safe statement is that no live Superset–DuckDB
   connection test has been performed.

---

## 8. Recommended next steps

1. **Approve environment and dependency plan before installation:** select a compatible
   Python version and pinned versions of `apache-superset`, `duckdb`, and `duckdb-engine`
   (or approve Docker after it is made available). Do not install until approved.
2. **Obtain or materialise an approved local `database/finops.duckdb`:** use an approved
   read-only copy/snapshot or approved build from the raw/summary data; do not commit the
   database file. Validate table/schema presence against prior Day 4 evidence in the target
   environment.
3. **Prepare Superset metadata/configuration in an isolated environment:** use a local
   virtual environment or approved Docker setup, secure `SECRET_KEY`/admin credentials via
   environment/secret storage, and never commit secrets or `superset_config.py`.
4. **Use read-only database access for connection tests:** prefer a copy/snapshot or
   read-only mount; avoid concurrent writes and verify DuckDB concurrency/file-locking
   behavior.
5. **Only after prerequisites are available, run an actual connection test:** configure the
   Superset database connection using the DuckDB SQLAlchemy URI, click **Test Connection**,
   then run SQL Lab smoke tests (`SELECT 1`, expected row counts/schema checks). Record the
   actual result, timestamp and environment; do not infer success from package installation.
6. **Capture real evidence after success:** save Superset connection/dashboard screenshots or
   logs only after an actual test succeeds, and update the Day 6 report with verified facts.
7. **Keep evidence provenance clear:** continue distinguishing prior Day 4 DuckDB
   validation and the Day 5 dbt 38/38 setup-environment result from the current local
   environment and from any future Superset connection evidence.

---

*Prepared 2027-01-02 from the read-only Day 6 inspection of the current local environment,
Git/PR state, existing reports, and the Day 5 Superset setup documentation. No packages were
installed, no services were started, no configurations/databases were changed, and no live
Superset–DuckDB connection test was performed.*
