# FinOpsFlow — Day 4 Data Quality & FOCUS Review

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Review date:** 2026-12-31
**Review type:** Read-only data-quality and FOCUS 1.2 evidence review
**Dataset in scope:** `data/raw/cloud_budget_2023_dataset.csv`
**Dataset SHA-256:** `b5c3c9d433583384e7145f22ea8946758c5a0e5ef970a837d281f6e5defe8359`

> **Status:** Documentation/review only. No dataset, database, SQL, Python, tests, mappings,
> existing report or other document was modified by this review. All approved FOCUS mappings
> are preserved unchanged.

---

## 1. Introduction

### 1.1 Purpose of the Day 4 review

This review consolidates the verified data-quality evidence for the FinOpsFlow billing
dataset and compares the dataset against the **21 mandatory fields of FOCUS 1.2**. It is
intended to:

- confirm the structural quality of the primary billing dataset using existing project
  reports and a read-only CSV verification;
- distinguish null/missing values from empty-string and whitespace-only values;
- document the current availability of FOCUS 1.2 mandatory fields;
- preserve the existing confirmed mappings and clearly separate Available, conditionally
  derivable and unavailable fields;
- record the evidence blockers that prevent a full FOCUS 1.2 compliance claim; and
- identify the evidence and approvals required before further mappings are implemented.

### 1.2 Dataset reviewed and scope

| Item | Value |
|---|---|
| Primary dataset | `data/raw/cloud_budget_2023_dataset.csv` |
| Rows × columns | **54,750 × 40** |
| Coverage | 2023-01-01 → 2023-12-31 (365 days; 150 rows/day) |
| Currency | `USD` in all 54,750 rows |
| Providers | AWS, Azure, GCP |
| Raw file size / hash | 18,033,444 bytes; SHA-256 `b5c3c9d4…5defe8359` |

The raw billing dataset is the primary subject of this review. Earlier project reports also
cover the daily account summary (24,446 rows × 15 columns) and monthly account summary
(360 rows × 15 columns); those summaries are context only here. The raw dataset is
excluded from Git via `.gitignore` (`data/`), and the summary CSVs are not present in the
inspected checkout.

### 1.3 Evidence sources used

| Evidence | Location | Used for |
|---|---|---|
| Phase 1 dataset inspection | `docs/phase1_dataset_inspection.md` | Shape, types, nulls, duplicates, coverage, formulas, constants |
| Dataset profiling report | `reports/data_profiling_report.md` | Dimensions, missing values, duplicate rows, cost/budget checks, limitations |
| SQL validation and reconciliation report | `reports/data_validation_report.md` | Record counts, duplicates, critical-column nulls, cost formulas, summary reconciliation |
| Week 2 data quality and dimension audit | `reports/week2_data_audit_report.md` | SQL NULLs, region/service/tag checks, identifier reuse, provider-service-resource matrix |
| Account/project audit | `reports/account_project_audit.md` | Account and project identifier reuse |
| FOCUS 1.2 gap analysis | `docs/focus_gap_analysis_report.md` | All 21 mandatory fields classified Available / Derivable / Unavailable |
| FOCUS pending mapping review | `docs/focus_pending_mapping_review.md`, `docs/focus_mapping_review.md` | 13 pending fields, evidence gaps, clarification register A1–A11 |
| FOCUS confirmed mappings validation | `reports/focus_confirmed_mappings_validation_20261218.md`, `docs/focus_validation_report.md` | 15/15 validation checks on the partial 10-column projection |
| Mapping registry | `src/fineopsflow/mappings.py` | 10 confirmed mappings, 13 awaiting-approval entries, 3 unavailable entries |
| Day 4 read-only raw CSV scan | Direct CSV verification on 2026-12-31 | Exact null/empty/whitespace/duplicate and baseline column counts |

---

## 2. Data-quality checks performed

The following checks are supported by existing reports and, where explicitly stated, the
Day 4 read-only raw-CSV verification.

### 2.1 Dataset dimensions

| Check | Result | Evidence |
|---|---|---|
| Raw dataset rows | **54,750** | Phase 1 inspection; profiling report; SQL validation; Day 4 scan |
| Raw dataset columns | **40** | Phase 1 inspection; profiling report; Week 2 audit; Day 4 scan |
| Daily account summary | 24,446 rows × 15 columns | Profiling report; SQL validation |
| Monthly account summary | 360 rows × 15 columns | Profiling report; SQL validation |
| Rows with mismatched field count | **0** | Day 4 read-only CSV scan |

### 2.2 Missing-value checks

| Check | Result | Evidence |
|---|---|---|
| Missing values across all 40 columns (pandas) | **0** | `docs/phase1_dataset_inspection.md` §3; `reports/data_profiling_report.md` §4 |
| SQL NULL values across all 40 columns | **0** | `reports/week2_data_audit_report.md` §6 |
| Missing values in critical columns (`date`, `cloud_provider`, `account_id`, `service`, `net_cost`, `currency`) | **0** | `reports/data_validation_report.md` §4 |
| Missing/empty cells in mapped FOCUS columns (10 columns) | **0** | `docs/focus_validation_report.md` V-04 |
| Empty-string cells across all 40 columns | **0** | Reported as 0 in `docs/focus_pending_mapping_review.md` §8.1; confirmed by Day 4 scan |
| Whitespace-only cells across all 40 columns | **0** | Day 4 read-only scan (previous Week 2 audit did not separately audit all columns for this) |
| Non-blank cells with leading/trailing whitespace | **0** | Day 4 scan; field-specific Week 2 checks also found 0 for region, service and provider/account/project identifiers |

### 2.3 Duplicate-row checks

| Check | Result | Evidence |
|---|---|---|
| Full-row duplicates in raw dataset | **0** | Phase 1 `df.duplicated().sum()` = 0; profiling report; SQL validation; Day 4 scan |
| Duplicate records in main dataset (SQL) | **0** | `reports/data_validation_report.md` §4 |
| Duplicate rows in daily/monthly summaries | **0** | `reports/data_profiling_report.md` §4 |
| Distinct `(date, cloud_provider, account_id, project_id)` billing keys | **54,750** (one row per key; no duplicate key group) | `docs/dau_integration_unit_economics_specification.md` §2.3, §7.2, §9.3 |

### 2.4 Date-range validation

| Check | Result | Evidence |
|---|---|---|
| First date | **2023-01-01** | Phase 1 §6.1; SQL validation |
| Last date | **2023-12-31** | Phase 1 §6.1; SQL validation |
| Distinct dates | **365** | Phase 1; SQL validation |
| Records per day | **150 every day** | Phase 1; SQL validation; Week 2 |
| Missing calendar days | **0** | FOCUS gap analysis §7 |
| Month coverage | 12/12 complete; 28-day months 4,200 rows, 30-day 4,500, 31-day 4,650 | FOCUS gap analysis §7 |
| Date storage | Text (`YYYY-MM-DD`) in CSV; should be cast to DATE during processing | Phase 1; SQL validation §6 |

### 2.5 Currency validation

| Check | Result | Evidence |
|---|---|---|
| Distinct currencies | **USD only** | Phase 1 §6.2; `reports/data_validation_report.md` §4; profiling report §4 |
| Rows with non-USD currency | **0** | SQL validation §4; Day 4 scan (54,750 USD rows) |
| FOCUS `BillingCurrency` value | `USD` (ISO 4217) | Confirmed mapping validation V-07; `docs/focus_validation_report.md` |

### 2.6 Provider distribution

| Provider | Record count | Evidence |
|---|---:|---|
| AWS | **18,250** | Phase 1 §6.2; FOCUS pending review §8.1; Day 4 scan |
| Azure | **18,122** | Phase 1 §6.2; FOCUS pending review §8.1; Day 4 scan |
| GCP | **18,378** | Phase 1 §6.2; FOCUS pending review §8.1; Day 4 scan |
| **Total** | **54,750** | All sources above |

### 2.7 Existing cost consistency checks

| Check | Result | Evidence |
|---|---|---|
| `net_cost = list_cost - discount_amount` | **Validation tolerance:** `$0.01` — the acceptable difference used for validation; all **54,750** rows passed within this tolerance. **Observed maximum difference:** `$0.0001` — the actual maximum difference found between `net_cost` and `list_cost - discount_amount`; **40,940** rows are exact matches and **13,810** rows differ by `$0.0001`. | Phase 1 §6.3; SQL validation §4; profiling report §5 |
| Total `list_cost` | **$526,500.2138** | SQL validation §5; FOCUS validation V-10 |
| Total `net_cost` | **$407,979.9963** | SQL validation §5; FOCUS pending review §8.1 |
| Total `amortized_cost` | **$354,375.5043** | SQL validation §5; FOCUS pending review §8.1 |
| Summary cost reconciliation | Daily (24,446 groups) and monthly (360 groups) all matched within `$0.01`; **0 mismatches / 0 missing groups** | SQL validation §4 |
| Summary row-count reconciliation | Daily 24,446 groups and monthly 360 groups matched; **0 mismatches / 0 missing groups** | SQL validation §4 |
| Negative values in inspected cost/budget columns | **None found** (0 rows) | Profiling report §4; SQL validation §4 |
| Zero or null budget amounts | **0** | SQL validation §4 |
| `budget_utilization_pct = forecast_monthly_cost / budget_amount` | Holds as a ratio: **54,750** matching, **0** non-matching, max difference ≈ `0.00005`; values are ratio 0–1 (max 0.0354), not multiplied by 100 | Phase 1 §6.3; profiling report §6 |

**Cost-formula tolerance vs observed difference:** the **validation tolerance is `$0.01`** (the acceptable difference used for validation), while the **observed maximum difference is `$0.0001`** (the actual largest difference found between `net_cost` and `list_cost - discount_amount`). These are distinct values and must not be confused.

### 2.8 Other relevant checks already performed

| Check | Result | Evidence |
|---|---|---|
| Confirmed FOCUS partial projection validation | **15/15 checks passed**; 54,750 input/output rows; 10 output columns; deterministic output; input SHA unchanged | `reports/focus_confirmed_mappings_validation_20261218.md`; `docs/focus_validation_report.md` |
| Provider dimension audit | 10 accounts, 15 projects, 6 regions, 9 resource types per provider; 0 missing dimension values; 0 extra spaces in checked provider/account/project identifiers | Week 2 audit §4 |
| Region audit | 18 provider-region combinations; 6 regions/provider; 0 missing; 0 leading/trailing spaces; official provider region validity **not verified** | Week 2 audit §2 |
| Resource/service audit | 27 provider-resource combinations; each contains 7 service values; 0 missing service values; 0 extra spaces | Week 2 audit §3 |
| Service tag consistency | `tags.service` matches `service` in **54,750/54,750** rows; 0 missing service tags; 0 mismatches | Week 2 audit §7; `docs/focus_pending_mapping_review.md` §8.1 |
| Tag quality | Missing/empty tags 0; malformed tag entries 0; duplicate tag keys and every tag value against source columns **not fully audited** | Week 2 audit §8 |
| Provider-service-resource matrix | 189 combinations (3 × 7 × 9); all populated; lowest combination 241 records; counts reconciled to 54,750 | Week 2 audit §9 |
| Identifier reuse | 10 `account_id` values and 15 `project_id` values reused across providers/accounts; each project ID appears in all 30 provider-account combinations; composite identifier `(cloud_provider, account_id, project_id)` observed | Week 2 audit §4–§5; `reports/account_project_audit.md` |
| Constant/low-variability fields | `is_anomaly = 0` in all 54,750 rows; `budget_status = under` in all rows; `budget_utilization_pct` range 0.0000–0.0354; `anomaly_score` varies 0.0112–0.6878 | Phase 1 §6.4; profiling report §7 |
| Raw CSV hash consistency | Input and output hash unchanged during confirmed-mapping validation; raw CSV SHA-256 `b5c3c9d4…5defe8359` | FOCUS validation V-13; Day 4 scan |

---

## 3. Missing values and duplicate findings

### 3.1 Exact findings and terminology

These are distinct checks and must not be conflated:

| Category | Definition | Verified count | Source / qualification |
|---|---|---:|---|
| Missing / NULL | Cell absent or SQL NULL | **0** across all 40 columns / 54,750 rows | Phase 1 pandas check; Week 2 SQL NULL check; SQL validation on selected columns |
| Empty string | Present field with zero characters | **0** across all 40 columns | Reported as 0 in the CSV check in `docs/focus_pending_mapping_review.md` §8.1; confirmed by Day 4 read-only scan |
| Whitespace-only | Field containing spaces/tabs only, not zero-length | **0** across all 40 columns | **Day 4 read-only scan**. The Week 2 audit explicitly stated that whitespace-only values required separate checks and did not claim a global check; it separately checked region/service/provider/account/project fields and found 0 padded values. |
| Leading/trailing whitespace on non-blank values | Value with surrounding spaces, not whitespace-only | **0** cells (all 40 columns) | Day 4 scan; field-specific Week 2 checks also found 0 |
| Full-row duplicates | Identical row repeated | **0** rows | Phase 1, profiling, SQL validation; confirmed by Day 4 scan |
| Duplicate composite billing keys | Repeated `(date, cloud_provider, account_id, project_id)` | **0 duplicate key groups**; 54,750 distinct keys | DAU specification §2.3, §7.2, §9.3 |

### 3.2 Existing evidence basis and its limits

- The **Phase 1 inspection** checked missing values with pandas (`df.isna()`) across all 40
  columns and duplicate rows with `df.duplicated().sum()`; both returned zero.
- The **Week 2 audit** checked SQL NULLs across all 40 columns and reported **0**, but
  explicitly noted that empty strings and whitespace-only values required separate checks.
  It separately verified zero missing region values, zero leading/trailing whitespace in
  regions, zero extra spaces in services and provider/account/project identifiers, and zero
  missing or empty tag values.
- The **FOCUS pending mapping review** records **0 SQL NULLs and 0 empty strings** in the
  CSV check and notes that whitespace-only values were not separately audited globally.
- The **Day 4 read-only raw CSV scan** confirmed:
  - 54,750 rows × 40 columns; 0 rows with incorrect field count;
  - 0 empty fields; 0 empty strings; **0 whitespace-only cells**;
  - 0 non-blank cells with leading/trailing whitespace;
  - 0 duplicate full rows.
- **No claim is made** that all possible semantic/business-rule checks or every tag-value
  rule have been audited. Checks not explicitly listed in the evidence sources above were
  not claimed as performed in this report.

---

## 4. FOCUS 1.2 mandatory field review

### 4.1 Scope and summary

The official FOCUS 1.2 Cost and Usage schema has **57 columns: 21 mandatory, 4 recommended
and 32 conditional** (`docs/focus_gap_analysis_report.md` §2). This section covers only the
**21 mandatory fields**.

| Category | Count | Meaning / current status |
|---|---:|---|
| **Available** | **5** | Present in the dataset and covered by confirmed mappings; already emitted by the partial pipeline |
| **Conditionally derivable** | **4** | Deterministic derivation from `date` exists, but **pending approval** (A11) and **not implemented** |
| **Unavailable** | **12** | 9 blocked by semantic verification + 3 blocked by absent source data |
| **Total mandatory fields** | **21** | — |

**Reconciliation of statuses:**

- **5 of 21 mandatory fields are currently available** through the 10 confirmed mappings
  (the other 5 confirmed mappings are Conditional-level fields, not mandatory).
- **4 of 21 mandatory fields are conditionally derivable and pending approval**.
- **12 of 21 mandatory fields are unavailable** (9 have a candidate column/rule but lack
  supporting evidence; 3 have no source data at all).
- In the mapping registry, the **13 pending mandatory mappings** consist of the **4
  conditionally derivable fields** plus **9 semantically blocked fields**; the **3 absent-data
  fields** are separately marked `unavailable`. No pending mapping is approved or
  implemented by this review.

### 4.2 Master list — all 21 mandatory FOCUS 1.2 fields

| # | FOCUS 1.2 mandatory field | Category | Source / candidate | Evidence or blocker |
|---:|---|---|---|---|
| 1 | `BilledCost` | **Unavailable** | candidate `net_cost` | No invoice ID, invoice total or payable evidence; `net_cost = list_cost − discount_amount` proves arithmetic only, not invoice-level `BilledCost` semantics |
| 2 | `BillingAccountId` | **Available** | `account_id` | 10 opaque codes `acct-001`…`acct-010`, 0 nulls; reused across all 3 providers, so use `(Provider, BillingAccountId)`; confirmed mapping |
| 3 | `BillingAccountName` | **Unavailable** | none | No human-readable account name or alias exists; opaque codes cannot supply it without invention |
| 4 | `BillingCurrency` | **Available** | `currency` | `USD` in all 54,750 rows; ISO 4217; confirmed mapping |
| 5 | `BillingPeriodEnd` | **Conditionally derivable** | `date` | First day of month after `date` at `00:00:00Z`; **pending A11** (billing-cycle/timezone confirmation); not implemented |
| 6 | `BillingPeriodStart` | **Conditionally derivable** | `date` | First day of month of `date` at `00:00:00Z`; **pending A11** (billing-cycle/timezone confirmation); not implemented |
| 7 | `ChargeCategory` | **Unavailable** | none | No charge-type column; constant `Usage` for every row is an unapproved assumption; non-negative costs and complete dates do not prove all rows are `Usage` |
| 8 | `ChargeClass` | **Unavailable** | none | No correction indicator; whether any correction rows exist is unconfirmed; FOCUS requires `NULL` for non-corrections and `Correction` only for corrections to previously invoiced periods |
| 9 | `ChargeDescription` | **Unavailable** | none | No description/purpose field; derived text `"{service} - {resource_type}"` is synthetic and unapproved; FOCUS says values SHOULD NOT be null |
| 10 | `ChargePeriodEnd` | **Conditionally derivable** | `date` | `(date + 1 day)` at `00:00:00Z` (exclusive end); **pending A11** (1-day period/timezone confirmation); not implemented |
| 11 | `ChargePeriodStart` | **Conditionally derivable** | `date` | `date` at `00:00:00Z`; **pending A11** (timezone/charge-period semantics); not implemented |
| 12 | `ContractedCost` | **Unavailable** | candidate `net_cost` | No negotiated contract, contracted unit price or separate pricing quantity evidence; `net_cost` is also candidate for `BilledCost` — unresolved conflict |
| 13 | `EffectiveCost` | **Unavailable** | candidate `amortized_cost` | Amortisation method undocumented; no prepaid-purchase schedule or `PricingQuantity`; synthetic EffectiveCost demo does not establish equivalence |
| 14 | `InvoiceIssuer` | **Unavailable** | none | No invoice issuer/payer entity exists; equating issuer with `cloud_provider` is an unapproved assumption |
| 15 | `ListCost` | **Available** | `list_cost` | Confirmed project mapping; sum 526,500.2138; exact 4-dp text preserved; public list-price semantics not independently verified |
| 16 | `PricingQuantity` | **Unavailable** | candidate `usage_quantity` | Consumed quantity is not proven to equal priced quantity; no unit-price column; `usage_quantity` already maps to `ConsumedQuantity` |
| 17 | `PricingUnit` | **Unavailable** | candidate `usage_unit` | 7 raw unit strings are not validated/normalised to FOCUS UnitFormat or linked to a provider price list/invoice unit; `usage_unit` already maps to `ConsumedUnit` |
| 18 | `Provider` | **Available** | `cloud_provider` | AWS, Azure, GCP raw values preserved; confirmed mapping; display-name normalisation pending A13 |
| 19 | `Publisher` | **Unavailable** | none | No publisher entity exists; equating publisher with provider is unapproved |
| 20 | `ServiceCategory` | **Unavailable** | candidate `service` | `service` has 7 complete values and official 19-value enum is verified, but the 7-to-category lookup is not approved; `Container`/`Serverless` classification needs confirmation (A10) |
| 21 | `ServiceName` | **Available** | `service` | 7 complete values: Analytics, Compute, Container, Database, Networking, Serverless, Storage; confirmed mapping |

### 4.3 Available mandatory fields (5 of 21 — confirmed mappings preserved)

| FOCUS field | Source column | Verified evidence | Status |
|---|---|---|---|
| `BillingAccountId` | `account_id` | 10 distinct `acct-001`…`acct-010`, 0 nulls; reused across all providers; use `(Provider, BillingAccountId)` | Confirmed — implemented |
| `BillingCurrency` | `currency` | `USD` in 54,750/54,750 rows | Confirmed — implemented |
| `Provider` | `cloud_provider` | AWS 18,250; Azure 18,122; GCP 18,378; raw values preserved | Confirmed — implemented |
| `ServiceName` | `service` | 7 values, 0 missing; broad service categories, not SKU names | Confirmed — implemented |
| `ListCost` | `list_cost` | Sum 526,500.2138; decimal text preserved; V-10 passed | Confirmed — implemented |

**All 10 confirmed mappings are preserved unchanged:**

| # | FOCUS field | Source column | Level | Status |
|---:|---|---|---|---|
| 1 | `BillingAccountId` | `account_id` | Mandatory | Confirmed — implemented |
| 2 | `BillingCurrency` | `currency` | Mandatory | Confirmed — implemented |
| 3 | `Provider` | `cloud_provider` | Mandatory | Confirmed — implemented |
| 4 | `ServiceName` | `service` | Mandatory | Confirmed — implemented |
| 5 | `ListCost` | `list_cost` | Mandatory | Confirmed — implemented |
| 6 | `ResourceType` | `resource_type` | Conditional | Confirmed — implemented raw values |
| 7 | `RegionId` | `region` | Conditional | Confirmed — implemented raw values |
| 8 | `ConsumedQuantity` | `usage_quantity` | Conditional | Confirmed — implemented |
| 9 | `ConsumedUnit` | `usage_unit` | Conditional | Confirmed — implemented raw values, not normalised |
| 10 | `Tags` | `tags` | Conditional | Confirmed — implemented as JSON |

The 5 conditional-level confirmed mappings do not increase mandatory-field coverage.

### 4.4 Conditionally derivable mandatory fields (4 — pending approval, not implemented)

All four derive from the complete `date` column (54,750/54,750 rows; 365 distinct dates;
150 rows/day; 12/12 complete months):

| FOCUS field | Proposed derivation (not implemented) | Blocker |
|---|---|---|
| `ChargePeriodStart` | `date + "T00:00:00Z"` | Confirm `date` is UTC midnight and represents inclusive effective period start (A11) |
| `ChargePeriodEnd` | `(date + 1 day) + "T00:00:00Z"` (exclusive) | Confirm one row represents a 1-day charge period and UTC boundary (A11) |
| `BillingPeriodStart` | first day of calendar month of `date` + `"T00:00:00Z"` | Confirm provider's actual billing-cycle start; FOCUS does not require calendar-month periods (A11) |
| `BillingPeriodEnd` | first day of following month + `"T00:00:00Z"` (exclusive) | Confirm provider's actual billing-cycle end; 12 complete data months do not establish the billing cycle (A11) |

**These four fields remain pending approval and must not be implemented or emitted yet.**

### 4.5 Unavailable mandatory fields (12)

#### 4.5.1 Blocked by semantic verification (9)

| FOCUS field | Candidate / proposal | Evidence or blocker |
|---|---|---|
| `BilledCost` | `net_cost` candidate | No invoice ID, total or payable reconciliation; formula `net_cost = list_cost − discount_amount` validated within the `$0.01` validation tolerance with an observed maximum difference of `$0.0001`, but this does not prove invoiced `BilledCost` semantics |
| `ContractedCost` | `net_cost` candidate | No contracted unit price, pricing quantity, contract or negotiated-price schedule; using `net_cost` for both `BilledCost` and `ContractedCost` is an unresolved conflict |
| `EffectiveCost` | `amortized_cost` candidate | Amortisation method undocumented; no prepaid schedule or proportionality evidence; `amortized_cost` always below `net_cost` (ratio 0.5165–0.9997) is not proof; synthetic demo explicitly not equivalence evidence |
| `ChargeCategory` | Constant `Usage` proposal | No charge-type column; all costs non-negative and dates complete do not prove all 54,750 rows are `Usage` rather than Purchase/Tax/Credit/Adjustment |
| `ChargeClass` | Constant `NULL` / correction rule | No correction indicator; whether correction rows exist for previously invoiced periods is unconfirmed |
| `ChargeDescription` | Derived `"{service} - {resource_type}"` or `NULL` | No source description field; derived text is synthetic/unapproved; FOCUS states values SHOULD NOT be null |
| `PricingQuantity` | `usage_quantity` candidate | Consumed quantity is not proven to equal priced quantity; no unit price or separate pricing quantity; `usage_quantity` already mapped to `ConsumedQuantity` |
| `PricingUnit` | `usage_unit` candidate | 7 raw units (`DB-hours`, `GB`, `GB-month`, `container-hours`, `query-hours`, `request-million`, `vCPU-hours`) are not validated against FOCUS UnitFormat or linked to provider price list/invoice unit; already mapped to `ConsumedUnit` |
| `ServiceCategory` | `service` candidate via 7→19 lookup | Source `service` complete (7 values; `tags.service` matches 54,750/54,750), official 19-value enum verified; lookup not approved and `Container`/`Serverless` classification requires confirmation (A10). **Potentially ready for team review, not approved.** |

#### 4.5.2 Blocked by absent source data (3)

| FOCUS field | Evidence or blocker |
|---|---|
| `BillingAccountName` | No human-readable account name or alias column exists; `acct-001`…`acct-010` are opaque codes. Must not be invented. |
| `InvoiceIssuer` | No invoice issuer/payer entity exists in the data. Deriving from `cloud_provider` would invent a billing party. |
| `Publisher` | No publisher entity exists in the data. Equating publisher with provider is an unapproved assumption. |

---

## 5. Data limitations and blockers

### 5.1 Missing provider invoice and contract evidence

- No invoice ID, invoice total, payable amount, invoice reconciliation file, or marketplace
  indicator exists in the 40 source columns.
- No contract, negotiated-price schedule, contracted unit price, or separate pricing quantity
  exists; only `discount_amount` and `discount_rate_pct` are present.
- **Blocks:** `BilledCost` (A1), `ContractedCost` (A2). `net_cost` is not approved FOCUS
  `BilledCost` and must not be treated as such.

### 5.2 Missing effective-cost methodology

- The calculation method behind `amortized_cost` is undocumented; no amortisation schedule
  or prepaid-purchase allocation evidence exists.
- `amortized_cost` is always below `net_cost` (ratio 0.5165–0.9997) and has no zeros, but
  observed values do not prove FOCUS effective-cost amortisation.
- The synthetic EffectiveCost demonstration explicitly does **not** establish that
  `amortized_cost` equals FOCUS `EffectiveCost`.
- **Blocks:** `EffectiveCost` (A3).

### 5.3 Missing charge classification and correction evidence

- No charge-type column distinguishes `Usage`, `Purchase`, `Tax`, `Credit` or `Adjustment`.
- No correction indicator, charge class, invoice-period field or retro-adjustment record
  exists.
- No source description/purpose field exists; a generated description would be synthetic.
- Non-negative cost values and a complete daily grid do not prove all rows are `Usage`.
- **Blocks:** `ChargeCategory` (A4), `ChargeClass` (A5), `ChargeDescription` (A6).

### 5.4 Missing billing-cycle and timezone confirmation

- `date` is stored as text (`YYYY-MM-DD`) with no time or timezone component; the dataset
  covers 365 daily dates (150 rows/day) but does not record whether the date is UTC midnight.
- One row per date does not establish a 1-day effective charge period.
- 12 complete calendar months show calendar coverage only, not the provider's actual billing
  cycle; FOCUS does not require calendar-month billing periods.
- **Blocks:** `ChargePeriodStart`, `ChargePeriodEnd`, `BillingPeriodStart`,
  `BillingPeriodEnd` (A11—all four are conditionally derivable but **pending approval**).

### 5.5 Missing pricing-unit evidence

- No unit prices, SKU IDs, meters, provider price list, or invoice unit exists.
- Consumed quantity/unit is not proven to equal priced quantity/unit; `usage_quantity` and
  `usage_unit` are already confirmed for `ConsumedQuantity`/`ConsumedUnit`.
- Seven raw usage-unit strings are not normalised to FOCUS `UnitFormat` and are not linked
  to provider pricing units.
- **Blocks:** `PricingQuantity`, `PricingUnit` (A9).

### 5.6 Missing service-category approval

- `service` is complete (7 values: Analytics, Compute, Container, Database, Networking,
  Serverless, Storage) and the official FOCUS 1.2 `ServiceCategory` enum has 19 values,
  but the 7→19 lookup is not approved; `Container` and `Serverless` need explicit
  classification confirmation.
- **Blocks:** `ServiceCategory` (A10), though it is the only pending mapping considered
  potentially ready for team review.

### 5.7 Other verified limitations

- **Three fields have no valid source at all:** `BillingAccountName`, `InvoiceIssuer`,
  `Publisher` (A7, A8). They require new source data or explicitly approved derivations;
  inventing them is prohibited.
- **Dataset provenance is unverified:** the profiling and validation reports state that
  whether the data represents actual cloud billing exports or synthetic data has not been
  independently verified; results are illustrative until provenance/licence is confirmed.
- **Only 2023 coverage and USD:** no other years or currencies are represented.
- **No positive anomaly or budget-status variation:** `is_anomaly = 0` and
  `budget_status = under` for all 54,750 rows; `budget_utilization_pct` is stored as a
  ratio (0–1, max 0.0354), not a 0–100 percentage.
- **Identifier reuse:** `account_id` (10 values) and `project_id` (15 values) are reused
  across providers/accounts; `account_id` is not unique across providers and `project_id`
  appears across all 30 provider-account combinations. Use the observed composite
  identifiers rather than single columns.
- **Generic/unverified labels:** `RegionId` uses AWS-style region codes even for Azure/GCP
  rows; official provider-specific region validity and provider-specific service/resource
  mappings were not verified. The 5 confirmed Conditional mappings (`ResourceType`,
  `RegionId`, `ConsumedQuantity`, `ConsumedUnit`, `Tags`) are raw/non-normalised or use
  JSON conversion; they do not imply full FOCUS normalisation.
- **Summary datasets not in inspected checkout:** daily (24,446 × 15) and monthly
  (360 × 15) summary CSVs are not present locally; the gap analysis records that they were
  available in the team's local environment but need a shared/reproducible location.
- **No premium-user or API-call fields:** billing data cannot calculate cost per premium
  user or API call. A separate synthetic DAU test dataset was added in Day 3 and is
  **test-only**; it is not confirmed actual application-usage data and does not establish
  production readiness.
- **No vendored FOCUS 1.2 specification:** the gap analysis notes the repo does not contain
  a local copy of the official specification; references point to the official FOCUS 1.2
  column pages.

---

## 6. Recommendations for the next stage

### 6.1 Evidence needed from the team

| Priority | Evidence / decision needed | Unblocks |
|---:|---|---|
| 1 | Confirm A11: `date` is UTC midnight, one row is a 1-day charge period, and the provider's actual billing-cycle start/end (calendar month?) | 4 conditionally derivable period fields |
| 2 | Invoice evidence: invoice ID, payable total, invoice-level reconciliation and confirmation of whether `net_cost` is invoiced `BilledCost`; resolve whether any marketplace/third-party rows exist | `BilledCost` |
| 3 | Contract/negotiated-pricing evidence: contracted unit price, pricing quantity, contract schedule; resolve `net_cost` conflict | `ContractedCost` |
| 4 | Amortisation methodology and prepaid-purchase schedule for `amortized_cost`; confirm proportionality to pricing quantity/time | `EffectiveCost` |
| 5 | Charge-type indicator or written confirmation that all rows are `Usage`; correction-record confirmation; approved description rule | `ChargeCategory`, `ChargeClass`, `ChargeDescription` |
| 6 | Unit-price/price-list evidence and approved FOCUS unit vocabulary; proof consumed quantity/unit equals priced quantity/unit | `PricingQuantity`, `PricingUnit` |
| 7 | Written approval of the 7→19 `ServiceCategory` lookup, including `Container` and `Serverless` classification | `ServiceCategory` |
| 8 | New source fields or explicit approved derivation policy for account name, invoice issuer and publisher | `BillingAccountName`, `InvoiceIssuer`, `Publisher` |
| 9 | Dataset provenance/licence confirmation; shared location for daily/monthly summary CSVs; confirmation of actual application-usage source for later unit economics | Provenance, reproducibility and later DAU integration |

### 6.2 FOCUS mapping review and approval

1. **Preserve all 10 confirmed mappings unchanged**: 5 mandatory mappings
   (`BillingAccountId`, `BillingCurrency`, `Provider`, `ServiceName`, `ListCost`) and 5
   conditional mappings (`ResourceType`, `RegionId`, `ConsumedQuantity`, `ConsumedUnit`,
   `Tags`) remain as currently implemented.
2. **Do not introduce or promote any new mapping** until the required evidence is reviewed
   and approved through the clarification register (A1–A11).
3. Keep the **4 period fields conditionally derivable and pending** until A11 is confirmed.
4. Keep the **9 semantically blocked fields pending** until their specific evidence gaps
   are closed; keep the **3 absent-data fields unavailable** until new data or an approved
   derivation exists.
5. `ServiceCategory` is the only pending field with sufficient source/enum evidence for a
   potential team decision; it still requires explicit approval of the 7-value lookup and
   `Container`/`Serverless` handling.
6. Record every approval decision with its evidence and date; never mark a field approved
   solely because a candidate column exists.

### 6.3 Additional data-quality tests

- Continue read-only checks for **null vs empty vs whitespace-only** values when the dataset
  or source refresh changes; keep the exact counts separate.
- Add/maintain checks for full-row duplicates and composite-key uniqueness
  (`(date, cloud_provider, account_id, project_id)` as verified for the billing row key).
- Add/maintain cost-range checks (no negative costs/budgets; zero/null budget amounts),
  formula tolerance checks (`net_cost = list_cost − discount_amount`), and budget-utilization
  ratio checks.
- Add/maintain date-coverage checks (365 dates, 150 rows/day, no gaps), currency distribution
  (`USD`), provider distribution (AWS 18,250 / Azure 18,122 / GCP 18,378), and identifier
  reuse observations.
- Extend tag validation to duplicate tag keys and full tag-value consistency against source
  columns (currently not fully audited).
- Re-run summary reconciliation (daily 24,446 groups; monthly 360 groups) whenever summary
  datasets are refreshed, and document shared data locations.
- Re-run the confirmed-mappings validation suite (currently 15/15 on the 10-column partial
  projection) after any approved mapping or pipeline change.

### 6.4 Validation before implementing further mappings

1. Obtain written evidence/approval for each clarification item (A1–A11) from the mentor /
   team lead.
2. Update mapping documentation/registry only after approval, preserving traceability to the
   evidence and decision.
3. Implement approved mappings in a reviewed change, keeping the raw dataset read-only and
   preserving existing confirmed mappings.
4. Re-validate row count, schema, nullability, formats, cost totals, accepted values,
   derivations, edge cases (month-end/year-end dates, zero/missing values) and deterministic
   output before exposing any new field.
5. Do not implement conditionally derivable or unavailable fields until their blockers are
   cleared.

---

## 7. Conclusion

The raw billing dataset is **structurally clean** on the checks supported by project
evidence and Day 4 verification: 54,750 rows × 40 columns; zero missing/null values, zero
empty strings, zero whitespace-only cells and zero duplicate rows; complete 2023 daily
coverage (365 dates, 150 rows/day); USD everywhere; provider distribution AWS 18,250,
Azure 18,122, GCP 18,378; validated net-cost and budget-utilization formulas; and
reconciled cost totals across the main, daily and monthly datasets. These findings support
using the dataset for analytics and for the confirmed partial FOCUS projection.

However, the FOCUS 1.2 review remains **partial**:

- Only **5 of 21 mandatory fields are currently available** and covered by confirmed
  mappings: `BillingAccountId`, `BillingCurrency`, `Provider`, `ServiceName`, `ListCost`.
- **4 mandatory fields are conditionally derivable but pending approval** (period fields).
- **12 mandatory fields are unavailable** (9 blocked by semantic verification and 3 blocked
  by absent source data).
- 10 confirmed mappings are unchanged; no pending field has been approved or implemented by
  this review.

Therefore, the current output must be described as a **partial FOCUS 1.2 projection** and
must **not** be called fully FOCUS 1.2 compliant. Full conformance would require evidence,
approvals and possibly new source fields for all 21 mandatory fields, followed by complete
validation.

---

*Prepared 2026-12-31 from existing verified project reports, FOCUS gap/mapping review
documentation, the confirmed-mappings validation evidence, and a read-only verification of
`data/raw/cloud_budget_2023_dataset.csv`. This is a documentation-only review; no production
SQL, Python, tests, datasets, database files, mappings or existing reports/documents were
modified.*
