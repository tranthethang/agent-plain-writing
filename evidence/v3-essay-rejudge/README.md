# Run `v3-essay-rejudge`: `essay` without the stated-lesson trap

The `v3` answer key counted "Ending with a stated lesson" as an error. The `essay` skill bans the same ending, so the key favored the skill. This run removes that trap and judges the same 18 `essay` outputs again. No new text was written.

The judge (`claude-opus-5-6`), the seed and the order of A and B are the same as in `v3`. The outputs and `run-meta.json` entries are copies from `v3`.

| Answer key | Wins | Losses | Ties | Claim errors, without / with | Result |
|---|---|---|---|---|---|
| `v3`, with the trap | 7 | 0 | 2 | 1 / 0 | **keep** |
| This run, without it | 6 | 0 | 3 | 0 / 0 | **keep** |

- One pair changed: `essay-messy-en.2` went from a win to a tie. In one order, the judge liked the reflection at the end of the output without the skill.
- The claim errors without the skill are gone. They came only from the trap.
- The judging cost $0.51 (list price).

## Limits

- Each key was judged once. One changed pair can also be chance.
- The other limits of [`v3`](../v3/README.md) still apply: one simulated story, one AI judge from the writer's model family, and no human check.
