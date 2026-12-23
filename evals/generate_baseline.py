#!/usr/bin/env python3
"""Shared eval case loader and prompt renderer for baseline generation.

This module uses Python standard library modules only.
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS_DIR = Path(__file__).resolve().parent
CASES_DIR = EVALS_DIR / "cases"
EVIDENCE_DIR = ROOT / "evidence"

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


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Load eval cases and render shared baseline prompts."
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Select all cases in evals/cases/ instead of the 5 smoke cases.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    cases = load_cases(include_all=args.all)
    for path in cases:
        print(path.stem)
    return 0


if __name__ == "__main__":
    sys.exit(main())
