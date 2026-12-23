"""Tests for the generated sub-skills: parity with shared/ and frontmatter (standard library only)."""
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
LANGS = ["vi", "en", "ja"]


def load_sync_shared():
    spec = importlib.util.spec_from_file_location("sync_shared", ROOT / "scripts" / "sync_shared.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def skill_dirs():
    return sorted(p for p in SKILLS.iterdir() if p.is_dir())


class SharedSyncTests(unittest.TestCase):
    def test_sync_check_passes(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_shared.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_name_matches_folder(self):
        for d in skill_dirs():
            text = (d / "SKILL.md").read_text(encoding="utf-8")
            m = re.search(r"^name: (.+)$", text, re.M)
            self.assertIsNotNone(m, d.name)
            self.assertEqual(m.group(1).strip(), d.name)

    def test_description_is_one_quoted_line(self):
        for d in skill_dirs():
            text = (d / "SKILL.md").read_text(encoding="utf-8")
            front = text.split("---")[1]
            lines = [l for l in front.splitlines() if l.startswith("description:")]
            self.assertEqual(len(lines), 1, d.name)
            m = re.fullmatch(r'description: "([^"]*)"', lines[0])
            self.assertIsNotNone(m, f"{d.name}: description must be one quoted line with no inner quotes")
            self.assertLess(len(m.group(1)), 1024, d.name)

    def test_no_router_skill_and_five_subskills(self):
        self.assertFalse((SKILLS / "agent-plain-writing").exists())
        names = [d.name for d in skill_dirs()]
        self.assertEqual(
            names,
            [
                "agent-plain-writing-api-design",
                "agent-plain-writing-common",
                "agent-plain-writing-essay",
                "agent-plain-writing-tech-blog",
                "agent-plain-writing-user-guide",
            ],
        )

    def test_language_file_sets_match(self):
        for d in skill_dirs():
            sets = [sorted(str(p.relative_to(d / "languages" / l))
                           for p in (d / "languages" / l).rglob("*") if p.is_file())
                    for l in LANGS]
            self.assertEqual(sets[0], sets[1], d.name)
            self.assertEqual(sets[0], sets[2], d.name)

    def test_subskills_hold_only_matching_example(self):
        prefix = "agent-plain-writing-"
        for d in skill_dirs():
            self.assertTrue(d.name.startswith(prefix), d.name)
            doc_type = d.name[len(prefix):]
            for lang in LANGS:
                examples = sorted(p.name for p in (d / "languages" / lang / "examples").iterdir() if p.is_file())
                self.assertEqual(examples, [f"{doc_type}.md"], f"{d.name}/{lang}")

    def test_subskills_have_writing_run_script(self):
        for d in skill_dirs():
            self.assertTrue((d / "scripts" / "check_style.py").is_file(), d.name)
            self.assertTrue((d / "scripts" / "writing_run.py").is_file(), d.name)

    def test_scaffold_example_only_for_supported_types(self):
        sync = load_sync_shared()
        for doc_type in ("api-design", "user-guide"):
            text = sync.build_skill_md(doc_type)
            self.assertIn(
                f"check_style.py --scaffold --lang en --type {doc_type}",
                text,
                doc_type,
            )
        for doc_type in ("common", "essay", "tech-blog"):
            text = sync.build_skill_md(doc_type)
            self.assertNotIn(
                "check_style.py --scaffold --lang en --type",
                text,
                doc_type,
            )

    def test_version_comes_from_the_changelog(self):
        version = load_sync_shared().read_version()
        for d in skill_dirs():
            front = (d / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
            self.assertIn(f'metadata:\n  version: "{version}"', front, d.name)

    def test_version_change_makes_skills_stale(self):
        sync = load_sync_shared()
        with tempfile.TemporaryDirectory() as d:
            sync.CHANGELOG = Path(d) / "CHANGELOG.md"
            sync.CHANGELOG.write_text("# Changelog\n\n## 9.9.9\n\n## 1.0.0\n", encoding="utf-8")
            path = SKILLS / "agent-plain-writing-common" / "SKILL.md"
            self.assertNotEqual(sync.build_skill_md("common").encode("utf-8"), path.read_bytes())

    def test_changelog_without_version_stops_the_sync(self):
        sync = load_sync_shared()
        with tempfile.TemporaryDirectory() as d:
            sync.CHANGELOG = Path(d) / "CHANGELOG.md"
            sync.CHANGELOG.write_text("# Changelog\n", encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "No version found"):
                sync.expected()


if __name__ == "__main__":
    unittest.main()
