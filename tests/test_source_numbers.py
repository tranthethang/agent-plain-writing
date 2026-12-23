"""Equal numbers in different formats match in the --source check (standard library only)."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("check_style", ROOT / "shared" / "scripts" / "check_style.py")
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)


def issues(draft, source):
    return checker.source_grounding_issues(draft, source)


class NumberFormatTests(unittest.TestCase):
    def test_equal_formats_match_both_ways(self):
        for a, b in [("10,000", "10.000"), ("10,000", "10000"), ("1.5", "1,5"),
                     ("1,000,000", "1.000.000"), ("1,234.5", "1.234,5")]:
            for draft, source in [(a, b), (b, a)]:
                with self.subTest(draft=draft, source=source):
                    self.assertEqual(issues(f"It holds {draft} rows.", f"It holds {source} rows."), [])

    def test_different_values_still_fail(self):
        self.assertTrue(issues("It holds 20.000 rows.", "It holds 10,000 rows."))

    def test_list_items_are_not_joined(self):
        self.assertEqual(issues("Pick 1 and 2.", "Options 1, 2 exist."), [])

    def test_leading_zero_is_not_a_thousands_group(self):
        self.assertTrue(issues("It takes 125 ms.", "It takes 0.125 s."))

    def test_numbers_in_source_code_count_as_sourced(self):
        for source in ("Set `limit=50`.", '```json\n{\n    "limit": 50\n}\n```', "Config:\n\n    limit = 50"):
            with self.subTest(source=source):
                self.assertEqual(issues("It keeps 50 rows.", source), [])
                self.assertTrue(issues("It keeps 60 rows.", source))


if __name__ == "__main__":
    unittest.main()
