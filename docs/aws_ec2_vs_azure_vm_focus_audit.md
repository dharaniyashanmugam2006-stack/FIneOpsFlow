# AWS EC2 vs Azure VM — FOCUS 1.2 Normalization Audit

**Project:** FinOpsFlow — Cloud Cost Intelligence & Unit Economics Engine
**Team:** Group 90 — Batch 24
**Prepared by:** Dharaniya S
**Date:** 2026-12-18
**Branch:** `dharaniya-phase2`
**Source archive audited:** `Dharaniya_FOCUS_Audit.zip` (Week 2 assignment upload)
**FOCUS version analysed:** **1.2**
**Audit type:** Read-only inspection of the archive contents — **no production pipeline, mappings, tests, or datasets were modified**

---

## 1. Objective and scope

This audit answers one question: **can the actual AWS and Azure records in the supplied
archive be compared as "AWS EC2" versus "Azure VM" for FOCUS 1.2 normalization?**

Scope of this audit:

1. Inspect the files inside `Dharaniya_FOCUS_Audit.zip` and identify the raw dataset,
   mapping documentation, normalized outputs and scripts.
2. Review the 10 existing approved FOCUS 1.2 mappings (unchanged).
3. Locate the actual AWS and Azure candidate billing records in the original dataset.
4. Test whether the generic labels `Compute` and `VM` are sufficient to establish
   provider-native identity (`AWS EC2`, `Azure Virtual Machines`).
5. Compare source fields, values, formats and missing fields between the two candidates.
6. Record matching fields, unmatched fields, normalization requirements and items still
   requiring team approval.
7. Separate **synthetic** classifications from **verified source information**.
8. Include real sample rows from the original dataset.

Out of scope: implementing new mappings, changing the pipeline, claiming FOCUS 1.2
compliance, or editing any data file.

---

## 2. Files inspected inside the ZIP

All entries in the archive are stored flat (no directories):

| File | Size (bytes) | What it is | Verified property |
|---|---:|---|---|
| `cloud_budget_2023_dataset.csv` | 18,033,444 | Original billing dataset | SHA-256 `B5C3C9D4…5DEFE8359` — **identical** to the repository raw dataset |
| `config.py` | 2,737 | Pipeline configuration copy | Text **identical** to `src/fineopsflow/config.py` after newline normalisation |
| `mappings.py` | 9,029 | Mapping registry copy | Text **identical** to `src/fineopsflow/mappings.py` after newline normalisation |
| `transform.py` | 3,178 | Transform functions copy | Text **identical** to `src/fineopsflow/transform.py` after newline normalisation |
| `validation.py` | 9,415 | Validation rules copy | Text **identical** to `src/fineopsflow/validation.py` after newline normalisation |
| `resource_normalization.py` | 5,871 | Synthetic resource-classification script | **Not present** in the repository branch (separate artifact) |
| `resource_normalized.csv` | 23,791,293 | Raw 40 columns + 4 synthetic classification columns | 54,750 rows × 44 columns |
| `focus_confirmed_partial.csv` | 10,119,000 | Partial FOCUS 1.2 projection | 54,750 rows × 10 columns; SHA-256 `4C793BDA…60F6C337` |
| `focus_review_20261218.csv` | 10,119,000 | Review copy of the normalized output | **Byte-identical** to `focus_confirmed_partial.csv` (same SHA-256) |
| `focus_validation_report.md` | 7,173 | Validation report (generated 2026-12-18 06:46:02 UTC) | 15/15 checks PASS; input SHA-256 matches raw dataset |

**Important archive gaps**

- The script `resource_normalization.py` reads
  `reference/synthetic_resource_mapping.csv`, but **that mapping reference is not included
  in the ZIP** (and is not in the repository). The synthetic rules behind
  `resource_normalized.csv` therefore cannot be audited from the supplied files — only
  their output columns can be inspected.
- Only the main billing dataset is supplied; the daily and monthly summary CSVs mentioned
  in earlier reports are not in the archive.

---

## 3. Existing approved mappings (unchanged)

The Phase 2 pipeline emits **10 approved mappings**. None was modified during this audit.

| # | FOCUS 1.2 field | Source column | FOCUS level | Transform | Status |
|---:|---|---|---|---|---|
| 1 | `BillingAccountId` | `account_id` | Mandatory | identity | Approved — implemented |
| 2 | `BillingCurrency` | `currency` | Mandatory | identity | Approved — implemented |
| 3 | `Provider` | `cloud_provider` | Mandatory | identity (raw values) | Approved — implemented |
| 4 | `ServiceName` | `service` | Mandatory | identity | Approved — implemented |
| 5 | `ListCost` | `list_cost` | Mandatory | identity (decimal text) | Approved — implemented |
| 6 | `ResourceType` | `resource_type` | Conditional | identity (raw values) | Approved — implemented |
| 7 | `RegionId` | `region` | Conditional | identity (raw values) | Approved — implemented |
| 8 | `ConsumedQuantity` | `usage_quantity` | Conditional | identity (decimal text) | Approved — implemented |
| 9 | `ConsumedUnit` | `usage_unit` | Conditional | identity (raw, not normalised) | Approved — implemented |
| 10 | `Tags` | `tags` | Conditional | semicolon `k=v` → JSON object | Approved — implemented |

**13 pending mandatory fields (unchanged, all still Pending):**
`BilledCost`, `ContractedCost`, `EffectiveCost`, `ChargeCategory`, `ChargeClass`,
`ChargeDescription`, `ChargePeriodStart`, `ChargePeriodEnd`, `BillingPeriodStart`,
`BillingPeriodEnd`, `PricingQuantity`, `PricingUnit`, `ServiceCategory`.

**3 unavailable fields (unchanged):** `BillingAccountName`, `InvoiceIssuer`, `Publisher`.

The ZIP validation report confirms the current partial output: 54,750 rows, 10 columns,
**15/15 validation checks passed**, and the input SHA-256 equals the original dataset.
That report also states the output is a **partial projection, not a compliant FOCUS 1.2
dataset**.

---

## 4. Dataset overview

| Property | Value |
|---|---|
| Rows × columns | **54,750 × 40** |
| Missing values / duplicate rows | 0 / 0 |
| Date coverage | 2023-01-01 → 2023-12-31 (365 distinct dates, 150 rows per day) |
| Currency | `USD` in all rows |
| Providers | AWS 18,250 · Azure 18,122 · GCP 18,378 |

### 4.1 Candidate records for this audit

| Candidate definition | AWS | Azure | GCP |
|---|---:|---:|---:|
| Rows with `resource_type = "VM"` | **2,011** | **2,040** | 2,064 |
| Rows with `service = "Compute"` | 2,652 | 2,573 | 2,609 |
| **`service = "Compute"` AND `resource_type = "VM"`** | **274** | **305** | 281 |

The 274 AWS and 305 Azure rows are the closest candidates to "AWS EC2" and "Azure VM" in
the source data — and they are exactly the rows the synthetic script classified.

### 4.2 Provider-native identity check

- A full-case-insensitive token search of **all 40 columns across all 54,750 rows** found
  **zero occurrences of `EC2`**.
- The token `VM` occurs **6,115 times**, exclusively in the `resource_type` column
  (AWS 2,011 + Azure 2,040 + GCP 2,064).
- No column in the source dataset holds a provider-native instance identity or shape:
  no EC2 instance ID, no instance type (e.g. `m5.large`), no Azure VM size (e.g. `Standard_D2s_v3`),
  no SKU / product family, no resource ID or resource name.
- `VM` + `Compute` also exists under **GCP (281 rows)**, so the combination is not
  exclusive to AWS or Azure.

---

## 5. AWS and Azure sample records (actual source rows)

Rows are taken verbatim from `cloud_budget_2023_dataset.csv` inside the ZIP.
Row numbers are 1-based data rows (header excluded).

### 5.1 AWS candidate — `cloud_provider = AWS`, `service = Compute`, `resource_type = VM` (data row 354)

| Field | Value |
|---|---|
| `date` | `2023-01-03` |
| `cloud_provider` | `AWS` |
| `account_id` | `acct-004` |
| `project_id` | `project-009` |
| `environment` | `dev` |
| `business_unit` | `HR` |
| `department` | `WebApps` |
| `cost_center` | `CC-1010` |
| `region` | `eu-central-1` |
| `service` | `Compute` |
| `resource_type` | `VM` |
| `usage_quantity` | `58.9076` |
| `usage_unit` | `vCPU-hours` |
| `list_cost` | `8.2471` |
| `discount_amount` | `1.6411` |
| `net_cost` | `6.6059` |
| `amortized_cost` | `4.8422` |
| `currency` | `USD` |
| `tags` | `team=WebApps;bu=HR;env=dev;provider=AWS;service=Compute` |

Synthetic columns present only in `resource_normalized.csv` for the same row:

| Added column | Value |
|---|---|
| `normalized_resource_type` | `Amazon EC2` |
| `normalization_status` | `synthetic_candidate_applied` |
| `is_synthetic` | `true` |
| `normalization_basis` | `Provider-specific candidate classification for generic VM records under Compute \| Limitation: Not verified using AWS resource IDs or instance types` |

### 5.2 Azure candidate — `cloud_provider = Azure`, `service = Compute`, `resource_type = VM` (data row 930)

| Field | Value |
|---|---|
| `date` | `2023-01-07` |
| `cloud_provider` | `Azure` |
| `account_id` | `acct-002` |
| `project_id` | `project-015` |
| `environment` | `staging` |
| `business_unit` | `HR` |
| `department` | `BI` |
| `cost_center` | `CC-1010` |
| `region` | `eu-central-1` |
| `service` | `Compute` |
| `resource_type` | `VM` |
| `usage_quantity` | `11.6967` |
| `usage_unit` | `vCPU-hours` |
| `list_cost` | `1.6375` |
| `discount_amount` | `0.1977` |
| `net_cost` | `1.4398` |
| `amortized_cost` | `1.0413` |
| `currency` | `USD` |
| `tags` | `team=BI;bu=HR;env=staging;provider=Azure;service=Compute` |

Synthetic columns present only in `resource_normalized.csv` for the same row:

| Added column | Value |
|---|---|
| `normalized_resource_type` | `Azure Virtual Machines` |
| `normalization_status` | `synthetic_candidate_applied` |
| `is_synthetic` | `true` |
| `normalization_basis` | `Provider-specific candidate classification for generic VM records under Compute \| Limitation: Not verified using Azure resource IDs or VM sizes` |

### 5.3 Candidate-set summary (source values only)

| Metric | AWS VM + Compute (274 rows) | Azure VM + Compute (305 rows) |
|---|---:|---:|
| Σ `list_cost` | 3,520.4672 | 3,606.0601 |
| Σ `net_cost` | 2,716.6190 | 2,810.5044 |
| Σ `amortized_cost` | 2,293.9505 | 2,360.7223 |
| Mean `list_cost` | 12.8484 | 11.8231 |
| `usage_quantity` min / max | 6.1179 / 269.7411 | 3.7292 / 263.2453 |
| Distinct `usage_unit` values | 1 — `vCPU-hours` | 1 — `vCPU-hours` |
| Distinct regions | 6 (AWS-style codes) | 6 (same AWS-style codes) |
| Distinct `account_id` / `project_id` | 10 / 15 | 10 / 15 |
| Distinct dates | 205 | 209 |

---

## 6. Field comparison table

| Attribute / source field | AWS candidate | Azure candidate | Format / meaning match? | Normalization implication |
|---|---|---|---|---|
| Schema (40 columns) | identical column set and order | identical column set and order | **Yes** | Both are structurally comparable |
| `cloud_provider` | `AWS` | `Azure` | Different by design | `Provider` approved (raw values) |
| `service` | `Compute` | `Compute` | **Yes** | `ServiceName` approved; FOCUS `ServiceCategory` is **pending** (A10) |
| `resource_type` | `VM` | `VM` | **Yes** — generic, not provider-native | `ResourceType` approved raw; `VM` does not distinguish EC2 from Azure VM |
| Provider-native instance identity | **absent** (no EC2 ID, no instance type) | **absent** (no VM ID, no VM size) | **No** | Cannot prove "AWS EC2" vs "Azure VM" from source |
| Resource ID / Resource Name | absent | absent | — | FOCUS fields not mapped (pending / unavailable) |
| `usage_quantity` | decimal, 4 dp (e.g. `58.9076`) | decimal, 4 dp (e.g. `11.6967`) | **Yes (format)** | `ConsumedQuantity` approved raw |
| `usage_unit` | `vCPU-hours` (all 274 rows) | `vCPU-hours` (all 305 rows) | **Yes (raw)** | `ConsumedUnit` approved raw, **not** FOCUS-normalised |
| `list_cost` | decimal, 4 dp (e.g. `8.2471`) | decimal, 4 dp (e.g. `1.6375`) | **Yes (format)** | `ListCost` approved; public list-price semantics unverified |
| `discount_amount` | decimal, 4 dp | decimal, 4 dp | Yes (format) | No approved FOCUS field |
| `net_cost` | decimal, 4 dp | decimal, 4 dp | Yes (format); semantics unproven | Candidate for `BilledCost` **and** `ContractedCost` — both **Pending** |
| `amortized_cost` | decimal, 4 dp | decimal, 4 dp | Yes (format); method undocumented | Candidate for `EffectiveCost` — **Pending** |
| `date` | `YYYY-MM-DD` string | `YYYY-MM-DD` string | **Yes** | Period fields conditionally derivable, **Pending** (A11) |
| `region` | 6 AWS-style codes | 6 **same** AWS-style codes | **Yes (raw)** | `RegionId` approved raw; Azure rows using AWS-style codes is a known limitation |
| `account_id` / `project_id` | code shared across providers | code shared across providers | Format yes; provider-unique **No** | Composite key `(Provider, BillingAccountId)` required; `SubAccountId` pending |
| `currency` | `USD` | `USD` | **Yes** | `BillingCurrency` approved |
| `tags` | `team=…;bu=…;env=…;provider=AWS;service=Compute` | same format with `provider=Azure` | Format **Yes** | `Tags` approved → JSON; surrounding whitespace trimmed |
| Missing mandatory FOCUS fields | `BilledCost`, `ContractedCost`, `EffectiveCost`, `ChargeCategory`, `ChargeClass`, `ChargeDescription`, `ChargePeriodStart/End`, `BillingPeriodStart/End`, `PricingQuantity`, `PricingUnit`, `ServiceCategory`, `BillingAccountName`, `InvoiceIssuer`, `Publisher` | same | **Matched by absence on both sides** | All 16 remain unresolved (13 Pending + 3 Unavailable) |

---

## 7. Matching and unmatched fields

### 7.1 Matching

- **Schema**: both candidates use the same 40-column layout with identical names and order.
- **Format match**: date (`YYYY-MM-DD`), decimal costs/quantities at 4 dp, `USD`, region code
  format, `tags` key-value string format.
- **Label match**: both have `service = Compute` and `resource_type = VM`.
- **Measure compatibility**: `usage_unit = vCPU-hours` for every row in both candidate sets.
- **Approved mapping coverage**: `Provider`, `ServiceName`, `ResourceType`, `RegionId`,
  `ConsumedQuantity`, `ConsumedUnit`, `ListCost`, `BillingCurrency`, `BillingAccountId`,
  `Tags` apply identically to both sets.

### 7.2 Unmatched / insufficient

| Gap | Detail |
|---|---|
| Provider-native identity | No AWS EC2 instance identifier/type and no Azure VM identifier/size in any of the 40 columns. `EC2` never appears in the dataset. |
| Target specificity | `VM` + `Compute` also exists for GCP (281 rows) — the labels are generic, not provider-exclusive. |
| `resource_type` semantics | Every provider's `VM` rows appear with **all 7 services** (AWS 265–304 per service; Azure 274–305), so `VM` is not tied to Compute. |
| Resource identity fields | No `resource_id`, `resource_name`, `sku_id`, `sku_price_id`, availability zone. |
| Cost semantics | `net_cost` and `amortized_cost` have no invoice, contract or amortisation documentation to prove FOCUS `BilledCost` / `ContractedCost` / `EffectiveCost`. |
| Locality semantics | Azure rows carry AWS-style region codes (e.g. `eu-central-1`); no region display name. |
| Account hierarchy | `account_id` and `project_id` codes repeat under all providers; not provider-unique. |
| Pending FOCUS fields | 13 mandatory fields remain Pending — no full normalization is possible yet. |

---

## 8. Normalization issues

### 8.1 The core issue: "AWS EC2" vs "Azure VM" is not provable from the dataset

The dataset cannot support the statement "these 274 AWS rows are EC2" or "these 305 Azure
rows are Azure VMs". What the data supports is:

> "AWS rows with generic `service = Compute` and `resource_type = VM`"
> and
> "Azure rows with generic `service = Compute` and `resource_type = VM`".

Establishing provider-native identity would require either provider-native evidence
(instance IDs/ARNs, instance type / VM size, SKU / product family) or an explicit team
decision that documents the assumption and marks it as synthetic.

### 8.2 What the supplied synthetic normalization produced

`resource_normalized.csv` = original 40 columns **plus** 4 added columns:
`normalized_resource_type`, `normalization_status`, `is_synthetic`, `normalization_basis`.

| Provider | Source `resource_type` | Service | Added `normalized_resource_type` | Status | `is_synthetic` | Rows |
|---|---|---|---|---|---:|---:|
| AWS | `VM` | `Compute` | `Amazon EC2` | `synthetic_candidate_applied` | true | **274** |
| Azure | `VM` | `Compute` | `Azure Virtual Machines` | `synthetic_candidate_applied` | true | **305** |
| AWS | `VM` | other 6 services | `VM` (preserved) | `not_mapped` | false | 1,737 |
| Azure | `VM` | other 6 services | `VM` (preserved) | `not_mapped` | false | 1,735 |
| GCP | `VM` | all 7 services (incl. 281 Compute) | `VM` (preserved) | `not_mapped` | false | 2,064 |
| all providers | other resource types | all services | original value preserved | `not_mapped` | false | 54,171 total not_mapped |

Totals: **579** synthetic candidates applied, **54,171** rows `not_mapped`, 54,750 rows total.

Each applied row carries an explicit limitation string, e.g.:

- AWS: `Not verified using AWS resource IDs or instance types`
- Azure: `Not verified using Azure resource IDs or VM sizes`

**Classification of this output:**

| Aspect | Verified source information | Synthetic classification |
|---|---|---|
| Original 40 columns and values | ✅ present unchanged | — |
| `cloud_provider`, `service`, `resource_type` (`VM`), costs, units, tags | ✅ source | — |
| `normalized_resource_type` = `Amazon EC2` / `Azure Virtual Machines` | ❌ not in source | ✅ added by `resource_normalization.py` |
| `normalization_status` = `synthetic_candidate_applied` | — | ✅ explicit flag |
| `is_synthetic` = `true` | — | ✅ explicit flag |
| `normalization_basis` + limitation text | — | ✅ explicit caveat |

### 8.3 Focused FOCUS output is unaffected by synthetic labels

- `focus_review_20261218.csv` is **byte-identical** (SHA-256 `4C793BDA…60F6C337`) to
  `focus_confirmed_partial.csv`: 54,750 rows × 10 columns
  (`BillingAccountId`, `BillingCurrency`, `ConsumedQuantity`, `ConsumedUnit`, `ListCost`,
  `Provider`, `RegionId`, `ResourceType`, `ServiceName`, `Tags`).
- It contains **no** `Amazon EC2` / `Azure Virtual Machines` value and **no** synthetic
  column. `ResourceType` there is the raw `VM`.
- Therefore the approved FOCUS projection does **not** implement provider-native EC2/VM
  normalization — correctly, because that mapping is not approved.

### 8.4 Other normalization requirements observed

1. **Provider-native resource naming** is not an approved FOCUS mapping; if wanted, it
   would have to be approved and kept as an extension (the 13 pending and `x_` extensions
   are still unapproved).
2. **Synthetic mapping reference missing**: `reference/synthetic_resource_mapping.csv`
   is referenced by `resource_normalization.py` but is absent from the ZIP and repository;
   the rule definitions (exact keys, basis, limits) cannot be audited.
3. **`resource_normalization.py` is not in the repository branch** — the normalized CSV is
   a separate artefact, not produced by the approved pipeline.
4. **`ServiceCategory`** (`Compute` candidate) is still **Pending** (needs 19-value official
   enum lookup approval).
5. **Units** (`vCPU-hours`, etc.) are raw and not FOCUS unit-format normalised.
6. **Date periods** are daily strings; UTC/timezone, one-day charge period and
   calendar-month billing period assumptions are **Pending** (A11).
7. **Cost semantics** (`BilledCost`, `ContractedCost`, `EffectiveCost`) remain Pending;
   `net_cost` cannot feed both `BilledCost` and `ContractedCost` without separate evidence.

---

## 9. Limitations

| # | Limitation | Impact on EC2 vs Azure VM comparison |
|---:|---|---|
| 1 | No `EC2` string exists in the raw dataset (0 hits across 40 columns × 54,750 rows) | Provider-native EC2 identity cannot be claimed |
| 2 | No instance type / VM size / SKU / resource ID | AWS VM cannot be verified as EC2; Azure VM cannot be verified as a specific VM SKU |
| 3 | `VM` + `Compute` also occurs for GCP (281 rows) | The label combination is not exclusive to AWS/Azure |
| 4 | `resource_type = VM` appears under all 7 services for every provider | `VM` is not tied to `Compute`; candidate selection is a convention |
| 5 | Dataset is synthetic / provenance unconfirmed (from Phase 1 reports) | Values must not be treated as real provider billing evidence |
| 6 | `account_id` / `project_id` repeat across providers | Provider must be part of the key |
| 7 | Azure rows use AWS-style region codes | Region identity is not provider-native |
| 8 | Synthetic mapping reference CSV missing from ZIP/repo | Cannot fully audit the synthetic classification rules |
| 9 | 13 mandatory FOCUS fields still Pending; 3 Unavailable | No full FOCUS 1.2 compliance; comparison limited to the 10 approved mappings |
| 10 | No invoice/contract data | Cannot validate `BilledCost` / `ContractedCost` |

---

## 10. Recommendations

1. **Do not label AWS `VM`+`Compute` records as "EC2" or Azure ones as "Azure VM"** in
   any FOCUS output unless Naseema/mentor explicitly approves it and it is flagged as an
   assumption or extension.
2. **Request the missing `reference/synthetic_resource_mapping.csv`** and add the
   `resource_normalization.py` reference to the repository only through the normal
   approval/commit process, so the rule set can be audited.
3. **For a verified comparison, obtain provider-native evidence**: AWS instance IDs/ARNs
   and instance types; Azure VM resource IDs and VM sizes; or a documented statement that
   the labels are generic. Without it, compare only at the generic `Compute` + `VM` level.
4. **Keep the 10 approved mappings unchanged**; do not promote any of the 13 Pending
   fields. In particular, `ServiceCategory` (`Compute` candidate) and period fields
   remain Pending.
5. **Keep the synthetic flags** (`is_synthetic`, `normalization_status`,
   `normalization_basis`, limitation text) whenever `resource_normalized.csv` is shared.
6. **State the counts honestly** in reporting: AWS 274 and Azure 305 are *candidates*
   from `VM`+`Compute`; the remaining 1,737 AWS and 1,735 Azure `VM` rows are not mapped.
7. **Do not commit** the ZIP, raw CSV, `resource_normalized.csv`, `focus_review_…csv` or
   other generated datasets to Git.

---

## 11. Conclusion

- **Structurally**, the AWS and Azure records are comparable: both use the same 40-column
  schema, same formats, same `USD` currency, same unit (`vCPU-hours` for the candidates),
  and both carry `service = Compute` and `resource_type = VM`.
- **Semantically**, the source dataset does **not** contain enough information to prove
  that these records are **AWS EC2** or **Azure Virtual Machines**: `EC2` never appears
  in any of the 40 columns, no instance type / VM size / SKU / resource ID exists, and the
  same `VM` + `Compute` combination also appears for GCP (281 rows).
- The supplied `resource_normalized.csv` classifies 274 AWS and 305 Azure rows as
  `Amazon EC2` / `Azure Virtual Machines`, but every such row is explicitly flagged
  `is_synthetic = true`, `normalization_status = synthetic_candidate_applied`, with a
  limitation stating it is not verified from provider-native IDs or sizes. This is a
  **synthetic candidate classification**, not verified source information. Its rule file
  is missing from the ZIP.
- The actual FOCUS projection (`focus_review_20261218.csv` = `focus_confirmed_partial.csv`)
  contains only the 10 approved mappings with raw `ResourceType = VM`; it does not claim
  EC2/VM identity and is **not** a fully compliant FOCUS 1.2 dataset.
- All 13 pending mandatory fields remain **Pending**; the 10 approved mappings are
  unchanged; the original dataset is untouched.

*Prepared 2026-12-18 from the actual files inside `Dharaniya_FOCUS_Audit.zip`, extracted
read-only to a temporary directory. No production pipeline, tests, mappings, datasets or
other documentation were modified to produce this audit.*
