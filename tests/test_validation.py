"""Unit tests for the validation rules.

Each test builds a tiny, valid dataset and then breaks exactly one thing, so we
can prove the matching check fails.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from fineopsflow import config  # noqa: E402
from fineopsflow.transform import tags_to_json  # noqa: E402
from fineopsflow.validation import validate  # noqa: E402

GOOD_SHA = config.EXPECTED_SOURCE_SHA256


def source_row(**overrides):
    row = {
        "account_id": "acct-001",
        "currency": "USD",
        "usage_quantity": "83.9565",
        "usage_unit": "GB-month",
        "list_cost": "9.6164",
        "cloud_provider": "AWS",
        "region": "us-west-2",
        "resource_type": "ObjectStorage",
        "service": "Storage",
        "tags": "team=Mobile;bu=Finance;env=staging;provider=AWS;service=Storage",
    }
    row.update(overrides)
    return row


def output_row(src):
    return {
        "BillingAccountId": src["account_id"],
        "BillingCurrency": src["currency"],
        "ConsumedQuantity": src["usage_quantity"],
        "ConsumedUnit": src["usage_unit"],
        "ListCost": src["list_cost"],
        "Provider": src["cloud_provider"],
        "RegionId": src["region"],
        "ResourceType": src["resource_type"],
        "ServiceName": src["service"],
        "Tags": tags_to_json(src["tags"]),
    }


def run_checks(sources, outputs, expected_rows=None):
    return validate(
        source_rows=sources,
        output_rows=outputs,
        output_columns=config.OUTPUT_COLUMNS,
        source_sha_before=GOOD_SHA,
        source_sha_after=GOOD_SHA,
        expected_rows=len(sources) if expected_rows is None else expected_rows,
    )


def status(checks, check_id):
    return next(c for c in checks if c.id == check_id).passed


class TestValidationRules(unittest.TestCase):
    def setUp(self):
        self.sources = [source_row(), source_row(account_id="acct-002")]
        self.outputs = [output_row(r) for r in self.sources]

    def test_clean_dataset_passes_every_check(self):
        checks = run_checks(self.sources, self.outputs)
        self.assertTrue(all(c.passed for c in checks), [c.detail for c in checks if not c.passed])

    def test_null_value_fails_v04(self):
        self.outputs[0]["RegionId"] = ""
        self.assertFalse(status(run_checks(self.sources, self.outputs), "V-04"))

    def test_placeholder_fails_v05(self):
        self.outputs[0]["ConsumedUnit"] = "Unknown"
        self.assertFalse(status(run_checks(self.sources, self.outputs), "V-05"))

    def test_unexpected_provider_fails_v06(self):
        self.outputs[0]["Provider"] = "Oracle"
        self.assertFalse(status(run_checks(self.sources, self.outputs), "V-06"))

    def test_wrong_currency_fails_v07(self):
        self.outputs[0]["BillingCurrency"] = "EUR"
        self.assertFalse(status(run_checks(self.sources, self.outputs), "V-07"))

    def test_altered_list_cost_fails_v09_and_v10(self):
        self.outputs[0]["ListCost"] = "9.6165"  # one unit in the 4th decimal
        checks = run_checks(self.sources, self.outputs)
        self.assertFalse(status(checks, "V-09"))
        self.assertFalse(status(checks, "V-10"))

    def test_altered_quantity_fails_v11(self):
        self.outputs[0]["ConsumedQuantity"] = "83.9566"
        self.assertFalse(status(run_checks(self.sources, self.outputs), "V-11"))

    def test_altered_tags_fail_v12(self):
        self.outputs[0]["Tags"] = '{"team":"Wrong"}'
        self.assertFalse(status(run_checks(self.sources, self.outputs), "V-12"))

    def test_row_count_mismatch_fails_v02(self):
        checks = run_checks(self.sources, self.outputs[:1])
        self.assertFalse(status(checks, "V-02"))

    def test_wrong_column_order_fails_v03(self):
        broken = [dict(reversed(list(o.items()))) for o in self.outputs]
        checks = validate(
            source_rows=self.sources,
            output_rows=broken,
            output_columns=list(reversed(config.OUTPUT_COLUMNS)),
            source_sha_before=GOOD_SHA,
            source_sha_after=GOOD_SHA,
            expected_rows=len(self.sources),
        )
        self.assertFalse(status(checks, "V-03"))


class TestRawIntegrityRule(unittest.TestCase):
    def test_changed_sha_fails_v13(self):
        src = [source_row()]
        out = [output_row(src[0])]
        checks = validate(
            source_rows=src,
            output_rows=out,
            output_columns=config.OUTPUT_COLUMNS,
            source_sha_before=GOOD_SHA,
            source_sha_after="0" * 64,
            expected_rows=1,
        )
        self.assertFalse(status(checks, "V-13"))


if __name__ == "__main__":
    unittest.main()
