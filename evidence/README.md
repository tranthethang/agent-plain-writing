# Evidence

Outputs and compliance checks from real-agent eval runs of the `agent-plain-writing` skills. Read each run's own `README.md`. Numbers from different runs are **not comparable** unless a run says so: the skills and the checker can change between runs.

## Folder layout

```
evidence/<run>/
├── README.md                          # summary of the run: table, what it shows, limits
├── <case>.with_skill.md               # raw output of the agent with the skills installed
└── results.json                       # mechanical scores from evals/score.py
```

The agent writes the `with_skill` outputs, and you save `results.json` with `evals/score.py` (see `evals/README.md`). After a run, write its `README.md` from `results.json`: use only numbers from `results.json`, and state which rules of the checker applied.

## Runs

### `v2/`

18 simulated cases, run on 2026-12-23 before version `1.0.0`. This run has no `README.md` of its own.

| Branch | Model and harness | Outputs with 0 violations |
|---|---|---|
| `with_skill` | `Gemini Helium (Medium)`, `antigravity`, one subagent per case | 18 of 18 |
| `without_skill` | `gemini-3.8-flash`, Gemini HTTP API | 8 of 18 |

The counts come from a new `evals/score.py` run on 2026-12-23 with the `1.0.0` checker. The `with_skill` outputs also have 0 warnings, 0 `invented_numbers` and 0 `TBD-n` issues. `results.json` keeps the scores of the original run.

Limits: the branches used different models and harnesses, so the difference cannot be credited to the skill. A checker score shows compliance with its rules, not better writing.
