# Water Mill (starter)

A copy of Water Mill for running your own projects: an orchestrator that runs
agent work on them. It takes a bead (one unit of work, kept in the `bd` issue
tracker), hands it to an agent, checks the result itself, and writes down what
happened. It starts with no projects registered, no nights run, and a context
graph that holds only lessons inherited from the factory it was built from
(`knowledge/README.md`). Read [docs/START-HERE.md](docs/START-HERE.md) first: it
is written for someone who has never seen this repository, and for a reader who
uses Claude Code or Codex. `STARTER.md` says which commit of Water Mill this
copy was built from.

**Read [docs/SAFETY.md](docs/SAFETY.md) before changing anything in
`engine.py`, `preflight.py`, `gitwork.py` or `caps.py`.** Those four files are
the safety model.

## Working here

On a Mac, macOS's own make (3.81) is refused: type `gmake` wherever this file says
`make` (`brew install make`; `docs/START-HERE.md`, "What you need", has the whole
explanation).

```bash
make install     # .venv + dependencies
make verify      # THE MERGE GATE: guard, ruff, the full suite
make test-fast   # everything except the tests that drive real subprocesses
make doctor      # preflight every registered project
# with only Codex installed (no claude command; it looks for the command, it runs nothing):
make doctor AGENT=codex
```

This copy must be a git repository, because some of its tests need git. A copy
made with "Use this template" or by duplicating (`docs/START-HERE.md`, 3.1) is
one. A plain download is not: `scripts/init.sh` makes it one (committing only if
git has your name and email), or run `git init -b main`, `git add -A` and make a
first commit.

Handoffs for the crew live in `HANDOFF-mill/` here, not `brain/handoffs/mill/`;
the crew files read the location from `CLAUDE.md` or `AGENTS.md`, which agree.

## Always

Run `make verify` before you keep a change; it must be green. Never run
`git stash`, `git reset --hard`, `git clean -f`, `git branch -D`,
`git checkout .`, `git restore .` or a force push. Do not edit files a project's
fence lists (the paths its contract says an agent must not change; the diff is
checked against it). If a command is refused, stop and report it; do not try
another way around.

## Running a bead through the crew

To run a bead through the crew, say `run bead <id> through the mill`. The `mill`
skill (`.claude/skills/mill/SKILL.md`; the same file is at
`.agents/skills/mill/SKILL.md`) holds the order and the rules: one agent at a
time, stopped before the merge unless the request says to merge it. Nothing else
needs typing.

**Findings.** Findings go into the session's findings worktree (`$FW`), never into the code branch, and a code pull request never changes `knowledge/findings.jsonl`; the session ends with one findings pull request, appended lines only, that its orchestrator opens, checks green, reports with the full list and leaves open: only a person merges it, no agent ever does. The `mill` skill, "Findings", is where it is carried out; `watermill findings-pr` prints the pull request's description from the diff.

## Auto-mill follow-ups

The crew is millstone, then bolter (standards review, report-only), then sluice
(spec review, the only reviewer that pushes), then tailrace. Sluice files a bead
for a clearly-defined smell (file, smell, concrete fix) labelled `auto-mill`,
P3, in the same repo; the orchestrator that landed the parent runs it through
the full crew right after. **Depth 1** (a smell found while working an
`auto-mill` bead is filed normally and never auto-run), **at most 2 per parent**,
**never auto-run anything touching the fence, security code, schema or CI**. The
workshop copy of this rule is `canon/workshop/CLAUDE.md`.

## Beads

Use `bd` for task tracking, not markdown lists. `bd prime` prints the commands.
Do not commit or push unless your instructions say to.

<!-- BEGIN CLAUDE-ONLY -->
## For Claude Code

This file is `CLAUDE.md`, the one Claude Code reads. `AGENTS.md` carries the same
rules for Codex, and a test keeps the two from drifting apart. The role
instructions are `.claude/agents/<role>.md` and the skills are
`.claude/skills/<name>/SKILL.md`. A hook, `.claude/hooks/block-dangerous-git.py`,
refuses the git commands under "Always" before they run.
<!-- END CLAUDE-ONLY -->
