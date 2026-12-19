# FOCUS 1.2 - Confirmed Mappings Validation Report

**Generated (UTC):** 2026-12-18T06:46:02+00:00
**FOCUS version targeted:** 1.2
**Implementation mode:** confirmed_only

> **This is a partial projection, not a compliant FOCUS 1.2 dataset.**
> Mandatory fields listed in section 4 are intentionally absent.

## 1. Execution summary

| Metric | Value |
|---|---|
| Input rows | 54,750 |
| Output rows | 54,750 |
| Output columns | 10 |
| Input SHA-256 | `b5c3c9d433583384e7145f22ea8946758c5a0e5ef970a837d281f6e5defe8359` |
| Output SHA-256 | `4c793bda1a09f3bd611b58e3d67227eb279184233c5b6593b1bdc50360f6c337` |
| Checks passed | 15 / 15 |
| Checks failed | 0 |

## 2. Validation results

| ID | Check | Result | Detail |
|---|---|---|---|
| V-01 | Source row count | PASS | expected 54750, read 54750 |
| V-02 | Output row count | PASS | expected 54750, written 54750 |
| V-03 | Output columns exactly as configured | PASS | 10 columns: ['BillingAccountId', 'BillingCurrency', 'ConsumedQuantity', 'ConsumedUnit', 'ListCost', 'Provider', 'RegionId', 'ResourceType', 'ServiceName', 'Tags'] |
| V-04 | No null or empty values in mapped columns | PASS | all 10 columns fully populated |
| V-05 | No placeholder values (no invented data) | PASS | no placeholder tokens found |
| V-06 | Provider values preserved and within expected domain | PASS | distinct providers: ['AWS', 'Azure', 'GCP'] |
| V-07 | BillingCurrency is ISO-4217 USD everywhere | PASS | distinct currencies: ['USD'] |
| V-08 | BillingAccountId cardinality matches source | PASS | 10 distinct account ids: ['acct-001', 'acct-002', 'acct-003', 'acct-004', 'acct-005', 'acct-006', 'acct-007', 'acct-008', 'acct-009', 'acct-010'] |
| V-09 | Identity mappings are byte-identical to source | PASS | 9 columns checked |
| V-10 | ListCost preserves exact decimal text and totals | PASS | row mismatches=0; source sum=526500.2138 output sum=526500.2138 |
| V-11 | ConsumedQuantity preserves exact decimal text | PASS | row mismatches=0; min=2.3163 max=285.3471 mean=83.9565 |
| V-12 | Tags are valid JSON and preserve source key/value pairs | PASS | all 54750 rows parsed; distinct key counts=[5] |
| V-13 | Raw dataset SHA-256 unchanged during the run | PASS | before=b5c3c9d433583384e7145f22ea8946758c5a0e5ef970a837d281f6e5defe8359 after=b5c3c9d433583384e7145f22ea8946758c5a0e5ef970a837d281f6e5defe8359 |
| V-14 | Aggregate baselines match Phase 1 measurements | PASS | sha_matches_baseline=True; list_cost_sum=526500.2138 qty_min=2.3163 qty_max=285.3471 qty_mean=83.9565 |
| V-15 | Deterministic output (repeat run is byte-identical) | PASS | first=4c793bda1a09f3bd... second=4c793bda1a09f3bd... |

## 3. Implemented mappings (10 confirmed)

| FOCUS 1.2 field | Source column | Level | Notes |
|---|---|---|---|
| `BillingAccountId` | `account_id` | Mandatory | Opaque account codes (acct-001..acct-010). The same 10 account codes appear under all three providers, so the identifying key is (Provider, BillingAccountId) - never BillingAccountId alone. |
| `BillingCurrency` | `currency` | Mandatory | All 54,750 rows are USD (ISO 4217). |
| `Provider` | `cloud_provider` | Mandatory | Raw values preserved exactly (AWS / Azure / GCP). Display-name normalisation (e.g. 'Amazon Web Services') is NOT applied - that decision is still pending (checklist item A13). |
| `ServiceName` | `service` | Mandatory | Values are broad service categories (Compute, Storage, Database, Serverless, Container, Analytics, ...), not provider SKU names. |
| `ListCost` | `list_cost` | Mandatory | Original decimal text preserved verbatim (no float conversion, no arithmetic), so 4-decimal precision cannot drift. |
| `ResourceType` | `resource_type` | Conditional | Source values are a mix of generic and provider-specific labels (VM, RDS, LambdaFunction, NoSQL, ObjectStorage, ...). They are preserved as-is and are NOT normalised to a FOCUS vocabulary. |
| `RegionId` | `region` | Conditional | AWS-style region codes (us-east-1, ap-south-1, ...) are used for Azure and GCP rows too. Preserved as-is; known data-quality limitation of the source dataset. |
| `ConsumedQuantity` | `usage_quantity` | Conditional | Original decimal text preserved verbatim. Approved by the team lead together with ConsumedUnit. |
| `ConsumedUnit` | `usage_unit` | Conditional | Raw unit strings preserved EXACTLY (GB-month, vCPU-hours, request-million, ...). FOCUS unit-format normalisation has NOT been performed and needs further validation. |
| `Tags` | `tags` | Conditional | Tags are converted into JSON objects. Keys are sorted, and surrounding whitespace is trimmed from keys and values. The original semicolon-delimited representation is therefore not preserved byte-for-byte. |

## 4. Mandatory FOCUS 1.2 fields NOT implemented

| Field | Status | Reason |
|---|---|---|
| `BilledCost` | awaiting approval | No invoice exists to prove net_cost == BilledCost (checklist A1). |
| `ContractedCost` | awaiting approval | No verified source mapping. `net_cost` has not been demonstrated to represent ContractedCost; the required pricing semantics and supporting evidence are unavailable. |
| `EffectiveCost` | awaiting approval | Candidate source is amortized_cost; not yet approved (A3). |
| `ChargeCategory` | awaiting approval | Would be a derived constant 'Usage'; needs sign-off (A4). |
| `ChargeClass` | awaiting approval | Would be constant NULL; nullability/meaning needs sign-off (A5). |
| `ChargeDescription` | awaiting approval | Would be synthesised text; not sourced (A6). |
| `ChargePeriodStart` | awaiting approval | Requires UTC/timezone decision from date (A11). |
| `ChargePeriodEnd` | awaiting approval | Requires exclusive-end/timezone decision (A11). |
| `BillingPeriodStart` | awaiting approval | Derived calendar-month assumption needs sign-off (A11). |
| `BillingPeriodEnd` | awaiting approval | Derived calendar-month assumption needs sign-off (A11). |
| `PricingQuantity` | awaiting approval | Would assume consumed quantity == priced quantity (A9). |
| `PricingUnit` | awaiting approval | Would require a normalised unit vocabulary (A9). |
| `ServiceCategory` | awaiting approval | Requires the exact FOCUS 1.2 enum and an approved lookup (A10). |
| `BillingAccountName` | unavailable | No name/alias column exists; must not be invented (A7). |
| `InvoiceIssuer` | unavailable | No invoice issuer entity exists; must not be invented (A8). |
| `Publisher` | unavailable | No publisher entity exists; must not be invented (A8). |

## 5. Known limitations

- This output is a PARTIAL projection of FOCUS 1.2 - it is NOT a compliant Cost and Usage dataset.
- No charge period, billing period, charge category or cost fields other than ListCost are emitted.
- ConsumedUnit values are raw source strings and have NOT been normalised to the FOCUS unit format.
- ResourceType, RegionId and Provider values are preserved exactly as found in the source and are not normalised to FOCUS vocabularies.
- Provider display names are not normalised (pending decision A13).
- BillingAccountId is not unique across providers; use (Provider, BillingAccountId) as the key.
- The source dataset is dated daily but no date column is emitted in this partial output.
