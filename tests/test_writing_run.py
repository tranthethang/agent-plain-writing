"""Tests for shared/scripts/writing_run.py stage-handoff CLI (standard library only)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "shared" / "scripts" / "writing_run.py"
CLEAN = "The worker stopped. We restarted it.\n"
BANNED = "The worker is very slow.\n"


def run_cli(*args, cwd=None):
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True, text=True, cwd=cwd,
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

            (run_dir / "20-draft.md").write_text(CLEAN, encoding="utf-8")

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

            (run_dir / "40-final.md").write_text(CLEAN, encoding="utf-8")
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

    def test_review_lens_loaded_from_doc_types_not_hardcoded(self):
        source = CLI.read_text(encoding="utf-8")
        self.assertNotIn("REVIEW_LENSES", source)
        with tempfile.TemporaryDirectory() as d:
            r = run_cli("new", "--slug", "lens-check", "--lang", "en", "--type", "user-guide", "--root", d)
            self.assertEqual(r.returncode, 0, r.stderr)
            run_dir = Path(r.stdout.strip())
            review_text = (run_dir / "30-edit-review.md").read_text(encoding="utf-8")
            self.assertIn("- [ ] One action per step:", review_text)
            self.assertIn("- [ ] Troubleshooting table present:", review_text)

    def test_review_lens_loaded_from_packaged_skill_md(self):
        packaged_cli = ROOT / "skills" / "agent-plain-writing-user-guide" / "scripts" / "writing_run.py"
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(
                [sys.executable, str(packaged_cli), "new", "--slug", "pkg-lens", "--lang", "en", "--type", "user-guide", "--root", d],
                capture_output=True, text=True,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            run_dir = Path(r.stdout.strip())
            review_text = (run_dir / "30-edit-review.md").read_text(encoding="utf-8")
            self.assertIn("- [ ] One action per step:", review_text)
            self.assertIn("- [ ] Troubleshooting table present:", review_text)


class EnforcedCheckTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def new_run(self):
        r = run_cli("new", "--slug", "demo", "--lang", "en", "--type", "common", "--root", str(self.root))
        self.assertEqual(r.returncode, 0, r.stderr)
        return Path(r.stdout.strip())

    def event_names(self, run_dir):
        lines = (run_dir / "events.jsonl").read_text(encoding="utf-8").splitlines()
        return [json.loads(line)["event"] for line in lines]

    def test_done_right_after_new_is_refused(self):
        run_dir = self.new_run()
        r = run_cli("done", str(run_dir))
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("40-final.md", r.stderr)
        self.assertIn("done=False", run_cli("status", str(run_dir)).stdout)

    def test_done_refuses_a_missing_final(self):
        run_dir = self.new_run()
        (run_dir / "40-final.md").unlink()
        self.assertEqual(run_cli("done", str(run_dir)).returncode, 2)
        self.assertEqual(self.event_names(run_dir), ["run_created"])

    def test_done_closes_only_a_clean_final(self):
        run_dir = self.new_run()
        final = run_dir / "40-final.md"
        final.write_text(BANNED, encoding="utf-8")
        r = run_cli("done", str(run_dir))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('Banned phrase "very"', r.stderr)
        self.assertEqual(self.event_names(run_dir), ["run_created"])

        final.write_text(CLEAN, encoding="utf-8")
        r = run_cli("done", str(run_dir), "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["event"], "run_done")
        self.assertEqual(self.event_names(run_dir), ["run_created", "run_done"])

    def test_done_passes_checker_options(self):
        run_dir = self.new_run()
        (run_dir / "40-final.md").write_text(CLEAN, encoding="utf-8")
        config = self.root / "PLAIN-WRITING.md"
        config.write_text('```plain-writing\n{"banned": ["restarted"]}\n```\n', encoding="utf-8")
        r = run_cli("done", str(run_dir), "--non-tech", "--config", str(config))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('Banned phrase "restarted"', r.stderr)

    def test_short_brief_option_is_gone(self):
        run_dir = self.new_run()
        for command in (("done", str(run_dir)), ("stage", str(run_dir), "review")):
            r = run_cli(*command, "--short-brief")
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("--short-brief", r.stderr)

    def test_review_returns_the_checker_code(self):
        run_dir = self.new_run()
        draft = run_dir / "20-draft.md"
        for text in (" \n\u3000\n", None):
            with self.subTest(text=text):
                if text is None:
                    draft.unlink()
                else:
                    draft.write_text(text, encoding="utf-8")
                for stage in (("review",), ("draft", "--check")):
                    r = run_cli("stage", str(run_dir), *stage)
                    self.assertEqual(r.returncode, 2, r.stdout)
                    self.assertIn("20-draft.md", r.stderr)
        self.assertEqual(self.event_names(run_dir), ["run_created"])

        for text, code in ((BANNED, 1), (CLEAN, 0)):
            with self.subTest(text=text):
                draft.write_text(text, encoding="utf-8")
                r = run_cli("stage", str(run_dir), "review")
                self.assertEqual(r.returncode, code, r.stdout + r.stderr)
                review = (run_dir / "30-edit-review.md").read_text(encoding="utf-8")
                self.assertIn(f"Exit code: {code}", review)

    def test_review_json_is_one_object(self):
        run_dir = self.new_run()
        (run_dir / "20-draft.md").write_text(BANNED, encoding="utf-8")
        r = run_cli("stage", str(run_dir), "review", "--json")
        self.assertEqual(r.returncode, 1, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual(data["check_exit"], 1)
        self.assertIn('Banned phrase "very"', data["check_output"])

    def test_review_no_run_checks_the_file(self):
        draft = self.root / "draft.md"
        base = ("stage", "none", "review", "--no-run")
        options = ("--file", str(draft), "--lang", "en", "--type", "common")
        self.assertEqual(run_cli(*base, *options, cwd=self.root).returncode, 2)
        for text, code in ((CLEAN, 0), (BANNED, 1), ("\n", 2)):
            with self.subTest(text=text):
                draft.write_text(text, encoding="utf-8")
                r = run_cli(*base, *options, cwd=self.root)
                self.assertEqual(r.returncode, code, r.stdout + r.stderr)

        draft.write_text(CLEAN, encoding="utf-8")
        for i in (0, 2, 4):
            r = run_cli(*base, *options[:i], *options[i + 2:], cwd=self.root)
            self.assertEqual(r.returncode, 2, options[i])
            self.assertIn(options[i], r.stderr)
        r = run_cli(*base, *options, "--json", cwd=self.root)
        self.assertEqual(json.loads(r.stdout)["check_exit"], 0)
        self.assertEqual([p.name for p in self.root.iterdir()], ["draft.md"])

    def test_new_rejects_unknown_language_and_type(self):
        for lang, doc_type in (("fr", "common"), ("en", "nope")):
            with self.subTest(lang=lang, doc_type=doc_type):
                r = run_cli("new", "--slug", "x", "--lang", lang, "--type", doc_type, "--root", str(self.root))
                self.assertEqual(r.returncode, 2)
                self.assertEqual(list(self.root.iterdir()), [])

    def test_stage_rejects_unknown_language_and_type(self):
        run_dir = self.new_run()
        for opt, val in (("--lang", "fr"), ("--type", "nope")):
            with self.subTest(opt=opt, val=val):
                r = run_cli("stage", str(run_dir), "pitch", opt, val)
                self.assertEqual(r.returncode, 2)
        self.assertEqual(self.event_names(run_dir), ["run_created"])

    def test_relative_traversal_is_rejected(self):
        self.new_run()
        outside = self.root / ".plain-writing" / "outside-run"
        outside.mkdir(parents=True, exist_ok=True)
        (outside / "events.jsonl").write_text('{"event": "run_created"}\n', encoding="utf-8")
        for args in (("status", "../outside-run"), ("stage", "../outside-run", "pitch")):
            with self.subTest(cmd=args[0]):
                r = run_cli(*args, "--root", str(self.root))
                self.assertEqual(r.returncode, 2)
                self.assertIn("Run not found", r.stderr)

    def test_git_ignores_the_run_folder(self):
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.new_run()
        r = subprocess.run(["git", "status", "--short"], cwd=self.root, capture_output=True, text=True, check=True)
        self.assertEqual(r.stdout, "")

    def test_broken_event_line_exits_2(self):
        run_dir = self.new_run()
        (run_dir / "40-final.md").write_text(CLEAN, encoding="utf-8")
        with (run_dir / "events.jsonl").open("a", encoding="utf-8") as fh:
            fh.write('{"event": \n')
        for command in (("status", str(run_dir)), ("done", str(run_dir)), ("stage", str(run_dir), "pitch")):
            with self.subTest(command=command[0]):
                r = run_cli(*command)
                self.assertEqual(r.returncode, 2)
                self.assertNotIn("Traceback", r.stderr)
                self.assertIn("events.jsonl, line 2", r.stderr)

    def test_a_crash_is_not_a_style_violation(self):
        run_dir = self.new_run()
        (run_dir / "20-draft.md").write_text(CLEAN, encoding="utf-8")
        (run_dir / "30-edit-review.md").write_bytes(b"caf\xe9\n")
        r = run_cli("stage", str(run_dir), "review")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertIn("Run error, not a style violation: UnicodeDecodeError", r.stderr)
        self.assertEqual(self.event_names(run_dir), ["run_created"])


if __name__ == "__main__":
    unittest.main()
