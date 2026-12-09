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
