# Limitations

- **The checker is mechanical.** It does not judge voice or meaning. With `--source`, it checks numbers but not names, events or cause and effect.
- **The numeric limits are starting estimates.** Nobody has verified them as standards. Run the checker on real texts from your team and adjust `profile.json`.
- **Examples are illustrations.** Stories and numbers in `examples/` are not real facts. In real work, use the author's facts or write `TBD-n`.
- **Mixed results in the blind evals.** Run [`v3`](../evidence/v3/README.md) compared one model with and without the skills, at version `1.0.0`.
  - An AI judge preferred the output with the skill for `essay` (7 wins, 0 losses, 2 ties) and for reply rewrites in `common` (6 wins, 0 losses, 3 ties).
  - It preferred the output without the skill for `api-design` (0 wins, 9 losses), `user-guide` (0 wins, 9 losses) and `tech-blog` (0 wins, 8 losses, 1 tie). Status updates in `common` had 3 wins, 4 losses and 2 ties.
  - Run [`v4`](../evidence/v4/README.md) tested `user-guide` again at version `1.1.0`, which continues step numbers across parts. The skill had 0 wins, 6 losses and 12 ties over two stories, so it still does not beat the model without it. One human agreed with the judge on only 6 of 10 pairs, and gave the skill 1 win, 8 losses and 1 tie.
  - Run [`v5`](../evidence/v5/README.md) tested `api-design` again at version `1.2.0`, which loosens the template. One human preferred the output without the skill in 5 of 6 pairs. The judge gave 4 wins, 3 losses and 2 ties. Neither meets the "keep" limits, so version `2.0.0` removed this skill.
  - No eval measured the writing quality of the vague-word warnings and voice rules that `common` got in version `2.0.0`.
  - Run [`v7`](../evidence/v7/README.md) tested `tech-blog` again at version `3.0.0`, which has new rules from real posts. One human gave the skill 7 wins, 4 losses and 1 tie. The judge gave 10 wins, 4 losses and 4 ties. Neither meets the "keep" limits.
  - Run [`v8`](../evidence/v8/README.md) tested `user-guide` again at version `3.1.0`, which loosens the template. One human gave the skill 4 wins, 7 losses and 1 tie. The judge gave 8 wins and 10 losses. Our stop rule for that result is "remove the skill", and its future is open. The skill lost every pair on a long task with branches, and won most pairs on a technical guide to rewrite.
  - The runs do not prove these effects. They have one or two simulated stories for each skill, one writer model, a judge from the same model family, and little or no human check.
- **Passing the checker does not mean the writing is better.** In `v3`, `v4`, `v5` and `v7`, every output with a skill passed the checker, and many still lost. In `v8`, 35 of 36 passed.
- **Few automated tests.** No test calls a model, so the tests do not cover the writing itself. They cover:
  - the eval scripts and cases
  - the `TBD-n` statistics in `evals/score.py`
  - the document-type set
  - the checker default type
  - the checker's skipped tables and report-label checks
  - the Units tables
  - the shipped samples in `examples/`
  - the report marker in `evals/score.py` (`strip_trailing_report`)
  - the time and date token count
  - the `PLAIN-WRITING.md` search from a subfolder
  - no length range in any profile, and no length or section warning on a long `tech-blog` text
  - the `doc-types/` file for every type
  - the parity of the generated sub-skills with `shared/` (`python3 -m unittest discover -s tests` and `python3 scripts/sync_shared.py --check`)

  `AGENTS.md` lists the manual checks for the rest.
- **Out-of-scope types.** `prose`, `poetry`, and `screen-design` are out of scope for now.

## Contributing

Read `AGENTS.md` first. It keeps the three language folders parallel and says which file owns which fact.

## License

GNU GPL v3. See `LICENSE`.
