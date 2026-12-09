# Handoff — water-mill-skb

## Millstone (2026-12-09)

**Where things stand.** Branch `claude/skb-bd-install-command`, PR number in the run record and PR body. Normal `make verify` green: 1402 passed in 4 min 30 s (commit base d8dd66d plus this change). Runner-like gate: see the PR body. Not blocked.

**Findings:** f-20261209-27b7f0b6, f-20261209-87007a01, f-20261209-4dc504ac (in the session's findings pull request; first recorded on this branch as f-20261209-32f52537, f-20261209-e93cfd1a, f-20261209-f2add327, then moved and re-recorded with cause pending by the orchestrator under the master's rules)

**What was tried and did not work.**
- First test file read `starter/files/docs/START-HERE.md`; a built starter has no `starter/`, so the starter's own gate (run by `init.sh --example` in the instance tests) failed. That test now lives in `tests/instance/test_bd_install_command_docs.py` (not shipped); the rest ships.
- Left a stray `import stat` (ruff caught it).

**Decision: how a failed install reaches the session.** `cloud-setup.sh` still exits 0 (non-zero before the report would only produce `canon drift: NOT RUN (... exited N ...)` with no cause, and would hide the reason). On failure it logs `cloud-setup: bd install failed: <cause>` AND prints `session setup: bd NOT INSTALLED (<cause>); ... install it by hand: <command>`. `session-start.sh` now copies `^(canon drift|session setup):` lines, and `session_start_merge.py` treats `NOT INSTALLED` as a warning mark (the systemMessage header is now "At session start:" instead of "Canon drift at session start:"; no test pinned the old header). Reason: bd prime failing with "command not found" prints on stderr only, which a hook that exits 0 never shows, so it does not already say so. Causes named: npm missing; npm exit non-zero (its last line); npm exit 0 but `bd --version` fails (first line, e.g. "bd binary not found"). A bd that runs but is not the pin is used as is and logged. A bd already on PATH is untouched as before.

**Lessons for the graph.** See the two findings above.

**Seams.** `.github/workflows/verify.yml`'s step text (single source, as test_verify_workflow does); `cloud-setup.sh` as a process with a stand-in npm (args, CI state it saw, stderr, exit); `init.sh`'s fix line; START-HERE text; `session-start.sh` stdout object.

**Proofs run (real npm, temporary `--prefix`, `CI=true`, bd 1.3.4).** npm 10.9.9 (container) and npm 12.2.3 (fetched into a scratch prefix): old command exit 0 and "bd binary not found" on both (12.2.3 also warns install-scripts); new command prints `bd version 1.3.4` on both. The real `cloud-setup.sh` with npm 12.2.3 and `CI=true` installed bd quietly into a temp `npm_config_prefix`. Not run: npm 11.19.1 (the runner's); container's own /opt/node22/bin/bd untouched.

**Look here first.** `scripts/cloud-setup.sh` install block (~line 94) and `tests/test_bd_install_command.py`.

**Open questions for the human.** Is a `session setup:` line prefix acceptable beside `canon drift:`, or should the hook get a general channel? Chosen as the smallest change.

**Follow-ups worth a bead.** START-HERE line ~76 says Node and npm are needed "only if you install bd the way cloud-setup does"; now also the route a newcomer is told to take when bd is missing. Not changed (out of what the bead asked).

## Bolter (2026-12-09)

Reviewed PR #197 at 482ae7d (diff `origin/main...482ae7d`, 3 commits) against the repo's standards. Report-only.

**Sources:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/0001`-`0018`, `CLAUDE.md`, the master's rules file. Missing: `CONTRIBUTING.md` (the repo has none; not a finding).

**Blocking**
1. Red before green not shown. `CODING_STANDARDS.md`, "Written conventions (canon/README.md and the crew files)": "a PR shows the new tests failing on the base ("Red before green"), unless it is docs-only." This PR is not docs-only. It adds `tests/test_bd_install_command.py` and `tests/instance/test_bd_install_command_docs.py`, and millstone's handoff says red before green was NOT run. To conform: run the two new test files against the base's `scripts/`, `starter/files/docs/START-HERE.md` and `scripts/session_start_merge.py` (new tests, old code), and quote which ones fail and how in the handoff and the PR body. `test_a_bd_that_runs_but_is_not_the_pin_is_used_and_said` and `test_a_missing_npm_is_the_cause` should fail on the base. If one passes there, say so.

**Advisory**
- Stale descriptions of the hook (fix in this PR; not auto-mill). The diff widens what the hook copies to `^(canon drift|session setup):` and adds `NOT INSTALLED` to the warning marks. Five places still say it copies only `canon drift:` lines and warns only on DIFFERS / NOT RUN: `CLAUDE.md:50-53`, `docs/AI.md:692-695` (this contradicts the new `docs/AI.md:1068-1076` in the same file), `scripts/session-start.sh:11-14`, `scripts/session_start_merge.py:1,15-16`, `tests/test_session_start_hook.py:7`. Also the `WARN_MARKS` comment (`session_start_merge.py:25-28`) names the producers and the test for only two marks; `NOT INSTALLED` comes from cloud-setup.sh and is pinned by `tests/test_bd_install_command.py`. Fix: name the second prefix and the third mark in each place.
- Contradicting comment, `scripts/cloud-setup.sh:105`: "`bd prime` then fails visibly". The handoff's own decision says bd prime's failure goes to stderr, which a hook that exits 0 never shows. That is why the `session setup:` line exists. Fix: delete the clause, or say the `session setup:` line is what is visible.
- Possible Duplicated Code, `scripts/cloud-setup.sh:108` and `:122`: the install command is spelled out twice, once run and once printed. If one changes alone, the printed fix differs from what ran, and no test compares the two directly. Fix: build the argv once (`bd_install=(env -u CI npm install -g --allow-scripts=@beads/bd "@beads/bd@$BD_VERSION")`), then run `"${bd_install[@]}"` and print it with `${bd_install[*]}` and the quotes. [auto-mill candidate]
- Possible Mysterious Name, `scripts/session-start.sh:82` `$tmp/drift.txt`, and `scripts/session_start_merge.py` `merge(raw, drift)`: both now carry `session setup:` lines too. Fix: rename them to `report.txt` / `report_lines`. [auto-mill candidate]
- Possible Duplicated Code in tests, `tests/test_bd_install_command.py`: `test_cloud_setup_runs_the_workflows_command` repeats `_failing_world`'s stand-in npm setup. Fix: give `_failing_world` an extra-PATH/env argument and use it in both. Also on line 111, `command_for(PIN).replace("$version", PIN)` has a no-op `.replace`. Drop it.
- Note for sluice (spec, not standards): when the install fails, cloud-setup.sh still exits before the canon-drift report. The session now gets the `NOT INSTALLED` line but no `canon drift:` summary and no `NOT RUN` line. Check whether that is the intended behaviour.

**Findings:** f-20261209-9c26b7bb (in the session's findings pull request; lesson, cause pending: a green gate does not show red before green). Bolter first recorded it as f-20261209-b303f9cb in a local commit in its own worktree; under the master's later rule (findings travel in one findings pull request, and bolter commits nothing) the orchestrator re-recorded it with `remember` in the findings worktree, and that commit was never pushed.

**Crew commits:** attempted 1 / accepted 1 / refused 0, a local commit that never reached the branch (the master then ruled that bolter makes no commit).

**Run record:** `knowledge/agent-runs/bolter-water-mill-skb-a2b1d67b25de.jsonl`, one line, key `session:1f2122c1-e7eb-555f-a3f0-bbe250b9d562:agent-a2b1d67b25de25dc7`, role bolter, bead water-mill-skb, pr 197, tool_calls 10, duration_s 54.409, transcript_located true. It was recorded before this section was written, so it undercounts the end of the run.

## Sluice (2026-12-09)

**Verdict: approve_after_fixes.** The bead's three places (init.sh's fix line, cloud-setup.sh's install, START-HERE) carry the workflow's command and a test pins each to the workflow's `run:` text. Out of scope respected: `.github/` untouched. Millstone's design stands (the master's ruling); I fixed what it left false or fragile.

**Red before green** (bolter's blocking finding; resolved by running it). The two new test files and the branch's tests/instance/test_init_script.py, copied onto a worktree of origin/main 6a6418a with main's scripts and START-HERE: 9 failed, 0 passed. init.sh line: no `--allow-scripts` command in the add_problem string. cloud-setup: npm saw `install -g @beads/bd@1.3.4 CI=true`, expected `--allow-scripts=@beads/bd ... CI=unset`. Exit-0-no-binary and not-the-pin: base runs to `cloud-setup: done` with no cause. npm-fails and missing-npm: base prints only `cloud-setup: bd install failed`. Hook: base stdout empty (`JSONDecodeError` on `''`), the `session setup:` line reached nobody. START-HERE (instance): no such command. init_script's changed assertion: refusal quotes the old command. No new test passed on the base. Also in the PR body.

**Bolter's advisories.** Stale descriptions: all fixed (CLAUDE.md hook paragraph and cloud-setup paragraph, docs/AI.md hook paragraph, session-start.sh header, session_start_merge.py docstring and WARN_MARKS comment, test_session_start_hook.py header; cloud-setup.sh's "fails visibly" clause gone). Duplicated install command: one array `bd_install` plus `bd_spec`, run and printed from the same words. `drift.txt`/`merge(raw, drift)`: renamed `report.txt`/`lines`. Test duplication and the no-op `.replace`: fixed (`_setup_with_npm`). All in 7cf9e3c. No auto-mill beads filed (master's rule: crew files none).

**My call on drift after a failed install: run it.** A failed install now sets `bd_ok=false`, skips only the beads-database loop (one log line, `no bd: beads databases not built`), and still runs `make install` and the canon-drift report. Why: neither needs bd, and skipping them gave the session NOT INSTALLED but no drift summary or NOT RUN line, which is the silence the drift report exists to prevent; `make install` is also what the session's gate needs. Pinned by `test_a_failed_install_still_runs_the_steps_that_need_no_bd` and by the real-hook test.

**Found and fixed (7cf9e3c).** (1) A bug in millstone's install block: an npm that fails with no output ended cloud-setup.sh with exit 1 and no cause (`grep -v` on empty input returns 1; pipefail plus errexit on the assignment). Reproduced by hand before the fix (rc=1, last line "installing bd"); now "no output", exit 0. (2) session-start.sh's NOT RUN condition tested "report file empty", so a setup that printed only a `session setup:` line and then exited non-zero lost its NOT RUN line; now it tests for a `canon drift:` line. (3) The hook test drove a stand-in setup; it now drives the real cloud-setup.sh through the real session-start.sh. (4) START-HERE's Node and npm row now names init.sh's route. (5) `knowledge/findings.jsonl` back to main's. STATUS counts re-measured: 5ab0f0b.

**Mutation runs** (patch-file restore, no stash). Hook grep back to `canon drift` only: 3 tests red. NOT INSTALLED mark removed: 2 red. Old NOT RUN condition: 1 red. Old install command run: 1 red. Early `exit 0` restored: 6 red. Replacing `sed` with `grep -v` inside `out_line` stayed green: equivalent there (the function runs inside `$(...)`, where errexit is not inherited, and falls back to "no output"), not a gap.

**Gates.** Normal `make verify` on 7cf9e3c: 1406 passed, 4m44s; runner-like (fresh shadow, claude/codex/gmake hidden, empty HOME, no token, CI=true): 1406 passed, 4m53s. Final tree 9900b07 (main's bead lines and the STATUS row only): normal gate 1406 passed, 4m50s; runner-like not re-run there (the only differences from 7cf9e3c are those two files). Built starter from 7cf9e3c: 278 files, `git init -b main`, `make install`, `CI=true make verify` 1155 passed in 1m50s; STATUS says the same.

**Not fixed / concerns.** The merge commit f6b36ca (main into the branch) has no crew trailers (git's default message); the squash drops it. A `session setup:` prefix beside `canon drift:` stays the chosen channel (millstone's open question, for the owner). Not run: npm 11.19.1 (the runner's) through cloud-setup.sh. Millstone's CI on 482ae7d: verify success.

**Findings:** f-20261209-dd6f73ae, f-20261209-d7f8709d (in the session's findings pull request).

**Crew commits:** attempted 5 / accepted 5 / refused 0 (f6b36ca merge, 7cf9e3c, 5ab0f0b, 9900b07 merge, and the commit carrying this section and the run records).

**Run record:** `knowledge/agent-runs/` sluice line, recorded before the push with verdict approve_after_fixes and 1 round; it cannot count the push, CI's result on the new head, or this section.

## Tailrace (2026-12-09)

**VERIFIED** (verify only; nothing merged, closed, committed or pushed). PR #197, head 05d73c822c1f7049a5f77168ffd12564002758d6 confirmed on GitHub.

- Main: `origin/claude/skb-bd-install-command..origin/main` is empty; main has gained nothing since the branch's last merge of main (9900b07).
- CI check-runs on the head: `verify` completed/success (job 148283935714), `sync` completed/success.
- Install bd step: `npm 11.19.1, node v24.22.3, bd pin 1.3.4` then `bd version 1.3.4 (7ef2fd05e)`. Pytest: `1406 passed in 337.66s (0:05:37)`, no skips (log has no "skipped"), then `verify: passed`.
- Crew lines, all commits on origin/main..branch: c7ea246, 3156f4f, 482ae7d (Mill-Agent millstone, Mill-Bead water-mill-skb); f6b36ca merge of main (no lines, expected); 7cf9e3c, 5ab0f0b, 9900b07 (a merge, but it carries the lines), 05d73c8 (Mill-Agent sluice, Mill-Bead water-mill-skb). Squash trailers: `Mill-Agent: millstone`, `Mill-Agent: sluice`, `Mill-Bead: water-mill-skb`.
- `git diff --stat origin/main...branch -- knowledge/findings.jsonl .beads .github canon`: empty. No non-run-record file and not the PR body names a model.
- **Findings:** none -- landing verification taught nothing new.

## Landed (2026-12-09, orchestrator)

**LANDED** PR #197 squash-merged by the master session as afb0ed508e2c62db9a48bb849c42a3cc38d82e4f on main, at head 05d73c8. CI `verify` on 05d73c8: `npm 11.19.1, node v24.22.3, bd pin 1.3.4`, `bd version 1.3.4 (7ef2fd05e)`, `1406 passed in 337.66s`, none skipped. The master's own gate at that head merged with main: 1406 passed in 5 min 1 s; the master also ran the old and new install commands in temporary npm folders with `CI=true` (npm 10.9.9): the old one left "bd binary not found", the new one a bd printing `bd version 1.3.4 (7ef2fd05e)`.

- Starter on 7cf9e3c (sluice): 278 files, 1155 tests passed with `CI=true make verify`, about 1m50s; docs/STATUS.md says the same.
- Red before green (sluice, after bolter's blocking finding): the new and changed tests against origin/main 6a6418a's files gave 9 failed, 0 passed.
- Bead: water-mill-skb closed on branch `claude/skb-close-beads`, which also carries the follow-ups water-mill-nfv (P3, run cloud-setup.sh with npm 11.19.1) and water-mill-iud (P3, the owner's question: one general report prefix for the session-start hook), both label `starter`, no parent.
- auto-mill: none.
- Findings: six, all cause `pending`, in the session's findings pull request (branch `claude/skb-findings`), which only the owner merges: f-20261209-27b7f0b6, f-20261209-87007a01, f-20261209-4dc504ac (millstone), f-20261209-9c26b7bb (bolter), f-20261209-dd6f73ae, f-20261209-d7f8709d (sluice). The first four were re-recorded by the orchestrator in the findings worktree with cause `pending` after the master's rules changed mid-run (findings travel in one separate pull request; `none` is a person's answer); their first ids never reached main.
- Crew commits for this bead: attempted 9 / accepted 9 / refused 0 (millstone 3, sluice 5 on the branch; bolter 1 local commit, never pushed, under a rule the master then withdrew). One tool call was refused: millstone's `git stash list` (the git-stash guardrail hook); not retried.
