# The context graph

Everything the factory has learned, in one place an agent can query while it is
working.

```bash
watermill recall "gate fails on a clean checkout"   # ask it
watermill recall --path watermill/recall.py         # ask about a file
watermill recall --detail f-20260828-a1b2c3d4       # open one answer
watermill remember my-project lesson "..."          # record a finding
watermill review                                    # the monthly sweep
```

The mechanical history was always written down -- `runs/index.jsonl` has the
runs, `runs/tasks.jsonl` the tasks and their root causes. What did not exist was
a way for the thing actually doing the work to ask **has this bitten anyone here
before**, at the moment it has the file open rather than twenty minutes earlier
when the prompt was assembled.

## The shape of it

| | |
|---|---|
| Sources of truth | `knowledge/findings.jsonl` (committed), `runs/tasks.jsonl`, `runs/index.jsonl` |
| The graph | Built in memory on every call by `watermill/recall.py`. No index, no cache, nothing to invalidate |
| Read by | `watermill recall`, and the agent's `recall` tool over MCP |
| Written by | `watermill remember` / `confirm` / `annotate-finding` (a person), `remember --by <role>` (a crew agent; with `--supersedes`, millstone, bolter or sluice proposes one), the `propose` tool (the engine's agent, quarantined) |
| Reviewed by | `watermill review`, monthly |

Findings are **committed to this repository**; run history is not. That split is
deliberate. The mechanical history is large, machine-written and local to
whichever machine ran the night -- it ships to Loki and stays in `runs/`.
Findings are small, hand-written, and the most valuable thing this factory
produces, so they live in git where they are diffable, reviewable, and present
in every checkout.

## It is queried, never loaded

This is the design constraint everything else follows from, and it is about
cost. The graph reaches an agent's context, and a context surface that returns
everything it has costs tokens on every task forever, gets *worse* as the
factory learns more, and is the reason a knowledge base ends up switched off.

So:

- the prompt carries **no findings at all** -- only six lines saying the tool
  exists (`agent.RECALL_BLOCK`);
- `recall` returns a handful of one-line hits under a hard character budget
  (`DEFAULT_LIMIT` 5, `MAX_LIMIT` 20, `BUDGET_CHARS` 1200) and says how many it
  left rather than returning them;
- `detail` opens exactly one id, and is the only call that returns long text. A task
  tried more than once is one id: every attempt is answered, newest first, inside the
  same budget, and the first line says how many older ones did not fit.

Knowledge growing must make the answers **better, never bigger**. There is a
test for each of those three, because a retrieval layer fails silently in
exactly this direction.

Two filters exist on the command line and deliberately **not** in the agent's
tool schema:

```bash
watermill recall "fence" --since 2026-06-01 --cause gate-hole
```

Free text is the right surface for somebody with a problem in front of them; a
date window and a root-cause bucket are what somebody *auditing* the graph
wants. Every parameter added to the tool is paid for in the prompt on every
task, so what goes in there is decided by measurement rather than by guess --
see **What the tool was asked** below.

`recall --cell <name>` answers from that project's findings and the factory's own
(those filed with no project). The name must be one `remember` accepts, spelled as
in `projects.yaml` (a disabled project, or one with no checkout here, counts):
anything else is refused with exit 3 and no answer, because filtering on it would
drop that project's findings without saying so. `--cell ''`, no `--cell`, and
`--everywhere` search every cell; `--detail` and `--usage` ignore `--cell`.

`recall --factory-only` answers from the factory's own findings alone, those filed with
no project; use it for a question about the factory's own files, whose names (`Makefile`,
`CLAUDE.md`) many projects share. It is a flag of its own because a blank `--cell` already
means every cell. A task or a run carries the project it ran on, so none of those is
returned. It may stand beside `--cell ''`; beside a project's name it is refused (exit 3);
`--everywhere` overrides it as it overrides `--cell`; `--detail` and `--usage` ignore it.
An empty answer says that only the factory's own were searched. The agent's `recall` tool
over MCP does not have it.

`recall` answers a missing `knowledge/findings.jsonl` with no findings and says nothing
about it. When the path exists and is not a regular file (a folder, a device), it answers
the same way and also prints one `watermill: warning:` line to stderr, which does not
change the exit code. A refused question and `--usage` do not print it. The agent's
`recall` tool over MCP answers with no findings and gives no warning.

## Asking by file

A query of words matches every finding that shares any one of them, which is often
hundreds. When the question is about files, ask by file:

```bash
watermill recall --path watermill/recall.py              # findings about this file
watermill recall "budget" --path watermill/recall.py     # of those, the ones the words match
watermill recall --diff origin/main..HEAD --repo ../my-project --cell my-project
```

`--path` (repeatable) keeps only the findings whose `refs.paths` are about the path:
first those that name it, then those that name something beneath it (it is a folder),
then those that name its own folder (the one directly above, no higher). `./x`, `x/`
and `x` are one path, and `docs` is not `docs-old`. Within each group a query's words
rank as they do without `--path`, and narrow: a finding that shares none is left out.
With no words the order is the finding's standing (the cell's own first, a stale one
down), then how many of the paths it matches that nearly, then the newer. `--cell`,
`--everywhere`, `--since`, `--cause`, `--limit` and the character budget work as
before. A factory finding (no cell) stays in under `--cell`, and its paths are compared
as written, whichever repository they meant. `--factory-only` leaves out every project's
findings, by file as by words.

`--diff BASE..HEAD --repo DIR` asks about the files `git diff --name-only BASE...HEAD`
prints in DIR (what HEAD changed since it left BASE), a renamed file under both names
and a deleted one under its old name; `--path` adds to them.

No hit prints one line, `No finding about these files: N finding(s) of cell X name a
path.` (`every cell`, or `the factory itself` under `--factory-only`), so "nothing about
these files" reads differently from a cell that records no paths (N is 0); `--json` carries
N as `findings_with_paths`. When there are findings about the files and the words,
`--since` or `--cause` left none of them, it says that instead:
`No finding about these files matches the query and its filters (M are about them): ...`
(M counts the factory's findings too, N only the cell's own). Refused (exit 3, the reason
on stderr and nothing else): a blank or absolute path or one holding `..`, a range that
is not two commits, a DIR that is no repository, `--diff` without `--repo` or the other
way round. `--detail` and `--usage` ignore all three. The agent's `recall` tool over MCP
has none of them: its schema grows when `recall --usage` shows the need.

The crew's recall step asks by file first (millstone: the files the bead names;
bolter and sluice: `--diff` of the pull request) and by words only when that returned
nothing, was refused, or the bead names no file. For water-mill itself `--factory-only` is
added to each of those commands. On a wide pull request `--diff` alone
puts the findings that name most of its files first, often general ones: a query beside
it brings the closer ones up. The step is in those three role files under `canon/`.

## Every finding carries a date

Two of them, and they are different questions:

- `observed_at` -- when the thing happened. Set it with `--on` when you are
  writing up something from last month; a lesson learned in March and typed up
  in August is five months old, not one day old.
- `recorded_at` -- when the line was written. Never used for staleness.

Age is measured from the most recent date anybody vouched for the finding --
`observed_at`, or the last `confirm`. Past `REVIEW_AFTER_DAYS` (90) it is
**stale**: still returned, weighed down in the ranking, and labelled in every
answer. Stale is not wrong; it means nobody has looked lately, and hiding it
would throw away the only thing anybody knows on a subject.

## Superseding, when the world changes

A finding that stops being true is not edited and not deleted. It is replaced
(ids are `f-YYYYMMDD-` plus eight hex; findings written before water-mill-bha
carry six hex and stay valid):

```bash
watermill remember my-project lesson "The linter needs Node 22; the old note said Node 20." \
    --supersedes f-20260301-9c1a7e42 --why "CI moved to Node 22 in 2026-08"
```

The old line stays in the file, gains a `superseded_by` edge, and stops being
returned by `recall`. Looking it up by id still works and says what replaced it
-- somebody arriving with an old id has to be told the belief moved, or they
will conclude the factory never knew it.

`--supersedes` without a `--why`, or with a blank one or a blank id, is refused (exit 3,
nothing written): somebody reads the reason before accepting the edge. The edge is a second
appended line, and with `--by <role>` it carries `recorded_by`, as a finding does;
`by` on that line is the new finding's id. An edge without `recorded_by` reads as "not
recorded", and `findings-pr` lists it with a person's lines because nothing marks it as an
agent's.

**Who may propose one.** A person, or millstone, bolter or sluice (not tailrace, which
`remember` refuses with exit 3) on the session's findings branch only, when they fix the
fault a finding describes or record a lesson that corrects an earlier one. The findings rule of 2026-12-09 kept `supersede` a
person's; on 2026-12-23 the master asked "May crew agents propose a supersede on the
findings branch, taking effect only when you merge?" and the owner answered "Yes I agree to
idea 3". **The owner's merge of the findings pull request is what makes it true.**
`watermill findings-pr` lists each supersede ahead of the findings, with both texts and the
reason, an agent's proposal marked apart from a person's, a cross-cell one marked, and one
of a finding the starter ships flagged (merging it turns the gate red until
`starter/inherited-findings.txt` is changed). Where main already supersedes the old finding,
the entry says by which, and which finding is in force after the merge: the one of the last
edge in the file as the merge leaves it, read from a three-way merge of the findings file
against `origin/main` without `merge=union`, which GitHub does not apply. If that finding is
itself superseded in the merged file, the entry says by which. Where the merge is not known, no
finding is named and the entry says why and what to do: after a conflict, merge main into the
findings branch and print the description again; where git cannot merge the file at all, that
does not help and the file itself needs looking at. A named finding holds for the `origin/main`
commit the line names, as this repository holds it (nothing is fetched), and only while main has
gained no further supersede of a finding the line names; if it has, fetch main and print the
description again. Where main does not supersede the old finding but another edge means `recall`
will not return the entry's new one (a later edge for the same old finding, or one that supersedes
the new finding, on the branch or on main), the entry names what is in force after the merge in the
same way, and says it is not known where the merge is not. A lesson recorded earlier on the same
findings branch that turns out wrong is removed, with its supersede line if it has one, and
re-recorded instead.

That is the same rule as the ledger and the task log: **a correction is a new
line, never an edit.** A store that can be edited is one whose history can be
quietly improved.

## Structure: a cause and a tag, required, and fillable later

`remember` and the agent's `propose` tool refuse a finding with no root cause
(`tasklog.ROOT_CAUSES`; `none` is an explicit answer, blank is not) or no tag.
An untagged finding with no cause can be found only by its words, which is the
one way the graph is not supposed to be reached.

**`pending` means "owner to judge."** It is accepted wherever a finding's cause
is (`remember`, `propose`, `annotate-finding`) and is deliberately *not* a root
cause: it is not in `tasklog.ROOT_CAUSES`, `watermill annotate` (the task log)
refuses it, and a finding whose merged cause is `pending` is listed under
**Missing structure** until the owner annotates it. Three buckets --
`none`, `gate-hole`, `agent-error` (`tasklog.HUMAN_ONLY`) -- are judgements only
a person may make, so the agent's `propose` tool refuses them and offers
`pending` or one of the specification buckets instead. Quarantine does not make
that safe: a guess in a judgement field is still read later as a judgement.
`remember` stays permissive for a person. A crew agent says who it is
(`remember --by millstone|bolter|sluice|tailrace`); the line then carries
`recorded_by` (a field of its own; `author` stays as it was, because `author` =
`agent` is what makes a line a proposal the query layer hides), and a
`HUMAN_ONLY` cause is refused at record time with `propose`'s message. A line with
no `recorded_by` reads as "not recorded", not as a person: old lines are never
rewritten.

**Two paths, and why.** The engine's agent, started by `watermill run`, can only
`propose`: its line is quarantined until a person promotes it, because nobody is
watching it write. The crew records through `remember --by`, and the owner sees
every line instead of promoting it: Findings go into the session's findings worktree (`$FW`), never into the code branch, and a code pull request never changes `knowledge/findings.jsonl`; the session ends with one findings pull request, appended lines only, that its orchestrator opens, checks green, reports with the full list and leaves open: only a person merges it, no agent ever does. `watermill findings-pr` prints that
pull request's description from the diff and refuses a branch that edits or removes
an older line, touches another file, or holds a crew line with a person-only cause;
it refuses too when git cannot read the file, rather than taking it for empty.
A line near the top names the base and the commit it was printed against.
A crew-recorded line is an ordinary active finding once that pull request is
merged; the owner's ruling is that only a person merges it ("Active on merge, but
only the human is allowed to merge the findings"). That is a rule the agents follow:
an agent holding the owner's token could merge, and nothing here stops it. What
checks it: `findings-pr` refuses a branch that is not a findings branch, sluice
bounces a code pull request that changes `knowledge/findings.jsonl`, and
`tests/test_findings_rule.py` fails when a crew file or the skill stops saying the
pull request is left open for a person. Until the person merges, the lines are not
in the graph, so `watermill review --lag` lists the bead as landed without a
finding; that is intended, and clears when the pull request merges.

**Worth reading together.** After its count, the description lists pairs of findings
the person merging should read side by side: an appended finding and another from
the same pull request or already recorded, which either share enough of their words
("says nearly the same") or are about the same file in the same project and share a
fair share of words ("same files"). It is a reading list by shared words, not a
claim that two findings contradict, and nothing is refused, changed or superseded
because of it. An appended finding is in at most three lines, there are at most 30,
the rest are counted, and with no pair there is no section. Superseded and rejected
findings and unpromoted proposals are not listed. It compares with the base branch
as it stands when the command runs; findings in another open pull request are not
compared, and a pair that says one thing in quite different words is missed. The
measure and both thresholds are in `watermill/recall.py`. `remember` uses the same
measure: after writing a line that says nearly the same as one in the graph, it
names that one in a single notice on stderr.

Findings written before that rule, and any whose cause turned out wrong, are
fixed by an **annotation line** -- a new `kind_of_line: "annotation"` carrying
`id` and any of `root_cause`, `tags`, `destination`, `by`. Nothing is edited:

```bash
watermill annotate-finding f-20260828-a1b2c3d4 --cause missing-context --tag fence --tag beads
watermill annotate-finding f-1 f-2 f-3 --cause none --tag housekeeping   # one set of flags
watermill annotate-finding --batch fixes.jsonl --json                     # or '-' for stdin
```

A batch is JSONL, one `{"id", "cause", "tags", "destination"}` per line. Every
row is checked against the store -- and against the line cap below -- before
the first line is written, so one bad row refuses the lot instead of leaving it
half applied. The command is `annotate-finding` because `annotate` is the task
log's verb for a task's root cause.

`read()`, `get()`, `recall` and the sweep see the **merged** finding: the latest
cause and the latest destination win, tags accumulate across the finding and
every annotation. Annotations are metadata -- they feed `--cause` filtering and
the sweep and do not appear in a recall hit, so the recall budget is unchanged.
They are bounded by the same 4096-byte `O_APPEND` cap as every other line.

## What an agent may write, and what happens to it

An agent's `propose` tool appends a finding **in quarantine**. It is never
returned to any agent -- not even the one that wrote it -- until a person
promotes it in the sweep:

```bash
watermill proposals                        # what is waiting
watermill proposals --promote f-...        # agents can now recall it
watermill proposals --reject f-... --why "not true"
```

A rejected proposal stays in the file and stays invisible: rejection is a
judgement, not a deletion, so the line survives and `recall` still will not
return it -- to an agent or to `--include-proposed`. `detail` on its id says it
was rejected rather than printing it as ordinary text, because an id in a
commit message outlives the decision behind it.

This is the task log's `hint`-versus-annotation boundary one level up. A machine
records what happened; only a person records why. A guess stored in the field a
judgement belongs in is worse than a blank, because it counts.

The provenance is stamped by the orchestrator, not claimed by the caller: the
cell, the run and the task come from the command line the engine built, so an
agent cannot file a finding against a project it is not working on.

## The monthly sweep

```bash
watermill review            # what needs a decision
watermill review --record   # say the sweep happened
watermill review --check    # exit 1 if the sweep is overdue, or a landed bead has no finding; 3 if it cannot tell
watermill review --lag      # just the beads landed without a finding
watermill review --inherited   # list the findings that came with the starter
```

When `projects.yaml` is missing or cannot be read, `--lag` checks only the
factory's own handoffs and says so on one line that starts `Registry not read`.

`--record` says a person read the sweep, so beside `--check` or `--lag`, which
show only a part of it, it is refused (exit 3, nothing written). `--check`
beside `--lag` is refused the same way: `--lag` exits 0 whatever it lists, so
the pair would drop the check's exit code. `--inherited` prints the whole sweep
with each inherited finding listed instead of counted, so it is refused beside
the other three.

All five refuse (exit 3, nothing written) when `knowledge/findings.jsonl` is
missing or cannot be read, because a missing file is not an empty graph: every
landed bead would look unrecorded, and `--record` would create the file. An
empty file is a graph with nothing in it and is reviewed as such. In cron,
`--check` therefore exits 1 for something overdue and 3 when it could not tell.

Knowledge rots in a way code does not. A failing test announces itself; a
finding that quietly stopped being true keeps being returned, carries the same
confident date it always had, and is read by an agent as current. Nothing in the
system can notice that on its own -- the world changed, not the file.

The sweep is eight lists, and every one of them is a decision a person has to
make:

1. **Stale** -- 90+ days unconfirmed. `confirm` it or supersede it.
2. **Proposed** -- agent findings in quarantine. Promote or reject.
3. **Twice, in two cells** -- Water Mill's own filing rule, as a query. A lesson
   that has now appeared in a second repository is ready to be promoted into the
   orchestrator's doctrine.
4. **Still only advice** -- lessons that never became a gate check or a fence
   path. Advice is a request; a gate is not.
5. **Missing structure** -- active findings that still lack a root cause (or
   whose cause is still `pending`) or a tag after annotations are merged. Fix
   with `annotate-finding`.
6. **Unknown root cause** -- active findings whose cause, after annotations are
   merged, is neither in `tasklog.ROOT_CAUSES` nor `pending`. Writing refuses
   such a value, so only an older or hand-written line has one. Each is listed
   with the bad value and `watermill annotate-finding <id> --cause <root-cause>`;
   a person chooses the cause. It is printed above "Still only advice", and
   it never makes `--check` fail.
7. **No root cause yet** -- discarded tasks nobody has annotated.
8. **Landed without a finding** -- beads whose handoff is marked `**LANDED**` in
   the factory's own `HANDOFF-mill/*.md` or in a registered checkout
   (`brain/handoffs/mill/*.md`) that no active finding cites in `refs.tasks`.
   The factory's beads are listed as `[water-mill]`; it is not registered, and a
   factory with no `HANDOFF-mill/` has none, which is not an error. The bead is
   the one the note's title names (a closing bracket such as `(second half)` is
   not part of the id, and is read only when the words before it name no known
   bead), else `<project>-<file name>`. The marker opens a line, or follows the
   bead id in the note's title (`# Handoff — demo-266.1 **LANDED** (#122,
   d1c4dbc, 2026-10-26)`). The date is the last `## Tailrace (date)` heading, else the
   date standing alone in the title marker's own tail.
   Ids are normalised, so `My Project-092` and `my-project-092`
   are one bead; a bare slug (`092`) matches only on a finding filed against
   that cell, so cite the full id with `--task`. A handoff marked `**LANDED**`
   with neither date is listed as landed on an unknown date and is always
   overdue -- it is not skipped. A handoff whose lander wrote
   `**Findings:** none -- <why>` is covered: deciding nothing was learned is a
   decision, silence is not. The waiver is read from the last `## Tailrace`
   section (every Findings line there must be that line); a note with no such
   section goes by its last Findings line, unless the heading above it names
   Millstone, Bolter or Sluice. A line saying `NEEDS_MANUAL`, or one quoted in a fenced
   block, never waives. Only beads landed on or after 2026-10-05 count
   (`--lag-since`); earlier ones were caught up by
   hand. A checkout that is not on this machine is reported, not an error; a
   checkout with no `brain/handoffs/mill/` folder is reported on its own line.

Nothing in it is automatic. Confirming a finding because the sweep suggested it
would be a clock resetting itself, which makes the whole staleness signal
meaningless.

**`--check` is the half that watches for absence.** It fails when the sweep is
overdue *and* when a bead landed more than 2 days ago (`--lag-days`) with no
finding, so the graph cannot fall behind the mill unnoticed. A monthly job that silently
stopped looks exactly like a month with nothing to review: both produce no
output. Same rule as the first project's backup-drill heartbeat and the Loki
`count_over_time(...[24h])` alert.

```cron
# 08:00 on the 1st -- the sweep to read
0 8 1 * *  cd /path/to/water-mill && ./bin/watermill review | mail -s "knowledge sweep" you
# 09:00 daily -- the alert that the sweep stopped happening
0 9 * * *  cd /path/to/water-mill && ./bin/watermill review --check
```

An empty factory is never overdue. An alert that fires on day one is one nobody
reads by day two.

## What the tool was asked

```bash
watermill recall --usage
watermill recall --usage --since 2026-08-01
```

The graph is the first thing here that costs tokens on every task whether or
not it earns them, and its failure modes are silent in both directions: an
agent that never calls the tool looks exactly like an agent whose questions
were all answered, and a tool that answers nothing looks exactly like a tool
nobody needed. So it is counted, in two places, and `--usage` prints one section
for each and says which is which.

**The local log.** Every call of the MCP tool is logged to `runs/recall.jsonl`
-- machine-written telemetry, filed with the run history rather than with the
findings. It is not tracked, the command line writes nothing to it, and a cloud
container's copy is thrown away with the container.

Three things come out of it, and the third is the reason it exists:

1. **Was the tool called at all** -- the single unknown `--recall` exists to
   resolve, and it cannot be answered without reading a transcript.
2. **The hit rate** -- mostly-empty answers mean either a badly described tool
   or a genuinely empty graph, and those need opposite responses.
3. **The questions that came back empty** -- not a failure report. That is the
   factory telling you which findings to write next, in the agents' own words.
   It leads the sweep's tool section for that reason.

**The tracked run records.** At sign-off `agents record` counts the agent's own
calls in its transcript and puts the numbers, never the query or a finding, in
its line under `knowledge/agent-runs/` (what is and is not counted: the docstring
of `watermill/recorded.py`; the field names: `docs/OBSERVABILITY.md`). `--usage`
adds them up per project and role, from this checkout and every registered one:

| Column | Meaning |
|---|---|
| `runs` | runs recorded: `no-counts` + `asked` + `never-asked` |
| `no-counts` | recorded before the counts existed, or with no readable transcript |
| `asked`, `never-asked` | runs with at least one search or `--detail`, and runs with none |
| `calls`, `no-hit`, `hits` | searches, empty answers, hit lines shown |
| `opened` | `--detail` calls |
| `failed`, `unread` | calls that errored or whose arguments `recall` refused, and calls in a command whose output shows no answer at all |

`no-hit` is a lower bound when output is cut. The columns from `calls` on show
`-` when no run in the row has counts: unknown, not zero. A registered project
with no checkout here is named under the table, not counted. `--since` filters on the day the
record was made. A recall that was skipped because the factory was absent cannot be
counted: a skip leaves no trace in the transcript and with no factory there is no
run record, so the usage table does not cover it.

Neither is read by `recall` nor reaches an agent: a tool that could see its own
usage statistics would be a tool with an incentive.

It is also how the query surface grows. A filter earns a place in the tool
schema when the log shows agents asking for it in words -- not before, because
the schema is the one part of this feature with a cost on every task.

## Why there is no database

An obvious shape for this is SQLite: a nodes table, an edges table, FTS5 over
the finding text, and a read-only connection an agent can run arbitrary
`SELECT` against. It was considered and measured rather than assumed, and the
measurement is the argument:

> **2,000 findings: 43ms to build the whole graph in memory, 37ms to search
> it.** That is roughly a century of this factory's output, answered in under a
> tenth of a second, with no schema, no migration, no index to rebuild and
> nothing to invalidate.

Full-text search is not the thing a database would add -- `recall` already does
lexical search with IDF weighting and path-aware tokenization, which is what
gets you the entry node before the edges get you the rest. What a database
would add is a *second* representation of data whose truth lives in three JSONL
files, and a cache that can be stale is a class of bug this design does not
currently have.

**The threshold is a measurement, not an opinion.** Revisit it when `recall
--usage` shows a p95 above ~250ms, or when the graph outgrows memory. Both are
observable; neither is true today.

### The two SQLite hazards, and what replaces them

The advice for a SQLite version of this would be right, and both problems are
real. They are worth writing down because *this* design has to answer them too:

**Multiple writers.** Two agents can be working two tasks at once. SQLite's
answer is WAL mode and a busy timeout. This store's answer is that there is
nothing to lock: a write is one `O_APPEND` write of one line, and a write under
the pipe buffer is atomic, so concurrent appends interleave whole lines. No
lock, no busy timeout, and no `database is locked` mid-task. `MAX_LINE_BYTES`
(4096) is what keeps that true, so an over-long finding is refused rather than
written -- and the bound is enforced in `_append`, covering every writer
including the free-text `note` on a supersession.
`test_concurrent_writers_do_not_lose_or_corrupt_a_line` drives ten real
processes at it, because the guarantee is the kernel's rather than the GIL's
and a thread pool would prove nothing.

**Network mounts.** `O_APPEND` atomicity is a property of *local* filesystems,
exactly as SQLite's locking is. `knowledge/` lives in the git checkout beside
the code, which is local wherever the factory runs. **Do not put the checkout
on NFS or SMB.** That is the one deployment that would need a real database, or
a small local API in front of this one -- and it would be the reason to build
it, rather than the retrieval cost.

## Where a lesson should actually go

This graph is the **fourth** destination, and the weakest. In descending order
of worth:

1. **The gate** -- a check that fails on the mistake. Cannot be ignored.
2. **`fence.paths`** -- checked against the diff, so it holds whatever the agent
   believed it was doing.
3. **`notes` in the contract** -- advisory, in the prompt, capped at 20.
4. **A finding here** -- queryable, dated, cross-cell.

A rule that can be mechanised must not be filed as a finding. `remember
--destination gate|fence|note|record` records where a lesson actually went, and
the sweep names every lesson that never went anywhere, every month, until
somebody either mechanises it or says why it cannot be.

## Findings that come with the starter

A starter's graph is not empty: it holds the lessons about the mill itself that
`starter/inherited-findings.txt` lists, one id per line with a topic and a reason.
`watermill starter build` writes them (`watermill/inherited.py`) from this
repository's own findings file, which it reads and never edits, and refuses (exit 3,
the id named, nothing written) a listed id that is unknown, not factory-wide,
superseded, not active, or whose line, **as it ships**, fails the leak rules. One line
per finding in finding-id order (oldest first), so the same input is the same bytes.

Each is another factory's observation, and says so. It carries the tag `inherited`
(a tag, not a field: every reader already keeps tags) and its original `observed_at`.
The strip: `refs` is `{}`, `source_run` and `source_task` are `""`, `author` is
`human` (`agent` would read as a proposal and be hidden), `root_cause` and
`destination` are `""` (they were the author's judgements about the author's
factory). Then:

- `recall` prints "from the author's factory, observed <date>" in place of the bare
  date, inside the same line width; `--detail` says whose belief it is.
- They are never stale, and `review` counts them apart under "Inherited"
  (`review --inherited` lists them), not as findings of the user's own: they are not
  asked to be confirmed, annotated or mechanised, and they never make
  `review --check` fail, on day one or a year on.
- `watermill drop <id>` (or `--all-inherited`) drops one: it appends a `reject`
  line, deletes nothing, and refuses (exit 3, nothing written) anything that is not a
  live inherited finding, ids given together with `--all-inherited`, and a `--why` too
  long for one line. An id named twice is dropped once.

The lines of a built starter's graph are checked by `leakcheck` (rule 2a) against the
tracked list, and `python -m watermill.inherited` prints the list as sentences for the
owner to read.

## Wiring it to a run

The contract decides, and the command line overrides it for one run:

```yaml
knowledge:
  recall: true      # off for a new contract until a supervised run has proven the seam
```

```bash
./bin/watermill run my-project --max-spend 5 --max-tasks 1 --supervised --recall     # on, whatever the contract says
./bin/watermill run my-project --max-spend 5 --max-tasks 1 --supervised --no-recall  # off, whatever the contract says
```

`run` prints `recall: on (contract)` or `recall: off (command line)` at the top
so a log says which it was. A project turns it on in its own contract once a supervised run has proven it.

With `--recall` the engine writes an MCP config into **the run's own log
directory** -- never into the target repository, where it would show up in `git
status` and get the task discarded for leaving the tree dirty -- and appends
`--mcp-config ... --allowedTools mcp__watermill__*` to the agent command. The
prompt is then built from what actually got wired, so it never advertises a tool
that is not there.

**This seam met a real agent on 2026-08-30** (run `20260830-090740`), and the
first attempt failed exactly the way the paragraph below predicted: the global
`--root` was placed after the `mcp` subcommand, argparse exited before the
handshake, and the agent reported `CONNECTION_CLOSED`. Fixed in the same
review; the re-run recorded one `recall` call and one proposal. The
`grep -c mcp__watermill` check on the task JSON returns 0 on a successful run
(`--output-format json` keeps only the final result) -- `recall --usage` is the
detector. The paragraph stays because the posture was right: that is the same
status `land` had before it met a real forge and found a bug on its
first attempt. Run it supervised, on one task, and read
`runs/<project>/<run>/tasks/<task>.json` for whether the tool was called at all.

It is also the one third-party-shaped thing that is deliberately **on** the run
loop, which is only acceptable because there is nothing on the other end of it:
every call is a local file read, with no network and no port.
