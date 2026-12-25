# Handoff — water-mill-qrwz

## Millstone (2026-12-25)

- **Where things stand:** pull request 371 (https://github.com/ziggyzims1-jpg/water-mill/pull/371), head 1ba55fb on claude/mill-batch-a2. `make verify` 2661 passed (1088s); runner-like 2661 passed (1085s). Not blocked.
- **What was tried and did not work:** no approach was abandoned. A comparison with copies of factory notes placed in two other projects' folders appended 6 lines on the second sweep, the same with base and new code: projects with different names share `crew:<bead>` keys.
- **Lessons for the graph:** a registered project may be called water-mill, so name-keyed maps must append; a handoff row is keyed by bead id alone, so two notes with one id re-append.
- **Findings:** f-20261225-0420397c, f-20261225-53f914a7 (in the session's findings pull request)
- **Seams:** `agents sweep` (what reaches runs/agents.jsonl), `recorded.collect`, `sessionlog.repo_name` and `_anchored` (a name with two checkouts). Red on 980a3be: 7 failed, 146 passed. Failing checks and causes: recorded lines read as `[]` (assignment replaced the list); session projects `factory`, `x` (dict.update replaced the path); log bytes differ after a second sweep (one key for two notes).
- **Look here first:** `watermill/crewlog.py`, `collect` and `PROJECT_MARK`. One existing test's expected key changed to `@project`.
- **Compared:** scratch copy of the 980a3be tree with frozen transcripts, fresh and existing log: same output, 619 lines, 619 rows (scripts in the scratchpad, `q/cmp.sh`).
- **Open questions for the human:** none.
- **Limits:** `agents record` still writes `detail.crew_key` as `crew:<bead>` for a run in such a project (recorded.build knows only the remote's name); no reader joins on it.
- **Follow-ups worth a bead:** two notes naming one bead id, in one folder (confirmed: 2 lines appended on every sweep) or in two differently named projects, still share a key.
- **Order of the sign-off:** `agents whoami` was run after the pull request was opened, not early.
- **Main:** moved to 342a171 before the push, in no file this change touches; not merged.
- crew commits: attempted 2 / accepted 2 / refused 0.

## Bolter (2026-12-25)

- **Read at:** 1ba55fb, the bead's own diff from 980a3be. Report-only: nothing pushed, no worktree made, no test run.
- **Standards sources:** CODING_STANDARDS.md, CONTEXT.md, the 18 files of docs/adr/ (0018 opened, the others by title), CLAUDE.md, docs/MASTER-RULES.md. Missing: CONTRIBUTING.md.
- **Blocking:** none.
- **Advisory:**
  1. Possible Speculative Generality, `watermill/sessionlog.py` (`Checkouts`, `_checkouts`). The one production caller that passes `known` (`cli._sweep_sessions`) always passes lists; the form with one path is used only by tests. Fix: make `known` a list of (name, path) pairs, the shape `recorded.collect` and `landed.sources` already build, drop the alias and the helper, and change the tests that pass a dict. [auto-mill candidate]
  2. Stale docstring, `watermill/recorded.py`, `collect`: "Recorded lines per checkout" and "listed under the checkout that holds it" (and the comment above `winners`) are not true when two checkouts share a name; lines are listed per project name. Fix: say "per project name" and "under the name of the checkout that holds it".
  3. Incomplete sentences: `docs/OBSERVABILITY.md` line 184 ("key `crew:<bead>`") and `watermill/sessionlog.py` lines 74-76 give the old key as the only one. Fix: point to the envelope's description of `key`, or add "(with `@project` after it for a project called water-mill)".
- **The changed passage in docs/OBSERVABILITY.md:** no bead id and no finding id, and true in a starter, whose factory is called water-mill too.
- **What failed:** nothing.
- **Findings:** none -- no blocking finding, and the traps here are already recorded by millstone.
- **Run record:** /home/user/.mill-stage/water-mill/qrwz/agent-runs/bolter-water-mill-qrwz-a6f87627f237.jsonl
- **For sluice, about a millstone finding not on main yet:** f-20261225-53f914a7 says a handoff row "is keyed by the bead id alone". After this change that is not quite so (a project called water-mill gets `@project`). The rest of the sentence holds.

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** The three places now keep both sets of records. Head 4d255a3 (f586802 and 4d255a3 are mine, one push).

- **Scope:** only what the bead names, its tests and `docs/OBSERVABILITY.md`; no off-limits file, no `knowledge/findings.jsonl`. The 3472 note and its four run records ride here on purpose.
- **Red before green, reproduced:** the four test files of 1ba55fb on 980a3be: the seven failures the pull request lists, 157 passed.
- **Bolter:** no blocking finding. Advisory 1 agreed and done here: `known` is a list of (name, checkout) pairs, and `Checkouts` and `_checkouts` are gone from `watermill/sessionlog.py`. Advisory 2 (`recorded.collect` docstring and comment) and 3 (`docs/OBSERVABILITY.md`, `sessionlog.py` docstring) fixed.
- **Gate on 4d255a3:** `make verify` 2661 passed, 886 s. The runner-like gate was not run again here. The `verify` check on that head is green.
- **Mutations:** ten, one at a time, in a second worktree, over the three changed code places; all caught, and the unchanged code passed 164.
- **With no such project:** 980a3be against 4d255a3, sessions included, on a fresh and an existing log, with one registered project present: printed output, log lines without `recorded_at` and rows the same; a second sweep added nothing.
- **With such a project** and one bead noted in both folders, whole sweep three times: base logged 156, 158, 160 lines and no recorded line; this code 625, 625, 625, with all 473 recorded lines.
- **What failed:** my first commit (f586802) left one test helper passing a dict, so six tests in `tests/test_sessionlog.py` failed. The clean control of the mutation run showed it; that gate run was stopped, 4d255a3 fixes it, and the mutations were run again.
- **Not fixed, as millstone says:** two notes with one bead id in one folder, or in two projects with different names, are appended again on every sweep; `agents record` still writes `detail.crew_key` as `crew:<bead>` in such a project.
- **For the lander:** the pull request text still says `sessionlog` accepts one path or a list and gives the gate of 1ba55fb; the squash message should say pairs. Main moved to cc602b9 in no file of this pull request, so it was not merged in; the merge has no conflict.
- **Auto-mill beads filed:** none; the one candidate was done here.
- **Findings:** f-20261225-6ec82a08 and f-20261225-4f3025f9 replace f-20261225-0420397c and f-20261225-53f914a7, which were removed before reaching main (the ids in the sections above are the old ones); f-20261225-e6d04128 is mine.
- crew commits: attempted 2 / accepted 2 / refused 0.

## Tailrace (2026-12-25)

**LANDED** (MERGED). Pull request 371 is squash commit ec38772e4fde5f9fc8b6d01cfc2ef72685eb01b9, from head 4d255a3. The master session merged it with the owner's leave; tailrace merged and opened nothing and did the steps after the merge only.

- **Out of date in the pull request's text:** it says sessionlog's `known` takes one path or a list, but it is a list of (name, checkout) pairs; and it gives the gate counts of 1ba55fb, not of the merged head.
- **Old finding ids above:** the millstone and bolter sections name f-20261225-0420397c, replaced before reaching main by f-20261225-6ec82a08, and f-20261225-53f914a7, replaced by f-20261225-4f3025f9.
- **Bead:** closed with "Closed water-mill-qrwz ... Merged in PR #371". The import left one stale row skipped (known) and updated three other beads to closed from main's file; only this bead's line is in the closing commit.
- **Main into the session branch:** merged cleanly, no conflict.
- **Conflicts:** none. **auto-mill:** none.
- **Findings:** f-20261225-6ec82a08, f-20261225-4f3025f9, f-20261225-e6d04128. They are in the session's findings worktree, uncommitted and not yet on main. Landing taught nothing new, so tailrace recorded none.
- **`review --lag`** (session branch worktree, exit 0): it lists water-mill-qrwz among 13 beads, "landed 2026-12-25", as expected while the findings are not merged. Six registered projects have no checkout here and were not checked.
- **By hand:** the session's findings pull request and its docs pull request.
- crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main, the bead close, this note with the run records).
