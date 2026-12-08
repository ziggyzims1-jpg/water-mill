# The workshop

The workshop is one plain folder on your computer that holds the factory and
your projects side by side, with one shared `.claude/` folder in it:

```text
my-workshop/
  .claude/          shared by every session you open under this folder
  CLAUDE.md         this page
  water-mill/       the factory (this starter, or your copy of it)
  my-project/       a project the factory drives
  my-other-project/
```

The factory and each project sit next to each other. Several of the factory's
commands find a project through its sibling folder (`../my-project`), so keep
that layout. The crew (four agents, `millstone`, then `bolter`, then `sluice`,
then `tailrace`) lives in each project's `.claude/agents/`. Canon (the one
master copy of the files projects share) renders it there when you run
`watermill sync`.

You do not need a workshop to use the factory. It is one way to run it, and it
works on your own computer only: a Claude Code cloud session cannot reach this
folder, so `watermill sync workshop` skips itself there. To use one, make the
folder, make a `.claude/` folder inside it, point `WATERMILL_WORKSHOP` at it and
run `watermill sync workshop`. That writes this page into it.

This page is a `CLAUDE.md`, the file Claude Code reads. Codex loads `AGENTS.md`
from the repository root down to the current folder (read in Codex's source), so
a file in the folder above your repositories is probably not read by it. A
workshop for Codex is not designed, and nobody has run Codex in one: to be tried
(`docs/CODEX.md`, section 6, point 1).

## Beads live in git, so push them

A bead is one task in a project's queue. Beads are only useful if you can reach
them from any machine. Every repository with a `.beads/` folder tracks
`issues.jsonl` in git. The rule: any session or agent that creates, updates,
closes or defers a bead commits and pushes `.beads/issues.jsonl` (a
`chore(beads): ...` commit is fine) before it stops. A bead change that was
never pushed is invisible to every other machine and every other session.

## Every agent writes a handoff note before it stops

No agent ends its turn without a handoff note. That includes the session that
runs the crew, each of the four crew agents and any helper you start for one
job. A compaction summary is a mechanical squeeze of a transcript. A handoff
note is written by the agent that still holds the context and knows which of the
last forty tool calls mattered.

- **Session-level work in a repository:** one file in that repository, replaced
  each time, saying where things stand.
- **The crew, per bead:** one file per bead, named by the bead id with its
  project prefix removed and lower-cased, in the folder that the repository's own
  `CLAUDE.md` (or `AGENTS.md`, for Codex) names (`brain/handoffs/mill/` when it
  names none). Each agent
  appends its own dated section: `## Millstone`, `## Bolter`, `## Sluice`,
  `## Tailrace`. The lander marks the file `**LANDED**` when the change merges.
- **A helper working a branch:** end the final report with a `## Handoff`
  section in the same shape: where things stand, what was tried and did not
  work, do this first, open questions.

The rule for all of them: say what failed, name files and functions, paste no
diffs, keep it to one page. Write it even when blocked, and most of all then.

## Auto-mill: small smells that the reviewer files run through the crew next

Sluice files a bead for a clearly-defined smell (it names the file, the smell
and a concrete fix) labelled `auto-mill`, priority P3, in the same repo. The
orchestrator that lands the parent bead runs each `auto-mill` bead through the
full crew (millstone, bolter, sluice, tailrace) right after, without asking.
The limits are the rule, not a suggestion:

- **Depth 1.** A smell found while working an `auto-mill` bead is filed as an
  ordinary bead, never labelled `auto-mill`, never auto-run.
- **At most 2 per parent bead.**
- **Never auto-run anything touching the fence, security code, the schema or
  CI.** The fence is the list of files a task may not change. Those are filed as
  ordinary beads for you to decide.
- P3, same repo as the parent, nothing cross-repo.

This page is the master copy of the rule for a workshop. The same rule is
repeated in the factory's `CLAUDE.md`, in `sluice.md` and `tailrace.md`, and in
`docs/AI.md`. Change all of them together. A test in the factory,
`tests/test_bolter.py`, fails when this page, the factory's `CLAUDE.md`,
`sluice.md` or `tailrace.md` loses a limit. It does not read `docs/AI.md`.

## Where the AI setup is described

`water-mill/docs/AI.md` describes every AI adaptation in the factory: the
harnesses and hooks, the crew, the rules and where each lives, the skills, cloud
constraints, `watermill sync` and the trial harness. `water-mill/docs/START-HERE.md`
is the guide for a first-time reader.
