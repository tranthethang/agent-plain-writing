"""Tests for check_style.py exit codes on config and checker errors (standard library only)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "shared" / "scripts" / "check_style.py"
CLEAN = "The worker stopped. We restarted it.\n"


class CheckerErrorTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def check(self, content, config=None):
        """Run the checker on `content` (str or bytes) with an optional config object."""
        draft = self.dir / "draft.md"
        draft.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
        self.config = self.dir / "PLAIN-WRITING.md"
        self.config.write_text(f"```plain-writing\n{json.dumps(config or {})}\n```\n", encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(CHECKER), str(draft), "--lang", "en", "--type", "common",
             "--config", str(self.config)],
            capture_output=True, text=True,
        )

    def assert_error(self, result, *parts):
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(len(result.stderr.strip().splitlines()), 1, result.stderr)
        for part in parts:
            self.assertIn(part, result.stderr)

    def test_non_utf8_file_is_a_checker_error(self):
        self.assert_error(self.check(b"caf\xe9 is open\n"),
                          "Checker error, not a style violation: UnicodeDecodeError")

    def test_wrong_config_names_the_file_and_field(self):
        cases = [
            ({"limits": {"common": {"sentence": "20"}}}, "limits.common.sentence"),
            ({"limits": {"common": {"sentence": True}}}, "limits.common.sentence"),
            ({"limits": {"common": 20}}, "limits.common"),
            ({"limits": [1]}, "limits"),
            ({"banned": "synergy"}, "banned"),
            ({"terms": "rate limit"}, "terms"),
        ]
        cases.append(({"allow": "robust"}, "allow"))
        for config, field in cases:
            with self.subTest(config=config):
                result = self.check(CLEAN, config)
                self.assert_error(result, f"Invalid config in {self.config}: {field} ")

    def test_null_and_number_limits_are_valid(self):
        result = self.check(CLEAN, {"limits": {"common": {"sentence": 20, "terms": None}}})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_style_codes_stay_the_same(self):
        self.assertEqual(self.check(CLEAN).returncode, 0)
        result = self.check("The worker is very slow.\n")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Banned phrase", result.stdout)

    def test_empty_and_whitespace_only_files_fail(self):
        for label, content in (("empty", ""), ("spaces", "   \n\t  \n"), ("code_only", "```\nfoo\n```\n")):
            with self.subTest(case=label):
                result = self.check(content)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("Empty document", result.stdout)

    def test_source_grounding_and_missing_source(self):
        brief = self.dir / "brief.md"
        draft = self.dir / "draft.md"
        brief.write_text("The job took 5 minutes.\n", encoding="utf-8")
        draft.write_text("The job took 5 minutes and saved 42 percent.\n", encoding="utf-8")
        r_bad = subprocess.run(
            [sys.executable, str(CHECKER), str(draft), "--lang", "en", "--type", "tech-blog",
             "--source", str(brief)],
            capture_output=True, text=True,
        )
        self.assertEqual(r_bad.returncode, 1, r_bad.stdout + r_bad.stderr)
        self.assertIn("42", r_bad.stdout)

        r_missing = subprocess.run(
            [sys.executable, str(CHECKER), str(draft), "--lang", "en", "--type", "tech-blog",
             "--source", str(self.dir / "missing.md")],
            capture_output=True, text=True,
        )
        self.assertEqual(r_missing.returncode, 2, r_missing.stdout + r_missing.stderr)
        self.assertIn("Source file not found", r_missing.stderr)

    def test_scaffold_unsupported_type_and_missing_file_exit_2(self):
        r_sc = subprocess.run(
            [sys.executable, str(CHECKER), "--scaffold", "--lang", "en", "--type", "tech-blog"],
            capture_output=True, text=True,
        )
        self.assertEqual(r_sc.returncode, 2, r_sc.stdout + r_sc.stderr)

        r_no_file = subprocess.run(
            [sys.executable, str(CHECKER), "--lang", "en", "--type", "common"],
            capture_output=True, text=True,
        )
        self.assertEqual(r_no_file.returncode, 2, r_no_file.stdout + r_no_file.stderr)


    def test_extract_numbers_ignores_indented_code_and_hyphenated_ids(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("check_style", CHECKER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        indented = (
            "Response:\n\n"
            '    {"order_id": "550e8400-e29b-41d4-a716-446655440000", "status": "paid"}\n'
        )
        self.assertEqual(mod.extract_numbers(indented), set())

        hyphenated = "## db-stage-02 maintenance\n\nUpgrade cluster db-stage-02.\n"
        self.assertEqual(mod.extract_numbers(hyphenated), set())

        mixed = (
            "## db-stage-02\n\n"
            "    GET /v1/orders/550e8400-e29b-41d4-a716-446655440000\n\n"
            "Latency dropped from 120 ms to 42.5 ms (64%).\n"
        )
        self.assertEqual(mod.extract_numbers(mixed), {"120", "42.5", "64"})

        # Dates, numeric ranges, and compound numeric modifiers stay extracted.
        self.assertEqual(mod.extract_numbers("On 2026-12-03, values are 10-20.\n"), {"2026", "12", "03", "10", "20"})
        self.assertEqual(
            mod.extract_numbers("A 30-minute timeout and a 5-day limit with a 10-second retry.\n"),
            {"30", "5", "10"},
        )
        self.assertEqual(mod.extract_numbers("ID 550e8400-e29b-41d4-a716-446655440000 and api-v2-123.\n"), set())


if __name__ == "__main__":
    unittest.main()
