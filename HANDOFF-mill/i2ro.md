# Handoff — water-mill-i2ro

## Millstone (2026-12-25)

**Where things stand.** Branch `claude/mill2-1`, head 8626554, pull request 390 (https://github.com/ziggyzims1-jpg/water-mill/pull/390). Pushed once. CI's result was not read. Gate in parts, not as one `make verify`: `make guard lint` clean; 2748 collected, four shards, 62 + 170 + 155 + 2361 = 2748 passed, none skipped, longest 701 s. The three changed test files under the runner-like PATH: 151 passed. `origin/main` moved to 6965389 (none of this pull request's files); not merged in. Not blocked.

crew commits: attempted 2 / accepted 2 / refused 0.

**What was tried and did not work.**
- Finishing the commit on the rerun was not built: `settings.json` is merged, so it could commit the person's own edit.
- The first helper in the new tests only picked up paths starting with a dot, so a mutation listing the whole tree's status passed; the helper and one test were changed (second commit).

**Lessons for the graph.** Whether a merged file holds uncommitted canon content needs a plan against HEAD, not git status alone.

**Findings:** f-20261225-5b1d0e1d (in the session's findings pull request). f-20261224-bb01b4bc (another findings branch) is no longer true of a checkout with no remote; not superseded here.

**Seams.** `cli.main` `sync --local` (`tests/test_sync_local.py`), `cli.main` `add` (`tests/test_add_local.py`, existing), exit code (`tests/test_exit_codes.py`). The failing check: a failing pre-commit hook, `sync app --local` exits 1, hook removed, rerun said `app: up-to-date`, exit 0. Hypothesis that proved true: `sync_local` returned on a clean plan before reading git status. Red on base 28234d4: 10 failed, 141 passed. Thirteen mutations, each red.

**Look here first.** `_uncommitted` and the `plan.clean` branch of `sync_local`, `watermill/sync.py`.

**Open questions for the human.**
- A checkout with a remote that matches canon still says `up-to-date` over uncommitted files (kept by instruction).

**Follow-ups worth a bead.**
- `docs/AI.md`, the `--local` bullet: "A project that already matches canon is reported up to date before any of those, so a rerun is safe" and its list of refusals do not cover the new one.
- `starter/files/docs/START-HERE.md` section 3.5: "`--no-commit` writes the files and leaves the commit to you. Run again, it finds nothing to do." is false after `--no-commit` until the files are committed.

**Left behind.** In the session's scratch folder `/tmp/claude-0/s/005749916954/scratchpad/`: worktrees `wi2ro`'s two scratch siblings `ri2ro` (holds copied test files) and `mi2ro`; folder `ti`; files `i2ro-*`.

**Run record:** `/home/user/.mill-stage/water-mill/i2ro/agent-runs/millstone-water-mill-i2ro-afaa21497b6f.jsonl`; not committed by me.

## Bolter (2026-12-25)

**Reviewed.** Pull request 390 at 8626554, against its merge-base with `origin/main`. Report-only: nothing edited, committed or pushed. The suite was not run; `ruff check` on the five changed Python files is clean, and four cases were probed in throwaway repositories. The previous bead's note and run records on the branch were left out of the review, as instructed.

**Sources.** Used: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0006 above all), `CLAUDE.md`, the smell baseline. Missing: `CONTRIBUTING.md`.

**Blocking: none.** Refusal with exit 3 and nothing modified, tests asserting on history, index and tree, a row in `tests/test_exit_codes.py` and red on the base are all there.

**Advisory** (none is an auto-mill candidate; 1 and 2 are for sluice to weigh against the bead).
1. `watermill/sync.py`, `_uncommitted`: a false positive, reproduced. Project synced and committed, then `session_start_hook: true` set in the registry, then the person adds a SessionStart hook of their own to `.claude/settings.json` without committing. The tree matches canon (their hook wins), the plan against HEAD wants canon's hook, so `sync --local` exits 3 and says canon "is not committed" for an edit that is entirely theirs. The same steps on main's code: up-to-date, exit 0, so this is a change in behaviour. The bead asks that a committed project with other uncommitted changes stays as it is, and the docstring says such a change "is not listed". Fix: compare what HEAD lacks with what the tree's own plan manages, or narrow the docstring and accept it.
2. `watermill/sync.py`, `_uncommitted`: a false negative, reproduced. After `--no-commit`, a `.gitignore` that ignores `.claude/` and `.agents/` makes `git status` list nothing, so the rerun says up-to-date with exit 0 while no canon file is committed; with only `.claude/hooks/` ignored it refuses but leaves the hook script out of the list. Fix: fall back to the plan's own paths for a file git ignores (`gitignored` is already there).
3. `watermill/sync.py`, `sync_local`: possible Duplicated Code, small: the sentence "canon is written here and is not committed" is spelled in both the refusal and the `uncommitted` lines. Fix: one local variable.

**Sentences this makes false or incomplete.** `docs/AI.md`, the `--local` bullet (the list of refusals, and "reported up to date before any of those, so a rerun is safe"); `starter/files/docs/START-HERE.md` section 3.5 ("Run again, it finds nothing to do", and its list of refusals). No other found in docs, scripts, canon, `CONTEXT.md` or docstrings.

**Readers of the output or exit code.** `scripts/init.sh` runs `sync example --local`: a rerun over a commit that failed now stops, exit 1, with the list printed, where it used to go on; its comments stay true. `cmd_add` prints the refusal and exits 1. `scripts/make-example.sh` does not run sync. `validate` and `drift` read the working tree, so they still say such a project matches canon.

**What failed.** Nothing was refused. Not verified: the full gate, a linked worktree as the project.

**Findings:** none -- no blocking finding, and the two edge cases belong to this pull request.

**Run record:** `/home/user/.mill-stage/water-mill/i2ro/agent-runs/bolter-water-mill-i2ro-abd7b0d0d5f2.jsonl`; not committed by me.

**Left behind.** No worktree. In the scratch folder: `i2ro-std-probe.py`, `i2ro-base-probe.py` (the four cases), `i2ro-base/` (main's files, extracted), and the probes' folders `tmpim2tni04`, `tmpcw1sn_j4`.

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Pull request 390, head ce99f1a, pushed once. The check `verify` was in progress on that head at the last look; its result was not read.

crew commits: attempted 4 / accepted 4 / refused 0.

**Red before green.** Reproduced in a second worktree: the three changed test files on main 6965389, 17 failed, 143 passed. Each change of behaviour I made was red on 8626554 first.

**Bolter's findings.** Blocking: none. Advisory 1 fixed, 2 fixed (one more flag to `git status`), 3 gone (one of the two sentences no longer exists). 801fb1d.

**What changed.**
- `_uncommitted` no longer plans again for HEAD. It reads what canon put in the working tree (the manifest names the settings entries) and checks that HEAD holds it. That fixes 1, and its mirror, which nobody had reported: canon's session-start hook written over a committed one of the person's own was called up to date.
- A rerun with `--no-commit` says `app: up-to-date (some of canon's files here are not committed)`, exit 0; the `uncommitted` state is gone. `Outcome.note` carries the words, `_sync_one` prints them.
- A committed settings.json in a shape canon cannot merge into (`{"hooks": []}`) made the rerun fail with exit 1; it is now named like the rest.
- The dirty-tree check runs the same git command as on main again.
- One sentence each in `docs/AI.md` and `starter/files/docs/START-HERE.md`, by the master's rulings.

**Verified.** Gate in parts on ce99f1a: guard and lint clean; 2757 collected, 62 + 170 + 155 + 2370 = 2757 passed, none skipped, longest 702 s (it includes a built starter's own `make verify`). Runner-like PATH: 160 passed. 29 mutations: 28 red; one green because it changes nothing visible (always asking git about the manifest). Six stayed green at first; tests were added for five (023ac17, 74169bb, ce99f1a) and one needless condition was removed.

**What failed.** A test I added for renames did not catch its mutation (skill too short for git to see a rename), so a first gate run was stopped and started again; a second full run followed the last test.

**Not done, and why.** A checkout with a remote that matches canon still says up to date over uncommitted files: kept, by the bead's limits. `add` over uncommitted canon now exits 1 where main exited 0; the project is registered either way.

**Findings:** f-20261225-788cbb24. It replaces f-20261225-5b1d0e1d, named in millstone's section: that one told the reader to plan against HEAD, which is what caused advisory 1, so it was removed from the findings branch and not superseded.

**Auto-mill beads:** none.

**For the lander.** Main was at 6965389 with none of this pull request's files; not merged in.

**Left behind.** In `/tmp/claude-0/s/005749916954/scratchpad/`: worktrees `ui2ro`, `umut`, `ubase` (the last two hold copied test files); folder `tu`.

## Tailrace (2026-12-25)

**LANDED** -- MERGED. Pull request 390, squash 8082a4d0313824fe348b020052705f62834a4595 on main, from head ce99f1a699f8dc26e9097ea46b4466d03198eaf2. The master session merged it; this run did only the steps after the merge. Sluice's verdict: approve_after_fixes. `verify` on that head: success, as the master session reported it (not read again here).

**Main had moved.** Pull request 391 (`docs/AI.md`, another part of the page) reached main after sluice's push. The master session ruled to merge the head as it was, on a local trial merge: no conflict, 1416 tests of 38 files passed.

**Branch.** Plain merge of `origin/main` into `claude/mill2-1`, no conflict in any file; `.beads/issues.jsonl` came out equal to main's before the close line.

**Bead.** `Closed water-mill-i2ro` with reason "Merged in PR #390". The import before it also brought water-mill-ke1 and water-mill-xbfb up to closed in this container. It was never marked in progress.

**auto-mill:** none.

**Conflicts resolved:** none.

**Findings:** f-20261225-788cbb24, f-20261225-be211463 (both uncommitted in the findings worktree, for the session's findings pull request). Millstone's f-20261225-5b1d0e1d was removed from the findings branch as wrong and replaced by the first; its "Lessons for the graph" line is that same wrong advice, so it was not filed. f-20261224-bb01b4bc is no longer true for a checkout with no remote, still true with one; it is not on main and was not superseded.

**Known limit kept.** A checkout with a remote that matches canon still says up-to-date over uncommitted files.

**By hand.** A person merges the session's findings pull request. The session docs pull request carries this note and the run records.

crew commits: attempted 3 / accepted 3 / refused 0.

**review --lag.** Run with the findings worktree's copy it does not list water-mill-i2ro, but only because that checkout has no note for the bead, so that says nothing. Run with the landing worktree's copy it does: "water-mill-i2ro [water-mill] landed 2026-12-25". That is expected until the session's findings pull request is merged, since the two findings are not on main. Exit 0 both times.
