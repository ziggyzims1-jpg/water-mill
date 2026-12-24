# Handoff — water-mill-lf9i

## Millstone (2026-12-24)

**Where things stand.** Pull request 336 (https://github.com/ziggyzims1-jpg/water-mill/pull/336), branch `claude/mill-followups-b`, one commit (e3ea1ae), one push. Gate OK, run in parts: guard, lint, 2453 of 2453 tests, 920s. CI not yet read. Not blocked.

crew commits: attempted 1 / accepted 1 / refused 0

**What was tried and did not work.**
- The first gate run was stopped at a 15-minute background limit I set, with no output because it was piped into `tail`. The second run, unbuffered into a log with a longer limit, passed. The slow part is the chunk holding `tests/instance/test_init_script.py`, which runs nested `make verify`.
- A new test helper named `_review` in `tests/test_review.py` shadowed an existing one and broke 11 old tests; renamed `_run_review`.

**Lessons for the graph.** Nothing a later agent is likely to repeat.
**Findings:** none -- a one-line reporting fix; nothing surprising about the factory.

**Seams.** `review --lag`, the full `review` and `review --check`, all through `cli.main`. Failing check: the new tests on 0d8dade, 5 failed (no `Registry not read` line), 54 passed. Cause: `landed.read` passes over `RegistryError`.

**Look here first.** `render_lag` in `watermill/review.py`, then `registry_problem` in `watermill/landed.py`. The `--check` test passes on the base too, on purpose.

**Choices made (also in the pull request).**
- `landed.read` keeps its two-value return; the problem comes from a separate reader, so the registry is loaded twice. water-mill-tmtm can move the source loop without touching it.
- With an empty lag list the new line replaces `no landed bead is waiting on a finding`, as `Checkout not found` does.
- The full review shows it only beside a lag list, so with a broken registry and no factory lag the full review is silent about it.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None. (A PyYAML error keeps its trailing `^` once collapsed to one line; cosmetic.)

## Bolter (2026-12-24)

**Sources.** `CODING_STANDARDS.md`, `docs/adr/` (list), `CONTEXT.md`, `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Blocking: none.**

**Advisory** (judgements, none blocks)
- `[auto-mill candidate]` possible Duplicated Code, `tests/test_review.py`: the new `_run_review(root, capsys, *flags)` does the job of the existing `_review(root, form)` under a near-identical name. Fix: drop `_run_review`, call `_review` and read `capsys` in the three new tests.
- Possible stale comment, `watermill/cli.py:1167` ("Prints nothing but the beads"): already untrue for `Checkout not found`, now untrue for a second line. Fix: name the lines about what was not checked.
- Possible Duplicated Code, `watermill/landed.py`: `registry_problem` and `read` each load the registry and catch `RegistryError`. The millstone chose this so `read` keeps its shape for water-mill-tmtm; settle it there, not here.

**Checked.** `tests/test_review.py` at e3ea1ae: 59 passed; ruff clean on `watermill` and that file. `review --lag` run by hand in an empty factory: one line, exit 0, for a missing and for a broken registry. Red on base not re-run.

**What failed.** One `recall` call of mine had wrong arguments; the `--diff` recall answered, and I opened no hit in detail.

**Findings:** none -- no blocking finding, nothing repeatable.

Run record: `/home/user/.mill-stage/water-mill/lf9i/agent-runs/bolter-water-mill-lf9i-aa5ac857d52c.jsonl`

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** Head 9eaed93; `verify` on it: success. The change does what the bead asks: one line in `--lag`, the factory's beads still listed, exit code 0. No out-of-scope file, no fenced path, `knowledge/findings.jsonl` untouched.

crew commits: attempted 2 / accepted 2 / refused 0

**Red before green.** Reproduced: the final helper version of `tests/test_review.py` (74823aa) on 0d8dade gave 5 failed, 54 passed, the same five as in the pull request.

**Bolter.** Blocking: none. Advisory 1 (second test helper) and 2 (untrue comment on `--lag` in `watermill/cli.py`) fixed in 74823aa. Advisory 3 (the registry loaded twice) left for water-mill-tmtm.

**Found and fixed.** `test_the_full_review_names_the_registry_only_beside_a_lag_list`: its first half could not fail. With an empty graph `render` returns before the lag section, so the "line is absent" check held even with the condition removed. A stale finding now takes it past that return (9eaed93); the same mutation then fails the test.

**Mutations** (each in its own worktree): error not collapsed to one line, 2 failed; line shown only with a lag list, 2 failed; sweep not reading the problem, 5 failed; full-review condition removed, 0 failed before 9eaed93 and 1 after.

**Also run.** `review --lag` by hand with a good registry (no new line), an unsupported version and random bytes: one line, exit 0 each time.

**Not run.** The whole gate locally: my changes are one test file and a comment, so I ran guard, lint and the affected test files (371 passed); CI ran the whole gate on the head.

**Failed on the way.** My first `recall --diff` lacked `--repo` and was refused; the second answered.

**Auto-mill beads:** none. **Remaining concerns:** none. The full review stays silent about a broken registry when no bead lags; that is the bead's scope, and `Checkout not found` behaves the same.

**Findings:** f-20261224-b3e776cb (in the findings worktree, not committed).

## Tailrace (2026-12-24)

**LANDED.** MERGED: pull request 336 as e95540c, from head 9eaed93. The master session merged it; this run confirmed that by a read and did only the steps after the merge.

**Bead.** `Closed water-mill-lf9i`, reason `Merged in PR #336`. The import said `1 stale skipped`; only this bead's line changed in the bead file. No auto-export warning. auto-mill: none for this bead.

**Conflicts.** None. main merged cleanly into the session branch. That merge commit (f07aefe) has git's default message and no crew commit lines.

crew commits: attempted 2 / accepted 2 / refused 0 (the bead close and this note, not counting the merge commit)

**By hand.** The owner merges the findings pull request; until then f-20261224-b3e776cb is not on main.

**Findings:** f-20261224-b3e776cb (sluice; on `claude/mill-followups-b-findings`, not yet on main).

`review --lag`, run from the findings worktree, exit 0: it lists water-mill-1lb4, c8jj, ddgz, keke and z3l3, not this bead. It proves nothing about this bead, because that worktree does not yet hold this note.
