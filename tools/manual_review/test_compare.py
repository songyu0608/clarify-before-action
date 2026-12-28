import json
import unittest
from pathlib import Path

from compare import report


SAMPLE = Path(__file__).with_name("sample.json").read_text(encoding="utf-8")


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(SAMPLE)
        self.versions = self.data["versions"]

    def test_scores_and_failure_ids(self):
        # The apparent gain disappears when both versions use the same cases.
        self.assertEqual(report(SAMPLE), """Common cases: picnic, soup, tea
demo-a  reviewed 4/4  passed 2/4  common 2/3
  failed: fruit, picnic
  material errors: -
  missing: -
demo-b  reviewed 3/4  passed 2/3  common 2/3
  failed: soup
  material errors: soup
  missing: fruit""")

    def test_missing_from_every_version(self):
        self.data["cases"]["bread"] = {"expected_action": "answer"}
        output = report(json.dumps(self.data))
        self.assertIn("reviewed 4/5  passed 2/4", output)
        self.assertIn("missing: bread\n", output)
        self.assertIn("missing: bread, fruit", output)

    def test_empty_version_has_no_score(self):
        self.versions["demo-c"] = {}
        output = report(json.dumps(self.data))
        self.assertIn("demo-c  reviewed 0/4  passed N/A", output)
        self.assertIn("missing: fruit, picnic, soup, tea", output)
        self.assertEqual(output.count("common N/A"), 3)

    def test_reject_duplicate_keys_instead_of_overwriting(self):
        for key in ("demo-a", "tea", "scope_match"):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "duplicate"):
                report(SAMPLE.replace(f'"{key}":', f'"{key}": null, "{key}":', 1))

    def test_reject_wrong_types_and_unknown_labels(self):
        row = self.versions["demo-b"]["tea"]
        for field, value in (("scope_match", 1), ("material_error", "false"),
                             ("observed_action", "unknown"), ("note", "extra")):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "demo-b / tea"):
                self.versions["demo-b"]["tea"] = {**row, field: value}
                report(json.dumps(self.data))

    def test_reject_incomplete_review(self):
        del self.versions["demo-b"]["tea"]["scope_match"]
        with self.assertRaisesRegex(ValueError, "scope_match"):
            report(json.dumps(self.data))

    def test_reject_unknown_case(self):
        self.versions["demo-b"]["typo"] = {}
        with self.assertRaisesRegex(ValueError, "typo: unknown case"):
            report(json.dumps(self.data))

    def test_reject_invalid_expectation(self):
        self.data["cases"]["tea"]["expected_action"] = "other"
        with self.assertRaisesRegex(ValueError, "tea: invalid expected_action"):
            report(json.dumps(self.data))

    def test_reject_bad_structure(self):
        for key, value in (("versions", {}), ("cases", []), ("versions", {"": {}}),
                           ("versions", {"a": None}), ("cases", {"tea": "answer"})):
            with self.subTest(value=value), self.assertRaises(ValueError):
                report(json.dumps({**self.data, key: value}))


if __name__ == "__main__":
    unittest.main()
