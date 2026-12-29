# bigboss

Coordinator (PM) mode skill for coding agents. It manages leads, workers and QA testers across a large multi-phase programming project, and never writes production code itself.

## Install

```bash
npx skills add syblock/bigboss-skill -g
```

## Update

```bash
npx skills update -g
```

## Use

| Agent | Command |
|---|---|
| Claude Code, Antigravity, ZCode | `/bigboss <goal or spec path> [leads=<model> workers=<model> qa=<model>]` |
| Codex | `$bigboss` |
| OpenCode | `@bigboss` |

The skill runs only when you call it. ZCode is the exception: it always loads the description.

## Optional dependencies

The skill refers to these, and they are not installed with it:

- `grilling` or `superpowers:brainstorming` for the planning shift
- [superpowers](https://github.com/obra/superpowers) skills for leads and workers

## Develop

Edit files in `skills/bigboss/` in this repo, then commit and push. Do not edit the installed copy: an update can overwrite it.
