"""Unit tests for the pure transform functions."""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from fineopsflow.transform import apply_transform, parse_tag_string, tags_to_json  # noqa: E402


class TestParseTagString(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(
            parse_tag_string("team=Mobile;bu=Finance"),
            {"team": "Mobile", "bu": "Finance"},
        )

    def test_all_five_keys_in_source_order(self):
        value = "team=Mobile;bu=Finance;env=staging;provider=AWS;service=Serverless"
        parsed = parse_tag_string(value)
        self.assertEqual(len(parsed), 5)
        self.assertEqual(parsed["provider"], "AWS")

    def test_trailing_semicolon_is_tolerated(self):
        self.assertEqual(parse_tag_string("a=1;b=2;"), {"a": "1", "b": "2"})

    def test_middle_empty_segment_is_skipped(self):
        self.assertEqual(parse_tag_string("a=1;;b=2"), {"a": "1", "b": "2"})

    def test_leading_trailing_and_middle_empty_segments_are_skipped(self):
        self.assertEqual(parse_tag_string(";;a=1;;b=2;;"), {"a": "1", "b": "2"})

    def test_whitespace_only_segment_is_skipped(self):
        self.assertEqual(parse_tag_string("a=1;  ;b=2"), {"a": "1", "b": "2"})

    def test_only_separators_raises(self):
        with self.assertRaises(ValueError):
            parse_tag_string(";;")

    def test_whitespace_is_trimmed(self):
        self.assertEqual(parse_tag_string(" a = 1 ; b = 2 "), {"a": "1", "b": "2"})

    def test_value_may_contain_equals_sign(self):
        # split on the FIRST '=' only, so the rest is preserved
        self.assertEqual(parse_tag_string("k=a=b"), {"k": "a=b"})

    def test_missing_equals_raises(self):
        with self.assertRaises(ValueError):
            parse_tag_string("teamMobile")

    def test_duplicate_key_raises(self):
        with self.assertRaises(ValueError):
            parse_tag_string("a=1;a=2")

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            parse_tag_string("")

    def test_none_raises(self):
        with self.assertRaises(ValueError):
            parse_tag_string(None)


class TestTagsToJson(unittest.TestCase):
    def test_is_valid_json(self):
        payload = tags_to_json("team=BI;bu=HR;env=prod")
        self.assertEqual(
            json.loads(payload),
            {"team": "BI", "bu": "HR", "env": "prod"},
        )

    def test_keys_are_sorted_and_output_is_deterministic(self):
        a = tags_to_json("z=1;a=2;m=3")
        b = tags_to_json("z=1;a=2;m=3")
        self.assertEqual(a, b)
        self.assertEqual(a, '{"a":"2","m":"3","z":"1"}')

    def test_values_preserved_exactly(self):
        payload = tags_to_json("env=staging")
        self.assertEqual(json.loads(payload)["env"], "staging")


class TestRegistry(unittest.TestCase):
    def test_identity_does_not_modify(self):
        self.assertEqual(apply_transform("identity", " 7.7912 "), " 7.7912 ")

    def test_unknown_transform_raises(self):
        with self.assertRaises(KeyError):
            apply_transform("does_not_exist", "x")


if __name__ == "__main__":
    unittest.main()
