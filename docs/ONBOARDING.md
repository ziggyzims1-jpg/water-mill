# Bringing a project into the factory

A project is ready for unattended work when four things are true, and the order
matters — each one is what makes the next one safe.

| # | Prerequisite | Proven by |
|---|---|---|
| 1 | A gate that catches real breakage | `watermill doctor --gate` |
| 2 | A verified restore | `commands.backup_check` exits zero |
| 3 | A fence over what must not change | `watermill validate` reports a non-zero count |
| 4 | A queue deep enough that the agent never invents work | preflight's "work available" |

**A project missing any of these can still be registered and driven
supervised.** That is the point of supervised mode. What it must not do is run
overnight.

## 0. What you need first

Words used below. A **registry** is `projects.yaml`, the list of repositories
this factory drives. A **contract** is a project's `watermill.yaml`, the only
thing the factory knows about it. The **gate** is the one command whose result
decides whether work is kept. The **crew** is four agents (millstone, bolter,
sluice, tailrace) that write, review and land one task each. **Canon** is the
folder `canon/` that holds the files every project shares, such as the crew.

- GNU Make 3.82 or newer. macOS ships 3.81 and the Makefile refuses it: on a
  Mac run `brew install make` and use `gmake` wherever this page says `make`.
  The factory runs a contract's `gate` and `install` itself, so on a Mac either
  write `gate: gmake verify` and `install: gmake install` in the contract, or
  put the `gnubin` folder that `brew info make` names first on PATH. (A starter's
  `docs/START-HERE.md`, "What you need", is the one full explanation.)
- This checkout, with `make install` done. Nothing else needs to be registered:
  with an empty registry `./bin/watermill projects` prints `No projects
  registered. Add one:  watermill add <name> <path>`.
- A project that is a git repository with a commit on its base branch (`main`
  below). Keep it next to this checkout, or give any path.
- `bd` (beads, the task queue) on your PATH, unless you set the queue to `none`
  in the contract. Installing it is outside this page.
- For step 1's canon PR, an `origin` remote on GitHub that already holds the
  base branch, and the `gh` command signed in. Without them the PR cannot be
  opened, and step 1 shows how to carry on.
- For step 6, the `claude` command (Claude Code) signed in, or another command
  given with `--agent`. One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. The engine has not been run
  with Codex, and it cannot bound a Codex run's spend today; `docs/CODEX.md`, section 5, says why.

## 1. Register it

```bash
./bin/watermill init ../my-project        # writes a commented watermill.yaml
$EDITOR ../my-project/watermill.yaml
git -C ../my-project add watermill.yaml
git -C ../my-project commit -m "Add the Water Mill contract"
./bin/watermill add my-project ../my-project --no-sync
./bin/watermill validate my-project
```

Commit the contract before anything else. Preflight refuses a tree with an
untracked file (`clean tree`), and `watermill.yaml` is one until you commit it.

`init` writes `gate: make verify`, `install: make install` and a beads queue.
Change them to what your project really has. Your project needs a `verify`
target (or whatever you put in `gate`) before step 2.

Plain `add` also syncs canon into the project: the crew, the skills and the git
guardrail. In a checkout with a git remote that is `watermill sync my-project`,
which opens a pull request and needs the GitHub `origin` remote and `gh` from step
0. When they are missing, `add` has already registered the project, prints why
`sync` did not run, and exits 1. `--no-sync` skips the step on purpose. Once the
project has an `origin` remote that holds `main`, `./bin/watermill sync my-project
--dry-run` lists the files it would add (any git remote will do for that; with no
`origin` it fails with `git fetch --quiet origin main failed` and exits 1). Run
`./bin/watermill sync my-project` once the GitHub remote and `gh` are ready.

In a checkout with no git remote, plain `add` takes the local route instead, the
same as `./bin/watermill sync my-project --local`: it writes the same files into
the checkout and makes one local commit, with no push and no pull request. If that
route refuses (a tree that is not clean, say), nothing is written, the project
stays registered and `add` exits 1. `--local` refuses a checkout that has a
remote, which takes the pull request.

Until that PR is merged, `validate` prints `my-project: synced files DIFFER from
canon`, then how many files are missing and the first three of them (when more
than three are missing and no other synced file differs; otherwise every path is
listed), and exits 1. The contract itself is
fine: the line `my-project: ok (...)` above it says so.

If the project cannot take a file yet, vendor the contract here instead — put it
in `projects/<name>.yaml` and point the registry at it with `contract:`. The
project's own file always wins later, so migrating it in is a move and a
deletion, with nothing to reconcile.

## 2. The gate

Set `commands.gate` to **exactly what CI runs**. Not a subset, not a faster
variant. A gate that differs from CI is two gates, and the agent will satisfy
the weaker one.

Then check it actually fails on breakage:

```bash
cd ../my-project
# break something small on purpose
<your gate command>    # this must fail
git checkout -- .
```

That sounds unnecessary and is not. A gate that cannot fail is indistinguishable
from a gate that ran, which is the whole failure mode this system exists to
prevent.

A gate that compares against a base (an earlier commit) can fail in a shallow
clone, even on an unchanged tree. A cloud session may clone an attached
repository with `git clone --depth 1`, and a session's own clone is not
guaranteed to be complete either. One real example of the wording:

```text
fingerprints: FAILED before comparing: no base to compare with: HEAD is origin/main and has no parent here
```

The fix is to fetch more history in the project's checkout:

```bash
git -C ../my-project fetch --depth=50 origin main
```

Run it only when the gate fails this way and
`git -C ../my-project rev-parse --is-shallow-repository` prints `true`:
`--depth=50` sets the history to 50 commits, so in a complete clone it cuts the
history (`git fetch --unshallow` brings it back).

Put the command and that condition in the project's own `CLAUDE.md` beside the
line that names the gate. The gate's failure message can name them too.

## 3. The backup

`commands.backup_check` must exit zero when a restore has been **verified**
recently. Not when a file exists — when a restore was performed and checked.

Building one is project-specific work, and the shape that has proven right is
three scripts:

- an **export** — deterministic, read-only, atomic, credentials stripped using
  the app's own redaction list rather than a second one that could drift
- a **restore** that refuses any target that is not scratch, with **no override
  flag**. The way to restore over production is to stop the app and move the
  file aside by hand, knowing that you did
- a **drill** that restores the newest export into a throwaway database, checks
  it, and deletes it. A passing drill writes a heartbeat; `backup_check` reads
  that heartbeat and fails when it goes stale

One warning from the first project that built this, because it is not obvious
and it cost a debugging session: **a check must not mutate its subject.** That
drill replayed migrations as one of its checks — and the migrations were not
purely schema, so the replay changed the data that the *next* check then read,
and it reported the corruption it had caused as a finding.

Until the export leaves the machine, a mistake is recoverable and a dead disk is
not. Preflight can enforce the first half and cannot enforce the second.

## 4. The fence

Start from these questions, not from a template:

- What has broken this project in production before? Those files.
- What can weaken the gate? The Makefile, the CI workflow, the linter config,
  the test helpers.
- What encodes a decision that took a long argument to reach? Doctrine files,
  consolidated modules, anything with a comment beginning "this is deliberately".
- What holds credentials, or decides what a backup redacts?
- The contract itself.

`watermill validate` warns when the fence is empty. An empty fence is a valid
contract and a bad idea.

## 5. The queue

Any tool that answers `ready` with JSON and accepts claim, release, close and
comment. Beads is what this was built against; a GitHub label and a wrapper
script would do. To start with beads, in the project:

```bash
cd ../my-project
bd init --prefix my-project
bd create "A first task" -d "Goal. Files. Verification. Out of scope." -t task -p 2
cd -
```

`bd init` writes and commits `.beads/`, its own `AGENTS.md` and `CLAUDE.md`
blocks, a `bd prime` hook in `.claude/settings.json` and folders for other
agent tools (`.codex/` for Codex, among them), which tell an agent in the
project to use beads. `CLAUDE.md` is the file Claude Code reads and `AGENTS.md`
the one Codex reads, so keep the project's own rules in both.

Then `./bin/watermill doctor --gate` should show `work available  N ready`, N being how many tasks you made.
Without a queue it refuses with `queue.ready failed ... no beads database found`.

**Depth is a safety mechanism, not a productivity one.** An agent with three
tasks and six hours does not stop after three tasks — it finds something to do,
and self-directed work drifts toward interesting code, which in most projects
means the schema, the migrations and the time handling. Those are exactly the
places it must not go.

Preflight refuses on an empty queue with the words *generate tasks, do not raise
caps*, which is the same rule from the other direction.

### What a task needs

Every task should name:

- **its files** — the agent should not have to search for where the work goes
- **a verification specific to this change** — not "the gate passes", which is
  already required, but what proves *this* task did its job
- **an out-of-scope clause** listing protected surfaces, even ones that look
  unrelated

Tasks that need a judgement call should not be in an unattended queue at all.
The agent will escalate them, which is the right outcome, but an escalation is
a task that cost money and produced nothing.

## 6. The first run

Supervised, one task, watching:

```bash
./bin/watermill run my-project --max-spend 5 --max-tasks 1 --supervised
```

The agent is the `claude` command (Claude Code) unless you pass
`--agent "<command>"`. Codex is not a usable choice today (`docs/CODEX.md`,
section 5). To see
the loop work without spending anything, pass a command that does nothing, such
as `--agent true`. The run then ends with the task discarded ("no commit and no
changes -- the agent did nothing") and `./bin/watermill report my-project` says
so. That proves the plumbing, not an agent.

Then [calibration](CALIBRATION.md): eight tasks, watched, recording *why* each
one went wrong rather than whether the code was right.

```bash
./bin/watermill calibrate my-project    # creates docs/calibration/my-project.md
```

`calibrate` copies `docs/calibration/TEMPLATE.md`, so that file must exist. It
prints the run command to use next and exits 0.

## 7. What comes back out

Onboarding a project is not only a cost. A repository the factory has never
driven is the only thing that can tell you whether the four prerequisites above
are right in general or merely right for the project they were written from —
so the second project onboarded is worth more as evidence than the first was.

What it produces goes to one of four places, in descending order of how much it
is worth:

1. **The gate** — a check that fails on the mistake. The only one that cannot be
   ignored, and the only acceptable answer to work that passed the gate and was
   still wrong.
2. **`fence.paths`** — checked against the diff afterwards, so it holds whatever
   the agent believed it was doing.
3. **`notes` in the contract** — advisory, carried in the prompt, capped at 20.
   For what neither of the above can express.
4. **`docs/calibration/<project>.md`** and the task log — everything else.

**A rule that can be mechanised must not be written as a note.** That is the
distinction the whole approach rests on: a note is a request, and a fence is
evidence.

### When a lesson belongs to Water Mill instead

**When it has appeared twice, in two repositories.** One project's frictions are
indistinguishable from that project's idiosyncrasies, and this orchestrator's
entire claim is that it is repo-agnostic — a lesson promoted from a single
sighting is how a general tool acquires one project's habits. Until the second
sighting it lives in that project's contract and its calibration record, which
is where it is true.

`./bin/watermill tasks` counts root causes across every project, which is what
makes the second sighting visible rather than remembered.

Only after that, an unattended night at 5 tasks and 3 hours — and the ramp in
[SAFETY.md](SAFETY.md#the-ramp) from there.

## Common refusals, and what they mean

| Refusal | Almost always |
|---|---|
| `clean tree` | An untracked file you meant to keep. Preflight is protecting it |
| `stale claims` | A previous run was killed. `watermill release <project> <id>` |
| `work available` | The queue is empty. Generate tasks; do not raise caps |
| `baseline gate` | The project is broken *before* the agent. Fix it first |
| `verified restore` | The drill has not run recently, or has never run |
| `not production` | An environment variable in your shell, not in the project |
| `spend ceiling` | `--max-spend` is required and has no default, on purpose |
