"""Declarative mapping table for FOCUS 1.2 - CONFIRMED mappings only.

Every entry below was explicitly approved. Anything not listed here is either
still under review or genuinely unavailable, and is therefore NOT emitted.

Adding a newly-approved mapping later is a matter of adding one entry here plus
its transform (if it is not an identity mapping) - no pipeline rewrite needed.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Mapping:
    """One source column -> one FOCUS 1.2 field."""

    focus_field: str
    source_column: str
    focus_level: str      # Mandatory | Conditional | Recommended
    transform: str        # key into transform.TRANSFORMS
    status: str           # "confirmed" (all entries here must be confirmed)
    notes: str            # documented limitation / caveat


# --- The 10 confirmed mappings ---------------------------------------------
CONFIRMED_MAPPINGS: tuple[Mapping, ...] = (
    Mapping(
        focus_field="BillingAccountId",
        source_column="account_id",
        focus_level="Mandatory",
        transform="identity",
        status="confirmed",
        notes=(
            "Opaque account codes (acct-001..acct-010). The same 10 account codes "
            "appear under all three providers, so the identifying key is "
            "(Provider, BillingAccountId) - never BillingAccountId alone."
        ),
    ),
    Mapping(
        focus_field="BillingCurrency",
        source_column="currency",
        focus_level="Mandatory",
        transform="identity",
        status="confirmed",
        notes="All 54,750 rows are USD (ISO 4217).",
    ),
    Mapping(
        focus_field="Provider",
        source_column="cloud_provider",
        focus_level="Mandatory",
        transform="identity",
        status="confirmed",
        notes=(
            "Raw values preserved exactly (AWS / Azure / GCP). Display-name "
            "normalisation (e.g. 'Amazon Web Services') is NOT applied - that "
            "decision is still pending (checklist item A13)."
        ),
    ),
    Mapping(
        focus_field="ServiceName",
        source_column="service",
        focus_level="Mandatory",
        transform="identity",
        status="confirmed",
        notes=(
            "Values are broad service categories (Compute, Storage, Database, "
            "Serverless, Container, Analytics, ...), not provider SKU names."
        ),
    ),
    Mapping(
        focus_field="ListCost",
        source_column="list_cost",
        focus_level="Mandatory",
        transform="identity",
        status="confirmed",
        notes=(
            "Original decimal text preserved verbatim (no float conversion, no "
            "arithmetic), so 4-decimal precision cannot drift."
        ),
    ),
    Mapping(
        focus_field="ResourceType",
        source_column="resource_type",
        focus_level="Conditional",
        transform="identity",
        status="confirmed",
        notes=(
            "Source values are a mix of generic and provider-specific labels "
            "(VM, RDS, LambdaFunction, NoSQL, ObjectStorage, ...). They are "
            "preserved as-is and are NOT normalised to a FOCUS vocabulary."
        ),
    ),
    Mapping(
        focus_field="RegionId",
        source_column="region",
        focus_level="Conditional",
        transform="identity",
        status="confirmed",
        notes=(
            "AWS-style region codes (us-east-1, ap-south-1, ...) are used for "
            "Azure and GCP rows too. Preserved as-is; known data-quality "
            "limitation of the source dataset."
        ),
    ),
    Mapping(
        focus_field="ConsumedQuantity",
        source_column="usage_quantity",
        focus_level="Conditional",
        transform="identity",
        status="confirmed",
        notes=(
            "Original decimal text preserved verbatim. Approved by the team "
            "lead together with ConsumedUnit."
        ),
    ),
    Mapping(
        focus_field="ConsumedUnit",
        source_column="usage_unit",
        focus_level="Conditional",
        transform="identity",
        status="confirmed",
        notes=(
            "Raw unit strings preserved EXACTLY (GB-month, vCPU-hours, "
            "request-million, ...). FOCUS unit-format normalisation has NOT "
            "been performed and needs further validation."
        ),
    ),
    Mapping(
        focus_field="Tags",
        source_column="tags",
        focus_level="Conditional",
        transform="tags_to_json",
        status="confirmed",
        notes=(
            "Semicolon key=value string converted to a JSON object. Keys are "
            "sorted for deterministic output. Surrounding whitespace is trimmed "
            "from tag keys and values before they are preserved in the JSON "
            "output."
        ),
    ),
)

# --- Mandatory FOCUS 1.2 fields that are NOT implemented --------------------
# Documented here (and in the validation report) so nobody mistakes this
# partial output for a compliant dataset.
UNRESOLVED_MANDATORY_FIELDS: tuple[dict[str, str], ...] = (
    {
        "field": "BilledCost",
        "status": "awaiting approval",
        "reason": "No invoice exists to prove net_cost == BilledCost (checklist A1).",
    },
    {
        "field": "ContractedCost",
        "status": "awaiting approval",
        "reason": "Candidate source is net_cost; not yet approved (checklist A2).",
    },
    {
        "field": "EffectiveCost",
        "status": "awaiting approval",
        "reason": "Candidate source is amortized_cost; not yet approved (A3).",
    },
    {
        "field": "ChargeCategory",
        "status": "awaiting approval",
        "reason": "Would be a derived constant 'Usage'; needs sign-off (A4).",
    },
    {
        "field": "ChargeClass",
        "status": "awaiting approval",
        "reason": "Would be constant NULL; nullability/meaning needs sign-off (A5).",
    },
    {
        "field": "ChargeDescription",
        "status": "awaiting approval",
        "reason": "Would be synthesised text; not sourced (A6).",
    },
    {
        "field": "ChargePeriodStart",
        "status": "awaiting approval",
        "reason": "Requires UTC/timezone decision from date (A11).",
    },
    {
        "field": "ChargePeriodEnd",
        "status": "awaiting approval",
        "reason": "Requires exclusive-end/timezone decision (A11).",
    },
    {
        "field": "BillingPeriodStart",
        "status": "awaiting approval",
        "reason": "Derived calendar-month assumption needs sign-off (A11).",
    },
    {
        "field": "BillingPeriodEnd",
        "status": "awaiting approval",
        "reason": "Derived calendar-month assumption needs sign-off (A11).",
    },
    {
        "field": "PricingQuantity",
        "status": "awaiting approval",
        "reason": "Would assume consumed quantity == priced quantity (A9).",
    },
    {
        "field": "PricingUnit",
        "status": "awaiting approval",
        "reason": "Would require a normalised unit vocabulary (A9).",
    },
    {
        "field": "ServiceCategory",
        "status": "awaiting approval",
        "reason": "Requires the exact FOCUS 1.2 enum and an approved lookup (A10).",
    },
    {
        "field": "BillingAccountName",
        "status": "unavailable",
        "reason": "No name/alias column exists; must not be invented (A7).",
    },
    {
        "field": "InvoiceIssuer",
        "status": "unavailable",
        "reason": "No invoice issuer entity exists; must not be invented (A8).",
    },
    {
        "field": "Publisher",
        "status": "unavailable",
        "reason": "No publisher entity exists; must not be invented (A8).",
    },
)

# --- Known limitations of this output --------------------------------------
LIMITATIONS: tuple[str, ...] = (
    "This output is a PARTIAL projection of FOCUS 1.2 - it is NOT a compliant "
    "Cost and Usage dataset.",
    "No charge period, billing period, charge category or cost fields other "
    "than ListCost are emitted.",
    "ConsumedUnit values are raw source strings and have NOT been normalised "
    "to the FOCUS unit format.",
    "ResourceType, RegionId and Provider values are preserved exactly as found "
    "in the source and are not normalised to FOCUS vocabularies.",
    "Provider display names are not normalised (pending decision A13).",
    "BillingAccountId is not unique across providers; use "
    "(Provider, BillingAccountId) as the key.",
    "The source dataset is dated daily but no date column is emitted in this "
    "partial output.",
)


def transform_names() -> set[str]:
    """Return the set of transform keys referenced by the mapping table."""
    return {m.transform for m in CONFIRMED_MAPPINGS}
