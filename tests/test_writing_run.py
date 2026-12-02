"""Tests for shared/scripts/writing_run.py stage-handoff CLI (standard library only)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "shared" / "scripts" / "writing_run.py"


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True, text=True,
    )


class WritingRunTests(unittest.TestCase):
    def test_full_lifecycle(self):
        with tempfile.TemporaryDirectory() as d:
            r_new = run_cli("new", "--slug", "demo-post", "--lang", "en", "--type", "tech-blog", "--root", d)
            self.assertEqual(r_new.returncode, 0, r_new.stderr)
            run_dir = Path(r_new.stdout.strip())
            self.assertTrue(run_dir.is_dir())

            for fname in ("00-brief.md", "10-pitch.md", "20-draft.md", "30-edit-review.md", "40-final.md", "events.jsonl"):
                self.assertTrue((run_dir / fname).is_file(), fname)

            (run_dir / "20-draft.md").write_text("The worker stopped. We restarted it.\n", encoding="utf-8")

            r_pitch = run_cli("stage", str(run_dir), "pitch", "--note", "outline ready")
            self.assertEqual(r_pitch.returncode, 0, r_pitch.stderr)

            r_review = run_cli("stage", str(run_dir), "review", "--note", "checked")
            self.assertEqual(r_review.returncode, 0, r_review.stderr)
            review_text = (run_dir / "30-edit-review.md").read_text(encoding="utf-8")
            self.assertIn("## Review Lens", review_text)
            self.assertIn("## Editorial Notes", review_text)
            self.assertIn("## Style Check", review_text)
            self.assertIn("No violations.", review_text)

            r_status = run_cli("status", str(run_dir), "--json")
            self.assertEqual(r_status.returncode, 0, r_status.stderr)
            status = json.loads(r_status.stdout)
            self.assertEqual(status["current_stage"], "review")
            self.assertFalse(status["done"])

            r_done = run_cli("done", str(run_dir))
            self.assertEqual(r_done.returncode, 0, r_done.stderr)

            events = [json.loads(line) for line in (run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual([e["event"] for e in events], ["run_created", "stage_handoff", "stage_handoff", "run_done"])

    def test_no_run_skips_directory_creation(self):
        with tempfile.TemporaryDirectory() as d:
            r = run_cli("new", "--slug", "dry", "--lang", "en", "--type", "tech-blog", "--root", d, "--no-run")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertFalse((Path(d) / ".plain-writing").exists())

    def test_per_type_pitch_and_review_lens_templates(self):
        expected = {
            "essay": ("- Scenes / Sections:", "Showing over telling"),
            "tech-blog": ("- Scenes / Sections:", "No meta-report opening"),
            "common": ("- Fact / Step list:", "No telegram-style staccato"),
            "user-guide": ("- Fact / Step list:", "No internal-mechanism leaks"),
            "api-design": ("- Rule ownership map:", "No TBD-n inflation"),
        }
        with tempfile.TemporaryDirectory() as d:
            for doc_type, (pitch_marker, lens_marker) in expected.items():
                r = run_cli("new", "--slug", f"s-{doc_type}", "--lang", "en", "--type", doc_type, "--root", d)
                self.assertEqual(r.returncode, 0, r.stderr)
                run_dir = Path(r.stdout.strip())
                pitch_text = (run_dir / "10-pitch.md").read_text(encoding="utf-8")
                review_text = (run_dir / "30-edit-review.md").read_text(encoding="utf-8")
                self.assertIn(pitch_marker, pitch_text, doc_type)
                self.assertIn("## Review Lens", review_text, doc_type)
                self.assertIn(lens_marker, review_text, doc_type)
                self.assertIn("## Editorial Notes", review_text, doc_type)

            r_unknown = run_cli("new", "--slug", "s-unknown", "--lang", "en", "--type", "unknown-type", "--root", d)
            self.assertEqual(r_unknown.returncode, 0, r_unknown.stderr)
            unknown_dir = Path(r_unknown.stdout.strip())
            self.assertIn("- Fact / Step list:", (unknown_dir / "10-pitch.md").read_text(encoding="utf-8"))
            self.assertIn("No telegram-style staccato", (unknown_dir / "30-edit-review.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
