# Install

Run this command in a terminal. It needs Node.js (for `npx`).

```bash
npx skills add tranthethang/agent-plain-writing -g
```

- `tranthethang/agent-plain-writing` is the GitHub repository that holds the skill.
- `-g` installs the skill globally (for your user), not into one project. Drop `-g` to install into the current project.

The command installs all four `agent-plain-writing-<type>` skills together (`agent-plain-writing-common` acts as the fallback for unclear requests). Then ask your agent to use the matching skill. See [02-usage](02-usage.en.md).

## Upgrade

```bash
npx skills update -g
```

An update does not delete removed skills. A copy from before `2.0.0` still holds the `api-design` skill. Remove it:

```bash
npx skills remove agent-plain-writing-api-design -g
```

A copy from before `1.0.0` also holds the router skill `agent-plain-writing`. Remove it:

```bash
npx skills remove agent-plain-writing -g
```

Drop `-g` for a project install. If you installed by hand, delete the old folders and copy the four folders again. [CHANGELOG.md](../CHANGELOG.md) lists the changes.

## Install by hand

If you do not use `npx`, copy every folder `skills/agent-plain-writing-*/` into the skills folder of your agent. Copy all four. Keep each folder name equal to the `name` in its `SKILL.md`.

| Tool | Where |
|---|---|
| Claude Code | `.claude/skills/` (project) or `~/.claude/skills/` (personal) |
| Other tools that read `SKILL.md` | See the tool's documentation |

## Notes

- Python 3.9 or later is needed only to run the checker ([03-checker](03-checker.en.md)). The skill has no other dependency.

Next: [02-usage](02-usage.en.md).
