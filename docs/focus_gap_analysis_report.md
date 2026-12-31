# FOCUS 1.2 Gap Analysis Report

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2026-12-14
**Branch:** `dharaniya-phase2`
**FOCUS version analysed:** **1.2** (as stated in `FOCUS_mapping.md`; no version change proposed)
**Status:** Analysis only — no production code, mappings, or data were modified.

---

## 1. Purpose and scope

This report answers one question: **how far is the current FinOpsFlow dataset from a
FOCUS 1.2–conformant Cost and Usage dataset, and exactly what is missing?**

It covers only the **21 mandatory columns** of the FOCUS 1.2 Cost and Usage dataset.
Conditional, Recommended and Optional columns are out of scope, except where they are
already implemented and must be preserved.

Every field is classified into exactly one category: **Available**, **Derivable**, or
**Unavailable**. No field is called "derivable" unless a deterministic calculation can be
performed from columns that actually exist in the dataset.

> A **Derivable (conditional)** field is still in the Derivable category. The
> "(conditional)" qualifier means the calculation exists but depends on an unconfirmed
> convention, so the field must not be implemented yet.

---

## 2. Sources inspected

| Source | Location | What it contributed |
|---|---|---|
| FOCUS mapping document | `FOCUS_mapping.md` (repo root) | Team's mapping decisions; states **FOCUS 1.2** |
| Official FOCUS 1.2 schema | `focus.finops.org/docs/specification/v1-2/columns/` | 57 columns; **21 Mandatory**, 4 Recommended, 32 Conditional |
| Phase 1 dataset inspection | `docs/phase1_dataset_inspection.md` | Shape, types, coverage, formula validation |
| Phase 1 profiling report | `reports/data_profiling_report.md` | Independent profiling results |
| SQL validation report | `reports/data_validation_report.md` | Reconciliation and data-quality checks |
| Phase 2 implementation | `src/fineopsflow/` (`mappings.py`, `pipeline.py`, `validation.py`, `config.py`) | The 10 approved mappings actually executed |
| Phase 2 validation report | `docs/focus_validation_report.md` | 15/15 checks passing on the partial projection |
| Raw dataset (read-only) | `data/raw/cloud_budget_2023_dataset.csv` | 54,750 × 40; used to test derivation validity |

> **Repository gap noted:** the repository does **not** contain a vendored copy of the
> FOCUS 1.2 specification. `FOCUS_mapping.md` references it, and the 21 mandatory fields
> in this report were verified against the official FOCUS 1.2 column index. If the mentor
> expects an offline schema reference in the repo, one should be added under `docs/spec/`.

---

## 3. Category definitions

| Category | Definition used in this report |
|---|---|
| **Available** | The dataset already contains the required information in a column whose meaning is agreed. Only a rename / format check is needed. |
| **Derivable** | The dataset does **not** contain the field, but a deterministic formula over existing, verified columns produces it — no external data and no guesswork. |
| **Unavailable** | No column exists and no valid calculation is possible from the dataset alone. Producing the field would require missing data or an unapproved assumption. |

### Classification notes (applying the "no assumption" rule)

- Dates (`ChargePeriod*`, `BillingPeriod*`) are **conditionally derivable** because every
  record has a complete `date` value: 54,750 rows, 365 distinct dates, 150 rows per day,
  all 12 months complete (28/30/31-day months = 4,200 / 4,500 / 4,650 rows). The formulas
  need no external input, but they remain conditional until the mentor confirms daily
  charge-period semantics, the UTC timezone and calendar-month billing periods.
- `ChargeCategory` is **not** treated as Derivable. The dataset has no charge-type column,
  so writing the constant `Usage` would be an *assumption about the data*, not a
  calculation. It stays Unavailable pending mentor confirmation.
- `PricingQuantity` / `PricingUnit` are **not** treated as Derivable. The dataset has
  `usage_quantity` / `usage_unit`, but nothing proves that consumed quantity equals
  *priced* quantity, and the raw unit strings (`GB-month`, `request-million`, …) have not
  been validated against FOCUS unit formats.
- `BilledCost` / `ContractedCost` / `EffectiveCost` are **not** treated as Available even
  though `net_cost` and `amortized_cost` exist, because their FOCUS semantics are
  unverified (no invoice exists to reconcile against).

---

## 4. Summary

| Category | Count | Share of 21 mandatory fields |
|---|---:|---:|
| **Available** | **5** | 23.8 % |
| **Derivable** (conditional) | **4** | 19.0 % |
| **Unavailable** | **12** | 57.1 % |
| **Total mandatory fields** | **21** | 100 % |

| Implementation status | Count |
|---|---:|
| Mandatory fields already emitted by the Phase 2 pipeline | **5** |
| Mandatory fields conditionally derivable, not yet implemented | **4** |
| Mandatory fields blocked (clarification / missing data) | **12** |
| **FOCUS 1.2 conformance achieved** | **No** |

---

## 5. Master table — all 21 mandatory FOCUS 1.2 fields

| # | FOCUS 1.2 field | Mandatory | Category | Source dataset column | Derivation formula | Reason if unavailable | Mentor clarification required |
|---:|---|:---:|---|---|---|---|:---:|
| 1 | `BilledCost` | Yes | **Unavailable** | candidate: `net_cost` | — | No invoice exists to prove `net_cost` is the invoiced amount (discounts applied, upfront charges excluded) | **Yes** |
| 2 | `BillingAccountId` | Yes | **Available** | `account_id` | — | — | No |
| 3 | `BillingAccountName` | Yes | **Unavailable** | — | — | No human-readable account name or alias exists; `acct-001` is an opaque code | **Yes** |
| 4 | `BillingCurrency` | Yes | **Available** | `currency` | — | — | No |
| 5 | `BillingPeriodEnd` | Yes | **Derivable** (conditional) | `date` | first day of the month **after** `date`, `00:00:00Z` | — | **Yes** (timezone/period convention) |
| 6 | `BillingPeriodStart` | Yes | **Derivable** (conditional) | `date` | first day of the month of `date`, `00:00:00Z` | — | **Yes** (timezone/period convention) |
| 7 | `ChargeCategory` | Yes | **Unavailable** | — | — | No charge-type column; `Usage` for every row would be an assumption | **Yes** |
| 8 | `ChargeClass` | Yes | **Unavailable** | — | — | No correction indicator. FOCUS requires `NULL` for rows that are not corrections (and for corrections within the current billing period), and `Correction` for corrections to previously invoiced billing periods. Whether such correction records exist in this dataset is unconfirmed. | **Yes** |
| 9 | `ChargeDescription` | Yes | **Unavailable** | — | — | No description field. FOCUS 1.2 permits `NULL` but states that values SHOULD NOT be null; a meaningful description is preferred. Generating one is an unapproved derivation. | **Yes** |
| 10 | `ChargePeriodEnd` | Yes | **Derivable** (conditional) | `date` | `date + 1 day`, `00:00:00Z` (exclusive end) | — | **Yes** (timezone/period convention) |
| 11 | `ChargePeriodStart` | Yes | **Derivable** (conditional) | `date` | `date`, `00:00:00Z` | — | **Yes** (timezone/period convention) |
| 12 | `ContractedCost` | Yes | **Unavailable** | candidate: `net_cost` | — | No negotiated-price evidence; mapping `net_cost` here is unapproved and would also consume the `BilledCost` candidate | **Yes** |
| 13 | `EffectiveCost` | Yes | **Unavailable** | candidate: `amortized_cost` | — | The amortisation method behind `amortized_cost` is undocumented and unverified | **Yes** |
| 14 | `InvoiceIssuer` | Yes | **Unavailable** | — | — | No invoice issuer / payer entity exists; deriving it from `cloud_provider` would invent a party | **Yes** |
| 15 | `ListCost` | Yes | **Available** | `list_cost` | — | — | No |
| 16 | `PricingQuantity` | Yes | **Unavailable** | candidate: `usage_quantity` | — | Nothing proves priced quantity equals consumed quantity; no unit-price column exists | **Yes** |
| 17 | `PricingUnit` | Yes | **Unavailable** | candidate: `usage_unit` | — | Raw unit strings are not validated against the FOCUS unit format; normalisation rules are undefined | **Yes** |
| 18 | `Provider` | Yes | **Available** | `cloud_provider` | — | — | No |
| 19 | `Publisher` | Yes | **Unavailable** | — | — | No publisher entity exists; equating publisher with provider is an unapproved assumption | **Yes** |
| 20 | `ServiceCategory` | Yes | **Unavailable** | candidate: `service` | — | Requires the exact FOCUS 1.2 enum and an approved lookup from the 7 raw service labels | **Yes** |
| 21 | `ServiceName` | Yes | **Available** | `service` | — | — | No |

---

## 6. Available fields (5)

| FOCUS field | Source | Verified property | Notes |
|---|---|---|---|
| `BillingAccountId` | `account_id` | 10 distinct codes, 0 nulls | **Not unique across providers** — the same 10 codes appear under AWS, Azure and GCP. The identifying key is `(Provider, BillingAccountId)`. |
| `BillingCurrency` | `currency` | 100 % `USD` | Valid ISO 4217 code. |
| `Provider` | `cloud_provider` | 3 values: AWS, Azure, GCP | Raw values preserved. Display-name normalisation (`Amazon Web Services`, …) is pending but is not required for conformance. |
| `ServiceName` | `service` | 7 values, 0 nulls | Values are broad categories (Compute, Storage, Database, …), not provider SKUs. |
| `ListCost` | `list_cost` | Agreed project mapping; Σ = 526,500.2138, 4-dp precision preserved | **Agreed project mapping, not independently verified.** Public list-price semantics have not been confirmed because no provider price list is available. |

All five are already implemented in the Phase 2 pipeline and pass validation checks
V-01…V-15.

---

## 7. Conditionally derivable fields (4)

All four derive from the single `date` column. The dataset was verified as complete and
gap-free before these formulas were accepted.

> **Conditional status:** these fields must **not** be implemented yet. They become
> implementable only after the mentor confirms (a) that one row represents a one-day
> charge period, (b) that dates are UTC, and (c) that the billing period is the calendar
> month.

### Derivation formulas

```text
ChargePeriodStart  = date + "T00:00:00Z"
ChargePeriodEnd    = (date + 1 day) + "T00:00:00Z"          # exclusive end
BillingPeriodStart = first_day_of_month(date) + "T00:00:00Z"
BillingPeriodEnd   = first_day_of_month(date + 1 month) + "T00:00:00Z"
```

### Validity evidence (from the raw dataset)

| Check | Result |
|---|---|
| Rows with a `date` value | 54,750 / 54,750 (0 nulls) |
| Distinct dates | 365 (2023-01-01 → 2023-12-31) |
| Rows per date | exactly 150, every date |
| Missing calendar days | 0 |
| Months covered | 12 / 12 |
| Days per month | 28 → 4,200 rows; 30 → 4,500 rows; 31 → 4,650 rows |

### Edge cases to test when implemented

- `2023-01-31` → `BillingPeriodEnd = 2023-02-01T00:00:00Z`
- `2023-02-28` → `BillingPeriodEnd = 2023-03-01T00:00:00Z`
- `2023-12-31` → `BillingPeriodEnd = 2024-01-01T00:00:00Z`

**Clarification still required:** confirm (a) daily charge-period semantics, (b) that the
daily `date` is UTC midnight, and (c) that the billing period is the calendar month.
Without those confirmations the fields are computable but remain **conditionally
derivable** and must **not** be implemented or emitted.

---

## 8. Unavailable fields (12)

### 8.1 Blocked by semantic verification (9)

A candidate column exists, but using it would require an unapproved interpretation.

| FOCUS field | Candidate column | What is missing |
|---|---|---|
| `BilledCost` | `net_cost` | Invoice-level evidence that `net_cost` is the billed amount |
| `ContractedCost` | `net_cost` | Negotiated-pricing evidence; FOCUS 1.2 makes this mandatory |
| `EffectiveCost` | `amortized_cost` | Documentation of the amortisation method |
| `ChargeCategory` | (none) | A charge-type indicator (usage / credit / tax / adjustment) |
| `ChargeClass` | (none) | Confirmation whether correction rows exist; FOCUS requires `NULL` except for corrections to previously invoiced periods, which must be `Correction` |
| `ChargeDescription` | (none) | An approved rule for a meaningful description; FOCUS permits `NULL` but states values SHOULD NOT be null, so null is not the preferred default |
| `PricingQuantity` | `usage_quantity` | Proof that priced quantity equals consumed quantity |
| `PricingUnit` | `usage_unit` | A validated unit vocabulary and normalisation rules |
| `ServiceCategory` | `service` | The exact FOCUS 1.2 enum and an approved label→category lookup |

### 8.2 Blocked by absent data (3)

| FOCUS field | What is missing |
|---|---|
| `BillingAccountName` | Any human-readable account name or alias |
| `InvoiceIssuer` | Any invoice issuer / payer entity |
| `Publisher` | Any publisher entity |

> These three must **not** be populated with derived strings or with the cloud provider
> name unless the mentor explicitly approves that derivation. Doing so would fabricate
> billing parties.

---

## 9. Previously approved mappings — preserved, unchanged

The Phase 2 implementation currently emits **10 confirmed mappings**. None of them was
modified, removed or reclassified by this analysis.

| # | FOCUS field | Source | FOCUS level | Status |
|---:|---|---|---|---|
| 1 | `BillingAccountId` | `account_id` | Mandatory | Available — implemented |
| 2 | `BillingCurrency` | `currency` | Mandatory | Available — implemented |
| 3 | `Provider` | `cloud_provider` | Mandatory | Available — implemented |
| 4 | `ServiceName` | `service` | Mandatory | Available — implemented |
| 5 | `ListCost` | `list_cost` | Mandatory | Available — implemented |
| 6 | `ResourceType` | `resource_type` | Conditional | Implemented (raw values) |
| 7 | `RegionId` | `region` | Conditional | Implemented (raw values) |
| 8 | `ConsumedQuantity` | `usage_quantity` | Conditional | Implemented (raw values) |
| 9 | `ConsumedUnit` | `usage_unit` | Conditional | Implemented (raw values, not normalised) |
| 10 | `Tags` | `tags` | Conditional | Implemented (JSON conversion) |

**5 of the 21 mandatory fields are covered by these 10 mappings.** The remaining 5
implemented fields are Conditional and do not reduce the mandatory gap.

---

## 10. Partial projection vs. FOCUS-compliant dataset

| Aspect | Current output | Fully compliant dataset |
|---|---|---|
| Mandatory fields present | **5 of 21** | 21 of 21 |
| Charge period / billing period | absent | present |
| Cost columns | `ListCost` only | `BilledCost`, `ContractedCost`, `EffectiveCost`, `ListCost` |
| Charge classification | absent | `ChargeCategory`, `ChargeClass`, `ChargeDescription` |
| Pricing detail | absent | `PricingQuantity`, `PricingUnit` |
| Billing parties | absent | `InvoiceIssuer`, `Publisher`, `BillingAccountName` |
| Conformance claim | **none** | may claim FOCUS 1.2 conformance |

> The Phase 2 output is a **partial FOCUS projection**. It is deliberately not labelled
> compliant, and the validation report states this in plain language. Any communication to
> the mentor, faculty or reviewers must use the phrase **"partial FOCUS 1.2 projection"**,
> not "FOCUS-compliant dataset".

---

## 11. Additional dataset information required from the mentor

### 11.1 Billing and cost semantics

1. **Invoice data** — invoice IDs, invoice totals, or a sample invoice for 2023, so
   `BilledCost` can be reconciled.
2. **`net_cost` definition** — does it include all discounts? Does it exclude upfront and
   recurring commitment charges? Is it pre- or post-amortisation?
3. **`amortized_cost` definition** — which amortisation method is used, and over what
   period?
4. **`list_cost` definition** — is it genuinely the public list price × pricing quantity?
5. **Negotiated pricing** — does any contract or discount schedule exist that would justify
   `ContractedCost`?

### 11.2 Charge classification

6. **Charge-type indicator** — confirm that all 54,750 rows are usage charges, or provide
   the field that distinguishes usage / credit / tax / adjustment / purchase.
7. **Correction records** — confirm whether any correction or retro-adjustment rows exist.
   `ChargeClass` must be `NULL` for rows that are not corrections and for corrections
   within the current billing period; it must be `Correction` only for corrections to
   previously invoiced billing periods.
8. **Description source** — approve a rule for a meaningful `ChargeDescription`. FOCUS
   permits `NULL` but states that values SHOULD NOT be null, so null should not be the
   default.

### 11.3 Pricing and SKU detail

9. **SKU identifiers and meters** — `sku_id`, `sku_meter`, `sku_price_id`.
10. **Unit prices** — list price and contracted price per unit.
11. **Unit vocabulary** — approved mapping from `GB-month`, `vCPU-hours`,
    `request-million`, `DB-hours`, `GB`, `container-hours`, `query-hours` to FOCUS unit
    format.

### 11.4 Account and party identification

12. **Billing account hierarchy** — are the 10 `account_id` values payer accounts or
    sub-accounts? Is `project_id` a sub-account?
13. **Account names** — any human-readable labels for `acct-001` … `acct-010`.
14. **Invoice issuer / publisher** — who issues the invoice, and who publishes the
    service? May they be equated with `cloud_provider`?

### 11.5 Location and service taxonomy

15. **Region semantics** — are the values `RegionId` (machine codes) or `RegionName`
    (display labels)? Why do AWS-style codes appear under Azure and GCP rows?
16. **Service category enum** — approval of a 7-value `service` → FOCUS `ServiceCategory`
    lookup.

### 11.6 Time and completeness

17. **Timezone** — confirm UTC and that one row represents one day at `00:00:00Z`.
18. **Summary datasets: Git vs. local availability** — the daily account summary
    (24,446 rows) and monthly account summary (360 rows) CSVs are **not tracked in
    GitHub** and are **not present in this local working copy**. They **are available in
    the team's local environment**: Sameera successfully loaded and verified both datasets
    (24,446 daily rows and 360 monthly rows). The gap is repository distribution, not data
    availability — a shared location or documented path is still needed so every member
    can reproduce the validation.
19. **Dataset provenance** — confirm whether the data is synthetic or real, and its licence.

---

## 12. Clarification register (traceable to Phase 2 checklist)

| ID | Question | Blocks | Fields affected |
|---|---|---|---|
| A1 | May `net_cost` be used as `BilledCost`? | 1 | `BilledCost` |
| A2 | May `net_cost` also serve as `ContractedCost`? | 1 | `ContractedCost` |
| A3 | Does `amortized_cost` represent effective (amortised) cost? | 1 | `EffectiveCost` |
| A4 | Is a constant `Usage` acceptable for `ChargeCategory`? | 1 | `ChargeCategory` |
| A5 | Do any correction rows exist? If none exist, `ChargeClass` is `NULL` for all rows; otherwise corrections to previously invoiced periods must be `Correction` | 1 | `ChargeClass` |
| A6 | Approve a rule for a meaningful `ChargeDescription` (NULL is permitted but SHOULD NOT be used) | 1 | `ChargeDescription` |
| A7 | `BillingAccountName` — null, or derive from `account_id`? | 1 | `BillingAccountName` |
| A8 | `InvoiceIssuer` / `Publisher` — null, or derive from provider? | 2 | `InvoiceIssuer`, `Publisher` |
| A9 | May `usage_quantity` / `usage_unit` populate `PricingQuantity` / `PricingUnit`? | 2 | `PricingQuantity`, `PricingUnit` |
| A10 | Approve the `service` → `ServiceCategory` lookup? | 1 | `ServiceCategory` |
| A11 | UTC midnight + calendar-month billing period? | 4 | All four period fields |

---

## 13. Impact and recommended next steps

| Priority | Action | Unblocks |
|---:|---|---|
| 1 | Get A11 confirmed, then implement the four period fields | 4 conditionally derivable fields |
| 2 | Get A1–A3 confirmed, then implement the three cost fields | 3 cost fields |
| 3 | Get A10 + the FOCUS enum, then implement `ServiceCategory` | 1 field |
| 4 | Get A4–A6 confirmed, then implement charge classification | 3 fields |
| 5 | Get A9 + unit vocabulary, then implement pricing fields | 2 fields |
| 6 | Request the missing data for accounts, issuer and publisher | 3 fields |

**21 of 21 is only a potential outcome**, not a guarantee. It could be reached only after
mentor clarification **and** additional source information. The existing dataset alone
cannot be assumed to achieve full coverage: three fields (`BillingAccountName`,
`InvoiceIssuer`, `Publisher`) require new source data or an explicitly approved
derivation. Until those are provided, the correct description remains **partial FOCUS 1.2
projection**.

---

*Prepared 2026-12-14. Based on FOCUS 1.2 (May 2025), `FOCUS_mapping.md`, the Phase 1
inspection report, and the Phase 2 implementation. No production file, mapping or dataset
was modified to produce this report.*
