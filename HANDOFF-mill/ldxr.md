# Handoff — water-mill-ldxr

## Millstone (2026-12-24)

**Where things stand.** PR https://github.com/ziggyzims1-jpg/water-mill/pull/363, branch `claude/mill-batch-a1`, code commit `da23e6c`, one push. Gate run in parts on the head: guard, lint, and 2644 collected tests in four shards (5 + 46 + 1262 + 1331), all passed. Changed test files pass under `tests/runner_path.py`. Not blocked. The PR also carries the previous bead's note and run records.

**What was tried and did not work.** A queue block in the test with `{task_id}` in `release`: the contract knows only `{id}` and `{text}` and refused with 2. No other approach was abandoned.

**Lessons for the graph.** **Findings:** f-20261224-8d0298ac (in the session's findings pull request). No supersede: the two earlier findings on `cli.py` and the exit code test are still true.

**Seams.** `cli.main` (exit code, output, disk); the source of `cli.py` (literal exit codes); `urllib.request.urlopen`, replaced only to make a push fail.

**Look here first.** `cmd_ship` in `watermill/cli.py`: `except shipper.NoURL` must stay above `except shipper.ShipError`, being a subclass. `cmd_sync` raises `sync.SyncRefusal` so the stderr line is unchanged. The `crashes` field and branch in `tests/test_exit_codes.py` are gone, since no row used them.

**Open questions for the human.** `ship` with no URL still exits 0 when there is nothing to send, or with `--dry-run`, because the URL is only checked at the push. A cron that lost `LOKI_URL` is refused only on a day with new lines. The bead asked for the code split only, so it was left.

**Follow-ups worth a bead.** None beyond the question above. Exit 2 refusals remain the earlier open question.

**Worktrees left.** `/tmp/claude-0/s/936953195673/scratchpad/base-ldxr` (holds two copied test files, so it cannot be removed without force).

**Crew commits:** attempted 1 / accepted 1 / refused 0.

## Bolter (2026-12-24)

**Reviewed.** PR 363 at `da23e6c`, against `origin/main`. Report-only: nothing edited, committed or pushed.

**Sources.** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (18 files, searched for exit and refusal wording; 0016 is the one that bears), `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Blocking: none.** The change moves the code towards the documented rule (`CODING_STANDARDS.md` line 21, `CLAUDE.md` "Refusals and failures are different", `CONTEXT.md` "Refusal"). All three stay true, and so does "the commands that still differ are on that list with a reason": the exit 2 rows and `recall --detail` remain, each with a reason.

**Advisory** (judgements, none blocks):
1. Possible misleading comment, `cmd_ship` in `watermill/cli.py`, the `except shipper.ShipError` branch: "shipping was attempted and did not land" is not true of the label refusals in `shipper.check_labels`, which the same branch catches before any push. `OTHER_EXITS` in `tests/test_exit_codes.py` does say so. By reading, the labels are built by the code, so the command line should not reach that case. Fix: add "(or a stream label was refused, a fault in this code)" to the comment.
2. Possible over-broad catch, `cmd_review` in `watermill/cli.py`: every `KnowledgeError` is reported as a line too long. That is the only cause today, since no date is passed. A new cause in `record_review` would be misreported. Fix, only if one is added: give the length refusal its own subclass, as `NoURL` does.
3. Small test gap: only `--note` has a row, although the sentence also names `--by`. I ran `--by` by hand: 3, one sentence, nothing written. Fix: one more `review --record --by` row.

**Reader list, by my own search** (scripts, workflows, Makefile, bin, mods, canon, docs, README, starter, Python callers). No reader that branches on a changed code was missed. `scripts/init.sh` 467 and 473 treat any non-zero alike; `scripts/sync-factory.sh` 56 accepts 0 and 3 from `review --lag`, which did not change; `docs/PUBLISH.md` 82 chains with `&&`. `docs/ONBOARDING.md` 68 and 78 and `docs/AI.md` 1096 are about the sync step and stay true. Other mentions (`docs/KNOWLEDGE.md` 315, `README.md` 73 to 131, `docs/ONBOARDING.md` 49, 233, 240, 289, `docs/SAFETY.md` 197) only tell a person to run the command. No doc sentence became false.

**Checked by running.** `tests/test_exit_codes.py`, `tests/test_registry.py` and `tests/test_shipper.py`: 301 passed. Ruff clean on `watermill/` and the exit code test. In a scratch factory, `review --record` with a long `--by` and a long `--note`, and `sync` with no target: 3 each, findings file still empty.

**Not verified.** The full gate, the red run on the base, the 18-case output comparison and the 15 mutations are millstone's; I did not repeat them.

**Findings:** none -- no blocking finding, so no repeatable trap to record.

**Run record:** `/home/user/.mill-stage/water-mill/ldxr/agent-runs/bolter-water-mill-ldxr-a79d83132d81.jsonl`, for sluice to commit.

**What failed.** Nothing; no call was refused.

## Sluice (2026-12-25)

**Verdict: approve.** PR 363 at `da23e6c`, unchanged: no fix, no commit, no push. `verify` on that head completed with success on 2026-12-24.

**Scope.** Exactly the bead's eight commands. The fence, the brief's off-limits files, every reader of the codes and `knowledge/findings.jsonl` are untouched. No "not yet fixed" or "not yet split" reason is left in `tests/test_exit_codes.py`. The rest of the diff is the previous bead's note and run records.

**Red before green, reproduced.** Head's two test files on `6fb5be4`: 17 failed, 238 passed, as the PR says. On the head: 255 passed; 301 with `tests/test_shipper.py`; 255 again under `tests/runner_path.py` with `CI=true`. Ruff clean.

**Output, base against head.** 33 cases as processes, each in its own throwaway factory, stdout and stderr compared separately and every file compared before and after. Each listed refusal goes 1 to 3 with both streams the same and nothing written. The only output that differs is `review --record` with `--note` or `--by` too long (a traceback before, one sentence now). Still 1: `add` with its sync step not run, a release command that fails, a push answered 500, a push refused. Still 0 or 2: everything else tried, a push to a local server included.

**Mutations.** 16 in a second worktree. 15 red: each of the nine new codes put back, `sync` raising the plain error, `NoURL` not raised, both failures turned into 3, `calibrate` writing before it refuses, the error line sent to stdout. One stayed green: `cmd_review` cutting `--by` short, because only `--note` has a row.

**What failed on the way.** My first comparison run had the ledger file name and two contract names wrong, so its `ship` and `release` cases proved nothing; corrected and run again. An earlier sluice was cut off before it recorded anything; nothing of it was used.

**Bolter's blocking findings:** none. **Advisories, none fixed:** the head is right as it stands and none merits a push. (1) The `cmd_ship` comment leaves out the label refusals; those are a fault in this code that the command line should not reach, and `OTHER_EXITS` already says it. (2) `KnowledgeError` has one cause on that path today. (3) The `--by` row is the gap above; the behaviour itself is right, checked by running it.

**Findings:** f-20261225-258f36e6. Millstone's f-20261224-8d0298ac is true: checked by running. No supersede: the two earlier findings on these files are general advice and still hold.

**Auto-mill beads filed:** none (the brief said not to file). Worth one small bead: the `review --record --by` row together with the `cmd_ship` comment.

**Open question for the human.** Should `ship` with no URL also refuse when there is nothing to send?

**For the lander.** Main is ahead by `scripts/init.sh`, its test, a handoff, run records and bead lines: no file in common with this PR. GitHub reports the PR mergeable, state `blocked`; I did not look into why. Worktree left, because it holds two copied test files: `wt-base2-363` in the scratchpad. The cut-off run's `wt-rev-363`, `wt-mut-363` and `wt-base-363` are also still there.

**Not verified.** The full suite was not repeated here; CI's `verify` on this head covers it.

**Crew commits:** attempted 0 / accepted 0 / refused 0.

## Tailrace (2026-12-25)

**LANDED**. MERGED: PR #363 as squash `3095f8c7f0076dcda188e05ba1a05f6caaed1ef5` on main, from head `da23e6caf03cca2285fdb58a7acc20e1f90bca94`. The master merged it; this run did only the steps after the merge, and merged and opened no pull request. The check `verify` on that head is completed with success.

**Bead.** `bd close` output, verbatim: `✓ Closed water-mill-ldxr — Refusals in add, sync, init, report, calibrate, release, review --record and ship exit 1, not 3: Merged in PR #363`. The import before it said `Imported 233 issues ... (1 stale skipped; use --allow-stale to restore older rows)` and `Updated 1 existing issue(s): water-mill-68v: status open → closed, close_reason` (main's state read into the database). The merged bead file changes one line, this bead's. No auto-export warning.

**Merge of main into the session branch.** Clean, no conflict.

**Sluice.** A first sluice was cut off by a usage limit and signed off nothing; the one whose section is above started afresh.

**auto-mill: none.**

**Findings:** f-20261224-8d0298ac, f-20261225-258f36e6 (both in the session's findings worktree; nothing new recorded by this run).

**For the orchestrator.** File as beads the small follow-up (the `review --record --by` row with the `cmd_ship` comment) and the owner's question (should `ship` with no URL also refuse when there is nothing to send?). The session branch needs no reset until the session docs pull request has merged.

**Crew commits:** attempted 2 / accepted 2 / refused 0 (the two closing commits that carry the bead line and this note).

`review --lag`, run from the findings worktree (exit 0), listed three other beads and not this one: `water-mill-c8jj`, `water-mill-dqk`, `water-mill-sst`. That worktree's checkout holds no note for this bead, so its absence there shows little; the two findings above are in its findings file.
