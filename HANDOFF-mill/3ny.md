# Handoff — water-mill-3ny

## Millstone (2026-12-25)

**Where things stand.** Pull request 380 (https://github.com/ziggyzims1-jpg/water-mill/pull/380), branch `claude/mill-batch-a2`, head `7bfff54`. Not blocked. Guard, lint and all 2692 tests passed, normal and runner-like, run in 4 shards (longest 647 s and 650 s). `origin/main` moved after the branch point (handoff and run record files only), so it was not merged.

**What was tried and did not work.** Nothing abandoned. A plain `git worktree remove` refused the red-on-base worktree because of the copied test files; it was left in place.

**Lessons for the graph.** Nothing a later agent would repeat.
**Findings:** none -- the change was direct and nothing surprised.

**Seams.** `watermill review` through `cli.main` (what a person sees and the exit code); the `review` rows in `tests/test_exit_codes.py` (refusals exit 3, write nothing). Red before green is in the pull request.

**Look here first.** `_render_inherited` and `render` in `watermill/review.py`. The new tests are appended to `tests/test_inherited.py` so that they ship in the starter; no existing line there changed (its module docstring still says inherited findings are "listed apart").

**Open questions for the human.** The count sentence reads "counted below" by default and "listed below" with `--inherited`; the flag's name and its refusal beside `--check`, `--lag`, `--record` were my choice.

**Follow-ups worth a bead.** `docs/AI.md`, "The monthly sweep", does not mention `--inherited`; no sentence there became false, so it was not edited.

crew commits: attempted 1 / accepted 1 / refused 0

## Bolter (2026-12-25)

Reviewed `a395634..7bfff54` on pull request 380.

**Sources.** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (18 files), root `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Blocking: none.**

**Advisory** (judgement, does not block).
- Incomplete lists of the forms of `review`: `docs/KNOWLEDGE.md:314-317` (the block naming each form) and `docs/AI.md:433-437` ("The monthly sweep": the forms, what `--record` is refused beside, "All four refuse") both leave out `--inherited`. Nothing there became false, but both read as full lists, and `--inherited` refuses the same way. Fix: add `watermill review --inherited   # list the findings that came with the starter` to the block; in `docs/AI.md` name `--inherited`, say it is refused beside the other three, and make "All four" "All five". [auto-mill candidate]

**Checked and right.** The changed sentences in `docs/KNOWLEDGE.md`, `CONTEXT.md`, the starter guide and the starter's `knowledge/README.md` are needed and true. The changed lines hold no bead or finding id. No other false sentence found in canon, root `CLAUDE.md`, `README.md` or the rest of the guide. The default output tells a person how to get an id: the line naming `review --inherited` sits just above `drop <id>`; an id taken from that list was dropped and the count went from 70 to 69. In a built starter, `--inherited` equals the base code's `review` output byte for byte; this factory's own output is unchanged. `--inherited` beside each of the other three exits 3. No existing line of `tests/test_inherited.py` changed.

**Not checked.** The full gate, the red-before-green run, a runner-like run. The CI check was still in progress when read. I ran four test files (219 passed) and lint on `watermill` and `tests`.

**What failed.** Nothing.

**Findings:** none -- no blocking finding, and no repeatable trap.

**Run record:** `/home/user/.mill-stage/water-mill/3ny/agent-runs/bolter-water-mill-3ny-ae85295859df.jsonl`

crew commits: attempted 0 / accepted 0 / refused 0 (report-only)

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Pull request 380, head `22acf9c` (one commit of mine on `7bfff54`). The bead is met: `review` prints the count, how to list them and the drop command; `review --inherited` lists them; `review --check` is unchanged; a factory with none prints what it printed before. Nothing out of scope or fenced was touched.

**Red before green, reproduced.** Base `a395634` in a second worktree: unchanged tests 113 passed, then with the new test files 9 failed, 113 passed, for the reasons the pull request gives.

**Bolter's findings.** No blocking ones. The advisory was fixed here instead of filed: `docs/KNOWLEDGE.md` and `docs/AI.md`, "The monthly sweep", now name `--inherited`, what it is refused beside, and that all five forms refuse on a missing file. Auto-mill beads: none.

**Verified myself.**
- This factory, base code against new code on the same root: `review`, `--lag` and `--check` identical byte for byte, same exit codes; `--inherited` equals plain `review`.
- A built starter (70 inherited): `--inherited` equals the old `review` byte for byte; `--check` and `--lag` identical, exit 0; the three refused pairs exit 3 and leave the findings file unchanged; a missing findings file is refused, exit 3, and not created.
- The same starter with two old findings of its own: the sections that need a decision come first and are unchanged, then the count; `--inherited` equals the old output; `--check` is the same line and exit 1. After `drop --all-inherited`, both forms equal the old output and no heading is left.
- 25 mutations of `_render_inherited`, `render` and the refusal in `cmd_review`, one at a time, after an unchanged control run (122 passed). 22 failed the tests at once.

**What failed.** Three mutations stayed green: the explaining paragraph replaced, the blank line after the list removed, and the width each finding is cut to changed. So nothing held "the list as before". Fixed with one appended test in `tests/test_inherited.py`, `test_the_inherited_section_is_exactly_this_in_both_forms`; all 25 now fail. No existing line of that file changed.

**Gate on `22acf9c`,** in parts: guard and lint, then all 2693 collected tests in four shards at once: 620 + 580 + 764 + 729 = 2693 passed (longest 590 s). I did not run it runner-like; the check on the pull request does that.

**For the lander.** `origin/main` moved during the review (beads, handoffs, run records, `docs/CODEX.md`); it touches no file of this pull request, so it was not merged in. The pull request's text gives the counts for `7bfff54` (2692), one test fewer than now.

**Not fixed.** The docstring at the top of `tests/test_inherited.py` still says inherited findings are "listed apart"; that file's existing lines were to stay as they are. No follow-up bead needed.

**Findings:** one, `f-20261225-6df330ec`, in the findings worktree, not committed.

crew commits: attempted 1 / accepted 1 / refused 0

**Check on `22acf9c`:** `verify`, success. **Worktrees left** (a plain remove refused them for a linked `.venv` or test edits): `wt-rev-380`, `wt-mut-380`, `wt-base-380` in the session scratchpad.

## Tailrace (2026-12-25)

**LANDED** (MERGED). Pull request 380 was merged by the master session with the owner's leave, before this run: squash commit `392b131d318cd01313e9ef07ac78e1ee683395be`, from head `22acf9cc6820f34a7b8e4161b16b1fd1b47415d4`. I confirmed that with one read and did the after-merge steps only.

**Bead.** `✓ Closed water-mill-3ny — review: print inherited findings as a count, not one line each: Merged in PR #380`. The import skipped one stale line, which is known. No auto-export warning.

**Session branch.** `origin/main` merged into `claude/mill-batch-a2` cleanly, with no conflict. The step that takes main's bead file by hand was skipped, as told. The close commit changes only this bead's line.

**auto-mill:** none.

**Conflicts resolved.** None.

**Left to do.** The bead close goes to main by beads-sync. This note and the run records wait on the session branch for the session docs pull request. The finding goes with the findings pull request, which a person merges.

**Worktrees left.** `wt-close-3ny` in the session scratchpad, besides those named above.

**Findings:** f-20261225-6df330ec (sluice's). Landing taught nothing new.

**review --lag.** Run from the session branch's worktree through the findings worktree's `watermill`: exit 0, six beads listed (`3te`, `8kw3`, `8rb`, `dqk`, `sst`, `sym`), not this one. That copy does not hold this note, so its silence on `3ny` shows nothing. With `--root` on the session branch's worktree: exit 0, `water-mill-3ny` is listed with others, as expected while its finding is not on main.

crew commits (tailrace): the merge of main and the bead close accepted, then this note's own commit; refused 0 up to here.
