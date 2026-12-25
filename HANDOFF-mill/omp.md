# Handoff — water-mill-omp

## Millstone (2026-12-25)

**Where things stand.** Branch `claude/mill-batch-c`, pull request 366 (https://github.com/ziggyzims1-jpg/water-mill/pull/366), head `4815733`. Only the publish half of the bead, as narrowed by the master of this session; `WORKSHOP_DEFAULT` in `watermill/sync.py` is untouched and left for the owner. The bead stays open. `make verify` on `4815733`: passed, 2639 tests, none failed or skipped. `tests/test_publish.py` under the `tests/runner_path.py` PATH: 54 passed. Not blocked. Main moved during the work; none of its new files is one this bead changes, so it was not merged.

**What was tried and did not work.** An earlier millstone was cut off by a usage limit after its one local commit. This one read the commit, found it right and kept it as it is; its gate log and draft body were not reused. Nothing else was abandoned.

**Lessons for the graph.** A test that asserts a private app name is absent has to derive the name, because a line that spells it is counted against `starter/name-baseline.txt`.
**Findings:** f-20261224-3e48c65a (recorded by the earlier millstone; in the session's findings pull request)

**Seams.** `watermill publish` through `cli.main`, URL unset, key set, runner faked: it is what a person reads and nothing can be sent. Red on `8fd4b70`: `assert 'zimmy' not in ...`, 1 failed, 53 passed.

**Look here first.** `credentials` in `watermill/publish.py`; `test_no_url_is_a_refusal_naming_the_variable` in `tests/test_publish.py`. The message still shows the app's name inside the variable `ZIMMY_URL`, and the test allows exactly that. The baseline drop (13 to 12) is required: with 13 the leak check is red.

**Crew commits.** attempted 1 / accepted 1 / refused 0 (the one commit is the earlier millstone's; this one made none, and saw no record of a refusal).

**Open questions for the human.** What a neutral workshop default should be (the other half of the bead).

**Follow-ups worth a bead.** Messages in `watermill/publish.py` that still name the app: "Zimmy answered <code>: ..." (two places), "could not reach Zimmy: ...", "Zimmy timed out after ...", and the no-key refusal "Mint an admin key in Zimmy's Settings ...".

**Left behind.** Scratch worktrees `red-omp` (earlier millstone's), `omp-red2`, `omp-base2` under the session scratchpad hold copied or edited files; see the report for which were removed.

## Bolter (2026-12-25)

**Reviewed.** Pull request 366, head `4815733` against `8fd4b70`: `watermill/publish.py`, `tests/test_publish.py`, `starter/name-baseline.txt`. The `water-mill-zsi8` handoff note and run records also on the branch were left out, as told. Nothing pushed; no tests run by this role.

**Sources.** Used: `CODING_STANDARDS.md`, `CONTEXT.md` and `docs/adr/` (0016 is the one that bears on publish), `CLAUDE.md`, `docs/MASTER-RULES.md`, the header rules of `starter/name-baseline.txt`. Missing: `CONTRIBUTING.md`.

**Blocking: none.** Checked in particular: the refusal still exits 3 and sends nothing; the test sits at the command-line seam and still states `ZIMMY_URL` literally; the baseline number falls, never rises; the commit is a conventional commit; the pull request shows red before green. No shipped doc quotes the old message (only `HANDOFF-mill/r3j-3.md`, a dated record, does).

**Advisory: none.** Millstone's list of other messages in `publish.py` that name the app is outside the narrowed scope and is not repeated here as a finding.

**What failed.** Nothing.

**Findings:** none -- no blocking finding, so no repeatable trap to record. f-20261224-3e48c65a (millstone's) agrees with the diff and with the baseline file's own header.

**Crew commits.** None: this role makes no commit.

## Sluice (2026-12-25)

**Verdict.** approve. Pull request 366 at `4815733`, nothing pushed by this role. Judged against the half the master of this session narrowed the bead to; the pull request text says which half, whose narrowing it is, and that the bead stays open.

**Red before green.** Reproduced: the new `tests/test_publish.py` on `8fd4b70` gives 1 failed, 53 passed, on the app's name in the old message. The import was checked to come from that worktree.

**Bolter.** No blocking finding and no advisory one. Auto-mill beads: none.

**Verified.** `make verify` on `4815733`: 2639 passed, none skipped, 14 min 41 s. A starter built from it: 2269 passed, 3 min 57 s. `tests/test_publish.py` under the `tests/runner_path.py` PATH with `CI=true` and an empty home: 54 passed. The real command with no URL prints the new message and exits 3. Four mutations of the message, all caught: the old text, the variable left out, `--to` left out, the app named again in other words. On a trial merge of main (it changed `watermill/cli.py`), `tests/test_publish.py` and `tests/test_exit_codes.py`: 147 passed, no conflict. Check `verify` on `4815733`: success, 11 min 4 s.

**Scope.** Three files, all needed; `watermill/sync.py` untouched; no off-limits file. The zsi8 note and its four records ride along on purpose.

**Found and not fixed, filed.** water-mill-vhky (P4, label starter): whether the five other messages in `watermill/publish.py` should name the app at all.

**What failed.** Nothing.

**Not verified.** The full gate on the head merged with the newer main; only the two test files above were run there.

**For the lander.** Do not close the bead: the workshop default is the owner's to choose. The earlier millstone's run has no record. water-mill-vhky is in the local bead database only, not yet in the tracked bead file.

**Findings:** none -- no fix pushed and no mutation survived.

**Left behind.** Scratch worktree `omp-rb` (holds a copied test file, so git will not remove it without force), and the built starter `starter-o`; `red-omp`, `omp-red2`, `omp-base2` are millstone's.

**crew commits: attempted 0 / accepted 0 / refused 0**

## Tailrace (2026-12-25)

**LANDED** (the publish half only; bead water-mill-omp is still OPEN). Outcome: MERGED. The master session merged pull request 366; this role merged and opened no pull request. Confirmed through the API: merged, head `48157331b4fd5ae769951325b2257707a413704f` (the head sluice approved), squash commit `bbc62a41e8a4dd5d92ea0579c1e4579789c06e6b`.

**What is left on the bead.** `WORKSHOP_DEFAULT` in `watermill/sync.py`: what a neutral default should be is the owner's to choose. No close was run and `.beads/issues.jsonl` was not committed. The master put the note about the half that landed on the bead; main's bead file did not yet hold that note when this was written. `bd close`: not run.

**Step 0b (main in the head)** was set aside by the master's rule for this batch: main had changed only files the pull request does not touch.

**Main into the session branch.** A plain merge of `origin/main` at `bbc62a4` into `claude/mill-batch-c`, no conflict.

**auto-mill:** none. Sluice filed water-mill-vhky (label starter, not auto-mill), which main's bead file holds.

**Records.** The first millstone run, cut off by a usage limit, has no run record. The three in the stage folder and this role's own are committed with this note.

**What failed.** Nothing.

**By hand.** The owner's choice of the workshop default; the session's findings pull request is the orchestrator's to open.

**Findings:** f-20261224-3e48c65a (millstone's; on the findings branch, not yet in a pull request merged to main). Landing taught nothing new.

**Crew commits.** Two: the merge of main, and the commit that carries this note.

**`review --lag`.** Run from the landing worktree, after this section was written, it lists the bead: `water-mill-omp [water-mill] landed 2026-12-25`. That is intended here: the bead's finding is on the findings branch and is not in the graph on main until the findings pull request merges. Run through the findings worktree's copy, the list does not name the bead, but that copy does not hold this note, so it shows nothing either way. Both exited 0. Other beads on the lists are not this role's.
