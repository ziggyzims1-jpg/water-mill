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

<!-- BEGIN CODEX-ONLY -->
## For Codex

**Status.** The crew in this repository (four agent roles, millstone, bolter,
sluice and tailrace, that take a bead from code to merge) is written for
Claude Code. One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. Treat every instruction as
unproven until `docs/CODEX.md` says otherwise.

**Before you work a bead, read `docs/CODEX.md`.** It says what replaces each
Claude Code feature, which git commands you must never run, and what to write
down.

**Where the conventions live.** Codex reads this file and not `CLAUDE.md`, which
carries the same rules; the `CLAUDE.md` of a folder that has one holds that
folder's rules, so open it as a file. The role instructions are
`.claude/agents/<role>.md`; the skills are `.claude/skills/<name>/SKILL.md`, and
the same files are also at `.agents/skills/<name>/SKILL.md`, the folder Codex's
own answer names for a repository's skills; nobody here has checked that in
Codex's pages or seen Codex pick them up (`docs/CODEX.md`, row T11).

**Beads files.** This starter ships no `.codex/` folder and no
`.agents/skills/beads/` (bd's own skill). In a project of your own, plain
`bd init` writes them; in this factory use `bd init --prefix water-mill --skip-hooks --skip-agents`,
which writes neither, and run `bd setup codex` to write them (see
`docs/CODEX.md`, section 2.1). Until one of those has run, the skill file the
`bd` text below names is not there. Plain `bd init` also rewrites the `bd` blocks
below with its own text.
<!-- END CODEX-ONLY -->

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

<!-- BEGIN BEADS INTEGRATION v:1 profile:minimal hash:970c3bf2 -->
## Beads Issue Tracker

This project uses **bd (beads)** for issue tracking. Run `bd prime` to see full workflow context and commands.

### Quick Reference

```bash
bd ready              # Find available work
bd show <id>          # View issue details
bd update <id> --claim  # Claim work
bd close <id>         # Complete work
```

### Rules

- Use `bd` for ALL task tracking — do NOT use TodoWrite, TaskCreate, or markdown TODO lists
- Run `bd prime` for detailed command reference and session close protocol
- Use `bd remember` for persistent knowledge — do NOT use MEMORY.md files

**Architecture in one line:** issues live in a local Dolt DB; sync uses `refs/dolt/data` on your git remote; `.beads/issues.jsonl` is a passive export. See https://github.com/gastownhall/beads/blob/main/docs/SYNC_CONCEPTS.md for details and anti-patterns.

## Agent Context Profiles

The managed Beads block is task-tracking guidance, not permission to override repository, user, or orchestrator instructions.

- **Conservative (default)**: Use `bd` for task tracking. Do not run git commits, git pushes, or Dolt remote sync unless explicitly asked. At handoff, report changed files, validation, and suggested next commands.
- **Minimal**: Keep tool instruction files as pointers to `bd prime`; use the same conservative git policy unless active instructions say otherwise.
- **Team-maintainer**: Only when the repository explicitly opts in, agents may close beads, run quality gates, commit, and push as part of session close. A current "do not commit" or "do not push" instruction still wins.

## Session Completion

This protocol applies when ending a Beads implementation workflow. It is subordinate to explicit user, repository, and orchestrator instructions.

1. **File issues for remaining work** - Create beads for anything that needs follow-up
2. **Run quality gates** (if code changed) - Tests, linters, builds
3. **Update issue status** - Close finished work, update in-progress items
4. **Handle git/sync by active profile**:
   ```bash
   # Conservative/minimal/default: report status and proposed commands; wait for approval.
   git status

   # Team-maintainer opt-in only, unless current instructions forbid it:
   git pull --rebase
   bd dolt push
   git push
   git status
   ```
5. **Hand off** - Summarize changes, validation, issue status, and any blocked sync/commit/push step

**Critical rules:**
- Explicit user or orchestrator instructions override this Beads block.
- Do not commit or push without clear authority from the active profile or the current user request.
- If a required sync or push is blocked, stop and report the exact command and error.
<!-- END BEADS INTEGRATION -->

<!-- BEGIN BEADS CODEX SETUP: generated by bd setup codex -->
## Beads Issue Tracker

Use Beads (`bd`) for durable task tracking in repositories that include it. Use the `beads` skill at `.agents/skills/beads/SKILL.md` (project install) or `~/.agents/skills/beads/SKILL.md` (global install) for Beads workflow guidance, then use the `bd` CLI for issue operations.

### Quick Reference

```bash
bd ready                # Find available work
bd show <id>            # View issue details
bd update <id> --claim  # Claim work
bd close <id>           # Complete work
bd prime                # Refresh Beads context
```

### Rules

- Use `bd` for all task tracking; do not create markdown TODO lists.
- Run `bd prime` when Beads context is missing or stale. Codex 0.129.0+ can load Beads context automatically through native hooks; use `/hooks` to inspect or toggle them.
- Keep persistent project memory in Beads via `bd remember`; do not create ad hoc memory files.

**Architecture in one line:** issues live in a local Dolt DB; sync uses `refs/dolt/data` on your git remote; `.beads/issues.jsonl` is a passive export. See https://github.com/gastownhall/beads/blob/main/docs/SYNC_CONCEPTS.md for details and anti-patterns.
<!-- END BEADS CODEX SETUP -->
