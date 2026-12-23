#!/usr/bin/env python3
"""Plain-writing checker for Vietnamese (vi), English (en) and Japanese (ja).

Usage:
    python3 scripts/check_style.py draft.md --lang en --type tech-blog
    python3 scripts/check_style.py spec.md  --lang ja --type api-design
    python3 scripts/check_style.py user-guide.md --lang vi --type user-guide
    python3 scripts/check_style.py post.md  --lang en --type tech-blog --non-tech

Limits, banned phrases and jargon lists come from languages/<lang>/.
Exit code: 0 = clean, 1 = violations, 2 = usage, config, or checker error.

Units: vi counts syllables (tieng), en counts words, ja counts characters.
The script is mechanical. It does not judge voice, rhyme or meter.
"""
import argparse
import json
import math
import re
import statistics
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANG_DIR = ROOT / "languages"


def available_langs():
    return sorted(p.name for p in LANG_DIR.iterdir() if (p / "profile.json").exists())


def load_profile(lang):
    path = LANG_DIR / lang / "profile.json"
    return json.loads(path.read_text(encoding="utf-8"))


def load_banned(lang, doc_type):
    section, out, warns = ["all"], [], []
    for line in (LANG_DIR / lang / "banned.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"\[([\w-]+(?:\s*,\s*[\w-]+)*)\]", line)
        if m:
            section = [s.strip() for s in m.group(1).split(",")]
            continue
        if "warn" in section:
            # `[warn]` warns for every type; `[warn,api-design]` only for the named types.
            types = [s for s in section if s != "warn"]
            if not types or doc_type in types:
                warns.append(line.lower())
        elif "all" in section or doc_type in section:
            out.append(line.lower())
    return out, warns


def load_shipped(lang, doc_type, proj):
    """Shipped banned and warning phrases, minus whole entries in the project's `allow` list."""
    allowed = {normalize_for_match(str(a), lang) for a in proj.get("allow") or []}
    return tuple([p for p in phrases if normalize_for_match(p, lang) not in allowed]
                 for phrases in load_banned(lang, doc_type))


def load_report_labels(lang):
    """Labels in the [report] section of banned.txt."""
    section, out = ["all"], []
    for line in (LANG_DIR / lang / "banned.txt").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"\[([\w-]+(?:\s*,\s*[\w-]+)*)\]", line)
        if m:
            section = [s.strip() for s in m.group(1).split(",")]
            continue
        if "report" in section:
            out.append(line.lower())
    return out


def report_issues(text, labels):
    """Flag report labels on any non-empty line outside fenced code blocks."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    lines = [l.strip().lstrip("-*> ").strip().lower() for l in text.splitlines()
             if l.strip() and not l.lstrip().startswith("#")]
    issues = []
    for line in lines:
        for label in labels:
            if line.startswith(label):
                issues.append(f'Report line inside the document: "{line[:50]}"')
                break
    return issues


def hard_break_issues(raw):
    """Flag trailing-space line breaks outside code blocks."""
    body = re.sub(r"```.*?```", "", raw, flags=re.S)
    n = len(re.findall(r"\S {2,}\n(?=[ \t]*\S)", body))
    return [f"Line break with trailing spaces: {n}x"] if n else []


def _strip_code_and_frontmatter_lines(raw):
    """Yield (lineno, text) for lines outside frontmatter and fenced code blocks, with inline code masked."""
    lines = raw.splitlines()
    in_code = False
    start = 0
    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                start = idx + 1
                break
    for idx in range(start, len(lines)):
        line = lines[idx]
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        masked = re.sub(r"`[^`]*`", "X", line)
        yield idx + 1, masked


def pattern_issues(raw, prof, doc_type="common"):
    """Flag enabled anti-slop patterns outside code blocks, scoped by doc_type."""
    patterns = prof.get("patterns") or {}
    regexes = prof.get("pattern_regexes") or {}
    if not patterns:
        return [], []

    controlled = prof.get("controlled_patterns") or {}
    controlled_types = set(controlled.get("types") or [])
    controlled_names = set(controlled.get("patterns") or [])
    max_per_doc = controlled.get("max_per_doc", 2)
    is_controlled_type = doc_type in controlled_types

    issues = []
    warnings = []
    controlled_hits = {}

    def record(name, lineno, count):
        if is_controlled_type and name in controlled_names:
            controlled_hits.setdefault(name, []).append((lineno, count))
        else:
            issues.append(f'Pattern "{name}" (line {lineno}): {count}x')

    count_re = re.compile(regexes["count_opening"], re.IGNORECASE) if regexes.get("count_opening") else None
    neg_re = re.compile(regexes["negative_parallel"], re.IGNORECASE) if regexes.get("negative_parallel") else None

    at_para_start = True
    prev_was_question = False

    for lineno, line in _strip_code_and_frontmatter_lines(raw):
        stripped = line.strip()
        if not stripped:
            at_para_start = True
            prev_was_question = False
            continue
        is_special = (
            stripped.startswith("#")
            or stripped.startswith("|")
            or bool(ITEM.match(stripped))
            or bool(re.fullmatch(r"[-=_ ]{3,}", stripped))
        )
        if is_special:
            at_para_start = True
            prev_was_question = False

        if patterns.get("dash"):
            c = len(re.findall(r"[\u2014\u2013]", line))
            if c:
                record("dash", lineno, c)

        if patterns.get("middle_dot"):
            c = len(re.findall(r"\u00b7", line))
            if c:
                record("middle_dot", lineno, c)

        if patterns.get("curly_quotes"):
            c = len(re.findall(r"[“”‘’]", line))
            if c:
                record("curly_quotes", lineno, c)

        if not is_special:
            if patterns.get("count_opening") and at_para_start and count_re:
                if count_re.search(stripped):
                    record("count_opening", lineno, 1)
            at_para_start = False

            if patterns.get("negative_parallel") and neg_re:
                c = len(neg_re.findall(stripped))
                if c:
                    record("negative_parallel", lineno, c)

            if patterns.get("question_run"):
                sents = split_sentences(stripped, prof["sentence_split"])
                for s in sents:
                    is_q = s.rstrip().endswith(("?", "？"))
                    if is_q and prev_was_question:
                        record("question_run", lineno, 1)
                    prev_was_question = is_q

    for name, hits in controlled_hits.items():
        total_hits = sum(c for _, c in hits)
        lines_str = ", ".join(str(ln) for ln, _ in hits)
        if total_hits > max_per_doc:
            issues.append(f'Pattern "{name}" ({doc_type}, lines {lines_str}): {total_hits}x (max {max_per_doc})')
        else:
            warnings.append(
                f'Pattern "{name}" ({doc_type}, lines {lines_str}): {total_hits}x (controlled use up to {max_per_doc}x)'
            )

    return issues, warnings


def _normalize_question(text):
    """Normalize a TBD-n question by lowercasing, removing punctuation, and collapsing spaces."""
    no_punct = "".join(
        " " if unicodedata.category(ch).startswith("P") else ch
        for ch in text.lower()
    )
    return " ".join(no_punct.split())


def tbd_stats(text):
    """Return TBD-n ids, ids without an Open items question, ids in code blocks, and duplicate question groups."""
    ids, in_code, asked = set(), set(), set()
    by_question = {}
    fenced = False
    for line in text.splitlines():
        if re.match(r"\s*(```|~~~)", line):
            fenced = not fenced
            continue
        found = re.findall(r"TBD-\d+", line)
        ids.update(found)
        if fenced:
            in_code.update(found)
            continue
        m = re.match(r"\s*[-*]\s*`?(TBD-\d+)`?\s*[:：]\s*(.*)", line)
        if m:
            tbd_id = m.group(1)
            asked.add(tbd_id)
            norm = _normalize_question(m.group(2))
            if norm:
                by_question.setdefault(norm, []).append(tbd_id)
    key = lambda x: int(x.split("-")[1])
    duplicates = [
        sorted(set(group), key=key)
        for group in by_question.values()
        if len(set(group)) >= 2
    ]
    duplicates.sort(key=lambda g: key(g[0]))
    return (
        sorted(ids, key=key),
        sorted(ids - asked, key=key),
        sorted(in_code, key=key),
        duplicates,
    )


def tbd_without_inline(text):
    """Return TBD-n ids that have an Open items question but appear nowhere else outside code blocks."""
    asked, inline = set(), set()
    fenced = False
    for line in text.splitlines():
        if re.match(r"\s*(```|~~~)", line):
            fenced = not fenced
            continue
        if fenced:
            continue
        m = re.match(r"\s*[-*]\s*`?(TBD-\d+)`?\s*[:：]", line)
        if m:
            asked.add(m.group(1))
            continue
        inline.update(re.findall(r"TBD-\d+", line))
    return sorted(asked - inline, key=lambda x: int(x.split("-")[1]))


def lines_outside_fences(raw):
    """Yield (lineno, line) outside fenced code blocks."""
    fenced = False
    for lineno, line in enumerate(raw.splitlines(), start=1):
        if re.match(r"\s*(```|~~~)", line):
            fenced = not fenced
        elif not fenced:
            yield lineno, line


BARE_TBD_RE = re.compile(r"(?<![A-Za-z0-9])TBD(?!-\d|[A-Za-z0-9])")


def _split_md_row(line):
    """Split a markdown table row into stripped cell strings."""
    s = line.strip()
    inner = s[1:-1] if s.startswith("|") and s.endswith("|") else s.lstrip("|")
    return [c.strip() for c in re.split(r"(?<!\\)\|", inner)]


def _is_sep_row(cells):
    return all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c)


def _count_mermaid_nodes(block):
    """Count distinct node/participant identifiers in a mermaid diagram block."""
    nodes = set()
    for line in block.splitlines():
        s = line.strip()
        if not s or s.startswith("%%"):
            continue
        pm = re.match(r"^(?:participant|actor)\s+([A-Za-z0-9_]+)", s, re.IGNORECASE)
        if pm:
            nodes.add(pm.group(1))
            continue
        sm = re.match(r"^([A-Za-z0-9_]+)\s*(?:-->>?|->>?)\s*([A-Za-z0-9_]+)", s)
        if sm:
            nodes.add(sm.group(1))
            nodes.add(sm.group(2))
            continue
        for m in re.finditer(r"([A-Za-z0-9_]+)\s*(?:\[|\(|\{)", s):
            nodes.add(m.group(1))
        for m in re.finditer(r"([A-Za-z0-9_]+)\s*(?:-->|---|-\.->|==>)\s*([A-Za-z0-9_]+)", s):
            nodes.add(m.group(1))
            nodes.add(m.group(2))
    return len(nodes)


def _section_lines(raw, section_names):
    """Collect (lineno, line) pairs per canonical section name outside fenced code blocks."""
    known = {t.lower(): t for t in section_names}
    sections = {}
    current = None
    for lineno, line in lines_outside_fences(raw):
        m = re.match(r"##\s+(?:\d+[.)]\s*)?(.+?)\s*#*$", line)
        if m:
            h = m.group(1).strip().lower()
            current = known.get(h)
            if current is not None:
                sections.setdefault(current, [])
            continue
        if current is not None:
            sections[current].append((lineno, line))
    return sections


def _is_allowed_dto_val(val, allowed_low, cond_prefix_low):
    v = val.strip().strip("`").strip()
    vl = v.lower()
    if not v or re.fullmatch(r"TBD-\d+", v):
        return True
    if vl in allowed_low:
        return True
    if cond_prefix_low and vl.startswith(cond_prefix_low):
        return True
    return False


def api_design_issues(raw, prof):
    """Check the fixed API template. Return (issues, warnings).

    A text with no template heading is a fragment, so only its tables and `TBD` marks are checked."""
    issues, warnings, headings = [], [], []
    rules = prof.get("api_rules") or {}
    boundary = prof["boundary"]
    rfc_forbidden = rules.get("rfc_forbidden") or []

    for lineno, line in lines_outside_fences(raw):
        if BARE_TBD_RE.search(line):
            issues.append(f"Bare TBD (line {lineno}): use TBD-1, TBD-2 with a question")
        s = line.strip()
        if s.startswith("|"):
            cells = _split_md_row(s)
            if any(not c.strip() for c in cells):
                issues.append(f"Empty table cell (line {lineno})")
        m = re.match(r"##\s+(?:\d+[.)]\s*)?(.+?)\s*#*$", line)
        if m:
            headings.append(m.group(1).strip())
        line_low = line.lower()
        for syn in rfc_forbidden:
            pat = phrase_pattern(syn.lower(), boundary, end_boundary=boundary)
            if re.search(pat, line_low):
                issues.append(f'Forbidden RFC 2119 synonym "{syn}" (line {lineno})')

    for mm in re.finditer(r"```mermaid\s*\n(.*?)```", raw, flags=re.S | re.IGNORECASE):
        n_nodes = _count_mermaid_nodes(mm.group(1))
        if n_nodes < 3:
            warnings.append(f"Mermaid block has only {n_nodes} node(s) (recommend 3+)")

    want = prof["api_sections"]
    known = {t.lower(): t for t in want}
    found = [known[h.lower()] for h in headings if h.lower() in known]
    if not found:
        warnings.append("No template section found: the API structure was not checked")
        return issues, warnings
    missing = [t for t in want if t not in found]
    extra = [h for h in headings if h.lower() not in known]
    if missing:
        issues.append(f'Missing section: {", ".join(missing)}')
    if extra:
        issues.append(f'Section outside the template: {", ".join(extra)}')
    if len(found) != len(set(found)):
        issues.append("A template section appears more than once")
    elif found != [t for t in want if t in found]:
        issues.append(f'Sections out of order. Use: {", ".join(want)}')

    sections = _section_lines(raw, want)

    # DTO table columns and Direction / Required cell checks.
    dto_sec = sections.get(want[1], []) if len(want) > 1 else []
    dto_cols = rules.get("dto_columns") or []
    if dto_sec and dto_cols:
        in_table = False
        cols_ok = False
        allowed_dir = [x.lower() for x in (rules.get("dto_direction") or [])]
        allowed_req = [x.lower() for x in (rules.get("dto_required") or [])]
        cond_prefix = (rules.get("conditional_prefix") or "").lower()
        for lineno, line in dto_sec:
            s = line.strip()
            if not s.startswith("|"):
                in_table = False
                cols_ok = False
                continue
            cells = _split_md_row(s)
            if _is_sep_row(cells):
                continue
            if not in_table:
                in_table = True
                got_low = [c.lower() for c in cells]
                want_low = [c.lower() for c in dto_cols]
                cols_ok = got_low == want_low
                if not cols_ok:
                    issues.append(
                        f'DTO table columns mismatch (line {lineno}): expected {" | ".join(dto_cols)}'
                    )
                continue
            if cols_ok and len(cells) >= 5:
                if allowed_dir and not _is_allowed_dto_val(cells[1], allowed_dir, ""):
                    issues.append(
                        f'Invalid DTO Direction "{cells[1]}" (line {lineno}): '
                        f'use {", ".join(rules["dto_direction"])} or TBD-n'
                    )
                if allowed_req and not _is_allowed_dto_val(cells[3], allowed_req, cond_prefix):
                    issues.append(
                        f'Invalid DTO Required "{cells[3]}" (line {lineno}): '
                        f'use {", ".join(rules["dto_required"])}, {rules.get("conditional_prefix", "Conditional")}, or TBD-n'
                    )

    # Processing boilerplate and execution order vs numbered steps.
    proc_sec = sections.get(want[3], []) if len(want) > 3 else []
    if proc_sec:
        proc_items = []
        has_numbered = False
        has_exec_order_tbd = False
        exec_labels = [x.lower() for x in (rules.get("execution_order_labels") or [])]
        for lineno, line in proc_sec:
            s = line.strip()
            if re.match(r"^\d+[.)．）]\s+", s):
                has_numbered = True
            im = ITEM.match(s)
            if im:
                proc_items.append(im.group(1).strip())
            for lbl in exec_labels:
                if re.search(re.escape(lbl) + r"\s*[:：]\s*`?TBD-\d+`?", s, re.IGNORECASE):
                    has_exec_order_tbd = True
        if has_exec_order_tbd and has_numbered:
            issues.append("Numbered steps in Processing alongside unconfirmed execution order (TBD)")
        prefix = (rules.get("processing_prefix") or "").lower()
        if prefix and len(proc_items) >= 3:
            hits = sum(1 for item in proc_items if item.lower().startswith(prefix))
            if hits > len(proc_items) / 2:
                warnings.append(
                    f'Processing repeats "{rules["processing_prefix"]}" on {hits}/{len(proc_items)} items'
                )

    # Side effects prose around None label.
    side_sec = sections.get(want[5], []) if len(want) > 5 else []
    none_label = rules.get("side_effects_none") or ""
    if side_sec and none_label:
        non_empty = [line.strip() for _, line in side_sec if line.strip()]
        if len(non_empty) == 1:
            bare = non_empty[0].strip("`").strip().rstrip(".。").strip()
            if bare and bare.lower() != none_label.lower():
                pat = phrase_pattern(none_label.lower(), boundary, end_boundary=boundary)
                if re.search(pat, bare.lower()):
                    issues.append(
                        f'Side effects adds prose around "{none_label}"; write only "{none_label}" when there are none'
                    )

    _, no_question, in_code, duplicates = tbd_stats(raw)
    if no_question:
        issues.append(f'No question under Open items: {", ".join(no_question)}')
    no_inline = tbd_without_inline(raw)
    if no_inline:
        issues.append(f'Question with no inline mark: {", ".join(no_inline)}')
    if in_code:
        issues.append(f'TBD inside a code block: {", ".join(in_code)}')
    for group in duplicates:
        issues.append(f'Same question asked twice: {", ".join(group)}')
    return issues, warnings


def user_guide_issues(raw, max_steps):
    """Check the step count of each procedure and the closing table. Return (issues, warnings).

    A heading, or a step numbered 1 after a higher number, starts a new procedure."""
    issues, warnings = [], []
    count, prev, first = 0, 0, 0
    has_steps = has_heading = table_after_steps = False

    def close():
        if max_steps and count > max_steps:
            issues.append(f"Procedure at line {first} has {count} steps (max {max_steps})")

    for lineno, line in lines_outside_fences(raw):
        m = re.match(r"(\d+)[.)．）]\s+", line)
        if re.match(r"#{1,6}\s", line):
            has_heading = True
            close()
            count = prev = 0
        elif m:
            n = int(m.group(1))
            if n == 1 and prev > 1:
                close()
                count = 0
            if count == 0:
                first = lineno
            count, prev = count + 1, n
            has_steps, table_after_steps = True, False
        elif line.lstrip().startswith("|"):
            table_after_steps = True
    close()
    if has_steps and not table_after_steps:
        text = "No troubleshooting table after the steps"
        (issues if has_heading else warnings).append(text)
    return issues, warnings


def load_terms(lang):
    path = LANG_DIR / lang / "terms.txt"
    return [
        l.strip().lower()
        for l in path.read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.lstrip().startswith("#")
    ]


QUOTED_RE = re.compile(r'"[^"\n]*"|“[^”\n]*”|「[^」\n]*」|『[^』\n]*』')
BOLD_RE = re.compile(r"\*\*(?=\S)[^\n]*?(?<=\S)\*\*")


def clean(text, mask_for=None):
    """Strip markup. With `mask_for` (a doc type), also hide text that phrase matching must skip."""
    text = unicodedata.normalize("NFC", text).replace("’", "'")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`]*`", "X", text)
    text = re.sub(r"https?://\S+?(?=[.,!?;:)\]]*(?:\s|$))", "URL", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<[^>]+>", "", text)
    if mask_for:
        # A user guide must bold exact screen labels. Elsewhere bold often carries slop, so it stays.
        if mask_for == "user-guide":
            text = BOLD_RE.sub(" X ", text)
        text = QUOTED_RE.sub(" X ", text)
    # Turn `*` bullets into `-` before the emphasis marks go. A `* * *` rule stays as it is.
    text = re.sub(r"(?m)^([ \t]*)\*[ \t]+(?!\*[ \t]+\*)", r"\1- ", text)
    text = re.sub(r"\*{1,3}", "", text)
    return text


ITEM = re.compile(r"(?:[-+*]\s+|・\s*|\d+[.)．）]\s+)(.*)")


def table_cells(line):
    """Return the non-empty cells of a table row. A separator row gives none."""
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
        return []
    return [c for c in cells if c]


def split_blocks(text, doc_type=None):
    """Return (kind, text) pairs. kind is 'para' or 'item'.

    Table rows are skipped, except in `api-design`, where each cell is an item."""
    blocks, cur = [], []

    def flush():
        if cur:
            blocks.append(("para", " ".join(cur)))
            cur.clear()

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            flush()
            continue
        if line.startswith("|") and doc_type == "api-design":
            flush()
            blocks.extend(("item", c) for c in table_cells(line))
            continue
        if line.startswith("#") or line.startswith("|") or re.fullmatch(r"[-=_ ]{3,}", line):
            flush()
            continue
        m = ITEM.match(line)
        if m:
            flush()
            blocks.append(("item", m.group(1)))
            continue
        cur.append(line.lstrip("> "))
    flush()
    return blocks


TIME_DATE_RE = re.compile(r"(?<![\d:-])(?:\d{1,2}:\d{2}|\d{4}-\d{2}-\d{2})(?![\d:-])")


def count_units(s, unit):
    if unit == "char":
        return sum(1 for ch in s if unicodedata.category(ch)[0] not in "PZC")
    s = TIME_DATE_RE.sub("x", s)  # `hh:mm` and `YYYY-MM-DD` count as one unit
    if unit == "word":
        return len(re.findall(r"\w[\w'-]*", s))
    return len(re.findall(r"\w+", s))  # syllable (Vietnamese)


ABBREV_RE = re.compile(
    r"\b(?:e\.g|i\.e|etc|vs|cf|dr|mr|mrs|ms|prof|v\.v)\.",
    re.IGNORECASE,
)


def split_sentences(s, pattern):
    # Protect dots in decimals, versions, URLs, and common abbreviations before splitting.
    protected = re.sub(
        r"https?://\S+?(?=[.,!?;:)\]]*(?:\s|$))",
        lambda m: m.group(0).replace(".", "\x00"),
        s,
    )
    protected = re.sub(r"(?<=\d)\.(?=\d)", "\x00", protected)
    protected = ABBREV_RE.sub(lambda m: m.group(0).replace(".", "\x00"), protected)
    return [x.replace("\x00", ".").strip() for x in re.split(pattern, protected) if x.strip()]


_VI_TONE_MAP = {
    "oà": "òa", "oá": "óa", "oả": "ỏa", "oã": "õa", "oạ": "ọa",
    "oè": "òe", "oé": "óe", "oẻ": "ỏe", "oẽ": "õe", "oẹ": "ọe",
    "uỳ": "ùy", "uý": "úy", "uỷ": "ủy", "uỹ": "ũy", "uỵ": "ụy",
}
_VI_TONE_RE = re.compile(
    r"(?<!q)(?:u[ỳýỷỹỵ])(?!\w)|o[àáảãạèéẻẽẹ](?!\w)"
)


def normalize_vi_tones(text):
    """Normalize old-style Vietnamese tone placement to new-style at syllable end."""
    return _VI_TONE_RE.sub(lambda m: _VI_TONE_MAP[m.group(0)], text)


def normalize_for_match(text, lang):
    """Normalize text or a phrase for substring matching."""
    text = unicodedata.normalize("NFC", text).lower()
    if lang == "vi":
        text = normalize_vi_tones(text)
    return re.sub(r"\s+", " ", text).strip()


def phrase_pattern(phrase, boundary, end_boundary=False):
    p = re.escape(phrase)
    if boundary:
        p = r"(?<!\w)" + p
        if end_boundary:
            p += r"(?!\w)"
    return p


def find_project_config(start):
    """Look for PLAIN-WRITING.md in `start`, then each parent. Stop after a folder that holds `.git`."""
    for folder in [start, *start.parents]:
        candidate = folder / "PLAIN-WRITING.md"
        if candidate.exists():
            return candidate
        if (folder / ".git").exists():
            return None
    return None


CONFIG_KEYS = ("default_lang", "default_type", "terms", "banned", "allow", "limits")
LIMIT_KEYS = ("sentence", "paragraph", "terms", "steps")


def known_types():
    return {t for lang in available_langs() for t in load_profile(lang)["types"]}


def invalid_config_field(data):
    """Return the first unknown or wrong field, or None."""
    for key in data:
        if key not in CONFIG_KEYS:
            return f"{key} is not a known field. Use: {', '.join(CONFIG_KEYS)}"
    for key in ("banned", "allow", "terms"):
        if data.get(key) is not None and not isinstance(data[key], list):
            return f"{key} must be a list"
    limits = data.get("limits")
    if limits is None:
        return None
    if not isinstance(limits, dict):
        return "limits must be an object"
    types = known_types()
    for doc_type, entry in limits.items():
        if doc_type not in types:
            return f"limits.{doc_type} is not a known type. Use: {', '.join(sorted(types))}"
        if not isinstance(entry, dict):
            return f"limits.{doc_type} must be an object"
        for key, val in entry.items():
            if key not in LIMIT_KEYS:
                return f"limits.{doc_type}.{key} is not a known limit. Use: {', '.join(LIMIT_KEYS)}"
            if val is not None and (isinstance(val, bool) or not isinstance(val, (int, float))):
                return f"limits.{doc_type}.{key} must be a number or null"
    return None


def load_project_config(config_path):
    """Load optional PLAIN-WRITING.md config from --config, or by searching up from cwd."""
    if config_path is not None:
        path = Path(config_path)
        if not path.exists():
            print(f"Config file not found: {path}", file=sys.stderr)
            return None, True
    else:
        path = find_project_config(Path.cwd())
        if path is None:
            return {}, False
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```plain-writing\s*\n(.*?)\n```", text, flags=re.S)
    if not m:
        if re.search(r"^```[^\n]*\n\s*\{", text, flags=re.M):
            print(f"Warning: {path} has a JSON block, but its fence is not ```plain-writing. "
                  "The checker did not read it.", file=sys.stderr)
        return {}, False
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON in {path}: {exc}", file=sys.stderr)
        return None, True
    if not isinstance(data, dict):
        print(f"Invalid config in {path}: expected JSON object", file=sys.stderr)
        return None, True
    field = invalid_config_field(data)
    if field:
        print(f"Invalid config in {path}: {field}", file=sys.stderr)
        return None, True
    return data, False


def length_range(cfg, short_brief=False):
    """Return the (lo, hi) length range, or None. A short brief uses `length_short` when the profile has it."""
    if short_brief and cfg.get("length_short"):
        return cfg["length_short"]
    return cfg.get("length")


def length_warning(prof, rng, length):
    """Return a warning only when the length is above the upper limit, else None. A shorter text is fine."""
    if not rng:
        return None
    lo, hi = rng
    if length <= hi:
        return None
    return f'Length about {length} {prof["length_label"]} (allowed {lo}-{hi})'


def rhythm_variance_warning(sent_lengths, prof):
    """Warn when a multi-sentence draft has overly uniform sentence lengths."""
    rhythm = prof.get("rhythm") or {}
    min_sentences = rhythm.get("min_sentences", 5)
    min_cv = rhythm.get("min_cv", 0.25)
    if len(sent_lengths) < min_sentences:
        return None
    mean_len = sum(sent_lengths) / len(sent_lengths)
    if mean_len <= 0:
        return None
    cv = statistics.pstdev(sent_lengths) / mean_len
    if cv < min_cv:
        return f"Monotonous sentence rhythm: CV={cv:.2f} (below {min_cv:.2f} across {len(sent_lengths)} sentences)"
    return None


# Groups of three digits. A leading zero (`0.125`) and dotted chains such as versions do not match.
GROUPED_RES = [
    re.compile(r"(?<![\d.,])[1-9]\d{0,2}(?:,\d{3})+(?!\d)"),
    re.compile(r"(?<![\d.,])[1-9]\d{0,2}(?:\.\d{3})+(?!\d|\.\d)"),
]
DECIMAL_COMMA_RE = re.compile(r"(?<![\d.,])(\d+),(\d{1,2})(?!\d|[.,]\d)")


def normalize_numbers(text):
    """Write equal numbers one way: `10,000` and `10.000` become `10000`, `1,5` becomes `1.5`.

    `1.234` may be a decimal or a thousands value. The draft and the source are normalized alike,
    so that ambiguity is accepted."""
    for pattern in GROUPED_RES:
        text = pattern.sub(lambda m: re.sub(r"[.,]", "", m.group(0)), text)
    return DECIMAL_COMMA_RE.sub(r"\1.\2", text)


def extract_numbers(text):
    """Return distinct numeric tokens from text, ignoring markdown list/heading numbers."""
    cleaned = clean(text)
    lines = []
    prev_blank = True
    in_indented = False
    for line in cleaned.splitlines():
        is_indented = bool(re.match(r"^(?: {4}|\t)", line))
        if is_indented and (prev_blank or in_indented):
            in_indented = True
            prev_blank = False
            continue
        in_indented = False
        s = line.strip()
        prev_blank = not s
        if not s:
            lines.append(s)
            continue
        s = re.sub(r"^#+\s*\d+(?:\.\d+)*\.?\s*", "", s)
        s = re.sub(r"^\d+[.)．）]\s+", "", s)
        lines.append(s)
    joined = "\n".join(lines)
    joined = re.sub(r"`?TBD-\d+`?", "", joined)
    # Exclude hyphenated identifiers (e.g. db-stage-02, 550e8400-e29b-...) while
    # keeping compound numeric modifiers (e.g. 30-minute, 5-day), dates, and ranges.
    def _strip_hyphenated_id(m):
        tok = m.group(0)
        if re.search(r"[A-Za-z]", tok) and re.search(r"\d", tok):
            if re.match(r"^[A-Za-z_]", tok) or re.search(r"\d[A-Za-z_]|[A-Za-z_]\d", tok):
                return ""
        return tok

    joined = re.sub(r"\b[A-Za-z0-9_]+(?:-[A-Za-z0-9_]+)+\b", _strip_hyphenated_id, joined)
    joined = normalize_numbers(joined)
    return set(
        re.findall(r"(?<![A-Za-z0-9_])(?<!\d\.)\d+(?:\.\d+)?(?!(?:\.\d|[A-Za-z0-9_]))", joined)
    )


def list_counts(text):
    """Return item counts of lists in text.

    A list is a line with two or more backticked tokens separated by commas,
    or a group of consecutive markdown bullet lines.
    """
    counts = set()
    group = 0
    for line in text.splitlines():
        if re.match(r"\s*[-*+]\s+\S", line):
            group += 1
        else:
            if group >= 2:
                counts.add(group)
            group = 0
        tokens = re.findall(r"`[^`]+`", line)
        if len(tokens) >= 2 and re.search(r"`\s*[,、，]\s*(?:and\s+|or\s+)?`", line):
            counts.add(len(tokens))
    if group >= 2:
        counts.add(group)
    return {str(n) for n in counts}


def source_grounding_issues(raw, source_text):
    """Flag numeric tokens present in raw that do not appear in source_text."""
    # `clean()` drops code. A source fact may sit in code (`limit=50`, a JSON sample), so read that too.
    unwrapped = re.sub(r"(?m)^[ \t]*```.*$", "", source_text).replace("`", " ")
    unwrapped = re.sub(r"(?m)^[ \t]+", "", unwrapped)
    source_nums = extract_numbers(source_text) | extract_numbers(unwrapped) | list_counts(source_text)
    draft_nums = extract_numbers(raw)
    unsourced = sorted(draft_nums - source_nums, key=lambda x: (float(x), x))
    if not unsourced:
        return []
    return [f'Unsourced numbers not in --source: {", ".join(unsourced)}']


def _split_guide_keys(cell):
    """Split a banned-guide phrase cell into individual lookup keys."""
    cleaned = re.sub(r"\*\([^)]*\)\*", "", cell)
    cleaned = re.sub(r"\([^)]*\)", "", cleaned)
    parts = re.split(r"[,、，]| / ", cleaned)
    keys = []
    for part in parts:
        k = part.strip().strip("「」\"'`").replace("…", " ").replace("...", " ")
        k = re.sub(r"^[〜～]\s*", "", k)
        k = re.sub(r"\s+", " ", k).strip()
        if k:
            keys.append(k)
    return keys


def load_banned_hints(lang):
    """Parse languages/<lang>/banned-guide.md tables into {normalized_phrase: replacement}."""
    path = LANG_DIR / lang / "banned-guide.md"
    if not path.is_file():
        return {}
    hints = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", s.strip("|"))]
        if len(cells) < 2:
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        first_low = cells[0].lower()
        if first_low in ("phrase", "word", "label", "cụm", "từ", "nhãn"):
            continue
        replacement = cells[1].strip()
        if not replacement:
            continue
        for key in _split_guide_keys(cells[0]):
            norm = normalize_for_match(key, lang)
            if norm and norm not in hints:
                hints[norm] = replacement
    return hints


def lookup_hint(phrase, hints, lang):
    """Find the best replacement hint for a banned or ambiguous phrase."""
    norm = normalize_for_match(phrase, lang)
    if not norm:
        return None
    if norm in hints:
        return hints[norm]
    containing = [k for k in hints if norm in k]
    if containing:
        best = min(containing, key=len)
        return hints[best]
    contained = [k for k in hints if k in norm and len(k) >= 2]
    if contained:
        best = max(contained, key=len)
        return hints[best]
    return None


def format_rules(lang, doc_type, prof, cfg, proj=None):
    """Format a compact rules summary for one (lang, doc_type) pair."""
    rhythm = prof.get("rhythm") or {}
    mult = rhythm.get("hard_ceiling_multiplier", 1.5)
    label = prof["unit_label"]
    lines = [f"rules lang={lang} type={doc_type} unit={prof['unit']}"]
    parts = []
    if cfg.get("sentence") is not None:
        soft = cfg["sentence"]
        parts.append(f"sentence={soft} {label} (hard_max={math.ceil(soft * mult)})")
    if cfg.get("paragraph") is not None:
        soft = cfg["paragraph"]
        parts.append(f"paragraph={soft} sentences (hard_max={math.ceil(soft * mult)})")
    if cfg.get("length"):
        parts.append(f"length={cfg['length'][0]}-{cfg['length'][1]} {prof['length_label']}")
    if cfg.get("length_short"):
        parts.append(f"length_short={cfg['length_short'][0]}-{cfg['length_short'][1]} {prof['length_label']}")
    if cfg.get("terms") is not None:
        parts.append(f"terms_max={cfg['terms']}")
    if cfg.get("steps") is not None:
        parts.append(f"steps_max={cfg['steps']}")
    lines.append("limits: " + (", ".join(parts) if parts else "none"))

    controlled = prof.get("controlled_patterns") or {}
    if doc_type in (controlled.get("types") or []):
        pats = ", ".join(controlled.get("patterns") or [])
        lines.append(f"controlled_patterns: {pats} (max_per_doc={controlled.get('max_per_doc', 2)})")

    proj = proj or {}
    banned_phrases, warn_phrases = load_shipped(lang, doc_type, proj)
    seen_banned = {p.lower() for p in banned_phrases}
    for p in (str(x).strip().lower() for x in (proj.get("banned") or []) if str(x).strip()):
        if p not in seen_banned:
            banned_phrases.append(p)
            seen_banned.add(p)
    hints = load_banned_hints(lang)
    lines.append(f"banned ({len(banned_phrases)}):")
    for p in banned_phrases:
        h = lookup_hint(p, hints, lang)
        lines.append(f"- {p} -> {h}" if h else f"- {p}")
    if warn_phrases:
        lines.append(f"warn ({len(warn_phrases)}):")
        for p in warn_phrases:
            h = lookup_hint(p, hints, lang)
            lines.append(f"- {p} -> {h}" if h else f"- {p}")
    extra_terms = list(dict.fromkeys(
        str(t).strip().lower() for t in (proj.get("terms") or []) if str(t).strip()
    ))
    if extra_terms:
        lines.append("project_terms: " + ", ".join(extra_terms))
    return "\n".join(lines)


_SCAFFOLD_TEXT = {
    "en": {
        "api_id_cols": ("Field", "Value"),
        "api_dto_cols": ("Field", "Direction", "Type", "Required", "Constraint"),
        "api_err_cols": ("Condition", "HTTP status", "Error code"),
        "api_tbd": "TBD-1",
        "guide_title": "Procedure title",
        "guide_goal": "Goal: state what the reader achieves.",
        "guide_step": "Step action.",
        "guide_trouble": "If something goes wrong",
        "guide_cols": ("You see", "What to do"),
    },
    "vi": {
        "api_id_cols": ("Trường", "Giá trị"),
        "api_dto_cols": ("Trường", "Hướng", "Kiểu", "Bắt buộc", "Ràng buộc"),
        "api_err_cols": ("Điều kiện", "Mã HTTP", "Mã lỗi"),
        "api_tbd": "TBD-1",
        "guide_title": "Tiêu đề thao tác",
        "guide_goal": "Mục tiêu: nêu kết quả người đọc đạt được.",
        "guide_step": "Hành động bước này.",
        "guide_trouble": "Nếu gặp lỗi",
        "guide_cols": ("Bạn thấy", "Cách xử lý"),
    },
    "ja": {
        "api_id_cols": ("項目", "値"),
        "api_dto_cols": ("項目", "方向", "型", "必須", "制約"),
        "api_err_cols": ("条件", "HTTPステータス", "エラーコード"),
        "api_tbd": "TBD-1",
        "guide_title": "手順タイトル",
        "guide_goal": "目的：読者ができることを一文で書きます。",
        "guide_step": "操作内容を記載。",
        "guide_trouble": "うまくいかないとき",
        "guide_cols": ("表示内容", "対処方法"),
    },
}


def format_scaffold(lang, doc_type, prof):
    """Return a localized Markdown skeleton for api-design or user-guide."""
    s = _SCAFFOLD_TEXT.get(lang, _SCAFFOLD_TEXT["en"])
    if doc_type == "api-design":
        secs = prof["api_sections"]
        rules = prof.get("api_rules") or {}
        dto_cols = rules.get("dto_columns") or s["api_dto_cols"]
        sample_dir = (rules.get("dto_direction") or ["Request"])[0]
        sample_req = (rules.get("dto_required") or ["Yes"])[0]
        id_c = " | ".join(s["api_id_cols"])
        id_sep = " | ".join("---" for _ in s["api_id_cols"])
        dto_c = " | ".join(dto_cols)
        dto_sep = " | ".join("---" for _ in dto_cols)
        err_c = " | ".join(s["api_err_cols"])
        err_sep = " | ".join("---" for _ in s["api_err_cols"])
        tbd = s["api_tbd"]
        return "\n".join([
            f"## {secs[0]}",
            "",
            f"| {id_c} |",
            f"| {id_sep} |",
            f"| name | {tbd} |",
            "",
            f"## {secs[1]}",
            "",
            f"| {dto_c} |",
            f"| {dto_sep} |",
            f"| field_name | {sample_dir} | string | {sample_req} | {tbd} |",
            "",
            f"## {secs[2]}",
            "",
            f"- {tbd}",
            "",
            f"## {secs[3]}",
            "",
            f"- {tbd}",
            "",
            f"## {secs[4]}",
            "",
            f"| {err_c} |",
            f"| {err_sep} |",
            f"| {tbd} | {tbd} | {tbd} |",
            "",
            f"## {secs[5]}",
            "",
            f"- {tbd}",
            "",
            f"## {secs[6]}",
            "",
            f"- `{tbd}`: ...",
        ])
    if doc_type == "user-guide":
        g_c = " | ".join(s["guide_cols"])
        g_sep = " | ".join("---" for _ in s["guide_cols"])
        g_row = " | ".join("..." for _ in s["guide_cols"])
        return "\n".join([
            f"## {s['guide_title']}",
            "",
            s["guide_goal"],
            "",
            f"1. {s['guide_step']}",
            f"2. {s['guide_step']}",
            "",
            f"## {s['guide_trouble']}",
            "",
            f"| {g_c} |",
            f"| {g_sep} |",
            f"| {g_row} |",
        ])
    return None


EMOJI_RE = re.compile(
    r"[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF]"
)
_EN_SMALL_WORDS = {
    "a", "an", "the", "and", "but", "or", "for", "nor",
    "on", "at", "to", "by", "of", "in", "with", "from", "as", "vs",
}


def _is_title_case_en(heading_text):
    """Return True if an English heading looks like Title Case instead of sentence case."""
    cleaned = re.sub(r"`[^`]*`", "", heading_text)
    cleaned = re.sub(r"^\d+(?:\.\d+)*[.)]?\s+", "", cleaned).strip()
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", cleaned)
    if len(words) < 3:
        return False
    after_first = [
        w for w in words[1:]
        if w.lower() not in _EN_SMALL_WORDS and not w.isupper()
    ]
    if len(after_first) < 2:
        return False
    cap_count = sum(1 for w in after_first if w[0].isupper())
    return cap_count / len(after_first) >= 0.75


def formatting_and_structure_issues(raw, lang, doc_type, prof, blocks, length, cfg):
    """Check mechanical formatting and type-specific prose structure outside code fences."""
    issues, warnings = [], []
    h2_count = 0
    for lineno, line in lines_outside_fences(raw):
        if doc_type in ("tech-blog", "essay"):
            found = EMOJI_RE.findall(line)
            if found:
                issues.append(f'Emoji not allowed in {doc_type} (line {lineno}): "{"".join(dict.fromkeys(found))}"')
        hm = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", line)
        if hm:
            hashes, htext = hm.group(1), hm.group(2)
            if re.search(r"\*\*[^*]+\*\*", htext):
                issues.append(f'Bold markup in heading (line {lineno}): "{line.strip()[:60]}"')
            if lang == "en" and _is_title_case_en(htext):
                warnings.append(f'Title Case heading (line {lineno}): use sentence case for "{htext[:60]}"')
            if doc_type == "essay" and len(hashes) in (2, 3):
                issues.append(f'Section heading not allowed in essay (line {lineno}): "{line.strip()[:60]}"')
            if doc_type == "tech-blog" and len(hashes) == 2:
                h2_count += 1

    if doc_type == "common":
        seen_first_para = False
        staccato_run = 0
        for kind, body in blocks:
            if kind != "para":
                if staccato_run >= 3:
                    warnings.append(f"Staccato rhythm: {staccato_run} consecutive 1-sentence paragraphs")
                staccato_run = 0
                continue
            p_sents = len(split_sentences(body, prof["sentence_split"]))
            if not seen_first_para:
                seen_first_para = True
                if p_sents > 2:
                    issues.append(f"Opening paragraph in common has {p_sents} sentences (max 2)")
            if p_sents == 1:
                staccato_run += 1
            else:
                if staccato_run >= 3:
                    warnings.append(f"Staccato rhythm: {staccato_run} consecutive 1-sentence paragraphs")
                staccato_run = 0
        if staccato_run >= 3:
            warnings.append(f"Staccato rhythm: {staccato_run} consecutive 1-sentence paragraphs")

    if doc_type == "tech-blog":
        rng = cfg.get("length")
        if rng and length >= rng[0] and not (3 <= h2_count <= 5):
            warnings.append(f"tech-blog has {h2_count} ## sections (expected 3-5)")

    return issues, warnings


def main():
    langs = available_langs()
    ap = argparse.ArgumentParser(description="Plain-writing checker")
    ap.add_argument("file", nargs="?")
    ap.add_argument("--lang", default=None, choices=langs)
    ap.add_argument("--type", dest="doc_type", default=None,
                    help="tech-blog, essay, api-design, user-guide, common")
    ap.add_argument("--non-tech", action="store_true",
                    help="limit jargon (reader is outside the field)")
    ap.add_argument("--config", default=None,
                    help="path to PLAIN-WRITING.md (default: search the current folder, then its parents)")
    ap.add_argument("--short-brief", action="store_true",
                    help="use length_short when the type has it")
    ap.add_argument("--source", default=None,
                    help="path to source brief for number grounding check")
    ap.add_argument("--rules", action="store_true",
                    help="print compact limits and active banned phrases for (lang, type) and exit")
    ap.add_argument("--scaffold", action="store_true",
                    help="print localized template for api-design or user-guide and exit")
    args = ap.parse_args()

    proj, err = load_project_config(args.config)
    if err:
        return 2

    lang = args.lang or proj.get("default_lang")
    if not lang:
        print("Missing --lang (and no default_lang in PLAIN-WRITING.md)", file=sys.stderr)
        return 2
    if lang not in langs:
        print(f"Unknown lang '{lang}'. Use: {', '.join(langs)}", file=sys.stderr)
        return 2

    doc_type = args.doc_type or proj.get("default_type") or "common"
    prof = load_profile(lang)
    if doc_type not in prof["types"]:
        print(f"Unknown type '{doc_type}'. Use: {', '.join(prof['types'])}", file=sys.stderr)
        return 2
    cfg = dict(prof["types"][doc_type])
    warnings = []

    proj_limits = (proj.get("limits") or {}).get(doc_type, {})
    for key in LIMIT_KEYS:
        if key in proj_limits and proj_limits[key] is not None:
            base = cfg.get(key)
            val = proj_limits[key]
            if base is not None and val > base * 1.5:
                warnings.append(
                    f'Project limit "{key}"={val} exceeds 1.5x profile base ({base})'
                )
            cfg[key] = val

    if args.non_tech and cfg["terms"] is None:
        cfg["terms"] = prof.get("non_tech_terms", 3)

    unit, label = prof["unit"], prof["unit_label"]
    boundary = prof["boundary"]

    if args.rules:
        print(format_rules(lang, doc_type, prof, cfg, proj))
        return 0
    if args.scaffold:
        out = format_scaffold(lang, doc_type, prof)
        if out is None:
            print(f"--scaffold supports api-design and user-guide, not '{doc_type}'", file=sys.stderr)
            return 2
        print(out)
        return 0
    if not args.file:
        print("Missing file path (or pass --rules / --scaffold)", file=sys.stderr)
        return 2

    if not Path(args.file).is_file():
        print(f"File not found: {args.file}", file=sys.stderr)
        return 2
    source_text = None
    if args.source is not None:
        source_path = Path(args.source)
        if not source_path.is_file():
            print(f"Source file not found: {args.source}", file=sys.stderr)
            return 2
        source_text = unicodedata.normalize("NFC", source_path.read_text(encoding="utf-8"))
    raw = unicodedata.normalize("NFC", Path(args.file).read_text(encoding="utf-8"))
    text = clean(raw)
    blocks = split_blocks(text, doc_type)

    rhythm_cfg = prof.get("rhythm") or {}
    ceiling_mult = rhythm_cfg.get("hard_ceiling_multiplier", 1.5)

    issues, total, n_sent = [], 0, 0
    sent_lengths = []
    issues += report_issues(text, load_report_labels(lang))
    issues += hard_break_issues(raw)
    if source_text is not None:
        issues += source_grounding_issues(raw, source_text)
    pat_issues, pat_warnings = pattern_issues(raw, prof, doc_type)
    issues += pat_issues
    warnings += pat_warnings
    if doc_type in ("api-design", "user-guide"):
        st_issues, st_warnings = (api_design_issues(raw, prof) if doc_type == "api-design"
                                  else user_guide_issues(raw, cfg.get("steps")))
        issues += st_issues
        warnings += st_warnings
    for kind, body in blocks:
        sents = split_sentences(body, prof["sentence_split"])
        n_sent += len(sents)
        total += count_units(body, unit)
        for s in sents:
            n = count_units(s, unit)
            sent_lengths.append(n)
            if cfg["sentence"]:
                hard_max = math.ceil(cfg["sentence"] * ceiling_mult)
                if n > hard_max:
                    issues.append(
                        f'Sentence has {n} {label} (hard max {hard_max}, soft {cfg["sentence"]}): "{s[:60]}..."'
                    )
                elif n > cfg["sentence"]:
                    warnings.append(
                        f'Sentence has {n} {label} (soft target {cfg["sentence"]}, hard max {hard_max}): "{s[:60]}..."'
                    )
        if kind == "para" and cfg["paragraph"]:
            p_count = len(sents)
            hard_p_max = math.ceil(cfg["paragraph"] * ceiling_mult)
            if p_count > hard_p_max:
                issues.append(
                    f'Paragraph has {p_count} sentences (hard max {hard_p_max}, soft {cfg["paragraph"]}): "{body[:50]}..."'
                )
            elif p_count > cfg["paragraph"]:
                warnings.append(
                    f'Paragraph has {p_count} sentences (soft target {cfg["paragraph"]}, hard max {hard_p_max}): "{body[:50]}..."'
                )

    rw = rhythm_variance_warning(sent_lengths, prof)
    if rw:
        warnings.append(rw)

    if not text.strip():
        issues.append("Empty document: no countable units found")

    lower = normalize_for_match(text, lang)
    phrase_text = normalize_for_match(clean(raw, mask_for=doc_type), lang)
    banned_phrases, warn_phrases = load_shipped(lang, doc_type, proj)
    hints = load_banned_hints(lang)
    extra_banned = [str(p).strip().lower() for p in (proj.get("banned") or []) if str(p).strip()]
    for phrase in dict.fromkeys(banned_phrases + extra_banned):
        norm_phrase = normalize_for_match(phrase, lang)
        if not norm_phrase:
            continue
        c = len(re.findall(phrase_pattern(norm_phrase, boundary), phrase_text))
        if c:
            hint = lookup_hint(phrase, hints, lang)
            suffix = f" -> use: {hint}" if hint else ""
            issues.append(f'Banned phrase "{phrase}": {c}x{suffix}')

    for phrase in warn_phrases:
        norm_phrase = normalize_for_match(phrase, lang)
        if not norm_phrase:
            continue
        c = len(re.findall(phrase_pattern(norm_phrase, boundary), phrase_text))
        if c:
            hint = lookup_hint(phrase, hints, lang)
            suffix = f" -> use: {hint}" if hint else ""
            warnings.append(f'Ambiguous phrase "{phrase}": {c}x{suffix}')

    if cfg["terms"] is not None:
        extra_terms = [str(t).strip().lower() for t in (proj.get("terms") or []) if str(t).strip()]
        all_terms = list(dict.fromkeys(load_terms(lang) + extra_terms))
        found = [t for t in all_terms
                 if re.search(phrase_pattern(normalize_for_match(t, lang), boundary, end_boundary=True), lower)]
        if len(found) > cfg["terms"]:
            issues.append(f'Jargon: {len(found)} terms (max {cfg["terms"]}): {", ".join(found)}')

    length = round(total / prof["length_divisor"])
    lw = length_warning(prof, length_range(cfg, args.short_brief), length)
    if lw:
        warnings.append(lw)

    fmt_issues, fmt_warnings = formatting_and_structure_issues(raw, lang, doc_type, prof, blocks, length, cfg)
    issues += fmt_issues
    warnings += fmt_warnings

    avg = total / n_sent if n_sent else 0
    print(f"lang={lang} type={doc_type} | {total} {label} "
          f"(about {length} {prof['length_label']}), {n_sent} sentences, "
          f"avg {avg:.1f} {label}/sentence")
    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings:
            print(f"- {w}")
    if issues:
        print(f"\n{len(issues)} violation(s):")
        for i in issues:
            print(f"- {i}")
        return 1
    print("No violations.")
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except Exception as exc:
        print(f"Checker error, not a style violation: {type(exc).__name__}: {exc}", file=sys.stderr)
        code = 2
    sys.exit(code)
