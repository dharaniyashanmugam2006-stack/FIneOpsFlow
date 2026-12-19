# FOCUS 1.2 Pending Mapping Review

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2026-12-19
**Branch:** `dharaniya-focus-pending-review` (base: `naseema`)
**FOCUS version reviewed:** **1.2** (as stated in `FOCUS_mapping.md`; no version change proposed)
**Document status:** Review draft for team/mentor — **10 confirmed mappings unchanged; all 13 pending mappings remain Pending; no mapping is approved or implemented by this document**

---

## 1. Objective and scope

This review re-examines the **13 mandatory FOCUS 1.2 fields that are still Pending** in the
FinOpsFlow project. For each pending field it verifies, against the actual source dataset and
the official FOCUS 1.2 specification:

- the proposed source column or derivation,
- the source-field evidence (values, formats, coverage),
- the official FOCUS 1.2 definition requirement,
- whether the proposal is supported by that evidence,
- the missing evidence or clarification required,
- the approval status and a recommendation.

**In scope:** the 13 pending mappings only.

**Out of scope:** approving or implementing any pending mapping, modifying the confirmed-only
pipeline, the 10 confirmed mappings, production code, tests, configuration or datasets, or
claiming full FOCUS 1.2 compliance.

### Sources inspected

**Verification baseline:** findings were re-checked read-only against `origin/naseema` at commit `9c62947efd0aefd0e713f40ad77c2b9feb32a620` (2026-12-19).

| Source | Location | Used for |
|---|---|---|
| Mapping registry | `src/fineopsflow/mappings.py` | 10 confirmed mappings; 13 `awaiting approval` entries; 3 `unavailable` entries |
| Pending review draft | `docs/focus_mapping_review.md` | Current wording, conflicts and pending status |
| Gap analysis | `docs/focus_gap_analysis_report.md` | 21 mandatory fields: 5 Available, 4 Derivable, 12 Unavailable |
| Team mapping document | `FOCUS_mapping.md` | Original candidate columns and validation notes |
| Phase 1 reports | `docs/phase1_dataset_inspection.md`, `reports/data_profiling_report.md`, `reports/data_validation_report.md` | Shape, quality and formula validation |
| Raw dataset (read-only) | `data/raw/cloud_budget_2023_dataset.csv` | Source columns, values, formats and statistics |
| Week 2 evidence (naseema) | `reports/week2_data_audit_report.md`, `reports/account_project_audit.md`, `reports/resource_classification_normalization_audit.md`, `reports/focus_confirmed_mappings_validation_20261218.md` | Dimension audit, service-tag consistency, identifier reuse, resource/service structure, confirmed-mapping validation (15/15) |
| Synthetic EffectiveCost demonstration | `docs/effective_cost_synthetic_demo.md`, `data/synthetic/effective_cost_demo.csv`, `src/fineopsflow/effective_cost_demo.py` | Synthetic allocation demo only — does not establish `amortized_cost` equals FOCUS `EffectiveCost` |
| Synthetic resource mapping reference | `reference/synthetic_resource_mapping.csv`, `src/fineopsflow/resource_normalization.py` | Synthetic candidate labels (`Amazon EC2`, `Azure Virtual Machines`) — not FOCUS source evidence |
| Official FOCUS 1.2 specification | `https://focus.finops.org/docs/specification/v1-2/columns/` | Definitions, feature levels, nullability, allowed values |

---

## 2. Existing confirmed mappings (reference only — unchanged)

The Phase 2 pipeline emits **10 confirmed mappings**. None was modified by this review.

| # | FOCUS 1.2 field | Source column | FOCUS level | Transform | Status |
|---:|---|---|---|---|---|
| 1 | `BillingAccountId` | `account_id` | Mandatory | identity | Confirmed — implemented |
| 2 | `BillingCurrency` | `currency` | Mandatory | identity | Confirmed — implemented |
| 3 | `Provider` | `cloud_provider` | Mandatory | identity (raw values) | Confirmed — implemented |
| 4 | `ServiceName` | `service` | Mandatory | identity | Confirmed — implemented |
| 5 | `ListCost` | `list_cost` | Mandatory | identity (decimal text) | Confirmed — implemented |
| 6 | `ResourceType` | `resource_type` | Conditional | identity (raw values) | Confirmed — implemented |
| 7 | `RegionId` | `region` | Conditional | identity (raw values) | Confirmed — implemented |
| 8 | `ConsumedQuantity` | `usage_quantity` | Conditional | identity (decimal text) | Confirmed — implemented |
| 9 | `ConsumedUnit` | `usage_unit` | Conditional | identity (raw, not normalised) | Confirmed — implemented |
| 10 | `Tags` | `tags` | Conditional | semicolon `k=v` → JSON object | Confirmed — implemented |

- **13 Pending mandatory fields** remain Pending (subject of this review).
- **3 Unavailable mandatory fields** remain unavailable outside this review: `BillingAccountName`,
  `InvoiceIssuer`, `Publisher`.
- **5 of the 21 mandatory fields are covered by these 10 confirmed mappings.**
- **Identifier reuse context (Week 2 audit):** 10 `account_id` values and 15 `project_id` values are reused across providers; each project ID appears in all 30 provider–account combinations. The observed composite identifier is `(cloud_provider, account_id, project_id)`.

---

## 3. Pending mappings summary

| # | FOCUS 1.2 field | Level | Question ID | Approval status |
|---:|---|---|---:|---|
| 1 | `BilledCost` | Mandatory | A1 | **Pending** |
| 2 | `ContractedCost` | Mandatory | A2 | **Pending** |
| 3 | `EffectiveCost` | Mandatory | A3 | **Pending** |
| 4 | `ChargeCategory` | Mandatory | A4 | **Pending** |
| 5 | `ChargeClass` | Mandatory | A5 | **Pending** |
| 6 | `ChargeDescription` | Mandatory | A6 | **Pending** |
| 7 | `ChargePeriodStart` | Mandatory | A11 | **Pending** |
| 8 | `ChargePeriodEnd` | Mandatory | A11 | **Pending** |
| 9 | `BillingPeriodStart` | Mandatory | A11 | **Pending** |
| 10 | `BillingPeriodEnd` | Mandatory | A11 | **Pending** |
| 11 | `PricingQuantity` | Mandatory | A9 | **Pending** |
| 12 | `PricingUnit` | Mandatory | A9 | **Pending** |
| 13 | `ServiceCategory` | Mandatory | A10 | **Pending** |

---

## 4. Comprehensive mapping review table

| # | FOCUS field name | Proposed source column | Source field evidence | Official FOCUS 1.2 requirement | Evidence supporting the mapping | Missing evidence or clarification | Approval status | Recommendation |
|---:|---|---|---|---|---|---|---|---|
| 1 | `BilledCost` | `net_cost` (candidate only) | 54,750/54,750 non-null; decimal; min 0.1447, max 38.0064, mean 7.4517, Σ 407,979.9963. `net_cost = list_cost − discount_amount` verified within $0.0001 on every row (40,940 exact; 13,810 differ by $0.0001). No invoice ID, invoice total or marketplace flag exists. | Mandatory Metric Decimal. Charge serving as the basis for invoicing, inclusive of all reduced rates and discounts, excluding amortisation of relevant purchases (one-time or recurring). MUST NOT be null; valid decimal; 0 for third-party payments (e.g. marketplace); denominated in BillingCurrency; sum of `BilledCost` per `InvoiceId` MUST match the invoice payable amount. | A complete post-discount cost column exists and its arithmetic is internally consistent. This proves only the formula `list_cost − discount_amount`, not invoice-level `BilledCost` semantics. | Invoice reconciliation evidence (`InvoiceId` + payable amount); proof `net_cost` is the invoiced basis and excludes relevant purchase amortisation; confirmation no marketplace rows. | **Pending** (A1) | Requires further evidence |
| 2 | `ContractedCost` | `net_cost` (candidate only) | Same `net_cost` column (54,750 non-null). No `ContractedUnitPrice`, no separate `PricingQuantity`, no contract or negotiated-price schedule (only `discount_amount`, `discount_rate_pct`). `net_cost` is already a candidate for `BilledCost`. | Mandatory Metric Decimal. Must equal `ContractedUnitPrice × PricingQuantity`; defaults to `ListCost` when negotiated discounts do not apply; MUST NOT be null; valid decimal; BillingCurrency; the product MUST match `ContractedCost` when unit price and pricing quantity are non-null and `ChargeClass` is not `Correction`; related-charge rules apply. | A post-discount cost column exists. Nothing supports the required contracted-price × priced-quantity calculation or the default rule. | Contracted unit price, pricing quantity and negotiated-pricing evidence; resolution of the unresolved conflict of using `net_cost` for both `BilledCost` and `ContractedCost`. | **Pending** (A2) | Requires further evidence |
| 3 | `EffectiveCost` | `amortized_cost` (candidate only) | 54,750/54,750 non-null; min 0.1418, max 34.7574, mean 6.4726, Σ 354,375.5043; always below `net_cost` (ratio 0.5165–0.9997, never equal); no zeros. Amortisation method undocumented; no prepaid-purchase schedule or `PricingQuantity`. The supplied synthetic EffectiveCost demo is synthetic only and does not establish that `amortized_cost` equals FOCUS `EffectiveCost`. | Mandatory Metric Decimal. Amortised cost after reduced rates, discounts and the applicable portion of relevant prepaid purchases; amortised portion should be proportional to `PricingQuantity` and time granularity; MUST be 0 when `ChargeCategory` is `Purchase` intended to cover future charges; MUST NOT be null; denominated in BillingCurrency. | The column name and the "always below `net_cost`" pattern are consistent with an amortised cost concept, but name and observed values are not evidence of the required calculation. | Documented calculation method; amortisation schedule / prepaid-purchase records; proportionality to `PricingQuantity` and time granularity; dependency on `ChargeCategory`. | **Pending** (A3) | Requires further evidence |
| 4 | `ChargeCategory` | Constant `Usage` for all 54,750 rows | No charge-type column among the 40 source columns. All cost/usage measures are non-negative; daily grid complete (365 dates × 150 rows); no Purchase/Tax/Credit/Adjustment marker is visible. | Mandatory Dimension String. MUST NOT be null; MUST be one of the 5 allowed values: `Usage`, `Purchase`, `Tax`, `Credit`, `Adjustment`; highest-level classification based on the nature of how the charge is billed. | Non-negative values and complete coverage do not prove every row is `Usage`; all five categories may be positive or negative. No direct evidence exists. | A charge-type indicator, or documented confirmation that all 54,750 rows are `Usage` (and none are `Purchase`, `Tax`, `Credit` or `Adjustment`). | **Pending** (A4) | Requires further evidence |
| 5 | `ChargeClass` | Constant `NULL`; `Correction` only for corrections to previously invoiced billing periods | No correction indicator, no charge type and no invoice-period field among the 40 source columns. | Mandatory Dimension String (allows nulls). MUST be `NULL` when the row is not a correction or is a correction within the current billing period; MUST NOT be null when the row is a correction to a previously invoiced billing period; the only allowed non-null value is `Correction`. | No evidence supports or contradicts the absence of corrections. If the team confirms no correction rows exist, `NULL` for all rows would satisfy the definition. | Confirmation whether any correction rows exist for previously invoiced billing periods; if yes, those records. | **Pending** (A5) | Requires further evidence |
| 6 | `ChargeDescription` | Derived text `"{service} - {resource_type}"` (e.g. `Storage - ObjectStorage`), or `NULL` | No description or purpose field exists; `service` (7 values) and `resource_type` (9 values) are complete; no textual charge summary exists. | Mandatory Dimension String (allows nulls). SHOULD NOT be null; high-level context / self-contained summary of the charge's purpose and price; StringHandling; maximum length SHOULD be provided in the metadata schema. | The two concatenated columns exist, but the resulting text is synthetic and not source data; no evidence it describes the charge's purpose and price. | An approved description rule and expected length, or a source description; FOCUS states values SHOULD NOT be null. | **Pending** (A6) | Requires further evidence |
| 7 | `ChargePeriodStart` | `date` at `00:00:00Z` | `date` complete in all 54,750 rows; 365 distinct dates, 2023-01-01 → 2023-12-31; exactly 150 rows/day; `YYYY-MM-DD` string with no time or timezone field. | Mandatory Dimension Date/Time. MUST NOT be null; MUST conform to DateTimeFormat; inclusive start bound of the effective period of the charge. | A complete daily date exists and is convertible to an ISO 8601 timestamp. UTC midnight and effective-period semantics are assumed, not recorded. | Confirmation that `date` is UTC midnight and represents the effective charge-period start; timezone metadata is absent. | **Pending** (A11) | Requires further evidence |
| 8 | `ChargePeriodEnd` | `(date + 1 day)` at `00:00:00Z` (exclusive) | Same complete daily `date` evidence; one row per date; 150 rows/day; no time or timezone field. | Mandatory Dimension Date/Time. MUST NOT be null; MUST conform to DateTimeFormat; exclusive end bound of the effective period of the charge. | Daily date coverage is compatible with a 1-day interval. The 1-day period and UTC boundary are assumptions. | Confirmation that one row represents a 1-day effective charge period and that the boundary is UTC midnight. | **Pending** (A11) | Requires further evidence |
| 9 | `BillingPeriodStart` | First day of the calendar month of `date`, `00:00:00Z` | 12/12 calendar months complete (28-day → 4,200 rows; 30-day → 4,500; 31-day → 4,650); daily rows only; no billing-cycle metadata. | Mandatory Dimension Date/Time. MUST NOT be null; DateTimeFormat; inclusive start bound of the actual billing period. The definition does not require every billing period to be a calendar month. | Calendar-month coverage shows data exists for every day; it does not establish the provider's billing cycle. | Confirmation of the provider's actual billing-period start (is the billing cycle a calendar month?). | **Pending** (A11) | Requires further evidence |
| 10 | `BillingPeriodEnd` | First day of the following month, `00:00:00Z` (exclusive) | Same as row 9: 12 complete months, 150 rows/day, no billing-cycle metadata. | Mandatory Dimension Date/Time. MUST NOT be null; DateTimeFormat; exclusive end bound of the actual billing period. | Calendar-month end is an assumption derived from the date's month, not evidence of the actual billing period. | Confirmation of the provider's actual billing-period end. | **Pending** (A11) | Requires further evidence |
| 11 | `PricingQuantity` | `usage_quantity` (candidate only) | 54,750/54,750 non-null; decimal; min 2.3163, max 285.3471, mean 83.9565. Already confirmed as `ConsumedQuantity`; no unit-price column and no separate pricing quantity exists. Week 2 audit: all 189 provider–service–resource combinations are populated and every resource type appears under all 7 services (generic labels; official provider validity not verified). | Mandatory Metric Decimal. MUST be null when `ChargeCategory` is `Tax`; MUST NOT be null when `ChargeCategory` is `Usage` or `Purchase` and `ChargeClass` is not `Correction`; MAY be null otherwise. Priced SKU volume based on `PricingUnit`, distinct from `ConsumedQuantity`; product with unit price MUST match the corresponding cost metric when unit price is not null and `ChargeClass` is not `Correction`. | A complete numeric quantity exists, but it is a consumed quantity. Nothing proves consumed quantity equals priced quantity; no unit price exists for the product rule. | Evidence that priced quantity equals `usage_quantity` (or a separate pricing quantity); `ChargeCategory` and `ChargeClass` confirmation; unit prices for the product rule. | **Pending** (A9) | Requires further evidence |
| 12 | `PricingUnit` | `usage_unit` (raw values, not normalised) | 7 distinct values: `DB-hours`, `GB`, `GB-month`, `container-hours`, `query-hours`, `request-million`, `vCPU-hours`; all 7 appear across `resource_type` values; already confirmed as raw `ConsumedUnit`; no price list or invoice unit. Week 2 audit: every provider–resource-type combination contains all 7 service values (27 provider–resource combinations, 189 combinations total, lowest 241 rows); these are generic labels, not provider pricing units. | Mandatory Dimension String (allows nulls). MUST be null when `PricingQuantity` is null; MUST NOT be null when `PricingQuantity` is not null; SHOULD conform to UnitFormat; MUST be semantically equal to the provider-published price-list pricing measurement unit (and invoice unit where provided); distinct from `ConsumedUnit`, often at coarser granularity. | Unit strings exist and are complete, but they are raw, not validated against FOCUS UnitFormat, and not linked to any provider price list. | Provider pricing unit / price list or invoice unit; approved FOCUS UnitFormat normalisation; confirmation consumed unit equals pricing unit. | **Pending** (A9) | Requires further evidence |
| 13 | `ServiceCategory` | Lookup from the 7 `service` values (`Analytics`, `Compute`, `Container`, `Database`, `Networking`, `Serverless`, `Storage`) to the official 19-value FOCUS 1.2 enum | `service` complete in all 54,750 rows; 7 distinct values. Week 2 audit: `tags.service` matches `service` in 54,750/54,750 rows (0 mismatches, 0 missing service tags). Official 19-value enum verified against the FOCUS 1.2 specification. | Mandatory Dimension String. MUST NOT be null; MUST be one of the 19 allowed values; highest-level classification of a service based on its core function; each service should have one and only one category that best aligns with its primary purpose. | The source field is complete and its values map naturally to official allowed values (see §5 candidate lookup). The classification itself requires team approval; `Container` and `Serverless` need confirmation. | Team approval of the 7-to-category lookup, including `Container` and `Serverless`; no lookup is finalised or implemented. | **Pending** (A10) | Potentially ready for team approval |

**EffectiveCost synthetic demo note:** `docs/effective_cost_synthetic_demo.md`, `data/synthetic/effective_cost_demo.csv` and `src/fineopsflow/effective_cost_demo.py` illustrate proportional allocation for a controlled synthetic purchase/usage example (purchase 120.00 → usage 40.00 + 80.00). The demo explicitly states it does not establish that the dataset's `amortized_cost` field is equivalent to FOCUS 1.2 `EffectiveCost`; it is **not** supporting evidence for this mapping (A3 remains Pending).

**Summary: 1 potentially ready for team approval · 12 requiring further evidence · 0 unavailable among the 13.**

---

## 5. Mappings potentially ready for team approval

### 5.1 `ServiceCategory` ← `service` (only field in this category)

This is the only pending mapping for which the source evidence and the official FOCUS 1.2
definition are both complete enough to decide now. It is **not approved and not implemented**;
the team must still approve the 7-value lookup.

Candidate lookup (proposal only):

| Source `service` value | Candidate FOCUS 1.2 `ServiceCategory` | Basis |
|---|---|---|
| `Analytics` | `Analytics` | Official allowed value for data processing, analytics and visualisation |
| `Compute` | `Compute` | Official allowed value for virtual, containerised, serverless or HPC infrastructure |
| `Container` | `Compute` | Official `Compute` description includes containerised infrastructure — **requires confirmation** |
| `Database` | `Databases` | Official allowed value is `Databases` (plural) |
| `Networking` | `Networking` | Official allowed value for network connectivity and management |
| `Serverless` | `Compute` | Official `Compute` description includes serverless infrastructure — **requires confirmation** |
| `Storage` | `Storage` | Official allowed value for storage services |

Official FOCUS 1.2 `ServiceCategory` allowed values (19, verified):
AI and Machine Learning · Analytics · Business Applications · Compute · Databases ·
Developer Tools · Multicloud · Identity · Integration · Internet of Things ·
Management and Governance · Media · Migration · Mobile · Networking · Security · Storage ·
Web · Other.

- Supporting evidence (Week 2 audit): `tags.service` matches `service` in 54,750/54,750 rows with 0 missing service tags; all 7 service values are complete.
- Missing: written team approval of the lookup and confirmation of `Container` and
  `Serverless`.
- Until then the field remains **Pending**.

**No other pending mapping is ready for approval at this stage.**

---

## 6. Mappings requiring further evidence

| Group | FOCUS fields | Evidence gap | Question IDs |
|---|---|---|---|
| Cost semantics | `BilledCost`, `ContractedCost`, `EffectiveCost` | No invoice reconciliation; no contracted unit price / pricing quantity; amortisation method undocumented; `net_cost` conflict between `BilledCost` and `ContractedCost`; synthetic EffectiveCost demo is not evidence of amortisation equivalence | A1, A2, A3 |
| Charge classification | `ChargeCategory`, `ChargeClass`, `ChargeDescription` | No charge-type indicator, no correction records evidence, no source description; FOCUS says `ChargeDescription` SHOULD NOT be null | A4, A5, A6 |
| Period semantics | `ChargePeriodStart`, `ChargePeriodEnd`, `BillingPeriodStart`, `BillingPeriodEnd` | UTC timezone, daily 1-day charge-period semantics and actual billing cycle are unconfirmed | A11 |
| Pricing semantics | `PricingQuantity`, `PricingUnit` | No evidence that consumed quantity = priced quantity; no unit price; no provider price list; raw units not normalised to FOCUS UnitFormat; `ChargeCategory`/`ChargeClass` unresolved; Week 2 audit: 189 provider–service–resource combinations are all populated and every resource type appears under all 7 services (generic labels only; official validity not verified) | A9 |

Notes:

- The four period fields are **conditionally derivable** from the complete `date` column but
  must not be implemented until A11 is confirmed.
- `ChargeCategory`, `ChargeClass`, `ChargeDescription`, `PricingQuantity` and `PricingUnit`
  depend on evidence that does not exist in any of the 40 source columns.

---

## 7. Unavailable mandatory fields

### 7.1 Within the 13 pending fields

**None** is declared unavailable at this stage. Every pending field has a candidate source
column or a proposed derivation, but **a candidate source column or proposed derivation is not,
by itself, sufficient evidence to approve a FOCUS mapping**. Approval requires supporting source
evidence that demonstrates the proposed mapping satisfies the relevant official FOCUS 1.2 field
definition. On the current evidence, 12 of the 13 lack that support and remain Pending, as
described in §4 and §6; `ServiceCategory` has sufficient data and definition evidence but still
awaits team approval (A10).

### 7.2 Already unavailable mandatory fields (outside the 13, unchanged)

| FOCUS 1.2 field | Approval status | Why unavailable | Question ID |
|---|---|---|---|
| `BillingAccountName` | `unavailable` | No human-readable account name or alias column exists; `acct-001` is an opaque code | A7 |
| `InvoiceIssuer` | `unavailable` | No invoice issuer / payer entity exists in the data | A8 |
| `Publisher` | `unavailable` | No publisher entity exists in the data | A8 |

These three must **not** be populated from invented values or the cloud-provider name without
explicit approval. They are not part of the 13 pending fields.

---

## 8. Verified evidence vs. assumptions

### 8.1 Verified facts (source data or official FOCUS 1.2 specification)

| Fact | Verified value |
|---|---|
| Dataset shape | 54,750 rows × 40 columns |
| Missing values | 0 SQL NULLs and 0 empty strings in the CSV check; whitespace-only values were not separately audited (Week 2 audit notes this limitation) |
| Duplicate rows | 0 (Phase 1 check) |
| Date coverage | 2023-01-01 → 2023-12-31; 365 distinct dates; exactly 150 rows/day; 12/12 months complete |
| Provider counts | AWS 18,250 · Azure 18,122 · GCP 18,378 |
| Account/project identifier reuse | 10 account IDs and 15 project IDs reused across providers; each project ID appears in all 30 provider–account combinations; composite key `(cloud_provider, account_id, project_id)` (Week 2 audit) |
| Region audit | 6 regions per provider (18 provider–region combinations); 0 missing region values or padded whitespace; official provider validity not verified (Week 2 audit) |
| Provider–service–resource matrix | 189 combinations (3 providers × 7 services × 9 resource types), all populated (lowest 241 records); each provider–resource-type combination contains all 7 services (Week 2 audit) |
| Currency | `USD` in all 54,750 rows |
| `service` values | 7: Analytics, Compute, Container, Database, Networking, Serverless, Storage |
| Service tag consistency | `tags.service` matches `service` in 54,750/54,750 rows; 0 missing service tags (Week 2 audit) |
| `resource_type` values | 9: BlockStorage, DataWarehouse, KubernetesCluster, LambdaFunction, LoadBalancer, NoSQL, ObjectStorage, RDS, VM |
| `usage_unit` values | 7: DB-hours, GB, GB-month, container-hours, query-hours, request-million, vCPU-hours |
| Negative cost/usage values | 0 rows in cost and usage columns |
| `net_cost = list_cost − discount_amount` | Holds for all 54,750 rows within $0.0001 (40,940 exact; 13,810 differ by $0.0001) |
| `amortized_cost` | Always below `net_cost`; never equal (ratio 0.5165–0.9997); no zeros |
| Cost/usage statistics | `list_cost` Σ 526,500.2138; `discount_amount` Σ 118,520.2229; `net_cost` Σ 407,979.9963; `amortized_cost` Σ 354,375.5043; `usage_quantity` min 2.3163 / max 285.3471 / mean 83.9565 |
| Absent source columns | No invoice ID/total, charge type/class, description, billing/charge period, pricing quantity/unit, SKU, contracted/list unit price, resource ID/name or availability zone |
| Official FOCUS 1.2 rules | Feature levels, nullability, allowed values and definition requirements stated in §4 and §5 were verified against the official FOCUS 1.2 column pages |

### 8.2 Assumptions (not established by the dataset — must not be treated as verified)

| Assumption | Field(s) affected | Status |
|---|---|---|
| `net_cost` is the invoiced basis for `BilledCost` | `BilledCost` | Unverified |
| `net_cost` also represents negotiated/contracted pricing | `ContractedCost` | Unverified; conflicts with `BilledCost` |
| `amortized_cost` follows FOCUS effective-cost amortisation and proportionality rules | `EffectiveCost` | Unverified; synthetic EffectiveCost demo explicitly does not establish equivalence |
| All 54,750 rows are `Usage` charges | `ChargeCategory` | Unverified |
| No correction rows exist, so `ChargeClass` is `NULL` everywhere | `ChargeClass` | Unverified |
| Derived text `"{service} - {resource_type}"` is an acceptable, meaningful description | `ChargeDescription` | Unverified (synthetic text) |
| `date` is UTC midnight and represents the effective charge-period start | `ChargePeriodStart` | Unverified |
| One row equals a 1-day charge period with an exclusive end at UTC midnight | `ChargePeriodEnd` | Unverified |
| The provider's billing period is the calendar month | `BillingPeriodStart`, `BillingPeriodEnd` | Unverified; FOCUS does not require calendar months |
| Consumed quantity equals priced quantity | `PricingQuantity` | Unverified |
| Raw `usage_unit` strings are valid FOCUS pricing units | `PricingUnit` | Unverified |
| `Container` and `Serverless` belong to `Compute` | `ServiceCategory` | Proposal only; requires confirmation |

---

## 9. Final findings

1. **10 confirmed mappings are unchanged**; the pipeline remains in confirmed-only mode.
2. **13 pending mappings remain Pending** — none is approved or implemented by this review.
3. **Only `ServiceCategory` is potentially ready for team approval**: the source field is
   complete (7 values) and the official 19-value enum is verified; the lookup and the
   `Container`/`Serverless` classification require team approval (A10).
4. **12 pending mappings require further evidence**, grouped as cost semantics (A1–A3),
   charge classification (A4–A6), period semantics (A11) and pricing semantics (A9).
5. **No pending mapping is declared unavailable** at this stage; the 3 unavailable mandatory
   fields (`BillingAccountName`, `InvoiceIssuer`, `Publisher`) remain outside the 13 and must
   not be invented.
6. **Conflicts flagged:** `net_cost` proposed for both `BilledCost` and `ContractedCost`;
   `usage_quantity`/`usage_unit` proposed for pricing fields while already mapped to consumed
   fields; constant `Usage` and constant `NULL` proposals are unverified; calendar-month
   billing periods are an assumption; `amortized_cost` semantics are undocumented and the
   synthetic EffectiveCost demo explicitly does not establish equivalence.
7. **No full FOCUS 1.2 compliance claim** may be made: 5 of 21 mandatory fields are confirmed
   and implemented, 13 are Pending, 3 are unavailable.

---

## 10. Questions for the team / mentor

| ID | Field(s) | Question | Evidence needed |
|---|---|---|---|
| A1 | `BilledCost` | May `net_cost` be used as the invoiced basis? Does it exclude amortisation of relevant purchases? Are any rows marketplace/third-party payments? | Invoice IDs and payable amounts, or documented confirmation |
| A2 | `ContractedCost` | Is there negotiated/contracted pricing in the data? If none, should `ContractedCost` default to `ListCost`? How is the shared `net_cost` conflict with `BilledCost` resolved? | Contracted unit price and pricing quantity, or confirmation none exists |
| A3 | `EffectiveCost` | What calculation produced `amortized_cost`? Is it proportional to `PricingQuantity` and time granularity? Should it be 0 for any `Purchase` rows? | Amortisation method and schedule; confirmation of related charges |
| A4 | `ChargeCategory` | Are all 54,750 rows `Usage` charges? If not, where is the charge type recorded? | Charge-type indicator or written confirmation |
| A5 | `ChargeClass` | Do any correction rows exist for previously invoiced billing periods? | Confirmation none exist, or the correction records |
| A6 | `ChargeDescription` | Should descriptions be derived (e.g. `"{service} - {resource_type}"`)? Is `NULL` acceptable given FOCUS says SHOULD NOT be null? | Approved description rule and expected length |
| A7 | `BillingAccountName` *(outside the 13)* | Are account names available from another source? | Account name list |
| A8 | `InvoiceIssuer`, `Publisher` *(outside the 13)* | Should these be `NULL` or derived from `cloud_provider`? | Explicit confirmation or approved derivation |
| A9 | `PricingQuantity`, `PricingUnit` | Does `usage_quantity` equal the priced quantity? What are the provider pricing units and the approved FOCUS UnitFormat mapping? | Unit-price/SKU evidence, price list or invoice unit, unit vocabulary approval |
| A10 | `ServiceCategory` | Do you approve the candidate `service` → `ServiceCategory` lookup, including `Container` → `Compute` and `Serverless` → `Compute`? | Written approval of the 7-value lookup |
| A11 | `ChargePeriodStart/End`, `BillingPeriodStart/End` | Is `date` UTC midnight? Is one row a 1-day charge period? Is the actual billing period the calendar month? | Confirmation of timezone, granularity and billing cycle |

---

## 11. Official FOCUS 1.2 references

| Field | Official URL |
|---|---|
| `BilledCost` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/billed-cost/ |
| `ContractedCost` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/contracted-cost/ |
| `EffectiveCost` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/effective-cost/ |
| `ChargeCategory` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/charge-category/ |
| `ChargeClass` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/charge-class/ |
| `ChargeDescription` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/charge-description/ |
| `ChargePeriodStart` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/charge-period-start/ |
| `ChargePeriodEnd` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/charge-period-end/ |
| `BillingPeriodStart` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/billing-period-start/ |
| `BillingPeriodEnd` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/billing-period-end/ |
| `PricingQuantity` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/pricing-quantity/ |
| `PricingUnit` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/pricing-unit/ |
| `ServiceCategory` | https://focus.finops.org/docs/specification/v1-2/columns/cost-and-usage/service-category/ |

---

*Prepared 2026-12-19 from `src/fineopsflow/mappings.py`, `docs/focus_mapping_review.md`,
`docs/focus_gap_analysis_report.md`, `FOCUS_mapping.md`, Phase 1 inspection/profiling/validation
reports, the read-only raw dataset and the official FOCUS 1.2 column pages. No production code,
tests, configuration, confirmed mappings or datasets were modified to produce this review.*
