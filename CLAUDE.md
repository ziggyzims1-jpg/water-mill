# Water Mill

A multi-project orchestrator for supervised and unattended agent work. It
claims a task from a project's queue, hands it to an agent, independently
verifies what reached the repository, and writes down what happened.

**Read [docs/SAFETY.md](docs/SAFETY.md) before changing anything in
`engine.py`, `preflight.py`, `gitwork.py` or `caps.py`.** Those four files are
the safety model, and most of what looks like an odd choice in them is a bug
somebody already had.

## Working here

On a Mac, macOS's own make (3.81) is refused: type `gmake` wherever this file says
`make` (`brew install make`). A starter's `docs/START-HERE.md`, "What you need",
has the whole explanation.

```bash
make install     # .venv + dependencies
make verify      # THE MERGE GATE: guard, ruff, the full suite
make test-fast   # everything except the tests that drive real subprocesses
make doctor      # preflight every registered project
# with only Codex installed (no claude command; it looks for the command, it runs nothing):
make doctor AGENT=codex
```

`make guard` (the gate's first step) also runs `scripts/check_session_hook.py`: a second SessionStart
hook in `.claude/settings.json` (what plain `bd init` adds) stops the gate with one sentence naming
`bd init --prefix water-mill --skip-hooks --skip-agents` and a block that undoes it (`set -eu`; it acts
only when the latest commit is bd's own, and removes `core.hooksPath` only when it is bd's). START-HERE
gives the same block. The five hook-shape tests in `tests/test_session_start_hook.py` stay strict.
Tests: `tests/test_check_session_hook.py` (the guide's block run with plain bash, each guard planted).

In a Claude Code cloud session, run `scripts/cloud-setup.sh` first (it is a
no-op outside one unless given `--force`): it installs `bd` (pinned 1.3.4, with
`env -u CI npm install -g --allow-scripts=@beads/bd "@beads/bd@<pin>"`, the
workflow's command; a failed install or a bd that does not run is logged and
printed as a `session setup: bd NOT INSTALLED (<cause>)` line that
`session-start.sh` carries into the session, the script still exits 0 and skips
only the beads databases; a
`bd` already on PATH is used as is), forces `BD_DOLT_AUTO_PUSH=false` and
`BD_DISABLE_METRICS=1` (bd's usage-metrics switch) into `CLAUDE_ENV_FILE`
(`make-example.sh` and `session-start.sh` set the switch for their own `bd`
only), builds the beads database of water-mill and every sibling
checkout with a `.beads/` from its tracked `issues.jsonl` alone (no Dolt remote,
no tracked file or commit changed, prefix derived from the repo's issue ids),
re-imports the jsonl every time, and runs `make install`. Run as a copy outside
a checkout it finds the factory under `CLOUD_SETUP_ROOT` by its files
(`scripts/cloud-setup.sh` and `bin/watermill`), a folder named `water-mill`
first, so the folder's name is not what it depends on. A fresh clone has
none of those, so `bd prime` and the crew agents fail without it. The
SessionStart hook in `.claude/settings.json` runs `scripts/session-start.sh`,
which runs it ahead of `bd prime`, in one command, because hooks for one event
may run in parallel. The hook only fires
when the session's cwd is inside a repo carrying it: a routine's orchestrator
starts in `/home/user`, so it must run the script by hand first. Its last step
prints `watermill drift` to stderr (never stdout, never fatal). Tests:
`tests/test_cloud_setup.py` (real `bd`, temp clones), `tests/test_canon_drift.py`.

`scripts/session-start.sh` is that hook command (water-mill-qdh). Claude never
sees the stderr of a hook that exits 0, so the drift report on stderr reached
nobody; stdout is context only when it is one JSON object. The wrapper runs the
setup once, keeps its `canon drift:` and `session setup:` lines, runs
`bd prime --hook-json` and prints bd prime's object with those lines appended to
`additionalContext`, plus a `systemMessage` (the owner's warning, headed "At
session start:") only when a project DIFFERS, the report did NOT RUN or bd was
NOT INSTALLED. It exits 0 always, prints nothing else on stdout, bounds each
step (`SESSION_START_SETUP_TIMEOUT` 420 s, `SESSION_START_PRIME_TIMEOUT` 60 s,
`SESSION_START_MERGE_TIMEOUT` 10 s), and on a merge failure prints bd prime's
output unchanged. A setup stopped by its bound, one that exits non-zero before
any `canon drift:` line, a setup file that is not there and arguments it does
not understand each add a `canon drift: NOT RUN` line, never silence. Its merge is
`scripts/session_start_merge.py` (standard library only). Tests:
`tests/test_session_start_hook.py` (stand-in `bd`, so nothing is skipped in CI).

`watermill sync` gives a project the SessionStart hook above only when its
`projects.yaml` entry says `session_start_hook: true` (off by default; the
entry is `canon/settings.session-start.json`, its command finds the factory
beside the project by its files and runs `scripts/session-start.sh`). A project
that did not opt in gets what it got before; one with a SessionStart hook of its
own is left alone, and the dry run says so. Tests: `tests/test_sync_session_start.py`.

`scripts/sync-factory.sh` fast-forwards this checkout (`pull --ff-only`, only on
a clean `main`, bounded by a timeout) so the context graph and the crew
definitions other repos read through their sibling `../water-mill` are never
days behind. It always exits 0 and prints nothing to stdout, so a SessionStart
hook can run it ahead of `bd prime --hook-json`. It also prints `review --lag`
and `watermill drift` to stderr.

`scripts/take_release.py [--apply] <copy>` takes a later release of the starter into
a copy (water-mill-2cl). Run from the new release's folder; standard library only; it
needs no shared git history (three-way per file against the release lists the build
writes as `releases/<commit>.sha256`), never commits or pushes, never writes the paths a
copy owns, and only appends inherited findings to the copy's `knowledge/findings.jsonl`.
With no list for the copy's release it compares two ways and overwrites nothing. Tests:
`tests/instance/test_take_release.py` (two starters from two commits, three kinds of copy;
a copy's full `make verify` is not among them), `tests/test_take_release_rules.py` (ships).
`watermill starter build` writes the list; `starter/files/releases/` holds the lists of
releases already sent, which `starter/released-commits.txt` names and `watermill starter
release-list <commit>` writes; the build refuses while one is missing. The release maker's
steps, the copy's full gate among them, are `docs/RELEASING.md` (not shipped; its blocks run
in `tests/instance/test_releasing_doc.py` with a `make` stand-in).

`scripts/make-example.sh <dir>` writes a practice project as its own git repo
(a small till whose rule is that money is whole cents, `make verify` as the gate
and the only CI step, a fence, three ready beads: one plain, one whose obvious
fix fails the gate, one whose obvious fix crosses the fence). Self-contained, so
it ships alone in the starter; refuses a non-empty `<dir>` with exit 3; skips
only the beads database without `bd`. Tests: `tests/test_make_example.py`.

`scripts/init.sh [--example|--no-example] [--agent claude|codex]
[--codex-setup]` is the first
run a newcomer makes in a fresh starter (not `watermill init`, which writes a
contract into a project). It checks git, Python 3.11+, GNU Make 3.82+ (`gmake`
first, and it prints `gmake` where a person must type it) and `bd` against the
pin in `scripts/cloud-setup.sh` (read, never copied), and exits 3 with nothing
changed when one is missing; makes a plain download a git repository (staged,
committed only when git has a name and email); runs `make install` (skipped when
`.venv` is complete) and `make verify`, exit 1 with the gate's output when red;
with the example, runs `make-example.sh`, `watermill add example ../example
--no-sync`, `watermill sync example --local` (one local commit in the example,
nothing pushed), `watermill validate example`, exit 1 unless it is green, and
`watermill doctor example --gate --agent <agent>`. A second run changes nothing
but `runs/example/doctor/gate/baseline.log` (gitignored, rewritten by
`doctor --gate`). It never runs plain `bd init` in the factory and never
touches GitHub. Outside the folder it writes the example and,
in HOME, pip's cache and bd's `~/.dolt/config_global.json`; it exports
`BD_DISABLE_METRICS=1`, because bd otherwise posts usage metrics and records
that in `~/.config/bd`. `gh` is looked for and never run (even `gh auth token`
wrote `~/.local/state/gh/device-id` into an empty HOME on a CI runner), so its
login is not checked and the script says so. `--example` without `claude` on
PATH is a refusal (exit 3, nothing changed): `doctor`'s tooling check looks for
the agent `watermill run` starts, `claude` by default; at a keyboard the example
is then not offered. Tests run under a first-run PATH: `tests/runner_path.py`
(bd, claude and codex hidden from every child; the command line also hides gmake
and puts first a `python3` run with `-S`, so without PyYAML, as CI's python3
is). `validate example` also checks water-mill's own synced files, so drift
there stops the run too. `--agent codex` only prints the Codex steps
`docs/CODEX.md` describes with their evidence labels. `--codex-setup`
(water-mill-gwx, the owner's decision) is the one flag that performs them, off
by default, after the gate: `bd init --prefix water-mill --skip-hooks
--skip-agents` then `bd setup codex`, only inside the `codex_setup` function
(the static test lets no other code name them); a `.beads/` folder already
there means `bd init` is not run over it, a `.beads` that is not a folder is
exit 3. bd stages its files and commits them itself when git has an identity;
the script commits nothing; a second run changes nothing; nothing says Codex
loads the files. Written for bash 3.2.
Tests: `tests/test_init_script_static.py` (ships),
`tests/instance/test_init_script.py` (builds a starter; one real `make install`
and `make verify` of it; elsewhere the repo's `.venv`, linked, and a
`make`/`gmake` shim).

`watermill drift` is the quiet canon-drift report: local, read-only, exit 0.
One line per project whose synced files differ from canon, naming the
`watermill sync <name>` that fixes it, then one summary line (`checked N`, how
many differ, which registered projects have no checkout here). `validate` prints
`<name>: NOT CHECKED against canon (no checkout at <path>)` for those too, and
its exit code is unchanged. A warning at session start, never a CI gate. A
report that failed, hung or never ran prints `canon drift: NOT RUN ...` in both
scripts instead of nothing. Both scripts launch `bin/watermill` with `.venv/bin`
first on PATH, because its `#!/usr/bin/env python3` would otherwise take a
system python3 that need not have PyYAML (CI's has none).

CI installs the pinned bd before the gate (version read from `BD_VERSION` in
`scripts/cloud-setup.sh`; a setup step, the gate is still `make verify`), and
`tests/ci_skips_fail.py` turns any skip into a failure when `CI` is set, so the
25 tests that need a real bd (skipped on every CI run until 2026-12-09) run there.

`make verify` is the gate and the only check CI runs, so a check that passes
locally cannot fail in CI for a reason spelled out in a YAML file. The steps
before it (`make install`, installing the pinned bd) are setup: they can fail
CI, never make it green, and they exist so the gate runs every test.

## Layout

| Path | Purpose |
|---|---|
| `watermill/contract.py` | The coupling surface. Read first |
| `watermill/registry.py` | Which repositories the factory drives |
| `watermill/sync.py` | `canon/` and its distribution: `sync` (a PR per repo, settings merge, workshop direct) and the drift check `validate` runs, plus `unmentioned_in_ai_doc`, the `docs/AI.md` mention check `validate` prints as a WARNING. Edit `canon/`, never a synced copy |
| `mods/mill-board/` | A Claude Code mod for the orchestrating session: panes for child sessions, subagents, active and follow-up beads, and the owner's open questions, plus usage above the prompt. Installed from this repo's `.claude-plugin/marketplace.json`; draws in a local session only, never in a cloud one (its README) |
| `canon/` | The one master of every file projects share (today the four crew agents, the git guardrail hook and 12 skills, `mill` among them); layout in `canon/README.md` |
| `watermill/starter.py` | `watermill starter build <dir>`: the clean starter copy of this factory for somebody else's projects, from `starter/`. Refuses (exit 3, nothing written) a non-empty `<dir>` and a manifest line that matches nothing; same input, same bytes |
| `starter/` | What the starter ships: `manifest.txt`, an allow-list of tracked files (a new file is not shipped until listed), and `files/`, the overlay that replaces the owner's data (empty registry), and `inherited-findings.txt`, the tracked list of findings that ship as the starter's graph (`watermill/inherited.py`; strict, the build refuses an id that does not qualify). Never shipped itself; nor is `tests/instance/`, the tests that assert on this repository's own data |
| `watermill/leakcheck.py` | The scanner behind the starter's leak check (personal details, owner data, project names; `tests/instance/test_leakcheck.py` builds the starter and runs it in `make verify`). Counts and allowances live in `starter/name-baseline.txt`, `starter/allowed-tokens.txt`, `starter/private-words.txt` |
| `watermill/preflight.py` | Everything that must hold before a run starts |
| `watermill/engine.py` | The run loop |
| `watermill/caps.py` | Six caps and their counting rules |
| `watermill/meter.py` | Cost and verdict from the agent's own output |
| `watermill/agent.py` | The prompt (pure) |
| `watermill/queue.py` | Queue adapter |
| `watermill/gitwork.py` | Git, and a guarded discard |
| `watermill/report.py` | The morning report (pure) |
| `watermill/ledger.py` | Append-only cross-project history, one line per run |
| `watermill/tasklog.py` | The same, one line per **task**, plus the root-cause taxonomy |
| `watermill/knowledge.py` | Findings: what was learned, when it was observed, and what superseded it |
| `watermill/findingspr.py` | The findings pull request's description, printed from the branch's diff (`watermill findings-pr`); a reader that refuses an edited or removed line |
| `watermill/recall.py` | The context graph over all three logs, and the one budgeted way to query it |
| `watermill/mcp.py` | The graph as a tool the agent calls mid-task. The only seam that runs *during* a task |
| `watermill/review.py` | The monthly sweep, and the check that notices the sweep stopped happening or a landed bead went unrecorded |
| `watermill/landed.py` | Beads the mill landed, read from `**LANDED**` handoffs in the factory's own `HANDOFF-mill/` and in registered checkouts. A reader |
| `watermill/agentlog.py` | `runs/agents.jsonl`: one line per unit of agent work, any agent kind. The schema is its docstring |
| `watermill/crewlog.py` | Mill crew history recovered from handoffs and bead JSONL, for `watermill agents sweep`. A reader |
| `watermill/recorded.py` | An agent's own sign-off facts (`agents record`), one tracked line per run in `knowledge/agent-runs/`; the one record that survives a cloud container |
| `watermill/trial.py` | The crew-vs-default-Claude trial: ledger, balanced randomisation, briefs, collect, blind scoring, status. Protocol and pre-registered analysis: `docs/TRIAL.md`. A reader of sessions and PRs, never part of a run |
| `watermill/usage.py` | What agents asked the graph and what it could not answer. Never readable by an agent |
| `watermill/land.py` | The pull request: create, verify, merge. Never part of a run |
| `watermill/shipper.py` | Ships both to Loki. A reader, never part of a run |
| `watermill/publish.py` | Assembles a status snapshot of every project and PUTs it to Zimmy. A reader, never part of a run; unknown is omitted, never zeroed |
| `projects/` | Where a vendored contract goes for a project that cannot take a file yet; none is in use (every registered project carries its own `watermill.yaml`), so it holds a README only |
| `docs/calibration/` | One findings record per project. The method is `docs/CALIBRATION.md` |
| `docs/RELEASING.md` | The release maker's steps for a starter release: build, its gate, take it into a copy of the release out now and run that copy's full gate, record it. Not shipped |
| `docs/TRIAL.md` | The trial protocol and its analysis plan, written before data. Amend only by dated amendment |
| `docs/CODEX.md` | Running a bead in Codex. One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. Every Codex statement tagged with its source, ending in a first-run checklist. Ships in the starter |
| `docs/OBSERVABILITY.md` | Shipping to Loki, and the LogQL worth pinning |
| `docs/KNOWLEDGE.md` | The context graph: why it is queried and never loaded, and the monthly sweep |
| `docs/AI.md` | Every AI adaptation in the mill, for the owner and a collaborator: harnesses, the crew, rules and where they live, skills, cloud constraints, the sync model, the trial harness, adding a project. `watermill validate` warns if a synced agent or skill is not named in it |
| `docs/` | Contract spec, safety model, onboarding, calibration. **`STATUS.md` is where things actually are**; the business plan that says what is being built and why is kept privately, outside this repo |
| `runs/` | Per-run logs. Gitignored, **never pruned automatically** |
| `knowledge/` | `findings.jsonl` -- **committed**, unlike `runs/`. See `docs/KNOWLEDGE.md` |

## Conventions

- **Refusals and failures are different, and have different exit codes.** A
  refusal means a precondition did not hold and nothing was modified (exit 3). A
  failure means work was attempted and did not land (exit 1). A cron wrapper
  needs to tell them apart: a refusal every night is a configuration problem, a
  failure every night is a project problem. `tests/test_exit_codes.py` holds the
  command line to it: a new subcommand, or a new literal exit code other than 0
  and 3 returned in `watermill/cli.py`, fails until it is listed there, and the
  commands that still differ are on that list with a reason. It cannot see every
  way to exit, so a new refusal path gets its own row.

- **Unknown keys in a contract or the registry are refused, never ignored.** A
  misspelled key is indistinguishable from a missing one once a run has started,
  and the missing one that matters is `fence`.

- **Nothing from a contract reaches a shell.** Commands are split with `shlex`
  and run as argv. Placeholders are substituted *after* splitting, so a task id
  or a comment body is data rather than syntax.

- **A check that parses output must ask for the whole output** (`tail_lines=0`).
  Truncated JSON does not parse as shorter JSON; it parses as a broken tool.

- **Never normalise a path with `lstrip("./")`.** It takes a character set, not
  a prefix, so `.github/workflows/x.yml` becomes `github/workflows/x.yml` and a
  fence over `.github/` silently matches nothing. Use `removeprefix`.

- **The agent's exit code is not evidence, and neither is ours.** Tests assert
  on what reached the repository — the commit log, the working tree, the files
  on disk — not on what the orchestrator recorded about itself.

- **A step that cannot fail must not be part of a green result.** No `|| true`,
  no `-` prefixes, no `continue-on-error`. `make typecheck` explains that there
  is no type checker and exits non-zero.

- **A cleanup routine is the most dangerous code here**, because it runs on the
  paths nobody tested. `gitwork.discard()` requires the caller to assert the run
  actually started; `test_a_refused_preflight_touches_nothing` pins it.

- **Caps are checked between tasks, never during one.** Halting mid-task risks a
  partial commit. The spend cap therefore overshoots by up to one task, and says
  so rather than pretending otherwise.

- **The stub agents test control flow, not agent behaviour.** Do not let a green
  suite become an argument that the loop is ready for an unattended night. See
  [docs/CALIBRATION.md](docs/CALIBRATION.md).

- **A machine records what happened; only a person records why.** `tasklog.py`
  writes one line per task automatically and leaves `root_cause` empty until
  somebody who watched supplies it. It may offer a `hint` — never for the three
  buckets in `HUMAN_ONLY`, and `gate-hole` above all, because work that passes
  every check and is still wrong is by definition invisible to the thing running
  the checks. A guess stored in the field a judgement belongs in is worse than a
  blank, because it counts.

- **Knowledge has four destinations and they are not interchangeable.** A
  lesson that can be mechanised goes into the gate (unignorable) or
  `fence.paths` (checked against the diff). Only what neither can express goes
  into `notes` in the contract, which reaches the agent's prompt as advice and
  is never checked afterwards. Writing a mechanisable rule as a note downgrades
  an enforced guarantee to a suggestion. The fourth is the context graph
  (`knowledge/findings.jsonl`, `docs/KNOWLEDGE.md`) — queried rather than
  carried, so it holds what is worth knowing *sometimes* rather than what is
  worth saying every time. It is the weakest of the four, and
  `remember --destination` plus the monthly sweep exist to keep a lesson from
  settling there when one of the first three could hold it.

- **There is no database, and the reason is a measurement.** The context graph
  is three append-only JSONL files rebuilt in memory on every call: 2,000
  findings cost 43ms to build and 37ms to search, so an index would buy a
  staleness bug and nothing else. Two consequences are load-bearing rather than
  incidental. Concurrency is handled by *not having a lock* — one `O_APPEND`
  write of one line under the pipe buffer is atomic, which is why
  `MAX_LINE_BYTES` refuses an over-long line instead of truncating it, and why
  the concurrency test drives ten real processes rather than threads. And that
  atomicity, exactly like SQLite's locking, holds only on a **local**
  filesystem: never put this checkout on NFS or SMB. Revisit the whole decision
  when `recall --usage` measures a p95 past ~250ms — not before, and not on
  anybody's estimate including this one.

- **A context surface is queried, never loaded.** The findings never enter a
  prompt; six lines saying a `recall` tool exists do. Anything an agent reads on
  every task is paid for on every task, so a surface that returns everything it
  knows costs more as the factory learns more — which is backwards, and is how a
  knowledge base ends up switched off. `recall` returns a few one-line hits
  under a character budget and says how many it left; `detail` opens exactly
  one. Knowledge growing must make the answers better, never bigger. The
  corollary is that the *tool schema* grows by measurement too: `recall
  --usage` records every query and, above all, every one that came back empty —
  which is both the list of findings worth writing and the evidence for which
  filter has earned a place in the schema every task pays for.

- **A finding carries the date it was observed, and a belief that changes is
  superseded rather than edited.** `observed_at` is when the thing happened and
  is not the day it was typed up; staleness is measured from it, or from the
  last time somebody confirmed it. A stale finding is still returned and
  labelled, because it may be the only thing anybody knows. A finding that
  stopped being true gets a `superseded_by` edge to the one that replaced it and
  both lines stay, so looking up an old id says what the belief moved to instead
  of returning nothing.

- **Silence is a failure mode, so something has to watch for absence.** A night
  that never ran looks exactly like a quiet night: both produce nothing. That is
  why `docs/OBSERVABILITY.md` makes `count_over_time(...[24h])` the first panel
  and the thing to alert on. This is the second sighting of the rule — the first
  project's backup drill needed a separate job to notice the drill had stopped —
  so by the rule below it now lives here. Third sighting:
  `watermill review --check`, which fails when the monthly knowledge sweep has
  stopped running, because a sweep nobody ran and a month with nothing to review
  produce identical output.

- **Anything that talks to a third party stays off the run loop.** `ship` is its
  own command with its own exit code, so a Loki outage cannot hang a night or
  leave a task claimed while a socket times out. Its high-water mark advances
  only after a push returned; there is no retry queue, because the history is
  still on disk and `--resend` exists. `land` is the second sighting: opening a
  pull request and waiting on CI is somebody else's build queue, and a night
  that blocked on it would hold a claimed task open across the outage.

- **A check that gates a decision runs before it, or it is decoration.** The
  gate runs before the work is kept; `review.verify` runs before the merge, and
  `land` never calls `merge` after a failed `verify` whatever the forge says
  about mergeability. `review.merge` without `review.verify` is refused at
  parse time rather than at 3am, so the dangerous combination is
  unrepresentable rather than merely discouraged.

- **A closed task says what closed it.** Every discard left a comment
  explaining itself and every success left nothing, so the queue held a
  complete record of the work this factory threw away and none of the work it
  kept -- the commit lived only in the ledger, in a repository the project
  cannot see. `WorkQueue.can_comment` exists because `comment()` returns False
  both for a project that declared no comment command and for a declared one
  that failed, and treating those the same means choosing between a false
  alarm everywhere and silence where it matters.

- **A lesson is promoted into Water Mill when it has appeared twice, in two
  repositories.** One project's frictions are indistinguishable from that
  project's idiosyncrasies, and this orchestrator's whole claim is that it is
  repo-agnostic. Until the second sighting a lesson lives in that project's
  contract and its calibration record, which is where it is true.

## Running a bead through the crew

To run a bead through the crew, say `run bead <id> through the mill`. The `mill`
skill (`.claude/skills/mill/SKILL.md`; the same file is at
`.agents/skills/mill/SKILL.md`) holds the order and the rules: one agent at a
time, stopped before the merge unless the request says to merge it. Nothing else
needs typing.

**Findings.** Findings go into the session's findings worktree (`$FW`), never into the code branch, and a code pull request never changes `knowledge/findings.jsonl`; the session ends with one findings pull request, appended lines only, that its orchestrator opens, checks green, reports with the full list and leaves open: only a person merges it, no agent ever does. The `mill` skill, "Findings", is where it is carried out; `watermill findings-pr` prints the pull request's description from the diff.

## Auto-mill follow-ups (owner's rule, 2026-10-14)

The crew is millstone, then bolter (standards review, report-only), then sluice
(spec review, the only reviewer that pushes), then tailrace. Sluice files a bead
for a clearly-defined smell (file, smell, concrete fix) labelled `auto-mill`,
P3, in the same repo; the orchestrator that landed the parent runs it through
the full crew right after. **Depth 1** (a smell found while working an
`auto-mill` bead is filed normally and never auto-run), **at most 2 per parent**,
**never auto-run anything touching the fence, security code, schema or CI**. The
workshop copy is `canon/workshop/CLAUDE.md`. Handoffs for the crew live in
`HANDOFF-mill/` here, not `brain/handoffs/mill/`; the crew files read the
location from this file.

## Where things are

[`docs/STATUS.md`](docs/STATUS.md) is the position; the plan is kept privately,
outside this repo. **A change that moves the position updates STATUS.md in the
same commit**, and if it contradicts the plan, say so to the owner. Left to
memory, the plan drifts into fiction and gets quietly stopped being read.

The number that governs everything else right now is **nights run: 0**.

## Adding a project

`docs/ONBOARDING.md`. Four prerequisites in order: a gate that catches real
breakage, a verified restore, a fence, and a queue deep enough that the agent
never has to invent work.


<!-- BEGIN BEADS INTEGRATION v:1 profile:minimal hash:6cd5cc61 -->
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
   git push
   git status
   ```
5. **Hand off** - Summarize changes, validation, issue status, and any blocked sync/commit/push step

**Critical rules:**
- Explicit user or orchestrator instructions override this Beads block.
- Do not commit or push without clear authority from the active profile or the current user request.
- If a required sync or push is blocked, stop and report the exact command and error.
<!-- END BEADS INTEGRATION -->
