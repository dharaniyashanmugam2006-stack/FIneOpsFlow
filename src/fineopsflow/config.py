"""Central configuration for the confirmed-only FOCUS 1.2 standardization.

All paths are resolved from the project root so the pipeline can be run from
any working directory. Nothing here writes to the raw dataset.
"""

from pathlib import Path

# <project root>/src/fineopsflow/config.py -> parents[2] == <project root>
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# --- Input (READ ONLY - never written to) -----------------------------------
RAW_CSV = PROJECT_ROOT / "data" / "raw" / "cloud_budget_2023_dataset.csv"

# SHA-256 of the raw dataset recorded during the read-only inspection.
# Used to prove the original file was not modified by this pipeline.
EXPECTED_SOURCE_SHA256 = (
    "B5C3C9D433583384E7145F22EA8946758C5A0E5EF970A837D281F6E5DEFE8359"
)

# --- Output (Git-ignored: .gitignore line "data/") --------------------------
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_CSV = OUTPUT_DIR / "focus_confirmed_partial.csv"
REPORT_JSON = OUTPUT_DIR / "focus_confirmed_partial.report.json"
REPORT_MD = OUTPUT_DIR / "focus_validation_report.md"

# --- Version pinning --------------------------------------------------------
# The team's FOCUS_mapping.md explicitly targets FOCUS 1.2. Do not change this
# value without an explicit team decision (checklist item D1).
FOCUS_VERSION = "1.2"
IMPLEMENTATION_MODE = "confirmed_only"

# --- Expectations -----------------------------------------------------------
EXPECTED_ROWS = 54_750

# Exact output column names, in FOCUS alphabetical convention.
OUTPUT_COLUMNS = [
    "BillingAccountId",
    "BillingCurrency",
    "ConsumedQuantity",
    "ConsumedUnit",
    "ListCost",
    "Provider",
    "RegionId",
    "ResourceType",
    "ServiceName",
    "Tags",
]

# Source columns that must be present for the confirmed mappings to run.
REQUIRED_SOURCE_COLUMNS = [
    "account_id",
    "currency",
    "usage_quantity",
    "usage_unit",
    "list_cost",
    "cloud_provider",
    "region",
    "resource_type",
    "service",
    "tags",
]

# Aggregate baselines measured from the raw dataset during Phase 1.
# These are used as *regression guards*: if the source data ever changes, the
# validation must fail loudly instead of silently producing different numbers.
BASELINE_LIST_COST_SUM = "526500.2138"   # Decimal, tolerance 0.01
BASELINE_QUANTITY_MIN = "2.3163"          # exact as stored
BASELINE_QUANTITY_MAX = "285.3471"        # exact as stored
BASELINE_QUANTITY_MEAN = "83.9565"        # rounded to 4 dp, tolerance 0.001

# Values that must never appear as substitutes for missing data.
FORBIDDEN_PLACEHOLDERS = {"", "NA", "N/A", "n/a", "null", "NULL", "None", "Unknown", "UNKNOWN"}
