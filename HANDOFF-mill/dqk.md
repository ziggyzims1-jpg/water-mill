# Handoff — water-mill-dqk

## Millstone (2026-12-24)

**Where things stand** — branch `claude/mill-batch-c`, commit 00783d9, PR #350 (https://github.com/ziggyzims1-jpg/water-mill/pull/350), not blocked. `make verify` on 00783d9: 2512 passed, exit 0. Starter built from 00783d9, own `make verify`: 2145 passed, exit 0. The two changed files under the runner-like PATH: 122 passed (not the whole gate). CI on the PR was not waited for. main had moved by findings commits only, so it was not merged in.

crew commits: attempted 1 / accepted 1 / refused 0

**What was tried and did not work** — Nothing abandoned. Removing the hook from `.claude/settings.json` alone does not reach the registration assertion (drift fails first).

**Lessons for the graph** — Seeing the registration assertion fail alone needs canon settings and the checkout to drop the hook together. **Findings:** f-20261224-edb81667 (in the session's findings pull request)

**Seams** — `watermill.sync.check` (public: canon against the committed checkout); the committed `.claude/settings.json` (hook registration, SessionStart, permissions).

**Look here first** — `test_water_mill_itself_is_in_sync_with_the_guardrail` in `tests/test_git_guardrail.py`. In a starter it reads the overlay `starter/files/.claude/settings.json`, so that file and `canon/settings.managed.json` must agree for the copy's gate.

**Open questions for the human** — none.

**Follow-ups worth a bead** — none.

## Bolter (2026-12-24)

Reviewed PR #350 at 00783d9 (one commit, two test files) against main.

**Standards sources** — read: `CODING_STANDARDS.md`, `CONTEXT.md`, `CLAUDE.md`, `docs/MASTER-RULES.md` (searched for the test and starter rules). `docs/adr/` listed, no ADR opened in full: judging by their titles none governs where a test file lives. Missing: `CONTRIBUTING.md`.

**Blocking: none.** Red-before-green evidence and seams are in the PR body, the commit title is conventional, no off-limits file, hook copy or canon file is touched.

**Advisory: none.**

**Checked** — the two changed files run in a detached worktree at 00783d9: 122 passed. The full gate and the starter build were not run by me; those counts are millstone's. No other tracked file outside `HANDOFF-mill/` and `.beads/` names either test or `test_owner_data`, so the move leaves no stale reference there.

**For sluice** — f-20261014-62d08f (drift masks other failures in `tests/test_git_guardrail.py`) is close to millstone's new f-20261224-edb81667; the new one adds how to reach the registration assertion alone. Not a contradiction, so no supersede proposed.

**What failed** — nothing.

**Findings:** none -- no blocking finding, so no repeatable trap to record.

**Run record** — `/home/user/.mill-stage/water-mill/dqk/agent-runs/bolter-water-mill-dqk-a21b6dad2548.jsonl` (left in staging, not committed).

## Sluice (2026-12-24)

**Verdict: approve.** Head 00783d9, nothing pushed. All three "done when" points of the bead hold.

**Scope** — two test files only; no hook copy, canon file, manifest or other off-limits path. The moved test is the old one minus its last assertion; that assertion stays in `tests/instance/test_owner_data.py`.

**Red before green** — the PR body's evidence is believable and I reproduced it against a starter I built from 00783d9 (millstone had altered archives of the repository, not a starter). In copies of it: a hand-edited `.claude/agents/millstone.md` fails drift; the guard's PreToolUse entry removed from `.claude/settings.json` fails drift; the hook command renamed in canon and checkout together fails the registration assertion; SessionStart removed gives `KeyError: 'SessionStart'`. The unaltered copy passes. The base starter's file does not hold the test. In a second worktree of this repository, `permissions` removed: only `test_water_mill_keeps_its_own_permissions_entries` fails.

**Gates I ran** — `make verify` on 00783d9: 2512 passed in 1081.44s, exit 0. The built starter, `git init`, `git add -A`, `make install`, `make verify`: 2145 passed in 270.38s, exit 0. The two changed files under the runner-like PATH: 122 passed. CI check `verify` on 00783d9: success.

**What failed** — my first two tries at the registration-only case still reported drift: renaming the hook in `canon/settings.managed.json` and `.claude/settings.json` is not enough, `.claude/watermill-managed.json` must be rewritten too (`sync.make_plan` then `sync.apply_plan` in the copy does it). My mistake in the scratch copy, not a fault in the change.

**Bolter's findings** — blocking none, advisory none; nothing to resolve. **Auto-mill beads filed:** none.

**Not done** — the whole gate under the runner-like PATH; the real CI run covers it.

**For the lander** — main has moved past the base; millstone reports findings commits only.

crew commits: attempted 0 / accepted 0 / refused 0

**Findings:** none -- no fix pushed and no mutation left a test green.

## Tailrace (2026-12-24)

**LANDED** — MERGED. PR #350 was squash-merged into main by the master session as `abb4fd264db79b9a323a0d68cc93e206b1b6af70`, from head `00783d9b149f0248f8f4e82f5b9cae824b434c7a`, the head sluice approved. Tailrace merged no pull request and opened none; it did only the steps after the merge.

**Step 0b** (main in the head) was set aside by the master's rule for this batch, main having changed only files the pull request does not touch.

**Conflicts** — none. `origin/main` merged cleanly into `claude/mill-batch-c` with a plain `git merge`; the merge commit was then amended, before any push, to carry the crew trailers.

**bd close** — `✓ Closed water-mill-dqk — Starter: keep the guardrail sync checks in the shipped suite; only the permissions assertion is the owner's: Merged in PR #350`. The import before it, from main's bead file, said `Imported 227 issues ... (1 stale skipped; use --allow-stale to restore older rows)` and `Updated 2 existing issue(s)` (water-mill-sst and water-mill-hifi, open to closed). No auto-export warning. `scripts/beads_merge.py` reported `changed ids: water-mill-dqk` only, one line in the bead file.

**auto-mill: none.**

**Carried to main by** — the bead close by the beads-sync workflow; this note and the run records wait on `claude/mill-batch-c` for the session docs pull request. The finding is on `claude/mill-batch-c-findings` and is not in the graph until a person merges the findings pull request, so `review --lag` may list this bead until then. Nothing new was learned in landing.

crew commits: attempted 3 / accepted 3 / refused 0

**Findings:** f-20261224-edb81667 (millstone's lesson, in the session's findings pull request; none added by tailrace)

**review --lag** — run through the findings worktree's code with `--root` at the checkout holding this note (main's graph): exit 0, `water-mill-dqk [water-mill] landed 2026-12-24` is listed, and it is the only bead listed. That is expected while the findings pull request is unmerged. Run from the findings worktree itself (exit 0), dqk is not listed; that tree does not hold this note yet.
