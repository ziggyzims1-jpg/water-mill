# Handoff — water-mill-skb

## Millstone (2026-12-09)

**Where things stand.** Branch `claude/skb-bd-install-command`, PR number in the run record and PR body. Normal `make verify` green: 1402 passed in 4 min 30 s (commit base d8dd66d plus this change). Runner-like gate: see the PR body. Not blocked.

**Findings:** f-20261209-32f52537, f-20261209-e93cfd1a, and f-20261209-f2add327 (the owner's Mac run of init.sh, STATUS.md row corrected). `remember` printed `author: human` on each; odd for an agent's own recording.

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
