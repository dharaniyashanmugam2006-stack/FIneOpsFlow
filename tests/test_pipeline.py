"""End-to-end tests for the pipeline using a self-contained CSV fixture.

These tests are fully independent of the local dataset:

  * no test reads ``config.RAW_CSV`` or anything under ``data/``;
  * the fixture is generated inside a temporary directory in ``setUp`` and
    deleted in ``tearDown``;
  * the raw-file integrity test now hashes the *fixture* before and after the
    pipeline runs, proving the pipeline never modifies its input.

The fixture contains exactly the source columns required by
``config.REQUIRED_SOURCE_COLUMNS`` - which is also the exact set of source
columns referenced by the confirmed FOCUS mappings.
"""

import csv
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fineopsflow import config, pipeline  # noqa: E402

# The pipeline only needs these source columns. We deliberately do NOT reuse
# the real dataset, so the tests run on any machine with no data/ directory.
FIXTURE_COLUMNS = list(config.REQUIRED_SOURCE_COLUMNS)

# A handful of realistic rows: all three providers, several services, several
# units, 4-decimal costs and the five-key tag format used by the source data.
FIXTURE_ROWS = [
    {
        "account_id": "acct-001",
        "currency": "USD",
        "usage_quantity": "12.5000",
        "usage_unit": "GB-month",
        "list_cost": "4.7704",
        "cloud_provider": "AWS",
        "region": "us-west-2",
        "resource_type": "ObjectStorage",
        "service": "Storage",
        "tags": "team=Mobile;bu=Finance;env=staging;provider=AWS;service=Storage",
    },
    {
        "account_id": "acct-002",
        "currency": "USD",
        "usage_quantity": "88.2500",
        "usage_unit": "vCPU-hours",
        "list_cost": "9.6164",
        "cloud_provider": "Azure",
        "region": "eu-west-1",
        "resource_type": "VM",
        "service": "Compute",
        "tags": "team=BI;bu=Marketing;env=prod;provider=Azure;service=Compute",
    },
    {
        "account_id": "acct-003",
        "currency": "USD",
        "usage_quantity": "3.0000",
        "usage_unit": "request-million",
        "list_cost": "1.0001",
        "cloud_provider": "GCP",
        "region": "ap-south-1",
        "resource_type": "LambdaFunction",
        "service": "Serverless",
        "tags": "team=WebApps;bu=Engineering;env=dev;provider=GCP;service=Serverless",
    },
    {
        "account_id": "acct-001",
        "currency": "USD",
        "usage_quantity": "55.7500",
        "usage_unit": "DB-hours",
        "list_cost": "21.4402",
        "cloud_provider": "AWS",
        "region": "us-east-1",
        "resource_type": "RDS",
        "service": "Database",
        "tags": "team=Mobile;bu=Finance;env=prod;provider=AWS;service=Database",
    },
    {
        "account_id": "acct-002",
        "currency": "USD",
        "usage_quantity": "7.2500",
        "usage_unit": "GB",
        "list_cost": "2.0002",
        "cloud_provider": "Azure",
        "region": "us-east-1",
        "resource_type": "BlockStorage",
        "service": "Storage",
        "tags": "team=BI;bu=Sales;env=staging;provider=Azure;service=Storage",
    },
]


class TestPipelineEndToEnd(unittest.TestCase):
    def setUp(self):
        """Create an isolated temporary directory and write the CSV fixture."""
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self.tmp.name)
        self.fixture_csv = self.tmp_dir / "fixture_source.csv"
        self.output_csv = self.tmp_dir / "focus_out.csv"

        self._write_fixture(self.fixture_csv)

    def tearDown(self):
        """Remove the temporary directory and everything created in it."""
        self.tmp.cleanup()

    # -- helpers ----------------------------------------------------------
    @staticmethod
    def _write_fixture(path: Path) -> None:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle, fieldnames=FIXTURE_COLUMNS, lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(FIXTURE_ROWS)

    def _run(self, expected_rows: int | None = None) -> dict:
        return pipeline.run(
            input_path=self.fixture_csv,
            output_path=self.output_csv,
            expected_rows=len(FIXTURE_ROWS) if expected_rows is None else expected_rows,
            write_reports=False,  # never touch data/processed
        )

    def _read_output(self) -> list[dict[str, str]]:
        with self.output_csv.open("r", encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    # -- fixture sanity ---------------------------------------------------
    def test_fixture_contains_every_required_source_column(self):
        with self.fixture_csv.open("r", encoding="utf-8", newline="") as handle:
            header = next(csv.reader(handle))
        self.assertEqual(header, FIXTURE_COLUMNS)
        for required in config.REQUIRED_SOURCE_COLUMNS:
            self.assertIn(required, header)

    def test_fixture_has_expected_row_count(self):
        with self.fixture_csv.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), len(FIXTURE_ROWS))

    # -- pipeline behaviour ------------------------------------------------
    def test_pipeline_produces_expected_shape_and_passes_all_checks(self):
        report = self._run()

        self.assertEqual(
            report["summary"]["failed"],
            0,
            [c for c in report["checks"] if not c["passed"]],
        )
        self.assertEqual(report["output"]["rows"], len(FIXTURE_ROWS))
        self.assertEqual(report["output"]["columns"], 10)

        with self.output_csv.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(reader.fieldnames, config.OUTPUT_COLUMNS)
            out_rows = list(reader)

        self.assertEqual(len(out_rows), len(FIXTURE_ROWS))
        for row in out_rows:
            self.assertTrue(row["Tags"].startswith("{"))
            self.assertNotEqual(row["ConsumedUnit"], "")

    def test_mapped_values_match_the_fixture_row_by_row(self):
        self._run()
        out_rows = self._read_output()

        for source, output in zip(FIXTURE_ROWS, out_rows):
            self.assertEqual(output["BillingAccountId"], source["account_id"])
            self.assertEqual(output["BillingCurrency"], source["currency"])
            self.assertEqual(output["Provider"], source["cloud_provider"])
            self.assertEqual(output["ServiceName"], source["service"])
            self.assertEqual(output["ListCost"], source["list_cost"])
            self.assertEqual(output["ResourceType"], source["resource_type"])
            self.assertEqual(output["RegionId"], source["region"])
            self.assertEqual(output["ConsumedQuantity"], source["usage_quantity"])
            self.assertEqual(output["ConsumedUnit"], source["usage_unit"])
            self.assertIn('"provider":"' + source["cloud_provider"] + '"', output["Tags"])

    # -- input integrity ---------------------------------------------------
    def test_fixture_file_is_not_modified(self):
        before = pipeline.sha256_of(self.fixture_csv)

        self._run()

        after = pipeline.sha256_of(self.fixture_csv)
        self.assertEqual(before, after, "pipeline must not modify its input file")

    def test_fixture_is_unchanged_even_when_validation_fails(self):
        before = pipeline.sha256_of(self.fixture_csv)

        # Deliberately wrong expectation -> checks fail, but the input must
        # still be untouched.
        report = self._run(expected_rows=len(FIXTURE_ROWS) + 1)
        self.assertGreater(report["summary"]["failed"], 0)

        self.assertEqual(before, pipeline.sha256_of(self.fixture_csv))

    # -- determinism / guards ---------------------------------------------
    def test_determinism_check_is_present_and_passes(self):
        report = self._run()
        determinism = next(c for c in report["checks"] if c["id"] == "V-15")
        self.assertTrue(determinism["passed"])

    def test_wrong_expected_row_count_fails(self):
        report = self._run(expected_rows=len(FIXTURE_ROWS) + 1)
        self.assertGreater(report["summary"]["failed"], 0)

    def test_outputs_are_created_inside_the_temporary_directory(self):
        self._run()
        self.assertTrue(self.output_csv.exists())
        self.assertFalse(self.output_csv.is_relative_to(ROOT / "data"))


if __name__ == "__main__":
    unittest.main()
