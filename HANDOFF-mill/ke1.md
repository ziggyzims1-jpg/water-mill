# Handoff — water-mill-ke1

## Millstone (2026-12-25)

**Where things stand.** PR #391 (https://github.com/ziggyzims1-jpg/water-mill/pull/391), `claude/mill2-3` at `ab58c56`, pushed once. Not blocked, not merged, bead open (in_progress). Gate run in parts: `make guard` and `make lint` green; all 2748 tests in 4 parallel shards (62+273+1129+1284) passed; runner-like run of `tests/test_crew_bd_import.py` and `tests/test_bead_close.py`, 25 passed. `validate`: water-mill matches canon.

**What was tried and did not work.**
- A planted case relying on a stale `FETCH_HEAD` after a failed fetch: git empties `FETCH_HEAD` when a fetch fails, so the unguarded command imports an empty file instead. The test now asserts that.
- Running the command only from outside the checkout: on the base it failed for the wrong reason (the old command has no `cd`), so the `main` case runs from the checkout and is red because the bead is not readable.
- `git worktree remove` of the red worktree refused (copied test file); left in place.

**Lessons for the graph.** `bd import` of an empty file exits 0. bd 1.3.4 import skips rows older than the database's ("stale skipped"), so importing main's file does not undo a local `in_progress`.
**Findings:** f-20261225-10f12c1d (in the session's findings pull request)

**Seams.** Crew file text, canon and rendered (the wording must not come back); the bullet's command run by `bash -c` with real `bd` in a container behind main (what an agent is told to run). Not a bug-loop bead; the base failing check is `test_a_bead_only_the_default_branch_has_can_be_read`.

**Look here first.** The `bd.` bullet in `canon/common/.claude/agents/millstone.md` (identical in `sluice.md`); `command()` in the test takes the command from it.

**Open questions for the human.** None.

**Follow-ups worth a bead.** `starter/files/docs/START-HERE.md`, the brief template's "Beads in the cloud" line, still says `bd import -i .beads/issues.jsonl` first (the checkout's file). Out of this bead's scope.

crew commits: attempted 2 / accepted 2 / refused 0

## Bolter (2026-12-25)

Reviewed #391 at `ab58c56`, report-only. The previous bead's note and run records were not reviewed.

**Sources.** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0003, 0006, 0010 bear on it), `docs/MASTER-RULES.md` "The rules", root `CLAUDE.md`. Missing: `CONTRIBUTING.md`.

**Blocking (1).** `tests/test_crew_bd_import.py`, `test_the_command_fails_and_imports_nothing` (faults `fetch_fails`, `no_bead_file`) against `docs/MASTER-RULES.md` rule 6: "each guard has its own planted case shown red with the guard removed". The bullet's `cd "$REPO" &&` guard has none. With that `&&` changed to `;` in all four crew files, all 10 tests stay green; without the guard and with a wrong `$REPO`, the command carries on in whatever repository the caller is standing in. Conforming change: a third case with `REPO` set to a path that does not exist, run from the container checkout, expecting a non-zero exit and `example-4` still unreadable, and shown red with only that `&&` replaced (the current all-at-once `replace("&&", ";")` cannot show it for one guard).

**Advisory (3).**
- Same test, the `mktemp` `&&`: also green when replaced by `;`. An empty `$F` makes the redirect fail, so a later guard stops the chain; pinning the whole command, from `cd "$REPO"`, in `wording_problems` covers it cheaply.
- `canon/common/.claude/agents/bolter.md:52`: still lets bolter `bd show` with no import, so it can miss a bead filed since the clone. Out of this bead's scope; a normal follow-up, canon crew file, not auto-mill.
- `starter/files/docs/START-HERE.md:781`: agree with millstone's follow-up; the brief template now contradicts the crew files it briefs. Not auto-mill.

**What failed.** One test path I guessed did not exist, so the first pytest call ran nothing; rerun, 10 passed. CI `verify` was still in progress when last read. The two mutants were `git archive` copies in the scratchpad, not worktrees.

**Findings:** none -- the trap is already in the graph (f-20261209-dc8ac5ab).

Run record: `/home/user/.mill-stage/water-mill/ke1/agent-runs/` (the `bolter-` file).

## Sluice (2026-12-25)

**Verdict: approve after fixes**, on `fbe265d`. Both crew files, canon and rendered, import the default branch's bead file before the first `bd` command, every time, in one sentence each; `docs/AI.md` section 8 reads true; `tailrace.md` and every off-limits path are untouched. No crew-file sentence changed in review.

**Red before green.** Reproduced: the final `tests/test_crew_bd_import.py` on `0fcfa49`, in a second worktree, 10 failed, 1 passed, for the reasons the pull request gives.

**Bolter's findings.**
- Blocking (the `cd "$REPO" &&` guard has no planted case): fixed in `fbe265d`, test only. `test_a_wrong_repo_imports_nothing_into_the_repository_the_caller_stands_in`: with `REPO` a path that does not exist, run from the container checkout, the command fails and imports nothing; with only that `&&` gone it exits 0 and imports there.
- Advisory 1 (the `mktemp` guard is unpinned): fixed in the same commit; `wording_problems` pins the whole command from `cd "$REPO"`, with a planted offender.
- Advisories 2 and 3 (`bolter.md`, the brief in `START-HERE.md`): out of this bead's scope; one follow-up text given to the orchestrator.

**Mutations** (in the second worktree, the same change in all four crew files, each `&&` alone made `;`): `cd` 6 failed, the new case among them; `mktemp` 5; fetch 5; `git show` 8; fetching `main` instead of `HEAD` 6, the `trunk` case among them; the old phrase put back in the rendered `sluice.md` only, 2. Unmutated, 11 passed. The `mktemp` and fetch guards are held by the wording check alone: a later step fails anyway when either is missing, so no behaviour case can single them out.

**Gate, run in parts on the final tree.** Guard and lint ok; 2749 collected = 62 (673 s) + 274 (79 s) + 1129 (201 s) + 1284 (202 s), all passed. `tests/instance/test_init_script.py` alone is the 673 s, so rebalancing by file cannot shorten it. Runner-like: 26 passed.

**What failed.** Nothing in the change. Moving the other files off the slow shard saved no time.

**Remaining concerns.** With `REPO` unset or empty, `cd ""` succeeds in bash and the command runs where the caller stands; the crew files assume `$REPO` everywhere, so not changed. Not verified: that an agent follows the sentence; the command on a Mac.

**For the lander.** `origin/main` had gained nothing since the branch's merge base, so it was not merged in. The previous bead's note and run records ride along on purpose.

**Auto-mill beads:** none filed. **Findings:** none -- the gap (each guard needs its own planted case) is already in the graph as f-20261209-dc8ac5ab. Millstone's f-20261225-10f12c1d is right: the `git show` mutation exits 0 on an empty file.

crew commits: attempted 1 / accepted 1 / refused 0

## Tailrace (2026-12-25)

**LANDED** — MERGED. Pull request #391 was merged by the master session with the owner's leave, not by this agent: squash `7fa22c0134513a0f84937100dd31124fcabdaa9b`, from head `fbe265dbbd8c5a314c62df517bb902cc16dba33f`, the head sluice approved (confirmed by one REST read). A final-checks run was made before the merge; this run is the one after it.

**After the merge.** `origin/main` merged into `claude/mill2-3` in a detached worktree before anything was written, no conflict; the hand step that takes main's bead file by path was skipped (session rule). Block A: `Imported 246 issues ... (1 stale skipped; use --allow-stale to restore older rows)`, then `✓ Closed water-mill-ke1 — Crew: millstone's and sluice's cloud bd bullets still import the checkout's bead file: Merged in PR #391`, 247 exported; no auto-export warning. Block B: `beads_merge: changed ids: water-mill-ke1`, one line changed. Two commits, one push to `claude/mill2-3`, no pull request: the bead close is carried to main by beads-sync, the note and run records wait for the session docs pull request.

**Follow-ups.** `auto-mill: none` (`bd list -l auto-mill` is empty). The follow-up sluice proposed was filed by the orchestrator as `water-mill-39dw` (P3, starter, not auto-mill), on its own branch to main; main already held it here.

**By hand.** The orchestrator: the session docs pull request, keeping the bead-close commit out of it; the findings pull request from `claude/mill2-3-findings` is the person's to merge.

**Findings:** f-20261225-10f12c1d (on `claude/mill2-3-findings`, not merged yet); landing taught nothing new.

crew commits: attempted 2 / accepted 2 / refused 0

`review --lag`: run through the findings worktree it exits 0 and does not list `water-mill-ke1`, but it reads that worktree's own handoffs, which do not hold this note, so that proves little. Run from the landing worktree (the note, without the unmerged finding) it exits 0 and lists `- water-mill-ke1 [water-mill] landed 2026-12-25`: intended until the findings pull request merges. f-20261225-10f12c1d names `water-mill-ke1`.
