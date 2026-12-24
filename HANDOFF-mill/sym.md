# Handoff — water-mill-sym

## Millstone (2026-12-24)

**Where things stand.** Pull request 352 (https://github.com/ziggyzims1-jpg/water-mill/pull/352), branch claude/mill-batch-b, head 433664b786ccb332154d868e300cad854ef29cdc, not blocked. Parts of `make verify` in four shards: guard and ruff passed, 2514 of 2514 passed; the same under the runner-like PATH with `CI=true`. Crew commits: attempted 1 / accepted 1 / refused 0. Main gained commits after the base (up to dbfd6a8); none touches a file of this work, so main was not merged. CI on the pull request was not waited for.

**What was tried and did not work.** Copying the new test file onto the base shows nothing red, because the check lives in the test file; the red is the base's test on an edited starter CLAUDE.md, plus mutations of the new one. The dated sizes measured after plain `bd init` were not kept: without the sizes they started from, today's reader would take them to mean the file shrank.

**Lessons for the graph.** Recorded in the findings worktree, each proposing a supersede.
**Findings:** f-20261224-38df443d (supersedes f-20261209-3c2d490e), f-20261224-941d0521 (supersedes f-20261208-24aebe1c) (in the session's findings pull request).

**Seams.** `over_budget(agents, claude)` in tests/instance/test_codex_starter_files.py (the one budget check, run on the overlay and on padded copies); the text of docs/CODEX.md section 6 point 1 (the stated budget); the overlay files (read only).

**Look here first.** `over_budget` and `test_the_doc_states_the_budget_the_tests_use`. The check counts CLAUDE.md although the doc says Codex counts only AGENTS.md; that is the earlier test's strictness, kept. The bound is strict: the two reaching 32,768 is a failure.

**Open questions for the human.** The doc says the files are "well under" the budget, as the bead asks; no test checks "well", only "under". The doc says the factory's tests fail at the budget, without naming the test file, which a starter does not carry.

**Follow-ups worth a bead.** None. water-mill-0sa's description still asks to re-measure the sizes in docs/CODEX.md; after this pull request there are none to re-measure.

## Bolter (2026-12-24)

**Sources.** Read at the head: `CODING_STANDARDS.md`, `CONTEXT.md` (all but a stretch in the middle that my output cut), root `CLAUDE.md`, `docs/MASTER-RULES.md` "The rules", the tag definitions at the top of `docs/CODEX.md`. `docs/adr/` (18 files): titles only, not opened; none is about doc figures or test shape. Missing: `CONTRIBUTING.md`. The previous bead's handoff and run records in the diff were not reviewed. Main has since gained three commits; none touches docs/CODEX.md or the test file.

**Blocking: none.** The [S2] tag on the budget is kept, no new statement about Codex is untagged, and no byte count of the two files is left in docs/CODEX.md. I ran the five budget and pointer tests of tests/instance/test_codex_starter_files.py in a detached worktree: 5 passed. I did not repeat the mutations or the gate.

**Advisory** (judgements; none is an auto-mill candidate)
- docs/CODEX.md section 6 point 1: "well under" is untested, only "under" is. The bead asks for those words and the figures bear them out today; no change needed unless sluice wants a margin.
- docs/CODEX.md section 6 point 1: possible gap for a starter's reader. It names only the factory's own test; the shipped `test_the_root_agents_file_fits_codexs_budget` (tests/test_codex_doc.py) does check their `AGENTS.md` against the budget. Fix: add half a sentence saying so.

**Supersedes proposed by millstone.** Neither is wrong. f-20261224-38df443d for f-20261209-3c2d490e: exact replacement, true once PR 352 is on main, so merge the findings pull request after it. f-20261224-941d0521 for f-20261208-24aebe1c: right for the pin, but drops the old line's general half (a pinned size goes red only after main is merged in, so re-measure after a merge). f-20261208-1457abea still holds re-measuring for quoted sizes and counts; its CODEX.md example is now out of date, its rule is not. No supersede proposed for it.

**Findings:** none -- no blocking finding, and the graph already holds what this review would teach.

**What failed.** My first recall by diff was refused for a missing `--repo`; run again with it, it worked.

**Run record.** /home/user/.mill-stage/water-mill/sym/agent-runs/bolter-water-mill-sym-abb6e88506fb.jsonl (staged, not committed). Crew commits: none, report-only.

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** The bead's two "done when" conditions hold on the new head, 6b930aee327adcbcbb2cc71c7db27cabecc2b612. Scope is clean: only docs/CODEX.md and tests/instance/test_codex_starter_files.py are this bead's; HANDOFF-mill/sst.md and the four run records belong to the previous bead and were left alone. No fenced or off-limits path.

**Red before green, reproduced.** On origin/main, one line added to starter/files/CLAUDE.md turns test_the_doc_states_the_measured_sizes red. On the new head, the same line added to both starter files leaves tests/instance/test_codex_starter_files.py and tests/test_codex_doc.py green, so the next bead can edit both files without touching a number.

**Mutations, each in its own worktree.** AGENTS.md padded past the budget: 4 red (the fit test, both padded-copy cases, and the shipped tests run in a built starter). `>=` made `>`: both padded-copy cases red. The check made always false: both red. The root AGENTS.md padded past the budget: the shipped test red, which proves the sentence I added. No gap found.

**Bolter's findings.** Blocking: none. Advisory 2 fixed in 6b930ae: the paragraph now also names tests/test_codex_doc.py, the check a starter's reader does have, on the root AGENTS.md alone. Advisory 1 not changed: the two files total 13,744 bytes, under half the budget; a tested margin would be a second limit nobody asked for.

**Gate on 6b930ae.** In parts: guard and ruff ok; 2514 collected, 404 + 504 + 603 + 1003 = 2514 passed, none skipped, 551 s. The runner-like run was not repeated for a one-sentence doc change; CI runs it.

**Auto-mill beads filed:** none; the bolter named no candidate and I found none.

**For the lander.** Merge the findings pull request after this one: f-20261224-38df443d is true only once this is on main. The pull request's Gate section still names 433664b. water-mill-0sa's description still asks to re-measure sizes the doc no longer holds; ignore that part.

**What failed.** Nothing was refused. Six scratch worktrees with edits in them (mut-a to mut-e, mut-base) need force to remove, so they were left in the session's scratchpad.

**Findings:** none -- the one fix was a missing half sentence, no mutation exposed a gap, and millstone's two findings already hold the lesson.

crew commits: attempted 1 / accepted 1 / refused 0

CI on 6b930ae: verify completed, success (14 minutes 5 seconds).

## Tailrace (2026-12-24)

**LANDED**

**Outcome: MERGED.** Pull request 352 is on main as squash commit eb51bc13d799b3b2a3de69b68f4f9953ddaf5dcd, from head 6b930aee327adcbcbb2cc71c7db27cabecc2b612. The merge was made before this run, reported by the master as done with the owner's leave; I confirmed it over REST and merged no pull request.

**After the merge.** origin/main merged into claude/mill-batch-b (28c69ce, no conflict), then the bead file alone (5869326), then this note and the run records, one push, no pull request. `bd close` said: "Closed water-mill-sym — Starter: docs/CODEX.md pins byte counts of the overlay files, so any edit to them breaks a test: Merged in PR #352". The import before it updated two existing issues from main's file (water-mill-dqk, water-mill-aks); no auto-export warning.

**auto-mill:** none (sluice filed none; `bd list -l auto-mill` found no issues).

**By hand.** Merge the findings pull request now that PR 352 is on main. water-mill-0sa's description still asks to re-measure sizes the doc no longer holds. Sluice's six mut-* scratch worktrees and red-sym are left in the session's scratchpad, as is this run's wt-land-352.

**Findings:** f-20261224-38df443d, f-20261224-941d0521 (millstone's, in the session's findings pull request); landing taught nothing further.

crew commits: attempted 3 / accepted 3 / refused 0 (counting the commit that carries this note).

`review --lag`, run with the findings worktree's watermill, exited 0. It listed water-mill-1lb4, 8juj, c8jj, ddgz, etza, keke, lf9i, rsbl, uskq and z3l3, not water-mill-sym. It reads the findings worktree's own handoff folder, which does not hold this note, so that absence proves nothing; the two findings above are in the worktree's findings file. Six other projects had no checkout here and were not checked.
