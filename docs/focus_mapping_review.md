# FOCUS 1.2 Mapping Review — 13 Pending Mandatory Fields

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2026-12-16
**Branch:** `dharaniya-phase2`
**FOCUS version analysed:** **1.2** (as stated in `FOCUS_mapping.md`; no version change proposed)
**Document status:** Draft for team lead review — **no mapping in this document is approved or implemented**

---

## 1. Purpose

This draft reviews the **13 mandatory FOCUS 1.2 fields that are still awaiting approval** in the
FinOpsFlow project. For each field it records:

- the possible source column (if any),
- the proposed FOCUS mapping,
- a short technical justification,
- the approval status.

It also states **how the 13 fields were identified**, separates direct candidates from derivations
and rule-based proposals, lists the unavailable fields, and records the assumptions and evidence
behind every proposal.

> Nothing in this document is a decision. Every proposal below requires an explicit documented team decision
> before it may be implemented in `src/fineopsflow/`.

---

## 2. Sources inspected for this review

| Source | Location | What it contributed |
|---|---|---|
| Source mappings | `src/fineopsflow/mappings.py` | The 10 approved mappings and the unresolved-field registry |
| Configuration | `src/fineopsflow/config.py` | `FOCUS_VERSION = "1.2"`, required source columns, output columns |
| FOCUS mapping document | `FOCUS_mapping.md` (repo root) | Team's initial mapping decisions and candidate columns |
| Gap analysis report | `docs/focus_gap_analysis_report.md` | 21 mandatory fields classified Available / Derivable / Unavailable |
| Dataset inspection | `docs/phase1_dataset_inspection.md` | Shape, types, coverage, formula validation |
| Profiling report | `reports/data_profiling_report.md` | Independent dataset observations |
| Validation report | `reports/data_validation_report.md` | SQL reconciliation and data-quality checks |
| Raw dataset (read-only) | `data/raw/cloud_budget_2023_dataset.csv` | 54,750 rows × 40 columns — used only to confirm column existence and statistics |
| Official FOCUS 1.2 specification | `https://focus.finops.org/docs/specification/v1-2/columns/` | Field definitions, allowed values and feature levels referenced in §11 |

---

## 3. The exact 13 pending fields

### 3.1 Where the number comes from

`src/fineopsflow/mappings.py` defines `UNRESOLVED_MANDATORY_FIELDS` with **16 entries**:

| Registry status | Count | Meaning |
|---|---:|---|
| `awaiting approval` | **13** | Pending fields — the subject of this review |
| `unavailable` | 3 | No valid source exists — outside this review |

The gap analysis report reaches the same 13 by a different route:
**21 mandatory fields = 5 Available + 4 Derivable (conditional) + 12 Unavailable**, where the
12 Unavailable split into **9 "blocked by semantic verification"** + **3 "blocked by absent data"**.
The pending set is therefore **4 + 9 = 13**.

### 3.2 The 13 pending fields

| # | FOCUS 1.2 field | Questions (register ID) |
|---:|---|---|
| 1 | `BilledCost` | A1 |
| 2 | `ContractedCost` | A2 |
| 3 | `EffectiveCost` | A3 |
| 4 | `ChargeCategory` | A4 |
| 5 | `ChargeClass` | A5 |
| 6 | `ChargeDescription` | A6 |
| 7 | `ChargePeriodStart` | A11 |
| 8 | `ChargePeriodEnd` | A11 |
| 9 | `BillingPeriodStart` | A11 |
| 10 | `BillingPeriodEnd` | A11 |
| 11 | `PricingQuantity` | A9 |
| 12 | `PricingUnit` | A9 |
| 13 | `ServiceCategory` | A10 |

### 3.3 Reconciliation note (no 13th field invented)

`FOCUS_mapping.md` was written before the 5 mandatory mappings were approved and uses a different
split: **11 fields "no direct source column identified" + 10 fields "possible mappings requiring
validation" = 21**. It does not itself contain a 13-item list. The 13-item list is unambiguous from
`mappings.py` and matches the gap report exactly. No additional field was added to reach 13.

### 3.4 Explicitly outside the 13

| FOCUS 1.2 field | Registry status | Why |
|---|---|---|
| `BillingAccountName` | `unavailable` | No account name or alias column exists (A7) |
| `InvoiceIssuer` | `unavailable` | No invoice issuer / payer entity exists (A8) |
| `Publisher` | `unavailable` | No publisher entity exists (A8) |

---

## 4. Existing approved mappings — unchanged by this review

The Phase 2 pipeline emits **10 approved mappings**. None of them is modified, reclassified or
reopened here.

| # | FOCUS field | Source column | FOCUS level | Status |
|---:|---|---|---|---|
| 1 | `BillingAccountId` | `account_id` | Mandatory | Approved — implemented |
| 2 | `BillingCurrency` | `currency` | Mandatory | Approved — implemented |
| 3 | `Provider` | `cloud_provider` | Mandatory | Approved — implemented |
| 4 | `ServiceName` | `service` | Mandatory | Approved — implemented |
| 5 | `ListCost` | `list_cost` | Mandatory | Approved — implemented |
| 6 | `ResourceType` | `resource_type` | Conditional | Approved — implemented |
| 7 | `RegionId` | `region` | Conditional | Approved — implemented |
| 8 | `ConsumedQuantity` | `usage_quantity` | Conditional | Approved — implemented |
| 9 | `ConsumedUnit` | `usage_unit` | Conditional | Approved — implemented |
| 10 | `Tags` | `tags` | Conditional | Approved — implemented |

**5 of the 21 mandatory fields are covered by these 10 mappings** (rows 1–5). The other 5 are
Conditional.

---

## 5. Mapping review table — the 13 pending fields

Official FOCUS 1.2 definitions for the fields discussed below are linked in §11.

| # | FOCUS Field | Possible Source Column | Proposed Mapping | Justification | Approval Status |
|---:|---|---|---|---|---|
| 1 | `BilledCost` | `net_cost` | `BilledCost = net_cost` | FOCUS `BilledCost` is the charge serving as the basis for invoicing, inclusive of reduced rates and discounts, while excluding amortisation of relevant prepaid purchases. `net_cost = list_cost - discount_amount` is mathematically validated for all 54,750 rows (within $0.0001), but this proves only the arithmetic relationship, not invoice-level `BilledCost` semantics. Invoice reconciliation evidence is missing. | **Pending — requires team lead review (A1)** |
| 2 | `ContractedCost` | `net_cost` | `ContractedCost = net_cost` | FOCUS `ContractedCost` is calculated as `ContractedUnitPrice × PricingQuantity` and represents negotiated/contracted pricing; it defaults to `ListCost` when negotiated discounts do not apply. `net_cost` alone does not establish either the contracted unit price or the pricing quantity. Using the same `net_cost` candidate for both `BilledCost` and `ContractedCost` creates an unresolved semantic conflict. | **Pending — requires team lead review (A2)** |
| 3 | `EffectiveCost` | `amortized_cost` | `EffectiveCost = amortized_cost` | FOCUS `EffectiveCost` includes applicable reduced rates, discounts and the proportional amortised portion of relevant prepaid purchases allocated to eligible charges. The calculation method behind `amortized_cost` is undocumented, so its name and observed values (mean 6.4726; always below `net_cost`, ratio 0.5165–0.9997) are insufficient to prove FOCUS compliance. | **Pending — requires team lead review (A3)** |
| 4 | `ChargeCategory` | *(none)* | Constant `Usage` for all 54,750 rows | FOCUS `ChargeCategory` identifies the nature of how a charge is billed and has five official values: `Usage`, `Purchase`, `Tax`, `Credit`, `Adjustment`. No charge-type column exists. Non-negative cost measures and complete daily coverage (365 dates × 150 rows) do not prove that every row is `Usage`: the absence of visible negative, credit or adjustment rows is not evidence of charge type. The constant `Usage` proposal is therefore an unapproved assumption. | **Pending — requires team lead review (A4); no source column** |
| 5 | `ChargeClass` | *(none)* | Constant `NULL` for all rows; if correction rows exist, `Correction` only for corrections to previously invoiced billing periods | FOCUS 1.2: mandatory; **MUST** be `NULL` for rows that are not corrections and for corrections within the current billing period; **MUST** be `Correction` for corrections to previously invoiced billing periods. The dataset contains no correction indicator; the team must determine whether any such records exist. | **Pending — requires team lead review (A5); no source column** |
| 6 | `ChargeDescription` | *(none — textual rule)* | Rule: `"{service} - {resource_type}"` (e.g. `Storage - ObjectStorage`), **or** `NULL` if the team decides | No description field exists. FOCUS 1.2 permits `NULL` but states values **SHOULD NOT** be null; a meaningful description is preferred. Generated text is a synthetic rule, not source data, so the rule must be approved. | **Pending — requires team lead review (A6); no source column** |
| 7 | `ChargePeriodStart` | `date` | `date` at `00:00:00Z` (ISO 8601 timestamp) | `date` is complete: 365 distinct days, 150 rows/day, 0 nulls, covering 2023-01-01 → 2023-12-31. FOCUS requires a Date/Time; daily granularity implies a midnight boundary. Timezone and granularity confirmation is still required. | **Pending — requires team lead review (A11)** |
| 8 | `ChargePeriodEnd` | `date` | `(date + 1 day)` at `00:00:00Z` — exclusive end | FOCUS charge periods are half-open `[Start, End)`. One row per date with 150 rows/day supports a 1-day period. Boundary check: 2023-12-31 → 2024-01-01T00:00:00Z. | **Pending — requires team lead review (A11)** |
| 9 | `BillingPeriodStart` | `date` | First day of the calendar month of `date`, `00:00:00Z` | FOCUS defines `BillingPeriodStart` as the inclusive start bound of the actual billing period; it does not require every billing period to be a calendar month. The dataset's daily coverage and 12 complete months (28-day → 4,200 rows, 30-day → 4,500, 31-day → 4,650) do not establish the provider's billing cycle. The calendar-month derivation remains conditional on team lead confirmation. | **Pending — requires team lead review (A11)** |
| 10 | `BillingPeriodEnd` | `date` | First day of the following month, `00:00:00Z` — exclusive | FOCUS defines `BillingPeriodEnd` as the exclusive end bound of the actual billing period. The calendar-month boundary is an assumption, not evidence from the data; it remains conditional on team lead confirmation. Boundary check: 2023-12-31 → 2024-01-01T00:00:00Z. | **Pending — requires team lead review (A11)** |
| 11 | `PricingQuantity` | `usage_quantity` | `PricingQuantity = usage_quantity` | Numeric and complete (min 2.3163, max 285.3471, mean 83.9565). However `usage_quantity` is a **consumed** quantity; no unit-price column exists to prove priced quantity equals consumed quantity. Using it here also assumes the same column can serve `ConsumedQuantity` (already approved) simultaneously. | **Pending — requires team lead review (A9)** |
| 12 | `PricingUnit` | `usage_unit` | `PricingUnit = usage_unit` — raw values, **not normalised** | 7 values: `DB-hours`, `GB`, `GB-month`, `container-hours`, `query-hours`, `request-million`, `vCPU-hours`. FOCUS unit-format normalisation has not been performed; an approved unit vocabulary is required. | **Pending — requires team lead review (A9)** |
| 13 | `ServiceCategory` | `service` | Lookup from the 7 `service` values (`Analytics`, `Compute`, `Container`, `Database`, `Networking`, `Serverless`, `Storage`) to the FOCUS 1.2 `ServiceCategory` enum | `service` is a category label, not a SKU. FOCUS `ServiceCategory` has 19 allowed values (listed in §6); each service should map to the single category that best represents its primary purpose. The seven source `service` labels are only candidates for classification. The 7-to-N lookup is not finalised or implemented and remains pending team lead approval. | **Pending — requires team lead review (A10)** |

**Every one of the 13 rows is pending.** No row in this table is implemented.

---

## 6. Classification of the 13 proposals

### A. Directly available candidate source columns (5 fields) — semantics unverified

| FOCUS field | Candidate column | Evidence from the dataset |
|---|---|---|
| `BilledCost` | `net_cost` | post-discount formula validated; invoice-level `BilledCost` semantics unproven |
| `ContractedCost` | `net_cost` | same column — unresolved conflict with `BilledCost`; no contracted unit price or pricing quantity evidence |
| `EffectiveCost` | `amortized_cost` | always below `net_cost`; amortisation method undocumented |
| `PricingQuantity` | `usage_quantity` | numeric, 2.3163–285.3471 |
| `PricingUnit` | `usage_unit` | 7 raw unit strings |

> `ServiceCategory` also reads `service`, but through an enum lookup rather than a direct copy.

`BilledCost` and `ContractedCost` each require their own separate semantic validation and supporting evidence; neither is confirmed from `net_cost` alone.

### B. Possible derivations from existing columns (4 fields)

All four derive deterministically from `date`. They are **conditionally derivable** — not
implemented — until the team validates and approves the daily charge-period semantics, UTC timezone
and calendar-month billing periods. FOCUS does not require every billing period to be a calendar
month, and the dataset's 12 complete months show only data coverage, not the provider's actual
billing cycle; the calendar-month rule therefore remains conditional.

| FOCUS field | Formula |
|---|---|
| `ChargePeriodStart` | `date` + `T00:00:00Z` |
| `ChargePeriodEnd` | `(date + 1 day)` + `T00:00:00Z` (exclusive end) |
| `BillingPeriodStart` | first day of month of `date` + `T00:00:00Z` |
| `BillingPeriodEnd` | first day of next month + `T00:00:00Z` |

### C. Mappings requiring team lead review — rule-based, no source column (3 fields)

| FOCUS field | Proposed rule |
|---|---|
| `ChargeCategory` | constant `Usage` for every row (one of the five official values: `Usage`, `Purchase`, `Tax`, `Credit`, `Adjustment`) |
| `ChargeClass` | constant `NULL` for every row (or `Correction` where FOCUS requires it) |
| `ChargeDescription` | derived text `"{service} - {resource_type}"`, or `NULL` |

Non-negative costs and complete daily coverage do not prove that every row is a `Usage` charge; the
constant `Usage` proposal remains an unapproved assumption.

`ChargeClass` must remain unassigned until the team confirms whether correction rows exist; no `Correction` value is applied to any dataset row.

### D. Unavailable fields with no valid source — **none inside the 13**

The fields with no valid source are the three listed in §3.4 (`BillingAccountName`,
`InvoiceIssuer`, `Publisher`), which are outside this 13-field review.

### Official FOCUS 1.2 ServiceCategory Allowed Values

FOCUS 1.2 defines **19** allowed `ServiceCategory` values. The exact spelling is significant —
for example, the allowed value is `Databases` (plural), not `Database`.

| # | Allowed value |
|---:|---|
| 1 | AI and Machine Learning |
| 2 | Analytics |
| 3 | Business Applications |
| 4 | Compute |
| 5 | Databases |
| 6 | Developer Tools |
| 7 | Multicloud |
| 8 | Identity |
| 9 | Integration |
| 10 | Internet of Things |
| 11 | Management and Governance |
| 12 | Media |
| 13 | Migration |
| 14 | Mobile |
| 15 | Networking |
| 16 | Security |
| 17 | Storage |
| 18 | Web |
| 19 | Other |

**Official reference:** https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/service-category/

Each service should map to the **single** category that best represents its primary purpose. The
seven source `service` labels (`Analytics`, `Compute`, `Container`, `Database`, `Networking`,
`Serverless`, `Storage`) are only **candidates** for classification — they do not form a final
lookup. No 7-to-N lookup is finalised or implemented in this document, and `ServiceCategory`
remains pending team lead approval (A10).

---

## 7. Evidence and assumptions

### 7.1 Evidence actually observed in the dataset

| Fact | Value |
|---|---|
| Rows × columns | 54,750 × 40 |
| Missing values / duplicate rows | 0 / 0 |
| `date` | 365 distinct days, 2023-01-01 → 2023-12-31, exactly 150 rows/day, 12/12 months complete |
| `service` | 7 values (Analytics, Compute, Container, Database, Networking, Serverless, Storage) |
| `resource_type` | 9 values (BlockStorage, DataWarehouse, KubernetesCluster, LambdaFunction, LoadBalancer, NoSQL, ObjectStorage, RDS, VM) |
| `usage_unit` | 7 values (listed in row 12) |
| `net_cost = list_cost - discount_amount` | holds for all rows within $0.0001 (40,940 exact; 13,810 differ by $0.0001) |
| `amortized_cost` | always below `net_cost`; never equal (ratio 0.5165–0.9997); calculation method undocumented |
| `on_demand_cost` | 3,584 zero values; always below `net_cost` — **not a candidate for any of the 13** |
| `budget_utilization_pct`, `cost_variance_*`, `discount_rate_pct` | stored as 0–1 fractions, not percentages |
| Charge-type indicator (for `ChargeCategory`) | **Not present** — none of the 40 source columns records how a charge is billed |
| Invoice, contract or unit-price evidence (for `BilledCost`, `ContractedCost`) | **Not present** — no invoice ID, contract, unit price or pricing-quantity column exists |
| Provider billing-cycle documentation (for `BillingPeriod*`) | **Not present** — the dataset records daily rows, not the provider's billing-period definition |

### 7.2 Assumptions requiring confirmation (none is asserted as fact)

| ID | Assumption | Fields affected |
|---|---|---|
| A1 | `net_cost` is the invoiced (billed) amount — invoice reconciliation evidence is missing | `BilledCost` |
| A2 | `net_cost` represents negotiated / contracted pricing — no contracted unit price or pricing quantity evidence exists | `ContractedCost` |
| A3 | `amortized_cost` follows FOCUS effective-cost amortisation — its calculation method is undocumented | `EffectiveCost` |
| A4 | Every row is a charge of nature `Usage` (constant `Usage` acceptable) — not provable from non-negative costs or daily coverage | `ChargeCategory` |
| A5 | No correction rows exist, so `ChargeClass` may be `NULL` | `ChargeClass` |
| A6 | A derived description is acceptable (or `NULL` is acceptable) | `ChargeDescription` |
| A9 | Consumed quantity equals priced quantity; raw units are usable or mappable | `PricingQuantity`, `PricingUnit` |
| A10 | A `service` → `ServiceCategory` classification using the 19 official values is correct | `ServiceCategory` |
| A11 | Dates are UTC midnight; 1-day charge period; billing period is a calendar month — coverage does not establish the provider billing cycle | all four period fields |

### 7.3 Conflicts and open points flagged (not resolved here)

1. **`net_cost` → both `BilledCost` and `ContractedCost`** — unresolved semantic conflict: FOCUS `ContractedCost` is `ContractedUnitPrice × PricingQuantity`, which `net_cost` alone cannot evidence.
2. **`usage_quantity` → `PricingQuantity` while already mapped as `ConsumedQuantity`** — assumes
   consumed quantity equals priced quantity; no unit-price column exists.
3. **`ServiceCategory` classification is unresolved** — no 7→N lookup is approved; the 19 official values include `Databases` (not `Database`), and `Container` / `Serverless` have no exact one-to-one value, so each source label must be classified by primary purpose.
4. **Calendar-month billing period is an assumption** — FOCUS does not require calendar-month periods, and 12 complete months of daily data do not establish the provider's billing cycle.

---

## 8. Team review requirements

| ID | Team decision / review question | Fields | Count |
|---|---|---|---:|
| A1 | May `net_cost` be used as `BilledCost`? (invoice reconciliation evidence is missing) | `BilledCost` | 1 |
| A2 | Is there evidence that `net_cost` represents contracted pricing, given that FOCUS `ContractedCost` requires `ContractedUnitPrice × PricingQuantity`? | `ContractedCost` | 1 |
| A3 | Does `amortized_cost` represent FOCUS effective cost? (calculation method undocumented) | `EffectiveCost` | 1 |
| A4 | Is a constant `Usage` acceptable for `ChargeCategory`? (official values: `Usage`, `Purchase`, `Tax`, `Credit`, `Adjustment`) | `ChargeCategory` | 1 |
| A5 | Do any correction rows exist? If none, `ChargeClass` is `NULL` for all rows; otherwise corrections to previously invoiced periods must be `Correction` | `ChargeClass` | 1 |
| A6 | Approve a rule for a meaningful `ChargeDescription` (`NULL` is permitted but SHOULD NOT be used) | `ChargeDescription` | 1 |
| A9 | May `usage_quantity` / `usage_unit` populate `PricingQuantity` / `PricingUnit`? | `PricingQuantity`, `PricingUnit` | 2 |
| A10 | Approve a `service` → `ServiceCategory` classification using the 19 official values? (only candidate labels are proposed; no lookup is finalised) | `ServiceCategory` | 1 |
| A11 | UTC midnight + 1-day charge period + actual billing cycle (calendar month?) | 4 period fields | 4 |

**Total blocked on decisions: 13 fields across 9 questions.**

For completeness, the three fields outside this review need separate inputs:
`BillingAccountName` (A7), `InvoiceIssuer` (A8), `Publisher` (A8). They must not be populated
from invented values or from the cloud-provider name without explicit approval.

---

## 9. Unavailable mappings (outside the 13)

| FOCUS 1.2 field | Registry status | Reason unavailable |
|---|---|---|
| `BillingAccountName` | `unavailable` | No human-readable account name or alias column exists; `acct-001` is an opaque code |
| `InvoiceIssuer` | `unavailable` | No invoice issuer / payer entity exists in the data |
| `Publisher` | `unavailable` | No publisher entity exists in the data |

---

## 10. Document history and scope confirmations

| Item | Status |
|---|---|
| Approved mappings changed | **No** — 10 mappings remain exactly as approved |
| Production code modified | **No** |
| Tests modified | **No** |
| Datasets modified | **No** |
| Other documentation modified | **No** |
| FOCUS spec version changed | **No** — remains 1.2 |
| Status | Draft — awaiting team review and documented decisions; not approved for implementation |

---

## 11. Official FOCUS 1.2 references

All field definitions and allowed values cited in this document were checked against the official
FOCUS 1.2 specification:

| Ref | FOCUS 1.2 field | Official reference |
|---|---|---|
| R1 | `BilledCost` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/billed-cost/ |
| R2 | `ContractedCost` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/contracted-cost/ |
| R3 | `EffectiveCost` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/effective-cost/ |
| R4 | `ChargeCategory` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/charge-category/ |
| R5 | `BillingPeriodStart` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/billing-period-start/ |
| R6 | `BillingPeriodEnd` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/billing-period-end/ |
| R7 | `ServiceCategory` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/service-category/ |

The FOCUS 1.2 column index (`https://focus.finops.org/docs/specification/v1-2/columns/`) was used
to confirm feature levels (Mandatory / Conditional / Recommended).

---

*Prepared 2026-12-16 from `src/fineopsflow/mappings.py`, `src/fineopsflow/config.py`,
`FOCUS_mapping.md`, `docs/focus_gap_analysis_report.md`, the Phase 1 inspection/profiling
reports and the read-only raw dataset. No production file, mapping, test or dataset was
modified to produce this draft.*
