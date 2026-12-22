"""Tests for the api-design and user-guide structure checks, `*` bullets and unknown config fields."""
import json
import re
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


def sections(lang):
    prof = json.loads((SHARED / "languages" / lang / "profile.json").read_text(encoding="utf-8"))
    return prof["api_sections"]


def spec(lang="en", titles=None, processing="TBD-1", question="- TBD-1: which code?"):
    titles = titles or sections(lang)
    bodies = {sections(lang)[3]: processing, sections(lang)[-1]: question}
    return "\n\n".join(f"## {t}\n\n{bodies.get(t, 'X')}" for t in titles) + "\n"


class ApiDesignTests(unittest.TestCase):
    def assert_issue(self, text, part):
        r = run(text, "api-design")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(part, r.stdout)

    def test_full_template_passes(self):
        for lang in LANGS:
            r = run(spec(lang), "api-design", lang)
            self.assertEqual(r.returncode, 0, f"{lang}: {r.stdout}{r.stderr}")

    def test_section_faults(self):
        t = sections("en")
        self.assert_issue(spec(titles=t[:4] + t[5:]), "Missing section: Errors")
        self.assert_issue(spec(titles=t + ["Changelog"]), "Section outside the template: Changelog")
        self.assert_issue(spec(titles=[t[1], t[0], *t[2:]]), "Sections out of order")

    def test_tbd_faults(self):
        self.assert_issue(spec(processing="TBD-1 and TBD"), "Bare TBD")
        self.assert_issue(spec(processing="TBD-1 and TBD-2"), "No question under Open items: TBD-2")
        self.assert_issue(spec(processing="None"), "Question with no inline mark: TBD-1")

    def test_empty_cell(self):
        self.assert_issue("| a | b |\n|---|---|\n| x |  |\n", "Empty table cell (line 3)")
        self.assertEqual(run("| a | b |\n|---|---|\n| x \\| y | z |\n", "api-design").returncode, 0)

    def test_fragment_gets_a_warning_only(self):
        r = run("The client sends the id.\n", "api-design")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("structure was not checked", r.stdout)

    def test_titles_match_their_mirrors(self):
        body = (SHARED / "doc-types" / "api-design.md").read_text(encoding="utf-8")
        body = body.split("## Template")[1].split("\n## ")[0]
        self.assertEqual(re.findall(r"^\d\. \*\*(.+?)\.\*\*", body, re.M), sections("en"))
        for lang in ("vi", "ja"):
            text = (SHARED / "languages" / lang / "profile.md").read_text(encoding="utf-8")
            table = dict(re.findall(r"^\| (.+?) \| (.+?) \|$", text, re.M))
            self.assertEqual([table[t] for t in sections("en")], sections(lang), lang)


class UserGuideTests(unittest.TestCase):
    TABLE = "\n## If something goes wrong\n\n| You see | Do |\n|---|---|\n| A | B |\n"

    def guide(self, *counts):
        parts = ["# Change it\n"]
        parts += ["\n".join(f"{i}. Tap **A**." for i in range(1, n + 1)) + "\n" for n in counts]
        return "\n".join(parts) + self.TABLE

    def test_step_limit(self):
        self.assertEqual(run(self.guide(7), "user-guide").returncode, 0)
        r = run(self.guide(8), "user-guide")
        self.assertEqual(r.returncode, 1)
        self.assertIn("8 steps (max 7)", r.stdout)

    def test_step_one_starts_a_new_procedure(self):
        self.assertEqual(run(self.guide(5, 5), "user-guide").returncode, 0)

    def test_missing_table(self):
        r = run(self.guide(3).replace(self.TABLE, ""), "user-guide")
        self.assertEqual(r.returncode, 1)
        self.assertIn("No troubleshooting table", r.stdout)

    def test_project_step_limit(self):
        cfg = '```plain-writing\n{"limits": {"user-guide": {"steps": 9}}}\n```\n'
        self.assertEqual(run(self.guide(9), "user-guide", config=cfg).returncode, 0)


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


if __name__ == "__main__":
    unittest.main()
