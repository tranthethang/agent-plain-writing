"""Unit tests for evals/run_arms.py. A fake `claude` command stands in for the model."""
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import run_arms  # noqa: E402

FAKE = '''#!{python}
import json, os, sys
from pathlib import Path
if "--version" in sys.argv:
    print("9.9.9 (Claude Code)")
    sys.exit(0)
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps({{"argv": sys.argv[1:], "cwd": os.getcwd(), "tmp": os.environ["CLAUDE_CODE_TMPDIR"]}}) + "\\n")
mode = os.environ.get("FAKE_MODE", "")
if mode == "fail":
    sys.stderr.write("boom")
    sys.exit(1)
skills = sorted(p.name for p in Path(".claude/skills").glob("*"))
listed = skills + ["debug"] + (["agent-plain-writing-essay"] if mode == "leak" else [])
print(json.dumps({{"type": "system", "subtype": "init", "model": "claude-test-1",
                  "claude_code_version": "9.9.9", "skills": listed}}))
if skills and mode != "noload":
    name = sys.argv[2].split("Use the ")[1].split(" skill.")[0]
    print(json.dumps({{"type": "assistant", "message": {{"content": [
        {{"type": "tool_use", "name": "Skill", "input": {{"skill": name}}}}]}}}}))
print(json.dumps({{"type": "result", "subtype": "success", "is_error": False,
                  "result": "Body.", "total_cost_usd": 0.01}}))
'''


class RunnerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        fake = self.tmp / "claude"
        fake.write_text(FAKE.format(python=sys.executable), encoding="utf-8")
        fake.chmod(0o755)
        self.evidence = self.tmp / "evidence"
        self.log = self.tmp / "log.jsonl"
        env = {"PATH": f"{self.tmp}{os.pathsep}{os.environ['PATH']}", "FAKE_LOG": str(self.log)}
        for patch in (mock.patch.dict(os.environ, env),
                      mock.patch.object(run_arms, "EVIDENCE_DIR", self.evidence)):
            patch.start()
            self.addCleanup(patch.stop)

    def run_main(self, *extra, mode="", run="r1"):
        out, err = io.StringIO(), io.StringIO()
        argv = ["--model", "claude-test-1", "--run", run, "--cases", "common-en", "--jobs", "1", *extra]
        with mock.patch.dict(os.environ, {"FAKE_MODE": mode}), redirect_stdout(out), redirect_stderr(err):
            code = run_arms.main(argv)
        return code, out.getvalue(), err.getvalue()

    def calls(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def meta(self, run="r1"):
        return json.loads((self.evidence / run / "run-meta.json").read_text(encoding="utf-8"))

    def test_both_arms_write_outputs_and_metadata(self):
        code, _, _ = self.run_main()
        self.assertEqual(code, 0)
        files = sorted(p.name for p in (self.evidence / "r1").iterdir())
        self.assertEqual(files, ["common-en.none.1.md", "common-en.skills.1.md", "run-meta.json"])
        meta = self.meta()
        none, skill = (meta["outputs"][f"common-en.{a}.1.md"] for a in ("none", "skills"))
        self.assertEqual((none["model"], none["claude_version"]), (skill["model"], skill["claude_version"]))
        self.assertEqual(none["loaded_skills"], [])
        self.assertEqual(skill["loaded_skills"], ["agent-plain-writing-common"])
        self.assertEqual(skill["cost_usd"], 0.01)
        self.assertTrue(meta["skill_versions"]["skills"])
        self.assertTrue(meta["git_commit"])
        for call in self.calls():
            self.assertIn("--strict-mcp-config", call["argv"])
            settings = json.loads(call["argv"][call["argv"].index("--settings") + 1])
            self.assertTrue(settings["sandbox"]["failIfUnavailable"])
            self.assertFalse(settings["sandbox"]["allowUnsandboxedCommands"])
            self.assertEqual(settings["sandbox"]["filesystem"]["denyRead"], [str(ROOT)])
            self.assertNotIn(str(ROOT), call["cwd"])
            self.assertFalse(Path(call["cwd"]).exists(), "temp folder not removed")
            self.assertTrue(Path(call["tmp"]).parent.name.startswith("apw-eval-"))
        prompts = [c["argv"][1] for c in self.calls()]
        self.assertEqual(prompts[1], "Use the agent-plain-writing-common skill.\n" + prompts[0])

    def test_dry_run_lists_calls_and_makes_none(self):
        code, out, _ = self.run_main("--dry-run", "--repeats", "2")
        self.assertEqual(code, 0)
        self.assertEqual(out.count("call: "), 4)
        self.assertEqual(self.calls(), [])
        self.assertFalse(self.evidence.exists())

    def test_isolation_error_stops_the_run(self):
        code, _, err = self.run_main("--arms", "none", mode="leak")
        self.assertEqual(code, 2)
        self.assertIn("agent-plain-writing-essay", err)
        self.assertEqual(list((self.evidence / "r1").glob("*.md")), [])

    def test_skill_arm_without_all_five_stops(self):
        partial = self.tmp / "partial"
        (partial / "agent-plain-writing-common").mkdir(parents=True)
        (partial / "agent-plain-writing-common" / "SKILL.md").write_text("x", encoding="utf-8")
        code, _, err = self.run_main("--arms", str(partial))
        self.assertEqual(code, 2)
        self.assertIn("does not list", err)

    def test_unloaded_skill_is_invalid(self):
        code, _, _ = self.run_main(mode="noload")
        self.assertEqual(code, 1)
        self.assertEqual(self.meta()["outputs"]["common-en.skills.1.md"]["status"], "invalid")
        self.assertEqual(self.meta()["outputs"]["common-en.none.1.md"]["status"], "ok")

    def test_failed_call_writes_no_output_and_resume_retries_it(self):
        code, _, _ = self.run_main(mode="fail")
        self.assertEqual(code, 1)
        info = self.meta()["outputs"]["common-en.none.1.md"]
        self.assertEqual(info["status"], "error")
        self.assertIn("boom", info["error"])
        self.assertEqual(list((self.evidence / "r1").glob("*.md")), [])

        self.assertEqual(self.run_main()[0], 0)
        self.assertEqual(len(self.calls()), 4)
        code, out, _ = self.run_main()
        self.assertEqual((code, out.count("skip: ")), (0, 2))
        self.assertEqual(len(self.calls()), 4)
        self.assertEqual(len(self.meta()["outputs"]), 2)

    def test_resume_with_another_model_is_refused(self):
        self.run_main()
        code, _, err = self.run_main("--model", "claude-test-2")
        self.assertEqual(code, 2)
        self.assertIn("claude-test-1", err)

    def test_run_name_cannot_leave_evidence(self):
        for bad in ("../escape", str(self.tmp / "abs"), "."):
            self.assertEqual(self.run_main(run=bad)[0], 2)
        self.assertEqual(self.calls(), [])

    def test_prompt_holds_the_brief_and_no_facts(self):
        for path in run_arms.select_cases():
            case = run_arms.load_case(path)
            prompt = run_arms.render_prompt(case, with_skill=False)
            self.assertIn(case["brief"], prompt)
            self.assertNotIn("## Facts", prompt)
            self.assertNotIn("Traps", prompt)
            self.assertEqual(prompt.startswith("Rewrite "), "-rewrite-" in path.stem)

    def test_rewrite_prompt_names_the_source_in_both_arms(self):
        for name, line in (("common-rewrite-en", "Rewrite the reply under Brief in plain English (`en`)."),
                           ("user-guide-rewrite-en",
                            "Rewrite the user-guide document under Brief in plain English (`en`).")):
            case = run_arms.load_case(run_arms.CASES_DIR / f"{name}.md")
            plain = run_arms.render_prompt(case, with_skill=False)
            self.assertEqual(plain.splitlines()[0], line)
            self.assertEqual(run_arms.render_prompt(case, with_skill=True).split("\n", 1)[1], plain)

    def test_session_variables_do_not_reach_the_child(self):
        with mock.patch.dict(os.environ, {"CLAUDECODE": "1", "CLAUDE_EFFORT": "low",
                                          "CLAUDE_CODE_OAUTH_TOKEN": "t"}):
            env = run_arms.child_env(self.tmp)
        self.assertNotIn("CLAUDECODE", env)
        self.assertNotIn("CLAUDE_EFFORT", env)
        self.assertEqual(env["CLAUDE_CODE_OAUTH_TOKEN"], "t")


if __name__ == "__main__":
    unittest.main()
