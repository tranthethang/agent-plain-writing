"""Which text and which types banned and warning phrases apply to (standard library only)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "shared" / "scripts" / "check_style.py"


def run_checker(text, lang, doc_type="common", *args, config=None):
    with tempfile.TemporaryDirectory() as d:
        draft = Path(d) / "draft.md"
        draft.write_text(text + "\n", encoding="utf-8")
        cfg = Path(d) / "PLAIN-WRITING.md"
        cfg.write_text(f"```plain-writing\n{config or '{}'}\n```\n", encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(CHECKER), str(draft), "--lang", lang, "--type", doc_type,
             "--config", str(cfg), *args],
            capture_output=True, text=True,
        )


class MaskTests(unittest.TestCase):
    def assert_code(self, code, text, lang="en", doc_type="common", **kw):
        r = run_checker(text, lang, doc_type, **kw)
        self.assertEqual(r.returncode, code, f"{text!r}\n{r.stdout}{r.stderr}")

    def test_bold_label_passes_in_user_guide(self):
        self.assert_code(0, "Tap **Configure**.", "en", "user-guide")
        self.assert_code(0, "Chạm **Cấu hình**.", "vi", "user-guide")

    def test_bold_is_still_matched_elsewhere(self):
        self.assert_code(1, "**Seamless sync:** it copies files.")
        self.assert_code(1, "Tap configure.", "en", "user-guide")

    def test_quoted_phrase_passes(self):
        for left, right in (('"', '"'), ("“", "”"), ("「", "」"), ("『", "』")):
            r = run_checker(f"The page says {left}robust{right} there.", "en")
            self.assertNotIn("Banned phrase", r.stdout, left)
        self.assert_code(1, "The page says robust there.")

    def test_project_banned_phrase_is_masked_in_quotes(self):
        cfg = '{"banned": ["zorblax"]}'
        self.assert_code(0, 'The label reads "zorblax".', config=cfg)
        self.assert_code(1, "The zorblax restarts.", config=cfg)

    def test_unclosed_quote_does_not_hide_the_next_line(self):
        self.assert_code(1, 'A stray " mark.\nThe tool is robust.\nAnother " mark.')


class WarnScopeTests(unittest.TestCase):
    MOVED = {
        "en": (["matters", "landscape", "quietly"], "secure"),
        "vi": (["hạng mục"], "phù hợp"),
        "ja": (["強力な"], "安全に"),
    }
    VAGUE = {
        "en": ["appropriate", "as needed", "if necessary", "etc.", "quickly", "easily", "flexible",
               "efficient", "user-friendly"],
        "vi": ["thích hợp", "nếu cần", "v.v", "nhanh chóng", "dễ dàng", "linh hoạt", "hiệu quả"],
        "ja": ["適切", "適宜", "必要に応じて", "迅速", "容易に", "柔軟", "効率的"],
    }

    def test_moved_phrases_only_warn(self):
        for lang, (plain, typed) in self.MOVED.items():
            for phrase in plain + [typed]:
                r = run_checker(f"X {phrase} X.", lang, "common")
                self.assertEqual(r.returncode, 0, f"{phrase}\n{r.stdout}")
                self.assertIn(f'Ambiguous phrase "{phrase}"', r.stdout)

    def test_typed_warning_is_silent_for_other_types(self):
        for lang, (_, typed) in self.MOVED.items():
            r = run_checker(f"X {typed} X.", lang, "user-guide")
            self.assertNotIn(f'"{typed}"', r.stdout, lang)

    def test_vague_words_only_warn_in_common(self):
        for lang, phrases in self.VAGUE.items():
            for phrase in phrases:
                r = run_checker(f"X {phrase} X.", lang, "common")
                self.assertEqual(r.returncode, 0, f"{phrase}\n{r.stdout}")
                self.assertIn(f'Ambiguous phrase "{phrase}"', r.stdout)
        self.assertNotIn("など", run_checker("x", "ja", "common", "--rules").stdout)

    def test_rules_list_moved_phrases_under_warn(self):
        for lang, (plain, typed) in self.MOVED.items():
            out = run_checker("x", lang, "common", "--rules").stdout
            banned, warn = out.split("\nwarn (")
            for phrase in plain + [typed]:
                self.assertIn(f"- {phrase}", warn, lang)
                self.assertNotIn(f"- {phrase} ->", banned, lang)
                self.assertNotIn(f"- {phrase}\n", banned, lang)

TEMPLATE = ROOT / "shared" / "templates" / "PLAIN-WRITING.example.md"


class AllowTests(unittest.TestCase):
    CONFIG = '{"allow": ["robust"]}'

    def test_allowed_phrase_passes_and_others_still_fail(self):
        self.assertEqual(run_checker("The tool is robust.", "en", config=self.CONFIG).returncode, 0)
        r = run_checker("The tool is seamless.", "en", config=self.CONFIG)
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_allowed_warning_phrase_is_silent(self):
        r = run_checker("It moreover works.", "en", config='{"allow": ["Moreover"]}')
        self.assertNotIn("Ambiguous phrase", r.stdout)

    def test_rules_omit_allowed_phrases(self):
        out = run_checker("x", "en", "common", "--rules", config='{"allow": ["robust", "moreover"]}').stdout
        self.assertNotIn("- robust", out)
        self.assertNotIn("- moreover", out)
        self.assertIn("- seamless", out)

    def test_project_banned_beats_allow(self):
        config = '{"allow": ["robust"], "banned": ["robust"]}'
        self.assertEqual(run_checker("The tool is robust.", "en", config=config).returncode, 1)

    def test_template_config_loads(self):
        r = subprocess.run(
            [sys.executable, str(CHECKER), "--rules", "--config", str(TEMPLATE)],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
