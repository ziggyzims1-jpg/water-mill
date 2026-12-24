# Handoff — water-mill-uskq

## Millstone (2026-12-24)

**Where things stand.** Pull request 343 (https://github.com/ziggyzims1-jpg/water-mill/pull/343), branch claude/mill-followups-b, commit 649ef3f. Full gate run in parts: 2505 passed, GATE OK. Not blocked.

`knowledge.Record.structured` is removed. Its assertions in `tests/test_knowledge.py` now use `recall.missing_structure`.

crew commits: attempted 1 / accepted 1 / refused 0

**What was tried and did not work.** Nothing was abandoned. Checking against `tasklog.ROOT_CAUSES` was set aside: it would keep a second copy of a rule only tests read.

**Lessons for the graph.** The old `not record.structured` assertion on a line with no cause and no tags held neither clause by itself; two assertions were added.

**Findings:** none -- nothing a later agent would repeat beyond the note above, and no finding described this fault.

**Seams.** `recall.build` + `recall.missing_structure`; `recall.unknown_cause` through `review.sweep` (existing tests). No red before green for a removal: mutations of `recall.py` in a second worktree turned the named tests red (table in the pull request).

**Look here first.** `_missing_structure` and its four tests in `tests/test_knowledge.py`.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None.

The mutation worktree `/tmp/claude-0/s/375563981932/scratchpad/mut-uskq` is left in place: it holds a mutated file and removing it needs a forced removal.

## Bolter (2026-12-24)

**Sources.** Used: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (list read; 0012 to 0014 cover the graph), `CLAUDE.md`, `docs/MASTER-RULES.md`, the smell baseline. Missing: `CONTRIBUTING.md`.

**Blocking: none.** The pull request says a removal has no honest red and gives a mutation table with the failing assertions instead, so "Red before green" is answered openly.

**Advisory: none.** The change removes a duplicated rule and adds none. The test helper `_missing_structure` in `tests/test_knowledge.py` is used seven times there and repeats nothing in `tests/test_review.py` or `tests/test_recall.py`.

**Checked.** No use of `Record.structured` is left in the tree; only the old notes in `HANDOFF-mill/7k7.md` name it, as history. The `PENDING` comment in `watermill/knowledge.py` still holds. `tests/test_knowledge.py`: 37 passed. Ruff is clean on both changed files. Not done: the mutations were not run again, and the full gate was not run.

**What failed.** Nothing.

**Findings:** none -- no blocking finding.

**Run record:** `/home/user/.mill-stage/water-mill/uskq/agent-runs/bolter-water-mill-uskq-add90692230c.jsonl`

## Sluice (2026-12-24)

**Verdict:** approve. The property is gone, which is one of the bead's two endings, and the pull request says why. Head 649ef3f; nothing pushed.

**Scope.** Code change is `watermill/knowledge.py` and `tests/test_knowledge.py` only; no off-limits path, no `knowledge/findings.jsonl`. The etza note and its four run records ride along on purpose.

**Red before green.** None is possible for a removal, and the pull request says so; accepted on the mutations, which I ran again myself.

**Nothing lost.** Each of the five old `structured` assertions has a `recall.missing_structure` counterpart at the same point, reading the merged cause and tags. The unlisted cause is held by `recall.unknown_cause` and its tests in `tests/test_review.py`.

**Verified.** `tests/test_knowledge.py`, `tests/test_review.py`, `tests/test_recall.py`: 142 passed; ruff clean. Mutations of `recall.py` in a second worktree, against the first two files: blank dropped, 1 red; pending dropped, 2 red; tags dropped, 2 red; every finding listed, 5 red; `unknown_cause` empty, 3 red. The blank-cause clause is held only by the assertion this change added. I did not run the full gate again; CI's `verify` on 649ef3f is a success.

**Bolter's blocking findings:** none to handle. **Auto-mill beads:** none.

**What failed:** nothing. **Not fixed, follow-ups:** none.

**Findings:** none -- no fix pushed and no gap found.

crew commits: attempted 0 / accepted 0 / refused 0

## Tailrace (2026-12-24)

**LANDED** Pull request 343, squash merge 3ebfa8448c3c0582c3d80c72eb2d93e5589194ea from head 649ef3f. The master session merged it; this run confirmed that by a read and did only the steps after the merge.

`bd close`: "Closed water-mill-uskq" with reason "Merged in PR #343". The import before it skipped 1 stale row. No auto-export warning.

No conflict: main merged cleanly into claude/mill-followups-b, and its `.beads/issues.jsonl` already equalled main's. auto-mill: none.

crew commits: attempted 3 / accepted 3 / refused 0 (merge of main, bead close, this note)

**Findings:** f-20261224-733801bb (Millstone's lesson for the graph, not yet in the graph; it waits in the findings worktree)

`review --lag`, run from the findings worktree, lists 1lb4, c8jj, ddgz, keke and z3l3, not this bead. That worktree does not hold this note, so the absence of uskq proves nothing; the finding above names the bead.

By hand: the session's findings pull request and docs pull request are the orchestrator's. The scratch worktrees are left in place.
