# Handoff — water-mill-etza

## Millstone (2026-12-24)

**Where things stand.** Branch `claude/mill-followups-b`, commit 200014e, pull request 342 (https://github.com/ziggyzims1-jpg/water-mill/pull/342). Gate run in parts: 2505 of 2505 passed. Not blocked. crew commits: attempted 1 / accepted 1 / refused 0.

**What was tried and did not work.** Dropping a condition from the shared helper alone does not show which of the four lists the tests hold. Each call was replaced by an inline filter missing one condition instead (16 runs). The existing tests left 10 of 16 green.

**Lessons for the graph.** Only a hand-built `Graph` can test the finding-kind condition.

**Findings:** f-20261224-4b6c04cc (in the session's findings pull request)

**Seams.** The four public list functions in `watermill/recall.py`, on a hand-built `Graph`. The new test is a pin and passes on the base too.

**Look here first.** `_own_active_findings` in `watermill/recall.py`, then `test_the_sweep_lists_hold_only_judged_findings_of_your_own_that_still_stand` in `tests/test_recall.py`.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None.

## Bolter (2026-12-24)

**Sources.** Used: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0012 to 0014 bear on this), `CLAUDE.md`, `docs/MASTER-RULES.md`, the smell baseline. Missing: `CONTRIBUTING.md`.

**Blocking: none.**

**Standards tension, for sluice to judge.** `CODING_STANDARDS.md` asks that "a PR shows the new tests failing on the base ("Red before green"), unless it is docs-only." The new test passes on the base, and the PR says so. Not blocking: f-20261216-ceb7cf40 records that a deliberate mutation supplies the red for a change that keeps behaviour. The PR describes its 16 mutations but pastes no failing output, which `millstone.md` asks for. Adding one assertion line to the PR body closes that.

**Advisory: none.** The change removes a Duplicated Code smell and adds none. `stale` and `inherited` keep their own filters, as the bead says.

**Checked.** The 16 mutations were run again in a second worktree (each condition dropped for each function): all 16 fail the new test on its list comparison. `tests/test_recall.py`, `tests/test_review.py` and `tests/test_inherited.py`: 125 passed. Ruff is clean on both changed files. The full gate was not run.

**What failed.** The first `recall --diff` call was refused because it lacked `--repo`; it worked with it.

**Findings:** none -- no blocking finding, and the one trap met is already recorded.

**Run record:** `/home/user/.mill-stage/water-mill/etza/agent-runs/bolter-water-mill-etza-a95bef5ca4c3.jsonl`

## Sluice (2026-12-24)

**Verdict: approve.** Head 200014e, nothing pushed. The `verify` check run on it is green. The diff is what the bead asked: one helper, four callers, `stale` left alone, `tests/test_review.py` and `tests/test_inherited.py` unedited, no fenced or off-limits path.

**Red before green.** The new test passes on the base, as it must for a refactor (run there: `tests/test_recall.py`, 45 passed). Mutations supply the red. I ran all 16 again with my own script: all go red on the new test, and in 10 of them it is the only one of the three files' tests that fails, as the pull request says.

**Bolter's blocking findings.** None. Its tension is closed: the failing assertion of one mutation is now in the pull request text.

**Verified.** Old and new code give the same ids in the same order for the four lists, on `knowledge/findings.jsonl` and on a hand-built graph of 1728 nodes that crosses kind, provenance, inherited, superseded, destination, cause and label. The three test files: 125 passed. Ruff clean on both files. The full gate was not run here, because nothing changed; CI ran it.

**What failed.** Nothing. One scratch worktree, `wt-rev-342-base`, holds a copied test file and is left in the scratchpad, because removing it needs a forced call.

**Findings:** none -- no fix pushed, and the gap the mutations showed is already f-20261224-4b6c04cc.

**Auto-mill beads:** none. **Follow-ups:** none. **For the lander:** nothing special.

crew commits: attempted 0 / accepted 0 / refused 0

## Tailrace (2026-12-24)

**LANDED** -- MERGED. The master session merged pull request 342 as 190ecbf; confirmed by a read. This run merged nothing and did the after-merge steps only.

**Bead.** `bd close`: "Closed water-mill-etza ... Merged in PR #342". The import said "1 stale skipped"; the bead-file check then changed only this bead's line. No auto-export warning. The close reaches main by beads-sync.

**Conflicts:** none; merging main into the session branch was clean and left the bead file equal to main's.

**auto-mill:** none (this bead carries the label itself; nothing filed under it).

**By hand.** The owner merges the findings pull request; the orchestrator opens the session docs pull request.

**Findings:** f-20261224-4b6c04cc, on claude/mill-followups-b-findings, not on main until that pull request merges.

crew commits: attempted 3 / accepted 3 / refused 0

**review --lag** (exit 0): lists water-mill-1lb4, c8jj, ddgz, keke and z3l3, not this bead. It reads the findings worktree's copy of the notes, which does not hold this one, so that absence proves little; the finding above names the bead.
