# Handoff — water-mill-sst

## Millstone (2026-12-24)

**Where things stand.** Branch `claude/mill-batch-b`, PR 349 (https://github.com/ziggyzims1-jpg/water-mill/pull/349), head 403793d. `make verify` on the committed tree: 2511 passed, exit 0, 13:55. PR checks not read. Not blocked. Run record staged in `agent-runs/` beside this note.
crew commits: attempted 1 / accepted 1 / refused 0

**What was tried and did not work.** Saying that `AGENTS.md` carries the root `CLAUDE.md` for any checkout: false in the factory, where root `AGENTS.md` holds bd's text only. Importing `tests/test_starter_guide.py` by hand needs `PYTHONPATH=.:tests`.

**Lessons for the graph.** The pair rule between `AGENTS.md` and `CLAUDE.md` is the starter's only.
**Findings:** f-20261224-74eac076 (in the session's findings pull request)

**Seams.** None; docs-only, no test added or changed, so no red run.

**Look here first.** `docs/CODEX.md`, row T4 in section 3.1. One line changed. The source tags and the sentence on the 2026-12-09 run are as before.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None.

## Bolter (2026-12-24)

Reviewed PR 349 at 403793d: one line, row T4 of `docs/CODEX.md`.

**Sources.** Used: `CODING_STANDARDS.md`, `docs/adr/`(index; none governs this row), `CONTEXT.md`, root `CLAUDE.md`, `docs/MASTER-RULES.md`, and the evidence-tag rule at the top of `docs/CODEX.md`. Missing: `CONTRIBUTING.md`.

**Blocking:** none. The tags ([S1] [S2] [answer]; to be tried [repo]) and the sentence on the 2026-12-09 run are unchanged. The added sentences state facts about this repository's files, not about what Codex did. Checked by reading: section 6 point 1 says what the row cites it for, and the factory's root `AGENTS.md` does not carry the rules of its `CLAUDE.md`.

**Advisory.**
1. Possible Duplicated Code (a sentence kept in two docs): `starter/files/docs/START-HERE.md` lines 465-467 still quote the old first message, "Read `CLAUDE.md` and the `CLAUDE.md` of every folder you touch", and cite row T4 for it. The row no longer holds that wording. The advice is not wrong there: that passage is about a user's own project, where T4 also asks for the root file. Fix: use T4's wording for a project ("Read the `CLAUDE.md` of every folder you touch and the root `CLAUDE.md`"), keeping "(to be tried; row T4 of `docs/CODEX.md`)". Outside this bead's scope (row T4 only). [auto-mill candidate]
2. Judgement, readability: the new sentence stacks "elsewhere", "included" and "unless". Possible fix: two sentences, "Anywhere else, add ... . You can leave that out only if you have seen that its `AGENTS.md` carries the same rules."

**What failed.** Nothing. Not run: the test suite (sluice verifies).

**Findings:** none -- no blocking finding, and the trap behind advisory 1 (search every shipped doc for a repeated claim) is already f-20261209-e7112b7a.

**Run record:** `/home/user/.mill-stage/water-mill/sst/agent-runs/bolter-water-mill-sst-a74e02fbeaf8.jsonl`
crew commits: attempted 0 / accepted 0 / refused 0

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** PR 349, head 07f85e6 (reviewed at 403793d). Row T4 now asks for the root file by default and names the starter as the exception, which is what the bead asked for.

**Red before green.** docs-only: one line of `docs/CODEX.md`.

**Bolter's findings.** No blocking ones. Both advisories resolved by one change, commit 07f85e6: the old quoted first message is the default again, so `starter/files/docs/START-HERE.md` (which quotes it and cites row T4) is in step without an edit, and the "elsewhere / included / unless" sentence is gone.

**Auto-mill beads.** None filed; nothing is left of either advisory.

**Verified.** Scope: only `docs/CODEX.md` changed, one line, no fenced or off-limits path. The source tags and the 2026-12-09 sentence are identical to main's. `pair_problems` from `tests/test_starter_guide.py` finds no difference for the starter's two files and a difference at paragraph 1 for the factory's own, so both statements in the row are true. Nothing in the row says Codex was seen doing anything new.
Gate on the final tree, in part: guard ok, lint clean, 262 passed in the seven test files that read these docs or build the starter. The full suite was not run locally on this head; the pull request's `verify` check ran it and succeeded.

**What failed.** Nothing. No mutation test: there is no code or test in the change.

**For the lander.** The pull request description still describes the first wording; its substance (root file by hand except in a starter) holds. Main gained only findings commits since the branch was cut.
**Findings:** none -- the trap behind the fix (a changed sentence quoted in another shipped doc) is already f-20261209-e7112b7a
crew commits: attempted 1 / accepted 1 / refused 0

## Tailrace (2026-12-24)

**LANDED.** Outcome: MERGED. PR 349 was squash-merged before this run, by the master with the owner's leave (as the launch prompt says), as c303a92744d153fa960bd07d0e5d3b72303b7a70 on main from head 07f85e674d36045f065c68f579f039e76aa45eec. Both shas confirmed with the REST API. This run merged no pull request and did the after-merge steps only.

**Bead.** `bd close` said: "✓ Closed water-mill-sst — docs/CODEX.md row T4: AGENTS.md now carries CLAUDE.md's text: Merged in PR #349". No auto-export warning. The import of main's bead file before it also said "1 stale skipped" and updated water-mill-hifi from open to closed in this container's database; only water-mill-sst's line is in the bead commit.

**Conflicts.** None: origin/main merged cleanly into `claude/mill-batch-b`, and the merged tree matched main's.

**auto-mill:** none (`bd list -l auto-mill` lists no issue).

**By hand.** Nothing for this bead. The bead commit is for beads-sync to carry to main; the note and run records wait on `claude/mill-batch-b` for the session docs pull request.

**What failed.** Nothing.

**Findings:** f-20261224-74eac076 (millstone's, in the session's findings pull request); landing taught nothing new.
crew commits: attempted 3 / accepted 3 / refused 0
`review --lag` (run from the findings worktree's command) does not list water-mill-sst. It reads the findings worktree's own handoff folder, which does not hold this note, so that absence proves nothing; the finding was checked in the findings file, where f-20261224-74eac076 names water-mill-sst. It lists ten beads of other sessions (1lb4, 8juj, c8jj, ddgz, etza, keke, lf9i, rsbl, uskq, z3l3), read against a findings file cut before those sessions' findings merged, as far as I can tell; not checked further.
