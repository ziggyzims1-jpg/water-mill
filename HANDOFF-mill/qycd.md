# Handoff — water-mill-qycd

## Millstone (2026-12-24)

**Where things stand.** Pull request 337 (https://github.com/ziggyzims1-jpg/water-mill/pull/337), branch `claude/mill-followups-b`, commit d2a952e. Gate run in parallel parts on that tree: guard, lint, 2455 passed. Not blocked. It also carries the `lf9i` note and run records, which is intended.

Choice: `watermill review --check --lag` is refused (exit 3, nothing done), as `--record` beside either is. No caller passes the pair.

crew commits: attempted 1 / accepted 1 / refused 0.

**What was tried and did not work.** The first `--lag` expected text in the new test was written from memory and was wrong; it was replaced with what the base code prints.

**Lessons for the graph.** None.

**Findings:** none -- the fix is a two-flag refusal and nothing about it would surprise a later agent.

**Seams.** The `watermill review` command line (exit code and output) and the exit-code table in `tests/test_exit_codes.py`.

**Look here first.** `cmd_review` in `watermill/cli.py`; `test_lag_and_check_each_work_alone_and_are_refused_together` in `tests/test_review.py`.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None.

## Bolter (2026-12-24)

**Sources.** Read: `CODING_STANDARDS.md`, `CLAUDE.md`, the rules in `docs/MASTER-RULES.md`. Searched for refusals, exit codes and the sweep, not read whole: `CONTEXT.md`, `docs/adr/` (0001 to 0018). Missing: `CONTRIBUTING.md`. Reviewed d2a952e; the `lf9i` note and run records were taken as intended and not reviewed.

**Blocking:** none.

**Advisory.**

- `docs/KNOWLEDGE.md`, "The monthly sweep", the new sentence "`--lag` always exits 0": the next paragraph says all four forms exit 3 when the findings file is missing or cannot be read. Fix: "`--lag` exits 0 whatever it lists", the wording the comment in `cmd_review` already uses. One line, sluice can make it here.

**What was run.** `tests/test_review.py` and `tests/test_exit_codes.py`: 147 passed; ruff clean on the three Python files. Not the full gate, and the red on the base was not repeated.

**What failed.** Nothing.

**Findings:** none -- no blocking finding, so no repeatable trap to record.

**Run record:** `/home/user/.mill-stage/water-mill/qycd/agent-runs/bolter-water-mill-qycd-ac92d7a006e4.jsonl`, for sluice to commit with its own.

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** The pair is refused (exit 3, nothing written) in either order; `--lag` alone and `--check` alone are unchanged. The bead allowed this choice and the pull request says why. No fenced or off-limits path is touched.

**Red before green.** Reproduced: the two test files on main's code give 2 failed, 145 passed, both failures on the pair.

**Mutations.** Refusal disabled in `cmd_review`: 2 failures. Condition widened to `or`: 8 failures. No gap.

**Bolter's findings.** Blocking: none. The advisory is fixed in 0561cd6: `docs/KNOWLEDGE.md` now says `--lag` exits 0 "whatever it lists".

**What was run.** Guard, lint, and the test files for the review command, exit codes and the docs: 362 passed. Not the full gate, because the only change is one doc sentence; CI runs it on 0561cd6.

**Not fixed.** The pull request text says `--lag` "is documented as never failing". That is loose in the same way as the old sentence; do not carry it into the squash message.

**What failed.** Nothing.

crew commits: attempted 1 / accepted 1 / refused 0.

**Auto-mill beads:** none. **Follow-ups:** none.

**Findings:** none -- no code fix was needed and no mutation showed a gap.

**Left behind.** The scratch worktree `wt-red-337` in the session scratchpad: it holds copied test files, so removing it needs force.

**CI.** `verify` on 0561cd6: success.

## Tailrace (2026-12-24)

**LANDED.** MERGED. The master session merged pull request 337 as 2ab4b62f478178fe5b2644d3bd5f9f0b417b61ec from head 0561cd6, confirmed by a read; this run merged no pull request and did the after-merge steps only. No conflict: main merged into the session branch with a tree identical to main.

**Bead.** `bd close`: "Closed water-mill-qycd ... Merged in PR #337". The import said "1 stale skipped"; the export differed from main's bead file in this bead's line only. No auto-export warning.

**Auto-mill:** none for this bead (the two open `auto-mill` beads, etza and tmtm, are from other beads).

**By hand.** The orchestrator merges main into the session branch as usual and opens the session docs pull request at the end. The scratch worktrees `wt-red-337`, `wt-qycd-red` and `wt-land-337` are left in the session scratchpad.

crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main and the two closing commits).

**Findings:** none -- a two-flag refusal merged cleanly and neither the crew nor the landing met a surprise.

`review --lag` (exit 0) does not list this bead; it reads the notes in the findings worktree, which does not hold this one yet, so that is weak evidence. It lists water-mill-1lb4, c8jj, ddgz, keke and z3l3, none of them this bead.
