# Evidence

Current eval status of the four `agent-plain-writing` skills. Each row is the latest blind comparison of one model with and without the skill.

| Skill | Version tested | AI judge: wins / losses / ties |
|---|---|---|
| `essay` | `1.0.0` | 7 / 0 / 2 |
| `common` | `1.0.0` | 9 / 4 / 5 |
| `tech-blog` | `3.0.0` | 10 / 4 / 4 |
| `user-guide` | `3.1.0` | 8 / 10 / 0 |

A win means that the judge preferred the output with the skill.

## What each result says

- **`essay`:** A second judging, without an answer-key line that favored the skill, gave 6 wins, 0 losses and 3 ties.
- **`common`:** Reply rewrites had 6 wins, 0 losses and 3 ties. Status updates had 3 wins, 4 losses and 2 ties. No eval measured the writing rules added in `2.0.0`.
- **`tech-blog`:** It wins by giving the cause early and repeating less. It loses when the other post ends with advice that readers can use.
- **`user-guide`:** It had 0 wins and 9 losses on a long task with branches, and 8 wins and 1 loss on a technical guide to rewrite.

## Which skill loads

At version `2.0.0`, requests that name no skill loaded the right one in 14 of 15 tries for `common`, 11 of 12 for `user-guide`, and 24 of 24 for `essay` and `tech-blog` together. No skill loaded in the 42 tries that need none.

## Limits

- The samples are small: one or two simulated stories for each skill.
- The counts come from an AI judge, not from human readers.
- The writer (`claude-sonnet-5-6`) and the judge (`claude-opus-5-6`) come from one model family.
- Results for different skills are not comparable, because the stories differ.

## Raw data

The raw outputs and full reports of runs `v2` to `v8` are no longer in this folder. They stay in the git history, up to commit `e823bfc`. To make a new run, follow [evals/README.md](../evals/README.md).
