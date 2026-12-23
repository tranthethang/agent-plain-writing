#!/usr/bin/env python3
"""Generate Gemini HTTP API baseline outputs and shared manual eval prompts.

This module uses Python standard library modules only.
"""
import argparse
from datetime import datetime, timezone
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS_DIR = Path(__file__).resolve().parent
CASES_DIR = EVALS_DIR / "cases"
EVIDENCE_DIR = ROOT / "evidence"
ENV_FILE = EVALS_DIR / ".env"

DEFAULT_MODEL = "gemini-4-helium"
DEFAULT_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"
GEMINI_API_BASE = DEFAULT_API_URL
HARNESS_NAME = "gemini-http-api"
MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2.0
RETRY_BACKOFF_MAX = 30.0
RETRY_HTTP_CODES = frozenset({429, 500, 502, 503, 504})

SMOKE_CASES = (
    "common-vi",
    "api-design-en",
    "tech-blog-ja",
    "essay-vi",
    "user-guide-ja",
)

LANG_NAMES = {
    "vi": "Vietnamese",
    "en": "English",
    "ja": "Japanese",
}

if str(EVALS_DIR) not in sys.path:
    sys.path.insert(0, str(EVALS_DIR))
from score import parse_case_meta  # noqa: E402


def extract_section(case_text, heading):
    """Return the trimmed markdown body of a level-2 section."""
    pattern = rf"^##\s+{re.escape(heading)}\s*\n(.*?)(?=^##\s|\Z)"
    match = re.search(pattern, case_text, flags=re.M | re.S)
    if not match:
        raise ValueError(f"Missing required section '## {heading}' in case file.")
    return match.group(1).strip()


def load_case_data(case_path):
    """Read a case markdown file and return metadata plus Audience and Brief."""
    path = Path(case_path)
    text = path.read_text(encoding="utf-8")
    meta = parse_case_meta(text)
    return {
        "name": path.stem,
        "path": path,
        "lang": meta["lang"],
        "type": meta["type"],
        "non_tech": meta["non_tech"],
        "short_brief": meta["short_brief"],
        "audience": extract_section(text, "Audience"),
        "brief": extract_section(text, "Brief"),
    }


def load_cases(include_all=False, cases_dir=CASES_DIR):
    """Return selected eval case paths in deterministic order."""
    directory = Path(cases_dir)
    if include_all:
        cases = sorted(p for p in directory.glob("*.md") if p.is_file())
        if not cases:
            raise FileNotFoundError(f"No case files found in {directory}")
        return cases

    cases = []
    for name in SMOKE_CASES:
        path = directory / f"{name}.md"
        if not path.is_file():
            raise FileNotFoundError(f"Smoke case file not found: {path}")
        cases.append(path)
    return cases


def render_prompt(case_path):
    """Render the shared writing prompt text for one eval case."""
    case = load_case_data(case_path)
    lang_label = LANG_NAMES.get(case["lang"], case["lang"])
    parts = [
        f"Write a {case['type']} document in {lang_label} (`{case['lang']}`).",
        "Use only the facts in the Brief below. Do not invent facts, numbers, or names.",
        "Return only the document body in Markdown, with no preamble or commentary.",
        "",
        "## Audience",
        "",
        case["audience"],
        "",
        "## Brief",
        "",
        case["brief"],
    ]
    return "\n".join(parts).strip() + "\n"


def build_api_payload(case_path, temperature=None):
    """Build a Gemini generateContent request payload using the shared prompt."""
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": render_prompt(case_path)}],
            }
        ]
    }
    if temperature is not None:
        payload["generationConfig"] = {"temperature": temperature}
    return payload


def render_manual_prompt(case_path, run_name):
    """Render one manual IDE prompt block using the shared prompt."""
    case_name = Path(case_path).stem
    target = f"evidence/{run_name}/{case_name}.with_skill.md"
    prompt = render_prompt(case_path).rstrip()
    return f"{prompt}\n\nWrite the output to `{target}`.\n"


def load_dotenv(env_path=None):
    """Parse KEY=VALUE pairs from a dotenv file without mutating os.environ."""
    values = {}
    path = Path(ENV_FILE if env_path is None else env_path)
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key:
            values[key] = value
    return values


def resolve_config(model_override=None, env=None, env_path=None):
    """Resolve Gemini API key, model, and base URL from environment or evals/.env."""
    environ = os.environ if env is None else env
    dotenv = load_dotenv(ENV_FILE if env_path is None else env_path)
    api_key = environ.get("GEMINI_API_KEY") or dotenv.get("GEMINI_API_KEY") or ""
    model = (
        model_override
        or environ.get("GEMINI_API_MODEL")
        or dotenv.get("GEMINI_API_MODEL")
        or DEFAULT_MODEL
    )
    api_url = (
        environ.get("GEMINI_API_URL")
        or dotenv.get("GEMINI_API_URL")
        or DEFAULT_API_URL
    )
    return api_key.strip(), model.strip(), api_url.strip().rstrip("/")


def redact_secret(text, secret):
    """Replace any occurrence of secret in text with [REDACTED]."""
    message = str(text)
    if secret:
        return message.replace(secret, "[REDACTED]")
    return message


def extract_gemini_text(response_json):
    """Extract generated text from a Gemini response, failing loudly on bad states."""
    candidates = response_json.get("candidates")
    if not candidates or not isinstance(candidates, list):
        raise RuntimeError("Gemini API response contained no candidates.")
    candidate = candidates[0]
    finish_reason = candidate.get("finishReason")
    if finish_reason is not None and finish_reason != "STOP":
        raise RuntimeError(
            f"Gemini API stopped with non-STOP finishReason: {finish_reason}"
        )
    content = candidate.get("content") or {}
    parts = content.get("parts") or []
    chunks = [
        part.get("text", "")
        for part in parts
        if isinstance(part, dict) and isinstance(part.get("text"), str)
    ]
    text = "".join(chunks).strip()
    if not text:
        raise RuntimeError("Gemini API returned empty text output.")
    return text + "\n"


def call_gemini_api(
    case_path,
    api_key,
    model,
    temperature=None,
    timeout=120,
    max_retries=MAX_RETRIES,
    sleep_fn=time.sleep,
    api_url=DEFAULT_API_URL,
):
    """Call the Gemini generateContent endpoint with bounded retries."""
    base_url = api_url.strip().rstrip("/")
    url = f"{base_url}/{model}:generateContent"
    body = json.dumps(build_api_payload(case_path, temperature=temperature)).encode(
        "utf-8"
    )
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    last_error = None
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8")
            data = json.loads(raw)
            return extract_gemini_text(data)
        except urllib.error.HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace").strip()
            except Exception:
                err_body = ""
            detail = redact_secret(err_body or exc.reason, api_key)
            last_error = RuntimeError(f"Gemini API HTTP {exc.code}: {detail}")
            if exc.code in RETRY_HTTP_CODES and attempt < max_retries:
                delay = min(RETRY_BACKOFF_BASE * (2 ** attempt), RETRY_BACKOFF_MAX)
                sleep_fn(delay)
                continue
            raise last_error from None
        except urllib.error.URLError as exc:
            detail = redact_secret(exc.reason, api_key)
            last_error = RuntimeError(f"Gemini API network error: {detail}")
            if attempt < max_retries:
                delay = min(RETRY_BACKOFF_BASE * (2 ** attempt), RETRY_BACKOFF_MAX)
                sleep_fn(delay)
                continue
            raise last_error from None
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Gemini API returned invalid JSON: {exc}") from None
    raise last_error or RuntimeError("Gemini API request failed.")


def render_prompt_pack(cases, run_name, scope):
    """Render the manual IDE prompt pack markdown for a list of cases."""
    lines = [
        f"# Manual IDE Prompt Pack (`{run_name}`)",
        "",
        f"Scope: `{scope}` ({len(cases)} cases). Harness: Antigravity or Claude Code (`with_skill`).",
        "",
        "Run each prompt below in a fresh IDE agent session with the `agent-plain-writing` skills installed.",
        "Each block uses the same shared prompt template as the Gemini HTTP API baseline branch.",
        "Save any post-check report after a `<!-- report -->` line at the end of the file.",
        "",
    ]
    for case_path in cases:
        case_name = Path(case_path).stem
        target = f"evidence/{run_name}/{case_name}.with_skill.md"
        block = render_manual_prompt(case_path, run_name).rstrip()
        lines.extend(
            [
                f"## {case_name}",
                "",
                f"Target: `{target}`",
                "",
                "```text",
                block,
                "```",
                "",
            ]
        )
    return "\n".join(lines)


def display_path(path):
    """Format path relative to ROOT when possible, otherwise absolute."""
    try:
        return str(Path(path).relative_to(ROOT))
    except ValueError:
        return str(path)


def write_prompt_pack(run_dir, cases, run_name, scope):
    """Write evidence/<run>/prompts.md and return its path."""
    target_dir = Path(run_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / "prompts.md"
    out_path.write_text(
        render_prompt_pack(cases, run_name, scope),
        encoding="utf-8",
    )
    return out_path


def resolve_run_dir(run_name, evidence_dir=EVIDENCE_DIR):
    """Return a validated run directory strictly inside evidence_dir."""
    if not run_name or Path(run_name).is_absolute():
        raise ValueError(f"Invalid --run name: {run_name!r}")
    base = Path(evidence_dir).resolve()
    candidate = (base / run_name).resolve()
    if candidate == base or not candidate.is_relative_to(base):
        raise ValueError(f"--run must stay inside {base}: {run_name!r}")
    return candidate


def default_run_name():
    """Return a UTC timestamp folder name for a new eval run."""
    return datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")


def write_baseline_meta(run_dir, meta):
    """Write baseline-meta.json into the run directory."""
    meta_path = Path(run_dir) / "baseline-meta.json"
    meta_path.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return meta_path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate Gemini HTTP API baseline outputs and shared prompts."
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Select all cases in evals/cases/ instead of the 5 smoke cases.",
    )
    parser.add_argument(
        "--run",
        default=None,
        help="Run directory name under evidence/ (default: UTC timestamp).",
    )
    parser.add_argument(
        "--model",
        default=None,
        help=f"Gemini model name (default: GEMINI_API_MODEL or {DEFAULT_MODEL}).",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=None,
        help="Optional sampling temperature sent in generationConfig.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing .without_skill.md outputs instead of skipping them.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print selected cases, target paths, and model without network calls.",
    )
    parser.add_argument(
        "--prompts-only",
        action="store_true",
        help="Write evidence/<run>/prompts.md only, without requiring GEMINI_API_KEY.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    cases = load_cases(include_all=args.all)
    scope = "all" if args.all else "smoke"
    run_name = args.run or default_run_name()
    try:
        run_dir = resolve_run_dir(run_name, evidence_dir=EVIDENCE_DIR)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    api_key, model, api_url = resolve_config(model_override=args.model)

    if args.dry_run:
        print(f"model: {model}")
        print(f"scope: {scope} ({len(cases)} cases)")
        print(f"run: {run_name}")
        print(f"  prompts -> evidence/{run_name}/prompts.md")
        if not args.prompts_only:
            for case_path in cases:
                print(
                    f"  {case_path.stem} -> evidence/{run_name}/{case_path.stem}.without_skill.md"
                )
        return 0

    if args.prompts_only:
        prompts_path = write_prompt_pack(run_dir, cases, run_name, scope)
        print(f"prompts: {display_path(prompts_path)} ({len(cases)} cases)")
        return 0

    if not api_key:
        print(
            "Error: Missing GEMINI_API_KEY. Set GEMINI_API_KEY in your environment "
            "or in evals/.env before running baseline generation.",
            file=sys.stderr,
        )
        return 2

    run_dir.mkdir(parents=True, exist_ok=True)
    prompts_path = write_prompt_pack(run_dir, cases, run_name, scope)
    print(f"prompts: {display_path(prompts_path)} ({len(cases)} cases)")
    meta = {
        "model": model,
        "temperature": args.temperature,
        "harness": HARNESS_NAME,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "scope": scope,
        "cases": {},
    }

    exit_code = 0
    for case_path in cases:
        name = case_path.stem
        out_path = run_dir / f"{name}.without_skill.md"
        if out_path.exists() and not args.force:
            print(f"skip: {name} (exists: {display_path(out_path)})")
            meta["cases"][name] = {"status": "skipped", "output": display_path(out_path)}
            continue
        try:
            text = call_gemini_api(
                case_path,
                api_key=api_key,
                model=model,
                temperature=args.temperature,
                api_url=api_url,
            )
            out_path.write_text(text, encoding="utf-8")
            print(f"ok: {name} -> {display_path(out_path)}")
            meta["cases"][name] = {"status": "written", "output": display_path(out_path)}
        except Exception as exc:
            message = redact_secret(exc, api_key)
            print(f"error: {name}: {message}", file=sys.stderr)
            meta["cases"][name] = {"status": "error", "error": message}
            exit_code = 1
            break

    write_baseline_meta(run_dir, meta)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
