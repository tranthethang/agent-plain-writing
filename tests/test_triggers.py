"""Unit tests for evals/triggers.json and evals/run_triggers.py. A fake `claude` stands in."""
import io
import json
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import run_arms  # noqa: E402
import run_triggers  # noqa: E402

REQUESTS = json.loads((ROOT / "evals" / "triggers.json").read_text(encoding="utf-8"))

FAKE = '''#!{python}
import json, os, sys
from pathlib import Path
if "--version" in sys.argv:
    print("9.9.9 (Claude Code)")
    sys.exit(0)
mode = os.environ["FAKE_MODE"]
if mode == "fail":
    sys.exit(1)
skills = sorted(p.name for p in Path(".claude/skills").glob("*"))
print(json.dumps({{"type": "system", "subtype": "init", "skills": skills}}), flush=True)
if mode != "noskill":
    print(json.dumps({{"type": "assistant", "message": {{"usage": {{"output_tokens": 5}}, "content": [
        {{"type": "tool_use", "name": "Skill", "input": {{"skill": mode}}}}]}}}}), flush=True)
print(json.dumps({{"type": "result", "subtype": "success", "is_error": False,
                  "result": "ok", "total_cost_usd": 0.02}}))
'''


def words(text):
    return re.findall(r"[^\W_]+", text.lower())


class RequestFileTest(unittest.TestCase):
    def test_skill_names_languages_and_minimum_counts(self):
        counts = {}
        for row in REQUESTS:
            self.assertIn(row["expect"], (*run_arms.SKILL_NAMES, "none"))
            counts[row["expect"]] = counts.get(row["expect"], 0) + 1
        for name in run_arms.SKILL_NAMES:
            self.assertGreaterEqual(counts.get(name, 0), 4, name)
        self.assertGreaterEqual(counts["none"], 8)
        self.assertEqual({r["lang"] for r in REQUESTS}, {"vi", "en", "ja"})
        self.assertEqual(len({r["id"] for r in REQUESTS}), len(REQUESTS))
        for pair in ("incident", "setup-steps"):
            self.assertGreater(len({r["expect"] for r in REQUESTS if r.get("pair") == pair}), 1, pair)

    def test_no_request_copies_a_description_phrase(self):
        descriptions = [
            re.search(r'^description: "(.*)"$', p.read_text(encoding="utf-8"), flags=re.M).group(1)
            for p in sorted((ROOT / "skills").glob("*/SKILL.md"))
        ]
        self.assertEqual(len(descriptions), 5)
        phrases = {tuple(w[i:i + 3]) for w in map(words, descriptions) for i in range(len(w) - 2)}
        ja_runs = {run[i:i + 8] for d in descriptions for run in re.findall(r"[\u3040-\u30ff\u4e00-\u9fff]+", d)
                   for i in range(len(run) - 7)}
        for row in REQUESTS:
            w = words(row["request"])
            copied = [w[i:i + 3] for i in range(len(w) - 2) if tuple(w[i:i + 3]) in phrases]
            copied += [s for s in ja_runs if s in row["request"]]
            self.assertEqual(copied, [], row["id"])


class TriggerRunTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        fake = self.tmp / "claude"
        fake.write_text(FAKE.format(python=sys.executable), encoding="utf-8")
        fake.chmod(0o755)
        for patch in (mock.patch.dict(os.environ, {"PATH": f"{self.tmp}{os.pathsep}{os.environ['PATH']}"}),
                      mock.patch.object(run_arms, "EVIDENCE_DIR", self.tmp / "evidence")):
            patch.start()
            self.addCleanup(patch.stop)

    def run_main(self, mode, *extra, run="r1"):
        argv = ["--model", "claude-t", "--run", run, "--ids", "R01", "--repeats", "1", *extra]
        with mock.patch.dict(os.environ, {"FAKE_MODE": mode}), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = run_triggers.main(argv)
        path = self.tmp / "evidence" / run / "triggers.json"
        return code, json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None

    def test_right_skill(self):
        code, data = self.run_main("agent-plain-writing-api-design")
        self.assertEqual(code, 0)
        row = data["results"][0]
        self.assertEqual((row["hit"], row["cost_usd"]), (True, None))
        self.assertEqual(data["summary"]["agent-plain-writing-api-design"]["hit_rate"], 1.0)

    def test_wrong_skill(self):
        _, data = self.run_main("agent-plain-writing-common")
        group = data["summary"]["agent-plain-writing-api-design"]
        self.assertEqual((group["hit_rate"], group["wrong"]), (0.0, {"agent-plain-writing-common": 1}))

    def test_no_skill_and_false_trigger(self):
        _, data = self.run_main("noskill")
        self.assertEqual((data["results"][0]["chosen"], data["results"][0]["cost_usd"]), ("none", 0.02))
        none_id = next(r["id"] for r in REQUESTS if r["expect"] == "none")
        _, data = self.run_main("agent-plain-writing-common", "--ids", none_id, run="r2")
        self.assertEqual(data["summary"]["none"]["false_triggers"], 1)

    def test_failed_call_is_an_error_and_is_retried(self):
        code, data = self.run_main("fail")
        self.assertEqual(code, 1)
        self.assertEqual(data["summary"]["agent-plain-writing-api-design"], {
            "calls": 0, "hits": 0, "errors": 1, "wrong": {}, "hit_rate": None})
        code, data = self.run_main("noskill")
        self.assertEqual((code, len(data["results"]), data["results"][0]["status"]), (0, 1, "ok"))

    def test_partial_resume_keeps_prior_errors_for_other_ids(self):
        code, _ = self.run_main("fail")
        self.assertEqual(code, 1)
        code, data = self.run_main("agent-plain-writing-tech-blog", "--ids", "R13")
        self.assertEqual(code, 1)
        by_id = {r["id"]: r["status"] for r in data["results"]}
        self.assertEqual(by_id, {"R01": "error", "R13": "ok"})

    def test_dry_run_makes_no_file(self):
        self.assertEqual(self.run_main("fail", "--dry-run"), (0, None))


if __name__ == "__main__":
    unittest.main()
