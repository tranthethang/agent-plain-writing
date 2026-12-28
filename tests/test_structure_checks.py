"""Tests for the prose and user-guide structure checks, `*` bullets and unknown config fields."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
CHECKER = SHARED / "scripts" / "check_style.py"
LANGS = ("vi", "en", "ja")


def run(text, doc_type, lang="en", config=None):
    with tempfile.TemporaryDirectory() as d:
        draft, cfg = Path(d) / "t.md", Path(d) / "PLAIN-WRITING.md"
        draft.write_text(text, encoding="utf-8")
        cfg.write_text(config or "", encoding="utf-8")
        return subprocess.run([sys.executable, str(CHECKER), str(draft), "--lang", lang,
                               "--type", doc_type, "--config", str(cfg)], capture_output=True, text=True)


class SharedCheckTests(unittest.TestCase):
    def test_unsourced_number_still_fails(self):
        with tempfile.TemporaryDirectory() as d:
            draft, brief = Path(d) / "t.md", Path(d) / "brief.md"
            brief.write_text("The note has at most 200 characters.\n", encoding="utf-8")
            for text, code in (("The note is one character over 200.\n", 0), ("The note has 201 characters.\n", 1)):
                draft.write_text(text, encoding="utf-8")
                r = subprocess.run([sys.executable, str(CHECKER), str(draft), "--lang", "en", "--type", "common",
                                    "--source", str(brief)], capture_output=True, text=True)
                self.assertEqual(r.returncode, code, r.stdout + r.stderr)

    def test_prose_structure_essay_and_common(self):
        r_essay = run("## Section one\n\nA thought.\n", "essay")
        self.assertEqual(r_essay.returncode, 1, r_essay.stdout)
        self.assertIn("Section heading not allowed in essay", r_essay.stdout)

        r_open = run("One. Two. Three.\n", "common")
        self.assertEqual(r_open.returncode, 1, r_open.stdout)
        self.assertIn("Opening paragraph in common has 3 sentences", r_open.stdout)

        r_stac = run("One.\n\nTwo.\n\nThree.\n", "common")
        self.assertEqual(r_stac.returncode, 0, r_stac.stdout)
        self.assertIn("Staccato rhythm: 3", r_stac.stdout)

    def test_rules_and_scaffold_modes(self):
        r_rules = subprocess.run(
            [sys.executable, str(CHECKER), "--rules", "--lang", "en", "--type", "user-guide"],
            capture_output=True, text=True,
        )
        self.assertEqual(r_rules.returncode, 0, r_rules.stderr)
        self.assertNotIn("steps_max", r_rules.stdout)
        self.assertIn("configure", r_rules.stdout)
        self.assertNotIn("leverage", r_rules.stdout)
        self.assertNotIn("user-friendly", r_rules.stdout)

        expected_guide_problem = {
            "en": "### What the reader sees",
            "vi": "### Điều người đọc thấy",
            "ja": "### 読者に見えるもの",
        }
        expected_guide_goal = {
            "en": "Goal:",
            "vi": "Mục tiêu:",
            "ja": "目的：",
        }
        for lang in LANGS:
            r_ug = subprocess.run(
                [sys.executable, str(CHECKER), "--scaffold", "--lang", lang, "--type", "user-guide"],
                capture_output=True, text=True,
            )
            self.assertEqual(r_ug.returncode, 0, r_ug.stderr)
            self.assertIn(expected_guide_goal[lang], r_ug.stdout)
            self.assertIn(expected_guide_problem[lang], r_ug.stdout)
            self.assertNotIn("|", r_ug.stdout)
            r_check = run(r_ug.stdout, "user-guide", lang)
            self.assertEqual(r_check.returncode, 0, r_check.stdout)

        with tempfile.TemporaryDirectory() as d:
            cfg = Path(d) / "PLAIN-WRITING.md"
            cfg.write_text(
                '```plain-writing\n{"banned": ["synergy", "leverage"], "terms": ["webhook", "cursor"]}\n```\n',
                encoding="utf-8",
            )
            r_proj = subprocess.run(
                [sys.executable, str(CHECKER), "--rules", "--lang", "en", "--type", "common", "--config", str(cfg)],
                capture_output=True, text=True,
            )
            self.assertEqual(r_proj.returncode, 0, r_proj.stderr)
            self.assertIn("- synergy", r_proj.stdout)
            self.assertIn("project_terms: webhook, cursor", r_proj.stdout)

class UserGuideTests(unittest.TestCase):
    LIMIT_9 = '```plain-writing\n{"limits": {"user-guide": {"steps": 9}}}\n```\n'
    STEP = {"en": "Tap **A**.", "vi": "Chạm **A**.", "ja": "**A**をタップします。"}

    def guide(self, *counts, lang="en"):
        parts = ["# A\n"]
        parts += ["".join(f"{i}. {self.STEP[lang]}\n" for i in range(1, n + 1)) for n in counts]
        return "\n".join(parts)

    def test_long_list_without_a_table_passes_by_default(self):
        for lang in LANGS:
            r = run(self.guide(12, lang=lang), "user-guide", lang)
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertNotIn("table", r.stdout)

    def test_project_step_limit(self):
        for lang in LANGS:
            r = run(self.guide(9, lang=lang), "user-guide", lang, config=self.LIMIT_9)
            self.assertEqual(r.returncode, 0, r.stdout)
            r = run(self.guide(10, lang=lang), "user-guide", lang, config=self.LIMIT_9)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("10 steps (max 9)", r.stdout)

    def test_rules_print_the_project_step_limit(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = Path(d) / "PLAIN-WRITING.md"
            cfg.write_text(self.LIMIT_9, encoding="utf-8")
            r = subprocess.run([sys.executable, str(CHECKER), "--rules", "--lang", "en", "--type", "user-guide",
                                "--config", str(cfg)], capture_output=True, text=True)
        self.assertIn("steps_max=9", r.stdout)

    def test_step_one_starts_a_new_procedure(self):
        self.assertEqual(run(self.guide(5, 5), "user-guide", config=self.LIMIT_9).returncode, 0)

    def test_heading_starts_a_new_count(self):
        def split(first, last):
            return "# Change it\n\n" + "\n".join(
                f"## {title}\n\n" + "".join(f"{i}. Tap **A**.\n" for i in range(start, end + 1))
                for title, start, end in (("Open it", 1, first), ("Finish it", first + 1, last)))
        self.assertEqual(run(split(6, 15), "user-guide", config=self.LIMIT_9).returncode, 0)
        r = run(split(6, 16), "user-guide", config=self.LIMIT_9)
        self.assertEqual(r.returncode, 1)
        self.assertIn("10 steps (max 9)", r.stdout)


class BulletTests(unittest.TestCase):
    ITEMS = ["The job runs now.", "**The** queue is empty.", "The cache is warm.",
             "The disk is full.", "The log is clean.", "The port is open."]

    def test_star_and_dash_bullets_give_the_same_result(self):
        star = run("".join(f"* {i}\n" for i in self.ITEMS), "common")
        dash = run("".join(f"- {i}\n" for i in self.ITEMS), "common")
        self.assertEqual(star.returncode, 0, star.stdout)
        self.assertEqual(star.stdout, dash.stdout)

    def test_star_rule_is_not_a_bullet(self):
        self.assertIn("2 sentences", run("One.\n\n* * *\n\nTwo.\n", "common").stdout)


class ConfigTests(unittest.TestCase):
    def test_unknown_names_exit_2(self):
        for data, name in (({"bannned": ["x"]}, "bannned"),
                           ({"limits": {"comon": {"sentence": 9}}}, "limits.comon"),
                           ({"limits": {"common": {"sentense": 9}}}, "limits.common.sentense")):
            r = run("Short text.\n", "common", config=f"```plain-writing\n{json.dumps(data)}\n```\n")
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn(name, r.stderr)

    def test_wrong_fence_warns(self):
        r = run("Short text.\n", "common", config='```json\n{"banned": ["short"]}\n```\n')
        self.assertEqual(r.returncode, 0)
        self.assertIn("did not read it", r.stderr)

    def test_shipped_template_is_valid(self):
        cfg = (SHARED / "templates" / "PLAIN-WRITING.example.md").read_text(encoding="utf-8")
        r = run("Short text.\n", "common", config=cfg)
        self.assertEqual((r.returncode, r.stderr), (0, ""))

def example(lang, doc_type):
    return (SHARED / "languages" / lang / "examples" / f"{doc_type}.md").read_text(encoding="utf-8")


def scaffold(lang, doc_type):
    return subprocess.run([sys.executable, str(CHECKER), "--scaffold", "--lang", lang, "--type", doc_type],
                          capture_output=True, text=True, check=True).stdout


class ExampleMatchesScaffoldTests(unittest.TestCase):
    def test_user_guide_closing_heading(self):
        for lang in LANGS:
            last = [l for l in scaffold(lang, "user-guide").splitlines() if l.startswith("## ")][-1]
            self.assertIn(last, example(lang, "user-guide").splitlines(), lang)


if __name__ == "__main__":
    unittest.main()
