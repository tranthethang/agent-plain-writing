"""Unit tests for evals/generate_baseline.py (no live network calls)."""
import io
import json
import os
import sys
import tempfile
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))
import generate_baseline as gb  # noqa: E402


class FakeResponse:
    def __init__(self, payload):
        self._raw = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._raw

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def make_gemini_response(text, finish_reason="STOP"):
    return {
        "candidates": [
            {
                "finishReason": finish_reason,
                "content": {"parts": [{"text": text}]},
            }
        ]
    }


class TestCaseSelectionAndPrompts(unittest.TestCase):
    def test_smoke_selection_returns_five_deterministic_cases(self):
        cases = gb.load_cases(include_all=False)
        names = [p.stem for p in cases]
        self.assertEqual(names, list(gb.SMOKE_CASES))
        self.assertEqual(len(names), 5)

    def test_all_selection_returns_eighteen_cases(self):
        cases = gb.load_cases(include_all=True)
        self.assertEqual(len(cases), 18)
        self.assertEqual([p.stem for p in cases], sorted(p.stem for p in cases))

    def test_prompts_only_writes_pack_without_api_key_and_matches_api_prompt(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env_file = tmp_path / "missing.env"
            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", env_file),
                mock.patch.dict(os.environ, {}, clear=True),
                mock.patch("urllib.request.urlopen") as mock_open,
                redirect_stdout(io.StringIO()),
            ):
                rc = gb.main(["--run", "r1", "--prompts-only"])
            self.assertEqual(rc, 0)
            mock_open.assert_not_called()

            prompts_md = (tmp_path / "r1" / "prompts.md").read_text(encoding="utf-8")
            self.assertEqual(prompts_md.count("Write the output to "), 5)
            for case_path in gb.load_cases(include_all=False):
                api_prompt = gb.build_api_payload(case_path)["contents"][0]["parts"][0][
                    "text"
                ].rstrip()
                self.assertIn(api_prompt, prompts_md)
                self.assertIn(
                    f"evidence/r1/{case_path.stem}.with_skill.md",
                    prompts_md,
                )

    def test_prompts_only_all_writes_eighteen_prompts(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                mock.patch.dict(os.environ, {}, clear=True),
                redirect_stdout(io.StringIO()),
            ):
                rc = gb.main(["--run", "r-all", "--prompts-only", "--all"])
            self.assertEqual(rc, 0)
            prompts_md = (tmp_path / "r-all" / "prompts.md").read_text(encoding="utf-8")
            self.assertEqual(prompts_md.count("Write the output to "), 18)


class TestGeminiBaselineRunner(unittest.TestCase):
    def test_dry_run_prints_default_model_and_writes_no_files(self):
        stdout = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                mock.patch.dict(os.environ, {}, clear=True),
                mock.patch("urllib.request.urlopen") as mock_open,
                redirect_stdout(stdout),
            ):
                rc = gb.main(["--run", "dry1", "--dry-run"])
            self.assertEqual(rc, 0)
            mock_open.assert_not_called()
            self.assertFalse((tmp_path / "dry1").exists())
        out = stdout.getvalue()
        self.assertIn("model: gemini-4-helium", out)
        self.assertIn("evidence/dry1/common-vi.without_skill.md", out)
        self.assertIn("evidence/dry1/prompts.md", out)

    def test_missing_api_key_exits_nonzero_and_writes_no_files(self):
        stderr = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                mock.patch.dict(os.environ, {}, clear=True),
                redirect_stderr(stderr),
            ):
                rc = gb.main(["--run", "no-key"])
            self.assertEqual(rc, 2)
            self.assertFalse((tmp_path / "no-key").exists())
        self.assertIn("GEMINI_API_KEY", stderr.getvalue())

    def test_run_name_traversal_exits_nonzero_and_writes_no_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            evidence_dir = tmp_path / "evidence"
            evidence_dir.mkdir()
            for bad_name in ("../escape", str(tmp_path / "abs-escape"), "."):
                stderr = io.StringIO()
                with (
                    mock.patch.object(gb, "EVIDENCE_DIR", evidence_dir),
                    mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                    mock.patch.dict(os.environ, {}, clear=True),
                    redirect_stderr(stderr),
                ):
                    rc = gb.main(["--run", bad_name, "--prompts-only"])
                self.assertEqual(rc, 2)
                self.assertIn("--run", stderr.getvalue())
            self.assertFalse((tmp_path / "escape").exists())
            self.assertFalse((tmp_path / "abs-escape").exists())

    def test_custom_gemini_api_url_from_env(self):
        secret = "dummy-url-test-key"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            env = {
                "GEMINI_API_KEY": secret,
                "GEMINI_API_URL": "https://proxy.example.invalid/v1beta/models/",
            }
            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                mock.patch.dict(os.environ, env, clear=True),
                mock.patch(
                    "urllib.request.urlopen",
                    side_effect=lambda req, timeout=120: FakeResponse(
                        make_gemini_response("Proxy response.")
                    ),
                ) as mock_open,
                redirect_stdout(io.StringIO()),
            ):
                rc = gb.main(["--run", "url-run"])
            self.assertEqual(rc, 0)
            req = mock_open.call_args_list[0].args[0]
            self.assertEqual(
                req.full_url,
                "https://proxy.example.invalid/v1beta/models/gemini-4-helium:generateContent",
            )

    def test_success_writes_outputs_and_metadata_without_secret(self):
        secret = "dummy-test-key-value"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                mock.patch.dict(os.environ, {"GEMINI_API_KEY": secret}, clear=True),
                mock.patch(
                    "urllib.request.urlopen",
                    side_effect=lambda req, timeout=120: FakeResponse(
                        make_gemini_response("# Draft\n\nBody text.")
                    ),
                ) as mock_open,
                redirect_stdout(io.StringIO()),
            ):
                rc = gb.main(["--run", "ok-run", "--temperature", "0.2"])
            self.assertEqual(rc, 0)
            self.assertEqual(mock_open.call_count, 5)
            # Key must be sent in header, never in URL.
            req = mock_open.call_args_list[0].args[0]
            self.assertNotIn(secret, req.full_url)
            self.assertEqual(req.get_header("X-goog-api-key"), secret)

            run_dir = tmp_path / "ok-run"
            self.assertTrue((run_dir / "prompts.md").is_file())
            for name in gb.SMOKE_CASES:
                out = (run_dir / f"{name}.without_skill.md").read_text(encoding="utf-8")
                self.assertIn("Body text.", out)

            meta_raw = (run_dir / "baseline-meta.json").read_text(encoding="utf-8")
            self.assertNotIn(secret, meta_raw)
            meta = json.loads(meta_raw)
            self.assertEqual(meta["model"], "gemini-4-helium")
            self.assertEqual(meta["temperature"], 0.2)
            self.assertEqual(meta["harness"], "gemini-http-api")
            self.assertEqual(meta["scope"], "smoke")
            self.assertTrue(meta["timestamp"])
            for name in gb.SMOKE_CASES:
                self.assertEqual(meta["cases"][name]["status"], "written")

    def test_resume_skips_existing_and_force_overwrites(self):
        secret = "dummy-resume-test-key"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            run_dir = tmp_path / "resume-run"
            run_dir.mkdir(parents=True)
            existing = run_dir / "common-vi.without_skill.md"
            existing.write_text("OLD CONTENT\n", encoding="utf-8")

            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                mock.patch.dict(os.environ, {"GEMINI_API_KEY": secret}, clear=True),
                mock.patch(
                    "urllib.request.urlopen",
                    side_effect=lambda req, timeout=120: FakeResponse(
                        make_gemini_response("NEW CONTENT")
                    ),
                ) as mock_open,
                redirect_stdout(io.StringIO()),
            ):
                rc1 = gb.main(["--run", "resume-run"])
            self.assertEqual(rc1, 0)
            self.assertEqual(mock_open.call_count, 4)
            self.assertEqual(existing.read_text(encoding="utf-8"), "OLD CONTENT\n")
            meta1 = json.loads((run_dir / "baseline-meta.json").read_text(encoding="utf-8"))
            self.assertEqual(meta1["cases"]["common-vi"]["status"], "skipped")

            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                mock.patch.dict(os.environ, {"GEMINI_API_KEY": secret}, clear=True),
                mock.patch(
                    "urllib.request.urlopen",
                    side_effect=lambda req, timeout=120: FakeResponse(
                        make_gemini_response("OVERWRITTEN")
                    ),
                ) as mock_open2,
                redirect_stdout(io.StringIO()),
            ):
                rc2 = gb.main(["--run", "resume-run", "--force"])
            self.assertEqual(rc2, 0)
            self.assertEqual(mock_open2.call_count, 5)
            self.assertEqual(existing.read_text(encoding="utf-8"), "OVERWRITTEN\n")
            meta2 = json.loads((run_dir / "baseline-meta.json").read_text(encoding="utf-8"))
            self.assertEqual(meta2["cases"]["common-vi"]["status"], "written")

    def test_retries_transient_http_error_then_succeeds(self):
        case_path = gb.load_cases(include_all=False)[0]
        err_429 = urllib.error.HTTPError(
            url="https://example.invalid",
            code=429,
            msg="Too Many Requests",
            hdrs=None,
            fp=io.BytesIO(b"rate limited"),
        )
        slept = []
        with mock.patch(
            "urllib.request.urlopen",
            side_effect=[err_429, FakeResponse(make_gemini_response("Recovered"))],
        ):
            text = gb.call_gemini_api(
                case_path,
                api_key="test-key",
                model="gemini-4-helium",
                sleep_fn=slept.append,
            )
        self.assertEqual(text, "Recovered\n")
        self.assertEqual(slept, [2.0])

    def test_empty_text_and_non_stop_finish_reason_raise(self):
        with self.assertRaisesRegex(RuntimeError, "empty text"):
            gb.extract_gemini_text(make_gemini_response("   ", finish_reason="STOP"))
        with self.assertRaisesRegex(RuntimeError, "MAX_TOKENS"):
            gb.extract_gemini_text(make_gemini_response("partial", finish_reason="MAX_TOKENS"))
        with self.assertRaisesRegex(RuntimeError, "no candidates"):
            gb.extract_gemini_text({"candidates": []})

    def test_api_key_redacted_in_logs_and_metadata_on_error(self):
        secret = "dummy-redaction-value"
        stderr = io.StringIO()
        stdout = io.StringIO()
        err = urllib.error.HTTPError(
            url="https://example.invalid",
            code=400,
            msg="Bad Request",
            hdrs=None,
            fp=io.BytesIO(f"Invalid key {secret}".encode("utf-8")),
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            with (
                mock.patch.object(gb, "EVIDENCE_DIR", tmp_path),
                mock.patch.object(gb, "ENV_FILE", tmp_path / "missing.env"),
                mock.patch.dict(os.environ, {"GEMINI_API_KEY": secret}, clear=True),
                mock.patch("urllib.request.urlopen", side_effect=err),
                redirect_stdout(stdout),
                redirect_stderr(stderr),
            ):
                rc = gb.main(["--run", "err-run"])
            self.assertEqual(rc, 1)
            meta_raw = (tmp_path / "err-run" / "baseline-meta.json").read_text(encoding="utf-8")
        self.assertNotIn(secret, stdout.getvalue())
        self.assertNotIn(secret, stderr.getvalue())
        self.assertNotIn(secret, meta_raw)
        self.assertIn("[REDACTED]", stderr.getvalue())
        self.assertIn("[REDACTED]", meta_raw)


if __name__ == "__main__":
    unittest.main()
