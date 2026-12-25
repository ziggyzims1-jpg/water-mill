# Handoff — water-mill-tby

## Millstone (2026-12-25)

**Where things stand.** Branch `claude/mill-batch-c`, head e9f3364, PR #374
(https://github.com/ziggyzims1-jpg/water-mill/pull/374), base main 39d49b7. One push.
Only `docs/STATUS.md` changed (plus the five files of the previous bead that ride along).
Full `make verify` on e9f3364: 2663 passed, exit 0 (15m56s; 18m51s on the run before the
edit). The five test files that read or scan the page: 290 passed. Not blocked. Not merged.
The bead was claimed in the local database only. Deviation from the role file: I edited and
committed in the main checkout `/home/user/water-mill` (already on the session branch), not in
a separate worktree. The tree is clean and equals the pushed head.

**crew commits:** attempted 1 / accepted 1 / refused 0.

**What was tried and did not work.** The roadmap and counters numbers about
zimmy-life-tracker cannot be re-measured here (no checkout), so they are dated, not
refreshed. The shallow clone does not allow dating them from the log; `HANDOFF.md` and
`HANDOFF-2026-08-28.md` date 47, 24, ~1m31s and 373. Running `watermill.landed.read` on the
session branch counts one more note than on `abcb895`, so counts were taken in a detached
worktree of `abcb895`. `main` moved to 39d49b7 during the work; not merged in (merges
cleanly, numbers name `abcb895`).

**Lessons for the graph.** See the two findings.
**Findings:** f-20261225-b135ccbf, f-20261225-b2dc49e4 (in the session's findings pull request)

**Seams.** None; docs-only.

**Look here first.** `docs/STATUS.md`: "In one paragraph" and the Actual column. Check the
words "last recorded", which mean not re-checked.

**Open questions for the human.** The nine in the PR body (annotation of the two tasks;
nights run; whether "nights run: 0" still holds; what is next; the trial in the separate
repo; testers; the "not started" items; the escalation format; re-measuring Zimmy rows).

**Stale or contradicting sentences outside scope** (line numbers at e9f3364; each a
follow-up candidate):

- 102: "**Water Mill has never driven a real agent.**"
- 113: "Nothing else in the review block has." (not checked; reads as of its date)
- 128-133: "**The knowledge surfaces exist and hold nothing.**" ... "but every one of them is empty, because a note is written after a task goes wrong and no task has run."
- 145: "**The graph holds its first sixteen human-written findings (2026-08-30).**" (dated; the `author` field cannot show who typed one)
- 177: "master of the shared files (today only the four crew agents)"
- 181: "Nobody has run `sync` against a real repo yet" (HANDOFF-mill/crz.md records one accidental sync pull request on water-mill, closed)
- 192: "Not yet synced to sibling repos: that is the owner's `watermill sync` step." (not checkable here)
- 229: "Not run: real crew agents, a real pull request, `/mill` as a slash command, and Codex." (crew agents, pull requests and one Codex run are recorded)
- 239: "Not yet run by a real session end to end" (findings pull requests are in the log)
- 244: "no real session has proposed one yet" (commit 9b31d58 on main names 2 proposed supersedes)
- 446: "Every number that should be climbing and is currently zero."
- 459: "| Findings in the context graph | **1,113** (13 of them superseded in the 2026-12 sweep) |" (1,940 and 32 on abcb895)
- 485-486: "Both are empty right now, and the counters above stay at zero until one task has been watched and named." (not all counters are zero)
- Row "First-run command" (long row, not edited): "anything in Codex" is said of one Mac screenshot; read alone it can seem to contradict the Codex run of 2026-12-09.

**Follow-ups worth a bead.** One bead to refresh "What is not" and "Counters" from the list
above. `CLAUDE.md` was not changed: no sentence in "Where things are" became false.

## Bolter (2026-12-25)

Report-only review of PR #374 at e9f3364, `docs/STATUS.md` only. No commits.

**Sources:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (18), `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`. No tracked document states a rule on sentence length or prose style, so readability is advisory.

**Blocking**

1. `docs/STATUS.md`, "In one paragraph": "**the crew** (millstone, bolter, sluice, tailrace): sessions that take one bead to one pull request". `CONTEXT.md` defines Crew as "The four agents that take a bead to a landed change, in order", and lists "session" under _Avoid_ for Agent run. Fix: "**the crew**: four agents (millstone, bolter, sluice, tailrace) that take one bead to a landed change, in that order".

**Advisory** (judgements, none blocks)

1. "Practice project" row: "The one run of a real agent on this practice project that this repository records was in Codex". The same page's `mill` skill entry (lines 218-229) records two dry walks by a fresh Claude Code session in a built starter's example project. Fix: "The one run of the four roles on this practice project ...".
2. Lines 13-15: the banner says every row down to "The context graph" was refreshed. The "First-run command" row was not, and still says "no Codex step has been run". Fix: name the rows not re-checked (First-run command, Shipping, Publishing).
3. "In one paragraph" is 311 words on many subjects in one block (186 before). Fix: four short paragraphs: the engine and its two tasks; the crew and the graph; the starter, Codex and the trial; what is unmeasured or unknown. Say what a bead is, and date the two tasks (2026-08-26, 2026-08-27): "since then" has no date before it.
4. "A session ends with one findings pull request": `CONTEXT.md` adds "when it recorded a finding". Add it.
5. Possible Duplicated Code: 1,940 and 32 stand in the paragraph and in the graph row; the three releases copy `starter/released-commits.txt`, which calls itself the data. Fix: keep each number in one place; in the paragraph give the count of releases and the file's name.
6. "Last recorded" is defined as this page dated 2026-08-28, but the graph row uses it for a run of 2026-08-30. Fix: "as recorded on 2026-08-30".
7. "as 'What is not' records": that section has metrics and pricing, not cell one ("Counters" has cells sold: 0). Fix: name both sections.
8. `docs/calibration/zimmy-life-tracker.md`, cited as evidence, says "Status: not run" and "Nothing has run", against two recorded tasks. Add it to the follow-up list.
9. "one default session": the glossary's Trial entry says "one default Claude".

**Checked and sound:** 1,940 findings, 32 superseded, 599 with a crew role, `author` `human` on all; three releases and the quoted words; 6 projects; 4 cores; both trial batches cancelled by the owner (the first in the epic's settled decisions, the second in `docs/TRIAL.md`) with no live ledger; the 2026-08-26 figures (24 paths, 47 tasks, ~1m31s) in `HANDOFF.md`. Nothing private found; no choice wrongly given to the owner.

**What failed:** one of my shell calls waited on standard input and I stopped it; nothing changed. The gate was not run. `landed.read` gives 140 on the branch, which adds one LANDED note, so 139 on `abcb895` fits; I did not run it on `abcb895` itself.

**Findings:** none -- the glossary slip is a single wording, not a repeatable trap.
**Run record:** /home/user/.mill-stage/water-mill/tby/agent-runs/bolter-water-mill-tby-a0b5881ce2c8.jsonl

## Sluice (2026-12-25)

**Verdict: approve after fixes.** PR #374, head 4df18c4 (one commit, `docs/STATUS.md` only; the PR's other five files are the previous bead's, on purpose). Docs-only, so no red-before-green. Scope holds: phase names, the "Plan" column, "What is not", "Counters", "The next unit of progress" and `CLAUDE.md` are untouched; nothing in the diff is fenced or off limits. Not merged.

**Bolter's blocking finding:** fixed in 4df18c4; the crew is "four agents ... that take one bead ... to a landed change, in that order".
**Bolter's advisories:** 1 to 7 and 9 taken. 5 went a little further: the releases are a count and the file's name, and the graph numbers stand in the row only. 8 is in the follow-up bead.

**What else I found and fixed (4df18c4).**
- "Zimmy's merge gate" cited `HANDOFF.md` for the list of steps. The file carries the ~1m31s and that CI runs exactly `make verify`, not the steps. The steps now say "last recorded".
- "nothing on `abcb895` builds them" (Falsifier, Boundary Falsifier, ranked docket) cannot be shown by a search. Now "no tracked file on `abcb895` but this page names them", which `git grep` confirms.
- "No project's contract is tracked here" was too wide: `scripts/make-example.sh` writes one, `watermill/scaffold/watermill.yaml` is a template, and tests hold samples. Now "No registered project's contract".
- The graph row did not say that run 20260830-090740 was a proof run on a throwaway clone and that it escalated (`HANDOFF.md`). It does now.

**Checked independently, in a detached worktree of abcb895.** 139 LANDED (`watermill.landed.read`), 1,940 findings, 32 superseded (`knowledge.read`), 599 with a crew `recorded_by`, `author` `human` on all, 8 root causes, 6 projects, 8 empty calibration rows, 3 releases, 4 cores. No judgement on either calibration task in any tracked file, beads and graph included. Both trial batches were the owner's cancellations (the epic's settled decisions; `docs/TRIAL.md`), and no live ledger is tracked. "Phase-3 work, arrived early" rests on the Phase 3 "Plan" cell. A test exists for each cap and each discard path named in the two rows between the refreshed ones.

**Gate.** Full `make verify` on 4df18c4: 2663 passed in 17m05s, exit 0.

**What failed or was not done.** Nothing about zimmy-life-tracker can be re-measured here. The gate's own time varies (18m51s, 15m56s, 17m05s); the page keeps the first, "about 19 minutes", measured on `abcb895`'s code. No mutation tests: no code.

**For the lander.** `main` moved to 8a57811 without touching `docs/STATUS.md`; not merged in. Wait for `verify` on 4df18c4.

**Follow-up:** water-mill-4k0q (P3, task, not auto-mill, no `starter` label: it is about the owner's own page). Its items 14 and 15 need the owner; the others do not. No auto-mill beads.

**Findings:** f-20261225-6370efd4, f-20261225-69eed913, f-20261225-408ecf88 (in the session's findings pull request)

crew commits: attempted 1 / accepted 1 / refused 0.

## Tailrace (2026-12-25)

**LANDED** -- MERGED. PR 374 was merged by the master session with the owner's leave, not by tailrace, as squash commit 7c663ea34919062902e1d3d19e418bdb0db3d376 from head 4df18c40de20f61ceabc1f8aa20f52e8e722f54c, the head sluice approved. Confirmed through the REST API (merged, merge sha, head). Tailrace ran only the steps after the merge.

**CI.** The `verify` check on that head is completed/success: https://github.com/ziggyzims1-jpg/water-mill/actions/runs/51746876298/job/159970494013

**Bead.** `bd close` said: "Closed water-mill-tby ... Merged in PR #374". No auto-export warning. The import first said "1 stale skipped" and updated water-mill-b64, water-mill-6bq and water-mill-qrwz to closed in the container's database. Block B's guard named water-mill-tby alone, 1 line added and 1 removed.

**Branch.** origin/main was merged into claude/mill-batch-c in a scratch worktree with no conflict (the tree then equalled main's), then the bead close and these notes were committed on top. No pull request opened or merged by tailrace. The bead close reaches main through beads-sync; the note and run records wait for the session docs pull request.

**auto-mill:** none (`bd list -l auto-mill` finds no open one). Follow-up: water-mill-4k0q (P3, open, already on main's bead file, not run).

crew commits: at the time of writing, attempted 2 / accepted 2 / refused 0 (the merge of main and the bead close); the docs commit that carries this note is counted in tailrace's report.

**Findings:** f-20261225-b135ccbf, f-20261225-b2dc49e4, f-20261225-6370efd4, f-20261225-69eed913, f-20261225-408ecf88 (committed in the findings worktree, not yet merged; landing taught nothing new)

**By hand:** the session's findings pull request is the session's last step, and only a person merges it.

`review --lag`, run in the landing worktree (exit 0), lists this bead among others, as expected while the findings pull request is not merged:

    - water-mill-tby [water-mill] landed 2026-12-25: HANDOFF-mill/tby.md
