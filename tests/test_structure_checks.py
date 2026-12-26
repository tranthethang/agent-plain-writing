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


def spec(lang="en", titles=None, errors="TBD-1", question="- TBD-1: which code?"):
    titles = titles or sections(lang)
    bodies = {sections(lang)[4]: errors, sections(lang)[-1]: question}
    return "\n\n".join(f"## {t}\n\n{bodies.get(t, 'X')}" for t in titles) + "\n"


class ApiDesignTests(unittest.TestCase):
    def assert_issue(self, text, part):
        r = run(text, "api-design")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(part, r.stdout)

    def test_sections_are_guidance(self):
        for lang in LANGS:
            t = sections(lang)
            layouts = {
                "full": t,
                "missing": t[:5] + t[6:],
                "extra": [*t[:7], "Changelog", t[7]],
                "renamed": ["Purpose", *t[1:]],
                "reordered": [t[1], t[0], *t[2:]],
                "no known title": ["A", "B"],
            }
            for name, titles in layouts.items():
                with self.subTest(lang=lang, layout=name):
                    text = "Text.\n" if name == "no known title" else spec(lang, titles)
                    text = f"## A\n\n{text}" if name == "no known title" else text
                    r = run(text, "api-design", lang)
                    self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                    self.assertNotIn("section", r.stdout.lower())

    def test_tables_and_steps_are_free(self):
        text = spec(errors="TBD-1").replace(
            "## Endpoint and request\n\nX",
            "## Endpoint and request\n\n| Type | Field |\n|---|---|\n| string | `x` |",
        ).replace(
            "## Processing and side effects\n\nX",
            "## Processing and side effects\n\nExecution order: `TBD-1`\n\n1. Check a.\n2. Check b.\n\nThere are none.",
        )
        r = run(text, "api-design")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_tbd_faults(self):
        self.assert_issue(spec(errors="TBD-1 and TBD"), "Bare TBD")
        self.assert_issue(spec(errors="TBD-1 and TBD-2"), "No question for: TBD-2")
        self.assert_issue(spec(errors="X"), "Question with no inline mark: TBD-1")

    def test_empty_cell(self):
        self.assert_issue("| a | b |\n|---|---|\n| x |  |\n", "Empty table cell (line 3)")
        self.assertEqual(run("| a | b |\n|---|---|\n| x \\| y | z |\n", "api-design").returncode, 0)

    def test_words_and_diagram(self):
        self.assert_issue("The system shall return 200.\n", "Forbidden RFC 2119 synonym")
        self.assert_issue("The system handles this in the appropriate way.\n", "appropriate")
        r = run("The API saves it.\n\n```mermaid\nflowchart LR\n  A[One] --> B[Two]\n```\n", "api-design")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("Mermaid block has only 2 node(s)", r.stdout)

    def test_unsourced_number_still_fails(self):
        with tempfile.TemporaryDirectory() as d:
            draft, brief = Path(d) / "t.md", Path(d) / "brief.md"
            brief.write_text("The note has at most 200 characters.\n", encoding="utf-8")
            for text, code in (("The note is one character over 200.\n", 0), ("The note has 201 characters.\n", 1)):
                draft.write_text(text, encoding="utf-8")
                r = subprocess.run([sys.executable, str(CHECKER), str(draft), "--lang", "en", "--type", "api-design",
                                    "--source", str(brief)], capture_output=True, text=True)
                self.assertEqual(r.returncode, code, r.stdout + r.stderr)

    def test_titles_match_their_mirrors(self):
        body = (SHARED / "doc-types" / "api-design.md").read_text(encoding="utf-8")
        body = body.split("## Sections")[1].split("\n## ")[0]
        self.assertEqual(re.findall(r"^\d\. \*\*(.+?)\.\*\*", body, re.M), sections("en"))
        for lang in ("vi", "ja"):
            text = (SHARED / "languages" / lang / "profile.md").read_text(encoding="utf-8")
            table = dict(re.findall(r"^\| (.+?) \| (.+?) \|$", text, re.M))
            self.assertEqual([table[t] for t in sections("en")], sections(lang), lang)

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

        body = " ".join(["word"] * 610)
        r_tb = run(f"## One\n\n{body}.\n", "tech-blog")
        self.assertIn("tech-blog has 1 ## sections (expected 3-5)", r_tb.stdout)

    def test_rules_and_scaffold_modes(self):
        r_rules = subprocess.run(
            [sys.executable, str(CHECKER), "--rules", "--lang", "en", "--type", "user-guide"],
            capture_output=True, text=True,
        )
        self.assertEqual(r_rules.returncode, 0, r_rules.stderr)
        self.assertIn("steps_max=7", r_rules.stdout)
        self.assertIn("configure", r_rules.stdout)
        self.assertNotIn("leverage", r_rules.stdout)
        self.assertNotIn("user-friendly", r_rules.stdout)

        expected_err_cols = {
            "en": "| Condition | HTTP status | Error code |",
            "vi": "| Điều kiện | Mã HTTP | Mã lỗi |",
            "ja": "| 条件 | HTTPステータス | エラーコード |",
        }
        expected_guide_cols = {
            "en": "| You see | What to do |",
            "vi": "| Bạn thấy | Cách xử lý |",
            "ja": "| 表示内容 | 対処方法 |",
        }
        expected_guide_goal = {
            "en": "Goal:",
            "vi": "Mục tiêu:",
            "ja": "目的：",
        }
        for lang in LANGS:
            r_sc = subprocess.run(
                [sys.executable, str(CHECKER), "--scaffold", "--lang", lang, "--type", "api-design"],
                capture_output=True, text=True,
            )
            self.assertEqual(r_sc.returncode, 0, r_sc.stderr)
            for heading in sections(lang):
                self.assertIn(f"## {heading}", r_sc.stdout)
            self.assertIn(expected_err_cols[lang], r_sc.stdout)
            self.assertEqual(run(r_sc.stdout, "api-design", lang).returncode, 0)

            r_ug = subprocess.run(
                [sys.executable, str(CHECKER), "--scaffold", "--lang", lang, "--type", "user-guide"],
                capture_output=True, text=True,
            )
            self.assertEqual(r_ug.returncode, 0, r_ug.stderr)
            self.assertIn(expected_guide_goal[lang], r_ug.stdout)
            self.assertIn(expected_guide_cols[lang], r_ug.stdout)
            self.assertEqual(run(r_ug.stdout, "user-guide", lang).returncode, 0)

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

    def test_profile_api_rules_schema_parity(self):
        keys = []
        for lang in LANGS:
            prof = json.loads((SHARED / "languages" / lang / "profile.json").read_text(encoding="utf-8"))
            keys.append(set(prof["api_rules"].keys()))
        self.assertEqual(keys[0], keys[1])
        self.assertEqual(keys[1], keys[2])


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

    def test_numbers_continue_across_parts(self):
        def split(first, last):
            parts = [("Open it", 1, first), ("Finish it", first + 1, last)]
            return "# Change it\n\n" + "\n".join(
                f"## {title}\n\n" + "".join(f"{i}. Tap **A**.\n" for i in range(start, end + 1))
                for title, start, end in parts) + self.TABLE
        r = run(split(6, 10), "user-guide")
        self.assertEqual(r.returncode, 0, r.stdout)
        r = run(split(6, 14), "user-guide")
        self.assertEqual(r.returncode, 1)
        self.assertIn("8 steps (max 7)", r.stdout)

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

def example(lang, doc_type):
    return (SHARED / "languages" / lang / "examples" / f"{doc_type}.md").read_text(encoding="utf-8")


def scaffold(lang, doc_type):
    return subprocess.run([sys.executable, str(CHECKER), "--scaffold", "--lang", lang, "--type", doc_type],
                          capture_output=True, text=True, check=True).stdout


class ExampleMatchesScaffoldTests(unittest.TestCase):
    def test_errors_header(self):
        for lang in LANGS:
            title = sections(lang)[4]
            header = re.compile(rf"^## {re.escape(title)}\n+(\|.*\|)$", re.M)
            self.assertEqual(header.search(example(lang, "api-design")).group(1),
                             header.search(scaffold(lang, "api-design")).group(1), lang)

    def test_user_guide_closing_heading(self):
        for lang in LANGS:
            last = [l for l in scaffold(lang, "user-guide").splitlines() if l.startswith("## ")][-1]
            self.assertIn(last, example(lang, "user-guide").splitlines(), lang)


if __name__ == "__main__":
    unittest.main()
