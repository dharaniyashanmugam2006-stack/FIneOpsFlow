"""End-to-end test of the pipeline on a 100-row slice of the real dataset.

Uses a temporary directory, so the real project files are never touched.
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

SAMPLE_SIZE = 100


class TestPipelineEndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self.tmp.name)
        self.sample_csv = self.tmp_dir / "sample_input.csv"
        self.output_csv = self.tmp_dir / "focus_out.csv"

        # Read the header + first N rows of the REAL raw file (read-only).
        with config.RAW_CSV.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader)
            rows = [next(reader) for _ in range(SAMPLE_SIZE)]

        with self.sample_csv.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)

    def tearDown(self):
        self.tmp.cleanup()

    def test_pipeline_produces_expected_shape_and_passes_all_checks(self):
        report = pipeline.run(
            input_path=self.sample_csv,
            output_path=self.output_csv,
            expected_rows=SAMPLE_SIZE,
            write_reports=False,
        )

        self.assertEqual(report["summary"]["failed"], 0,
                         [c for c in report["checks"] if not c["passed"]])
        self.assertEqual(report["output"]["rows"], SAMPLE_SIZE)
        self.assertEqual(report["output"]["columns"], 10)

        with self.output_csv.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            self.assertEqual(reader.fieldnames, config.OUTPUT_COLUMNS)
            out_rows = list(reader)

        self.assertEqual(len(out_rows), SAMPLE_SIZE)
        for row in out_rows:
            self.assertTrue(row["Tags"].startswith("{"))
            self.assertNotEqual(row["ConsumedUnit"], "")

    def test_raw_file_is_not_modified(self):
        before = pipeline.sha256_of(config.RAW_CSV)
        pipeline.run(
            input_path=self.sample_csv,
            output_path=self.output_csv,
            expected_rows=SAMPLE_SIZE,
            write_reports=False,
        )
        self.assertEqual(before, pipeline.sha256_of(config.RAW_CSV))

    def test_determinism_check_is_present_and_passes(self):
        report = pipeline.run(
            input_path=self.sample_csv,
            output_path=self.output_csv,
            expected_rows=SAMPLE_SIZE,
            write_reports=False,
        )
        determinism = next(c for c in report["checks"] if c["id"] == "V-15")
        self.assertTrue(determinism["passed"])

    def test_wrong_expected_row_count_fails(self):
        report = pipeline.run(
            input_path=self.sample_csv,
            output_path=self.output_csv,
            expected_rows=SAMPLE_SIZE + 1,
            write_reports=False,
        )
        self.assertGreater(report["summary"]["failed"], 0)


if __name__ == "__main__":
    unittest.main()
