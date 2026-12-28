"""Unit tests for evals/judge_pairs.py. Fake judge replies, no model call."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import judge_pairs as jp  # noqa: E402
import run_arms  # noqa: E402


def reply(winner, claims_a=(), claims_b=()):
    return json.dumps({"claims_a": list(claims_a), "claims_b": list(claims_b),
                       "missing_a": [], "missing_b": [], "winner": winner, "reason": "r"})


def prefers(marker):
    """A judge that always picks the version holding `marker`, and faults the other one."""
    def fake(prompt, model, max_budget_usd=1.0, timeout=600):
        a = prompt.split("## Version A")[1].split("## Version B")[0]
        winner = "A" if marker in a else "B"
        return reply(winner, *(([], ["bad"]) if winner == "A" else (["bad"], []))), 0.01
    return fake


class JudgeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.evidence = Path(tmp.name)
        patch = mock.patch.object(run_arms, "EVIDENCE_DIR", self.evidence)
        patch.start()
        self.addCleanup(patch.stop)
        self.make_run(["common-en", "common-rewrite-en", "essay-en", "tech-blog-en", "user-guide-en"])

    def make_run(self, cases):
        run = self.evidence / "r1"
        run.mkdir(exist_ok=True)
        outputs = {}
        for case in cases:
            for arm, text in (("none", "PLAIN one\n"), ("skills", "BETTER one\n\n<!-- report -->\nREPORT\n")):
                name = f"{case}.{arm}.1.md"
                (run / name).write_text(text, encoding="utf-8")
                outputs[name] = {"case": case, "arm": arm, "repeat": 1, "status": "ok"}
        (run / "run-meta.json").write_text(json.dumps({"model": "claude-w", "outputs": outputs}))
        return run

    def run_main(self, fake, *extra):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(jp, "call_judge", side_effect=fake) as judge, \
                mock.patch.object(run_arms, "claude_version", return_value="9"), \
                redirect_stdout(out), redirect_stderr(err):
            code = jp.main(["--run", "r1", "--model", "claude-j", "--jobs", "1", *extra])
        return code, judge, out.getvalue() + err.getvalue()

    def load(self, name):
        return json.loads((self.evidence / "r1" / name).read_text(encoding="utf-8"))

    def test_consistent_winner_maps_back_to_the_arm(self):
        code, judge, _ = self.run_main(prefers("BETTER"))
        self.assertEqual(code, 0)
        self.assertEqual(judge.call_count, 10)
        groups = self.load("summary.json")["groups"]
        self.assertEqual(sorted(groups), ["common", "common-rewrite", "essay", "tech-blog", "user-guide"])
        for row in groups.values():
            self.assertEqual((row["wins"], row["losses"], row["ties"], row["order_disagreements"]), (1, 0, 0, 0))
            self.assertEqual(row["claim_errors"], {"none": 1, "skills": 0})
        for prompt in (c.args[0] for c in judge.call_args_list):
            self.assertNotIn("REPORT", prompt)

    def test_the_two_orders_are_swapped(self):
        self.run_main(prefers("BETTER"))
        first, second = self.load("judgments.json")["pairs"]["common-en.1"]["orders"]
        self.assertEqual((first["a"], first["b"]), (second["b"], second["a"]))
        self.assertEqual(jp.pair_order(1, "x", "none", "skills"), jp.pair_order(1, "x", "none", "skills"))
        self.assertEqual({jp.pair_order(1, str(i), "none", "skills")[0] for i in range(20)}, {"none", "skills"})

    def test_order_flip_counts_as_a_tie(self):
        self.run_main(lambda *a, **k: (reply("A"), 0.0))
        row = self.load("summary.json")["groups"]["essay"]
        self.assertEqual((row["ties"], row["wins"], row["losses"], row["order_disagreements"]), (1, 0, 0, 1))

    def test_invalid_json_is_retried_once_then_recorded_as_error(self):
        code, judge, _ = self.run_main(lambda *a, **k: ("not json", 0.01))
        self.assertEqual(code, 1)
        self.assertEqual(judge.call_count, 20)
        row = self.load("summary.json")["groups"]["essay"]
        self.assertEqual((row["errors"], row["ties"]), (1, 0))

        code, judge, _ = self.run_main(prefers("BETTER"))  # a resumed run judges the errors again
        self.assertEqual((code, judge.call_count), (0, 10))

    def test_one_bad_reply_then_a_good_one(self):
        replies = iter(["oops", "```json\n" + reply("tie") + "\n```"])
        with mock.patch.object(jp, "call_judge", side_effect=lambda *a, **k: (next(replies), 0.01)):
            out = jp.judge_order(jp.load_case("common-en"), {"none": "x", "skills": "y"}, "none", "skills", "claude-j")
        self.assertEqual((out["status"], out["winner"], out["cost_usd"]), ("ok", "tie", 0.02))
        self.assertNotIn("error", out)

    def test_pair_with_an_invalid_output_is_excluded(self):
        run = self.evidence / "r1"
        meta = self.load("run-meta.json")
        meta["outputs"]["essay-en.skills.1.md"]["status"] = "invalid"
        (run / "run-meta.json").write_text(json.dumps(meta))
        self.run_main(prefers("BETTER"))
        summary = self.load("summary.json")
        self.assertEqual(summary["excluded_pairs"], ["essay-en.1"])
        self.assertNotIn("essay", summary["groups"])

    def test_prompt_holds_no_arm_skill_or_checker_term(self):
        blank = {"audience": "", "brief": "", "facts": ""}
        for doc_type in run_arms.TYPES:
            prompt = jp.render_prompt({**blank, "type": doc_type}, "", "").lower()
            for term in ("none", "skill", "plain-writing", "plain writing", "checker", "check_style",
                         "banned", "violation", "baseline", "arm "):
                self.assertNotIn(term, prompt, f"{doc_type}: {term}")

    def test_only_the_essay_prompt_allows_inner_thoughts(self):
        blank = {"audience": "", "brief": "", "facts": ""}
        allowed = "Implied detail and the narrator's inner thoughts are allowed."
        for doc_type in run_arms.TYPES:
            with self.subTest(type=doc_type):
                prompt = jp.render_prompt({**blank, "type": doc_type}, "", "")
                self.assertEqual(allowed in prompt, doc_type == "essay")

    def test_placeholder_inside_an_output_is_not_expanded(self):
        prompt = jp.render_prompt(jp.load_case("common-en"), "keep {{FACTS}} here", "b")
        self.assertIn("keep {{FACTS}} here", prompt)

    def test_judgments_of_other_arms_are_refused(self):
        self.run_main(prefers("BETTER"))
        code, judge, out = self.run_main(prefers("BETTER"), "--baseline", "skills", "--candidate", "cut")
        self.assertEqual((code, judge.call_count), (2, 0))
        self.assertIn("compares none and skills", out)

    def test_dry_run_makes_no_call(self):
        code, judge, out = self.run_main(prefers("BETTER"), "--dry-run")
        self.assertEqual((code, judge.call_count), (0, 0))
        self.assertIn("10 call(s)", out)

    def test_thresholds_give_each_skill_a_result(self):
        rules = jp.load_thresholds()
        def result(wins, losses, ties, without=0, with_skill=0):
            row = {"wins": wins, "losses": losses, "ties": ties,
                   "claim_errors": {"none": without, "skills": with_skill}}
            return jp.verdict(row, "none", "skills", rules)
        self.assertEqual(result(6, 3, 0), "keep")  # exactly two thirds
        self.assertEqual(result(5, 3, 1), "revise")
        self.assertEqual(result(3, 0, 6), "revise")  # ties are more than half
        self.assertEqual(result(3, 5, 1), "reconsider")
        self.assertEqual(result(4, 4, 1, with_skill=1), "reconsider")
        self.assertEqual(result(8, 1, 0, with_skill=1), "revise")
        self.assertEqual(result(4, 4, 1), "revise")
        self.assertIsNone(result(0, 0, 0))

    def test_common_result_includes_the_rewrite_pairs(self):
        self.run_main(prefers("BETTER"))
        skills = self.load("summary.json")["skills"]
        self.assertEqual(sorted(skills), sorted(run_arms.TYPES))
        self.assertEqual((skills["common"]["wins"], skills["common"]["result"]), (2, "keep"))

    def test_human_sheet_is_blind_and_scored_against_the_judge(self):
        run = self.evidence / "r1"
        self.assertEqual(self.run_main(prefers("BETTER"), "--human", "sheet", "--sample", "5")[0], 0)
        sheet = (run / "human-sheet.md").read_text(encoding="utf-8")
        key = self.load("human-key.json")
        self.assertEqual(len(key), 5)
        types = {jp.load_case(v["pair"].rsplit(".", 1)[0])["type"] for v in key.values()}
        self.assertEqual(types, set(run_arms.TYPES))
        for term in ("skills", "none", "REPORT", "plain-writing"):
            self.assertNotIn(term, sheet)
        self.assertEqual(self.run_main(prefers("BETTER"), "--human", "sheet")[0], 2)

        self.run_main(prefers("BETTER"))
        for number, entry in key.items():
            right = "A" if entry["A"] == "skills" else "B"
            wrong = "B" if right == "A" else "A"
            sheet = sheet.replace(f"Winner {number}: ", f"Winner {number}: {wrong if number == '1' else right}")
        (run / "human-sheet.md").write_text(sheet, encoding="utf-8")
        self.assertEqual(self.run_main(prefers("BETTER"), "--human", "score")[0], 0)
        score = self.load("human-score.json")
        self.assertEqual((score["compared"], score["agreed"], score["agreement"]), (5, 4, 0.8))
        self.assertTrue(score["judge_reliable"])

    def test_hidden_notes_are_dropped_and_visible_text_stays(self):
        for text, expected in (("Body.\n\n<!-- report -->\nGuesses: none.\n", "Body.\n"),
                               ("Body.\n\n<!-- report\nTBD-1: Why?\n-->\n", "Body.\n"),
                               ("One.\n\n<!-- TBD-1: Why? -->\n\nTwo.\n", "One.\n\nTwo.\n"),
                               ("```html\n<!-- kept -->\n```\n\nTBD-1: Why?\n",) * 2):
            self.assertEqual(jp.visible_text(text), expected)

    def test_reasons_on_the_sheet_do_not_change_the_score(self):
        run = self.evidence / "r1"
        self.run_main(prefers("BETTER"), "--human", "sheet", "--sample", "5")
        self.run_main(prefers("BETTER"))
        sheet = (run / "human-sheet.md").read_text(encoding="utf-8")
        answered = sheet
        for number in self.load("human-key.json"):
            self.assertEqual(sheet.count(f"\nWinner {number}: \nReason {number} (optional): \n"), 1)
            answered = answered.replace(f"\nWinner {number}: \n", f"\nWinner {number}: A\n")
        reasoned = answered.replace("(optional): \n", "(optional): B is longer, a tie at best\n")
        self.assertNotEqual(answered, reasoned)
        scores = []
        for text in (answered, reasoned):
            (run / "human-sheet.md").write_text(text, encoding="utf-8")
            self.run_main(prefers("BETTER"), "--human", "score")
            scores.append(self.load("human-score.json"))
        self.assertEqual(scores[0]["compared"], 5)
        self.assertEqual(scores[0], scores[1])

    def test_langs_filters_the_human_sheet(self):
        self.make_run([f"{name}-{lang}" for name in ("essay", "user-guide") for lang in ("vi", "en", "ja")])
        self.assertEqual(self.run_main(prefers("BETTER"), "--human", "sheet", "--langs", "vi", "en")[0], 0)
        pairs = {entry["pair"] for entry in self.load("human-key.json").values()}
        self.assertEqual(pairs, {"essay-vi.1", "essay-en.1", "user-guide-vi.1", "user-guide-en.1"})

    def test_sheet_without_langs_picks_the_same_items(self):
        run = self.make_run([f"{name}-{lang}" for name in ("essay", "user-guide") for lang in ("vi", "en", "ja")])
        expected = [p["key"] for p in jp.sample_pairs(jp.find_pairs(run, "none", "skills")[0], 4, 1)]
        self.run_main(prefers("BETTER"), "--human", "sheet", "--sample", "4")
        self.assertEqual([entry["pair"] for entry in self.load("human-key.json").values()], expected)

    def test_bad_langs_exit_2_and_write_nothing(self):
        before = sorted(p.name for p in (self.evidence / "r1").iterdir())
        with self.assertRaises(SystemExit) as caught:
            self.run_main(prefers("BETTER"), "--human", "sheet", "--langs", "fr")
        self.assertEqual(caught.exception.code, 2)
        for extra, message in ((("--human", "sheet", "--langs", "ja"), "No pair"),
                               (("--langs", "en"), "only with --human sheet"),
                               (("--human", "score", "--langs", "en"), "only with --human sheet")):
            code, judge, out = self.run_main(prefers("BETTER"), *extra)
            self.assertEqual((code, judge.call_count), (2, 0), extra)
            self.assertIn(message, out)
        self.assertEqual(sorted(p.name for p in (self.evidence / "r1").iterdir()), before)


if __name__ == "__main__":
    unittest.main()
