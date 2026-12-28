"""Tests soft-ceiling limits and rhythm variance checks in check_style.py (standard library only)."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "shared" / "scripts" / "check_style.py"


def run_checker(text, lang, doc_type="tech-blog"):
    with tempfile.TemporaryDirectory() as d:
        draft = Path(d) / "draft.md"
        draft.write_text(text + "\n", encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(CHECKER), str(draft), "--lang", lang, "--type", doc_type],
            capture_output=True, text=True,
        )


class RhythmCheckTests(unittest.TestCase):
    def test_soft_ceiling_warns_without_failing(self):
        # en tech-blog: soft=20, hard=30. A 24-word sentence should warn and exit 0.
        s24 = " ".join(["word"] * 24) + "."
        r = run_checker(s24, "en", "tech-blog")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("soft target 20", r.stdout)

    def test_hard_ceiling_fails(self):
        # en tech-blog: hard=30. A 32-word sentence should fail with exit 1.
        s32 = " ".join(["word"] * 32) + "."
        r = run_checker(s32, "en", "tech-blog")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("hard max 30", r.stdout)

    def test_paragraph_soft_and_hard_ceiling(self):
        # tech-blog: paragraph soft=6, hard=9 in every language.
        sentence = {"vi": "Máy chủ chạy lại. ", "en": "The server runs again. ", "ja": "再起動した。"}
        for lang, s in sentence.items():
            with self.subTest(lang=lang):
                r6 = run_checker(s * 6, lang)
                self.assertNotIn("soft target 6", r6.stdout)
                r7 = run_checker(s * 7, lang)
                self.assertEqual(r7.returncode, 0, r7.stdout + r7.stderr)
                self.assertIn("soft target 6", r7.stdout)
                r10 = run_checker(s * 10, lang)
                self.assertEqual(r10.returncode, 1, r10.stdout + r10.stderr)
                self.assertIn("hard max 9", r10.stdout)

    def test_monotonous_rhythm_warns_across_languages(self):
        cases = [
            ("en", " ".join(["One two three four five six."] * 5)),
            ("vi", " ".join(["Một hai ba bốn năm sáu."] * 5)),
            ("ja", "".join(["これはテスト用の短い文です。"] * 5)),
        ]
        for lang, text in cases:
            with self.subTest(lang=lang):
                r = run_checker(text, lang, "tech-blog")
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("Monotonous sentence rhythm", r.stdout)

    def test_varied_rhythm_has_no_monotony_warning(self):
        text = (
            "The cache failed. "
            "Every request hit the primary database at once and stalled the queue. "
            "We added a short lock. "
            "Latency dropped back to normal within two minutes of the deploy. "
            "Done."
        )
        r = run_checker(text, "en", "tech-blog")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("Monotonous sentence rhythm", r.stdout)


if __name__ == "__main__":
    unittest.main()
