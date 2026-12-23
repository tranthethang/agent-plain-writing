"""The `## Facts` answer key holds nothing that the writer cannot see in `## Brief`."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = sorted((ROOT / "evals" / "cases").glob("*.md"))

sys.path.insert(0, str(ROOT / "shared" / "scripts"))
from check_style import extract_numbers, list_counts  # noqa: E402

# A count of one item that the brief writes as a word ("an old desk fan").
ONE_ITEM = re.compile(r"\b1 (?=desk fan|chiếc quạt)|(?<=扇風機) 1台")


def section(text, heading):
    match = re.search(rf"^## {heading}\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    if not match:
        raise AssertionError(f"missing section: ## {heading}")
    return match.group(1)


def unsourced_numbers(text):
    brief = section(text, "Brief")
    facts = ONE_ITEM.sub("", section(text, "Facts"))
    return extract_numbers(facts) - extract_numbers(brief) - list_counts(brief)


class TestCaseFacts(unittest.TestCase):
    def test_fact_numbers_are_in_the_brief(self):
        self.assertTrue(CASES)
        for path in CASES:
            with self.subTest(case=path.stem):
                text = path.read_text(encoding="utf-8")
                self.assertEqual(unsourced_numbers(text), set())

    def test_number_only_in_facts_is_reported(self):
        text = "## Brief\n\nOne desk fan.\n\n## Facts\n- Fan: 1 desk fan\n- Delay: 73 seconds\n"
        self.assertEqual(unsourced_numbers(text), {"73"})


if __name__ == "__main__":
    unittest.main()
