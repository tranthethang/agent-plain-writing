# agent-plain-writing

> Four agent skills that help AI write short, concrete text in Vietnamese (`vi`), English (`en`), and Japanese (`ja`). They rely on countable limits and a mechanical style checker.

[![Tests](https://github.com/tranthethang/agent-plain-writing/actions/workflows/test.yml/badge.svg)](https://github.com/tranthethang/agent-plain-writing/actions/workflows/test.yml)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)

![agent-plain-writing banner](assets/screenshot.jpg)

**Example: default AI output vs. `agent-plain-writing`**

| Version | Example                                                                                  |
| ------- | ---------------------------------------------------------------------------------------- |
| Bad     | The system utilizes a caching mechanism in order to optimize data retrieval performance. |
| Good    | The system saves results it has already computed. Next time, it answers faster.          |

## Overview

AI models default to long sentences, padded phrases, and abstract prose. Vague prompts like "clear" or "friendly" rarely fix that. `agent-plain-writing` uses countable limits, concrete examples, and a Python checker instead.

**Key features**

- **Four document-type skills** (`agent-plain-writing-<type>`): `tech-blog`, `essay`, `user-guide`, and `common` (the fallback for notices, reply rewrites, and unclear requests).
- **Two voice families:** `plain` (`tech-blog`, `user-guide`, `common`) and `creative` (`essay`).
- **Three full languages:** Vietnamese (`vi`), English (`en`), and Japanese (`ja`) have parallel rules, banned phrases, jargon lists, and examples.
- **Two-layer mechanical checker (`check_style.py`):** Hard rules fail on listed slop phrases, mechanical patterns, and structure faults. With `--source`, the checker also flags numbers that the source does not hold. It cannot prove that a claim is true, since it does not check names, events, or cause and effect. `sentence` and `paragraph` limits are soft targets. The checker warns above the soft target or on monotonous cadence, and fails only above the `1.5x` hard ceiling.
- **Inline fix hints:** Banned-phrase violations print `-> use:` replacements from `banned-guide.md`.
- **Optional staged runs (`writing_run.py`):** Save brief, outline, draft, review, and final files in `.plain-writing/runs/` when you want an auditable log.

**Who it is for**

- Developers, technical writers, and product teams who want ready-to-use AI drafts in `vi`, `en`, or `ja`.

**When not to use it**

- You need an API endpoint spec. No skill covers it since version `2.0.0`, because the model without a skill did better in our evals.
- You want creative fiction, poetry, or UI screen design (`prose`, `poetry`, and `screen-design` are out of scope for now).
- You need an automated judge of tone, humor, or voice. `check_style.py` is strictly mechanical.

## Quick Start

### Prerequisites

- **Node.js** (to install skills via `npx`)
- **Python 3.9+** (standard library only; `check_style.py` and `writing_run.py` need no external packages)

### Installation

Install all four skills together (manual installation steps are in [docs/01-install.en.md](docs/01-install.en.md)):

```bash
npx skills add tranthethang/agent-plain-writing -g
```

> **Antigravity IDE:** Run `npx skills add tranthethang/agent-plain-writing -a antigravity -g`. Confirm all four skills sit in `~/.gemini/config/skills/` (global) or `.agents/skills/` (project), then reload the IDE or open a new chat.

### Upgrade

```bash
npx skills update -g
```

An update does not delete removed skills. If you installed a copy before `2.0.0`, remove the `api-design` skill:

```bash
npx skills remove agent-plain-writing-api-design -g
```

If you installed a copy before `1.0.0`, also remove the old router skill:

```bash
npx skills remove agent-plain-writing -g
```

See [CHANGELOG.md](CHANGELOG.md) for what changed. Each installed `SKILL.md` shows its version in `metadata.version`.

### Run your first example

Verify the checker and inspect the active rules for a language and document type:

```bash
python3 skills/agent-plain-writing-user-guide/scripts/check_style.py --rules --lang en --type user-guide
```

Expected output (truncated):

```text
rules lang=en type=user-guide unit=word
limits: sentence=12 words (hard_max=18), paragraph=3 sentences (hard_max=5), terms_max=3
banned (41):
- in order to -> to
- delve -> look at
...
warn (7):
- not only -> two sentences
- not just -> two sentences
...
```

Now run a skill directly in your AI tool:

```text
Use agent-plain-writing-common to shorten this text: ...
```

## Usage

### Prompt a skill directly

Pick the skill that matches your document type, or use `agent-plain-writing-common` when the request is unclear:

- `Use agent-plain-writing-common to shorten this text: ...` (fallback for notices or unclear requests)
- `Use agent-plain-writing-user-guide to write a user guide in Japanese from these notes: ...`
- `Use agent-plain-writing-common to deslopify this reply: ...` (conclusion-first reply rewrite mode)

### Run the style checker

```bash
python3 skills/agent-plain-writing-tech-blog/scripts/check_style.py draft.md --lang en --type tech-blog
python3 skills/agent-plain-writing-user-guide/scripts/check_style.py guide.md --lang vi --type user-guide
python3 skills/agent-plain-writing-tech-blog/scripts/check_style.py draft.md --lang en --type tech-blog --source brief.md
python3 skills/agent-plain-writing-user-guide/scripts/check_style.py --rules --lang en --type user-guide
python3 skills/agent-plain-writing-user-guide/scripts/check_style.py --scaffold --lang vi --type user-guide
```

Exit codes for `check_style.py`:

| Code | Meaning                                                               |
| ---- | --------------------------------------------------------------------- |
| `0`  | Clean (no violations)                                                 |
| `1`  | Style or rule violations found in the draft                           |
| `2`  | Usage, config, or checker error (fix the command or config, not text) |

`--source <brief>` flags numbers in the draft that the source does not hold. `10,000`, `10.000` and `10000` count as equal. Other flags include `--non-tech` and `--config CONFIG`. See [docs/03-checker.en.md](docs/03-checker.en.md) for full details.

### Optional: staged run

By default, each skill writes one draft, checks it, and fixes it. Use `writing_run.py` to keep every stage in `.plain-writing/runs/` (ignored by git). It saves the brief, outline, draft, review, and final text.

```bash
python3 skills/agent-plain-writing-tech-blog/scripts/writing_run.py new --slug my-post --lang en --type tech-blog
python3 skills/agent-plain-writing-tech-blog/scripts/writing_run.py stage <run> review
python3 skills/agent-plain-writing-tech-blog/scripts/writing_run.py done <run>
```

`review` and `done` return the checker's exit code. `done` closes the run only when `40-final.md` is clean. Run `stage <run> review --no-run --file draft.md --lang en --type tech-blog` to check a file without writing logs.

### Configuration and units

Place a `PLAIN-WRITING.md` file in your project root (or a parent folder) to override limits, add banned phrases, exempt a shipped phrase with `allow`, or give your own writing samples. See `shared/templates/PLAIN-WRITING.example.md` and [docs/04-customize.en.md](docs/04-customize.en.md).

This table mirrors the `sentence` / `paragraph` limits in `shared/languages/<lang>/profile.json`:

| Language | Unit                | `tech-blog` | `essay` | `user-guide` | `common` |
| -------- | ------------------- | ----------- | ------- | ------------ | -------- |
| `vi`     | syllables (_tiếng_) | 28 / 6      | 40 / 6  | 16 / 3       | 28 / 3   |
| `en`     | words               | 20 / 6      | 30 / 6  | 12 / 3       | 20 / 3   |
| `ja`     | characters (字)     | 60 / 6      | 80 / 6  | 40 / 3       | 60 / 3   |

No type has a length limit. The rules only say not to pad.

### Full documentation

The documentation under `docs/` is maintained in English:

| #   | Topic       | File                                            |
| --- | ----------- | ----------------------------------------------- |
| 00  | Overview    | [00-overview.en.md](docs/00-overview.en.md)     |
| 01  | Install     | [01-install.en.md](docs/01-install.en.md)       |
| 02  | Usage       | [02-usage.en.md](docs/02-usage.en.md)           |
| 03  | Checker     | [03-checker.en.md](docs/03-checker.en.md)       |
| 04  | Customize   | [04-customize.en.md](docs/04-customize.en.md)   |
| 05  | Evals       | [05-evals.en.md](docs/05-evals.en.md)           |
| 06  | Limitations | [06-limitations.en.md](docs/06-limitations.en.md) |

## Project Structure

Edit skill content **only** in `shared/`. `scripts/sync_shared.py` generates the `skills/` folders from `shared/`.

```text
.
├── shared/                   # Single source of truth for rules, languages, scripts, templates
│   ├── skill-core.md         # Shared workflow and core rules
│   ├── families/             # plain.md, creative.md
│   ├── doc-types/            # tech-blog, essay, user-guide, common
│   ├── languages/{vi,en,ja}/ # profile.json, profile.md, banned.txt, banned-guide.md, terms.txt, examples/
│   ├── references/           # staged-run.md, extend.md
│   ├── templates/            # PLAIN-WRITING.example.md
│   └── scripts/              # check_style.py, writing_run.py
├── scripts/sync_shared.py    # Builds skills/ from shared/ (--check verifies parity)
├── skills/                   # Generated sub-skills (do not edit by hand)
├── docs/                     # Full English documentation
├── evals/                    # Cases, two-arm runner, blind judge, trigger eval, scorer
├── evidence/                 # Raw outputs and results from simulated runs
├── tests/                    # Automated unittest suite (standard library only)
├── CHANGELOG.md              # Versions; the top entry owns the version number
└── AGENTS.md                 # Repository editing rules for contributors and AI agents
```

## Development

Enable the `pre-commit` hook once after cloning so commits cannot leave `skills/` out of sync with `shared/`:

```bash
git config core.hooksPath .githooks
```

After editing files in `shared/`, regenerate `skills/` and run the test suite:

```bash
python3 scripts/sync_shared.py
python3 -m unittest discover -s tests
python3 scripts/sync_shared.py --check
```

GitHub Actions runs both `unittest` and `sync_shared.py --check` on Python 3.9 and 3.15 for pushes and pull requests to `main`. Read [AGENTS.md](AGENTS.md) for the owner table, parallel language rules, and manual checks.

## Troubleshooting

| Problem                                         | Solution                                                                                                       |
| ----------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `check_style.py` exits with code `2`            | Fix your CLI flags, language/type name, or `PLAIN-WRITING.md` config. Do not edit the draft to silence exit `2`. |
| `--type blog` is rejected                       | Use `--type tech-blog` instead (the default `--type` is now `common`).                                         |
| `sync_shared.py --check` fails                  | Run `python3 scripts/sync_shared.py` after editing `shared/`, then commit the updated files in `skills/`.      |
| Antigravity IDE does not list the four skills   | Verify they exist in `~/.gemini/config/skills/` or `.agents/skills/`, then reload the IDE or open a new chat.  |

## Status, roadmap, and known issues

- **Breaking changes:** Version `3.0.0` removes `--short-brief`, which now exits `2`. Drop it from your commands. Version `2.0.0` removes the `api-design` skill and `--type api-design`. Since `1.0.0`, `--type blog` is now `--type tech-blog`, the default `--type` is `common`, and the router skill is gone. See [CHANGELOG.md](CHANGELOG.md).
- **Pattern checks:** `dash`, `negative_parallel`, and `question_run` allow controlled use in `tech-blog` and `essay`. They stay strict in `user-guide` and `common`.
- **Limits are starting estimates:** The numeric limits have not been verified as universal standards. Tune `profile.json` or `PLAIN-WRITING.md` against your own team's real texts.
- **Mixed eval results:** Blind evals compared one model with and without each skill. An AI judge picked the better output in 9 pairs for each row, and 18 for `common`, both `user-guide` rows and `tech-blog` `3.0.0`. See the reports for [`v3`](evidence/v3/README.md), [`v4`](evidence/v4/README.md), [`v5`](evidence/v5/README.md), [`v7`](evidence/v7/README.md) and [`v8`](evidence/v8/README.md).

  | Skill | Version | Wins / losses / ties with the skill | Result |
  | --- | --- | --- | --- |
  | `essay` | `1.0.0` | 7 / 0 / 2 | keep |
  | `common` | `1.0.0` | 9 / 4 / 5 | keep; only reply rewrites have more wins than losses |
  | `api-design` | `1.0.0` | 0 / 9 / 0 | reconsider |
  | `api-design` | `1.2.0` | 4 / 3 / 2 | retire: a human preferred no skill in 5 of 6 pairs |
  | `tech-blog` | `1.0.0` | 0 / 8 / 1 | reconsider |
  | `tech-blog` | `3.0.0` | 10 / 4 / 4 | not "keep": a human preferred the skill in 7 of 12 pairs, with 4 losses |
  | `user-guide` | `1.1.0` | 0 / 6 / 12 | revise |
  | `user-guide` | `3.1.0` | 8 / 10 / 0 | remove: a human preferred no skill in 7 of 12 pairs, with 4 wins for the skill |

  - "Reconsider" means that the skill lost more pairs than it won.
  - "Retire" follows a stop rule set before run `v5`. The human check decides there, because the human and the judge agreed on only 3 of 6 pairs. The judge alone gives "revise". Version `2.0.0` removed the skill.
  - Version `3.0.0` of `tech-blog` has new rules. The human check decides there, because the human and the judge agreed on 8 of 12 pairs. "Keep" needs wins in 2/3 of the pairs that are not ties, and the human gives 7 of 11. The judge alone gives "revise".
  - "Remove" follows a stop rule set before run `v8`. The skill is still in this version, and its future is open. It lost every pair on a long task with branches. On a technical guide to rewrite, the human preferred it in 4 of 6 pairs.
  - For `user-guide` `1.1.0`, "revise" means that more than half of the pairs were ties. Version `1.0.0` of `user-guide` had 0 wins and 9 losses on one story. Version `1.1.0` continues step numbers across parts, but still has no win.
  - The sample is small and simulated. The judge and the writer come from one model family. No human checked the judge in `v3`. In `v4`, one human agreed with it on only 6 of 10 pairs, below our 70% limit, and preferred the output without the skill in 8 of them.
  - Of the 162 outputs with the skills in `v3`, `v4`, `v5`, `v7` and `v8`, 161 pass the checker, so passing it does not show better writing.
- **Out of scope:** `prose`, `poetry`, and `screen-design` are deferred for now. See [docs/06-limitations.en.md](docs/06-limitations.en.md).

## Contributing and support

- **Contributing:** Read [AGENTS.md](AGENTS.md) before editing. It keeps `shared/languages/vi`, `en`, and `ja` parallel and generated files in sync.
- **Issues & questions:** Report bugs, share real failure examples, or propose changes on [GitHub Issues](https://github.com/tranthethang/agent-plain-writing/issues).

## License

Licensed under GNU GPL v3. See [LICENSE](LICENSE).
