"""Provider-specific resource classification using an explicit synthetic reference.

The source billing CSV is read-only. Original columns and values are preserved.
Synthetic candidate classifications are clearly labelled and never presented
as verified provider-native resource identities.
"""

import csv
from collections import Counter
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SOURCE_CSV = PROJECT_ROOT / "data" / "raw" / "cloud_budget_2023_dataset.csv"
MAPPING_CSV = PROJECT_ROOT / "reference" / "synthetic_resource_mapping.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_CSV = OUTPUT_DIR / "resource_normalized.csv"

REQUIRED_SOURCE_COLUMNS = {
    "cloud_provider",
    "resource_type",
    "service",
}

ADDED_COLUMNS = [
    "normalized_resource_type",
    "normalization_status",
    "is_synthetic",
    "normalization_basis",
]


def load_mappings():
    """Load and validate the separate synthetic mapping reference."""
    mappings = {}

    with MAPPING_CSV.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        required = {
            "source_provider",
            "source_resource_type",
            "source_service",
            "normalized_resource_type",
            "normalization_status",
            "is_synthetic",
            "mapping_basis",
            "limitation",
        }

        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("Mapping reference is missing required columns.")

        for row in reader:
            key = (
                row["source_provider"].strip(),
                row["source_resource_type"].strip(),
                row["source_service"].strip(),
            )

            if key in mappings:
                raise ValueError(f"Duplicate mapping rule: {key}")

            if row["is_synthetic"].strip().lower() != "true":
                raise ValueError(
                    f"Expected an explicitly synthetic mapping: {key}"
                )

            if row["normalization_status"].strip() != "synthetic_candidate":
                raise ValueError(
                    f"Unexpected mapping status for {key}"
                )

            mappings[key] = row

    if not mappings:
        raise ValueError("No mapping rules were found.")

    return mappings


def normalize_resources(expected_rows=54750):
    """Create a separate CSV with original and normalized classifications."""
    if not SOURCE_CSV.exists():
        raise FileNotFoundError(f"Source dataset not found: {SOURCE_CSV}")

    if not MAPPING_CSV.exists():
        raise FileNotFoundError(f"Mapping reference not found: {MAPPING_CSV}")

    mappings = load_mappings()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    total_rows = 0
    matched_rows = 0
    status_counts = Counter()

    with SOURCE_CSV.open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)

        if not reader.fieldnames:
            raise ValueError("Source CSV has no header.")

        missing = REQUIRED_SOURCE_COLUMNS - set(reader.fieldnames)
        if missing:
            raise ValueError(f"Missing source columns: {sorted(missing)}")

        if set(ADDED_COLUMNS) & set(reader.fieldnames):
            raise ValueError("Output columns already exist in source dataset.")

        output_fields = reader.fieldnames + ADDED_COLUMNS

        with OUTPUT_CSV.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=output_fields)
            writer.writeheader()

            for row in reader:
                total_rows += 1

                key = (
                    row["cloud_provider"].strip(),
                    row["resource_type"].strip(),
                    row["service"].strip(),
                )

                mapping = mappings.get(key)

                if mapping:
                    row["normalized_resource_type"] = (
                        mapping["normalized_resource_type"]
                    )
                    row["normalization_status"] = "synthetic_candidate_applied"
                    row["is_synthetic"] = "true"
                    row["normalization_basis"] = (
                        mapping["mapping_basis"]
                        + " | Limitation: "
                        + mapping["limitation"]
                    )
                    matched_rows += 1
                    status_counts["synthetic_candidate_applied"] += 1
                else:
                    row["normalized_resource_type"] = row["resource_type"]
                    row["normalization_status"] = "not_mapped"
                    row["is_synthetic"] = "false"
                    row["normalization_basis"] = (
                        "Original source resource_type preserved; "
                        "no synthetic mapping rule matched."
                    )
                    status_counts["not_mapped"] += 1

                writer.writerow(row)

    if total_rows != expected_rows:
        raise ValueError(
            f"Expected {expected_rows:,} source rows, but processed {total_rows:,}."
        )

    print("Resource normalization completed.")
    print(f"Source rows processed : {total_rows:,}")
    print(f"Mapping rules loaded  : {len(mappings)}")
    print(f"Synthetic candidates  : {matched_rows:,}")
    print(f"Unmapped rows         : {total_rows - matched_rows:,}")
    print(f"Output columns        : {len(output_fields)}")
    print(f"Output file           : {OUTPUT_CSV}")

    for status, count in sorted(status_counts.items()):
        print(f"{status:28}: {count:,}")


if __name__ == "__main__":
    normalize_resources()
