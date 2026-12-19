
import csv
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fineopsflow import resource_normalization as rn  # noqa: E402


class TestResourceNormalization(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        self.source_csv = self.root / "source.csv"
        self.mapping_csv = self.root / "mapping.csv"
        self.output_dir = self.root / "processed"
        self.output_csv = self.output_dir / "resource_normalized.csv"

        self.source_columns = [
            "account_id",
            "cloud_provider",
            "resource_type",
            "service",
        ]

        self.mapping_columns = [
            "source_provider",
            "source_resource_type",
            "source_service",
            "normalized_resource_type",
            "normalization_status",
            "is_synthetic",
            "mapping_basis",
            "limitation",
        ]

        self.mappings = [
            {
                "source_provider": "AWS",
                "source_resource_type": "VM",
                "source_service": "Compute",
                "normalized_resource_type": "Amazon EC2",
                "normalization_status": "synthetic_candidate",
                "is_synthetic": "true",
                "mapping_basis": "Synthetic AWS candidate",
                "limitation": "Not verified using AWS instance types",
            },
            {
                "source_provider": "Azure",
                "source_resource_type": "VM",
                "source_service": "Compute",
                "normalized_resource_type": "Azure Virtual Machines",
                "normalization_status": "synthetic_candidate",
                "is_synthetic": "true",
                "mapping_basis": "Synthetic Azure candidate",
                "limitation": "Not verified using Azure VM sizes",
            },
        ]

        self.patches = [
            patch.object(rn, "SOURCE_CSV", self.source_csv),
            patch.object(rn, "MAPPING_CSV", self.mapping_csv),
            patch.object(rn, "OUTPUT_DIR", self.output_dir),
            patch.object(rn, "OUTPUT_CSV", self.output_csv),
        ]

        for item in self.patches:
            item.start()
            self.addCleanup(item.stop)

        self.write_mappings(self.mappings)

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_mappings(self, mappings):
        with self.mapping_csv.open(
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=self.mapping_columns
            )
            writer.writeheader()
            writer.writerows(mappings)

    def write_source(self, rows):
        with self.source_csv.open(
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=self.source_columns
            )
            writer.writeheader()
            writer.writerows(rows)

    def test_provider_candidates_and_unmapped_rows(self):
        rows = [
            {
                "account_id": "A1",
                "cloud_provider": "AWS",
                "resource_type": "VM",
                "service": "Compute",
            },
            {
                "account_id": "A2",
                "cloud_provider": "Azure",
                "resource_type": "VM",
                "service": "Compute",
            },
            {
                "account_id": "A3",
                "cloud_provider": "GCP",
                "resource_type": "VM",
                "service": "Compute",
            },
            {
                "account_id": "A4",
                "cloud_provider": "AWS",
                "resource_type": "RDS",
                "service": "Database",
            },
        ]

        self.write_source(rows)
        rn.normalize_resources(expected_rows=4)

        with self.output_csv.open(
            newline="", encoding="utf-8"
        ) as file:
            output = list(csv.DictReader(file))

        self.assertEqual(len(output), 4)

        self.assertEqual(
            output[0]["normalized_resource_type"], "Amazon EC2"
        )
        self.assertEqual(
            output[0]["normalization_status"],
            "synthetic_candidate_applied",
        )
        self.assertEqual(output[0]["is_synthetic"], "true")

        self.assertEqual(
            output[1]["normalized_resource_type"],
            "Azure Virtual Machines",
        )
        self.assertEqual(output[1]["is_synthetic"], "true")

        self.assertEqual(
            output[2]["normalized_resource_type"], "VM"
        )
        self.assertEqual(output[2]["normalization_status"], "not_mapped")
        self.assertEqual(output[2]["is_synthetic"], "false")

        self.assertEqual(
            output[3]["normalized_resource_type"], "RDS"
        )
        self.assertEqual(output[3]["is_synthetic"], "false")

    def test_original_columns_and_values_are_preserved(self):
        rows = [{
            "account_id": "A1",
            "cloud_provider": "AWS",
            "resource_type": "VM",
            "service": "Compute",
        }]

        self.write_source(rows)
        rn.normalize_resources(expected_rows=1)

        with self.output_csv.open(
            newline="", encoding="utf-8"
        ) as file:
            output = list(csv.DictReader(file))

        for column in self.source_columns:
            self.assertEqual(output[0][column], rows[0][column])

        for column in rn.ADDED_COLUMNS:
            self.assertIn(column, output[0])

    def test_duplicate_mapping_rules_are_rejected(self):
        self.write_mappings(self.mappings + [self.mappings[0]])

        with self.assertRaises(ValueError):
            rn.load_mappings()

    def test_non_synthetic_mapping_is_rejected(self):
        invalid = [dict(self.mappings[0])]
        invalid[0]["is_synthetic"] = "false"

        self.write_mappings(invalid)

        with self.assertRaises(ValueError):
            rn.load_mappings()


if __name__ == "__main__":
    unittest.main()
