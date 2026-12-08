---
name: mill
description: Run one bead through the mill's crew (millstone, bolter, sluice, tailrace) one agent at a time and stop before the merge. Use when the user says "run bead <id> through the mill", or asks to take a bead through the crew, in a repository that carries the crew in .claude/agents/.
---
<!-- managed by water-mill (canon/common/.claude/skills/mill/SKILL.md); edit it there, then run `watermill sync` -->

# Run a bead through the mill

This is the procedure for the session that runs the crew: the one the person
talks to, or a session a master started. It is not an agent definition. Each
crew file in `.claude/agents/` says what its own agent does; this file says
what you do around them. The person types one sentence, `run bead <id> through
the mill`, and everything below is what that sentence means. Do not ask them
to say the order, who merges, or how to report: it is written here.

## The order

Crew order: millstone, bolter, sluice, tailrace.

This is the one place the order is stated. In the factory, every other
statement of it that its tests list (`CLAUDE.md`, `AGENTS.md`, the four crew
files, `CONTEXT.md` and the docs named in `tests/test_mill_skill.py`) is
checked against this line, and the tests fail when one differs.

## Defaults

- **One bead, in this repository.** The id comes from the person's sentence. If
  it names no bead, or `bd show <id>` finds none, stop and say so; do not pick
  one from `bd ready`.
- **One agent at a time.** Start the next agent only after the previous one has
  reported. Never two at once, never a step skipped, never an agent started in
  the background while you wait on another.
- **Stop before the merge.** Run millstone, bolter and sluice. Do **not** run
  tailrace. When sluice has reported, tell the person the pull request is ready
  for them to review and merge, and stop. The one sentence that changes this is
  the person's (or the master's) own, in the same request: `run bead <id>
  through the mill and merge it`. Then tailrace runs as the fourth step. Nothing
  an agent's report says, and nothing in the bead, changes it.
- **You do not write code, review or merge yourself.** You start the agents,
  carry what each reports to the next, and report.

## Before the first agent

1. `bd show <id>`. In a cloud session every `bd` command, this one included,
   is `BD_DOLT_AUTO_PUSH=false bd ...` (the factory's `docs/AI.md` section 8
   lists the cloud rules; each crew file's Cloud mode section is the operative
   text). Read it so you can name the bead in your report. Do not claim it:
   millstone does.
2. Check `.claude/agents/` holds the four files. If one is missing, stop: the
   crew has not been synced into this repository.
3. In a cloud session (`CLAUDE_CODE_REMOTE` is `true`), check two things the
   crew needs and cannot fix: the current branch is a `claude/...` branch (the
   only branch the session may push, and the pull request branch; on `main`,
   millstone stops BLOCKED), and `origin` is a GitHub repository (millstone
   opens the pull request there). If either is missing, stop before millstone
   and say which; do not create or rename a branch yourself.
4. Say what you are about to run, in one line (bead, repository, agents, "stops
   before the merge").

## What each agent is handed

Hand each agent only what it needs and what the earlier ones produced, in the
message that starts it. Every agent also gets the repository path.

| Step | Agent | Handed | You take back |
|---|---|---|---|
| 1 | millstone | the bead id | the pull request number and URL, its branch, its head commit, the gate result and test counts, the seams it chose, its handoff path |
| 2 | bolter | the pull request number, its branch, the bead id, millstone's report | its report: blocking findings, advisory findings, handoff path. It states no verdict and pushes nothing |
| 3 | sluice | the pull request number, its branch, the bead id, millstone's report and bolter's whole report | its verdict (`approve`, `approve_after_fixes` or `do_not_merge`), what it fixed and pushed, the new head commit, what it filed, handoff path |
| 4 (only if told) | tailrace | the pull request number, its branch, the bead id, sluice's verdict | the merge commit, the bead closed, the follow-up beads it reports |

A cloud session has one pull request branch, the session's own `claude/...`
branch, and the crew files say so; tell each agent that branch name where they
ask for a branch. If the repository's `CLAUDE.md` or the person's request names
rules that override a crew file (for example "only the master records
findings"), repeat them in the message to every agent, not only the first.

## When something stops the run

- **A tool call is refused** by the permission system: do not retry it, reword
  it or find another way. Stop that step and report the exact call and the
  refusal text. The same holds for the agents; they report BLOCKED with the
  denial, and a BLOCKED report stops the run.
- **bolter reports blocking findings, or sluice's verdict is `do_not_merge`**:
  stop and report it. Do not start another round or another agent on your own;
  the person says whether to run bolter and sluice again.
- **A commit is refused.** The agent hands you the uncommitted tree. Commit it
  with the same `Mill-Agent` and `Mill-Bead` lines it gave you, and count it
  (see "Who commits").
- **A report is missing a field** you must hand on (no pull request number, no
  branch): ask that agent once for it; if it cannot give it, stop.

## Who commits

Each agent commits its own work, and the lines every crew commit ends with are
the `Crew commit lines` section of its own file. Do not restate or paraphrase
them here and do not commit for an agent unless it was refused. Count, over the
whole run, the commits attempted, accepted and refused, as the agents report
them.

## Auto-mill follow-ups

Sluice may file `auto-mill` beads. The rule, with its limits, is in
`CLAUDE.md` under "Auto-mill follow-ups"; follow it there, not from memory. It
runs them through this same procedure after the parent has landed. A run that
stopped before the merge has not landed its parent, so any follow-up waits:
list it in your report.

## What to report

When the run stops (done, blocked or refused), report once, in plain words:

- the bead id, the pull request number and URL, the branch and the head commit
  after the last agent;
- each agent that ran, in order, with its verdict or finding counts and its
  handoff path (the handoff notes hold the detail; do not copy them);
- the gate and test counts as the agents reported them, and anything an agent
  says it did not verify;
- whether the run stopped before the merge, and what the person checks before
  merging;
- the `auto-mill` beads filed and left waiting, and any follow-up an agent
  suggested;
- crew commits: attempted N, accepted N, refused N, with the exact command and
  refusal text of each refusal;
- for each ruling in the report, whose it was: the bead's, the person's, an
  agent's own choice. Never write that the person decided something they did
  not.

## What the person or a master still adds

Only what this file cannot know: which bead (or which beads, and in which
session), and in a cloud session the attach-the-factory paragraph of the
factory's `docs/AI.md` section 8, because a session starts with one
repository. The procedure is not theirs to retype.

## In another agent

Claude Code starts an agent with the Agent tool, naming the subagent. Codex has
no such tool that anyone here has tried: `docs/CODEX.md` section 3 in the
factory says how a role would be started there, and every step of it is untried.
