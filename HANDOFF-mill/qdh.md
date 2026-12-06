# Handoff — water-mill-qdh

## Millstone (2026-12-01)
- **Where things stand**: PR #153, head 61e4151 on claude/focused-goodall-6ryfoz (fast-forward push). `make verify` 929 passed. CI-like (no bd on PATH, dependency-less python3 first): verify passed, 907 passed 22 skipped (old needs_bd skips; none in the new test file). Not blocked.
- **What was tried and did not work**: nothing abandoned. One slip: I first edited the files in the main checkout, then moved them to the worktree (copied, reverted main, verified git status clean there). A hung setup first produced no drift line (silence reads as clean), so the wrapper now adds `canon drift: NOT RUN (session setup stopped after Ns)` on timeout rc 124/137.
- **Lessons for the graph**: a SessionStart wrapper that merges into bd prime's JSON must fall back to bd prime's raw stdout when there is nothing to add, so a laptop or non-cloud session is byte-identical to before. `timeout` is absent on macOS: the wrapper's bounds apply only where it exists (unbounded there, as before).
- **Seams**: `scripts/session-start.sh` as a process; the real SessionStart command string from `.claude/settings.json` run with CLAUDE_PROJECT_DIR at a temp factory (real cloud-setup.sh, real watermill drift, stand-in bd); `--setup sync-factory.sh` laptop form.
- **Look here first**: scripts/session-start.sh, then `merge` in scripts/session_start_merge.py.
- **Open questions**: the owner's laptop step (workshop hook -> `bash <checkout>/scripts/session-start.sh --setup sync-factory.sh`) is NOT done; documented in docs/AI.md. Wrapper passes the hook's stdin to bd prime but gives setup </dev/null.
- **Follow-ups**: end-to-end check in a fresh cloud session (orchestrator, per bead); no `timeout` fallback watchdog for macOS.

## Bolter (2026-12-01)

PR #153, head 61e4151 (confirmed), diff `origin/main...origin/claude/focused-goodall-6ryfoz`: 6 files (`.claude/settings.json`, `CLAUDE.md`, `docs/AI.md`, `scripts/session-start.sh`, `scripts/session_start_merge.py`, `tests/test_session_start_hook.py`).

**Sources:** present and used: `CODING_STANDARDS.md` (root), `CONTEXT.md`, `docs/adr/0001`-`0018`, root `CLAUDE.md` ("Working here", "Conventions"), `canon/README.md` (settings), `.claude/watermill-managed.json`, plus the Fowler baseline. Missing: `CONTRIBUTING.md`, `docs/CODING_STANDARDS.md` (the root one exists). `docs/SAFETY.md` does not apply: none of its four files is touched.

**Blocking: none.** Checked and not breached:
- `.claude/settings.json`: only the SessionStart command changed. SessionStart is not in `canon/` or `settings.managed.json` (canon/README.md:12 manages only its listed entries), so it is not a synced-copy edit.
- "No `|| true`" (CLAUDE.md Conventions; CODING_STANDARDS.md:20): `session-start.sh:59` `grep ... || : >"$tmp/drift.txt"` and the unconditional `exit 0` are in a hook the bead requires to exit 0, not in a gate step, so the rule (about green results) does not bite.
- Red before green is in the PR body (23 failed / 1 passed on base). Commit style conventional. `docs/AI.md` and `CLAUDE.md` both updated.

**Advisory** (judgements, never blocking):
1. Possible Duplicated Code / Primitive Obsession: `session_start_merge.py` `WARN_MARKS = (" DIFFERS from canon", "NOT RUN")` re-states wording owned by `watermill/cli.py:141` and the NOT RUN echoes in `cloud-setup.sh`/`sync-factory.sh`/`session-start.sh:63`. The real-chain tests catch a DIFFERS rewording; a NOT RUN rewording in cloud-setup.sh is caught only by the stand-in string. Fix: a comment at each producer naming the consumer, or a shared constant.
2. Untested path: `session-start.sh:44-51` (no `mktemp` scratch, "the old command, exactly") has no test; CLAUDE.md warns the paths nobody tested are where cleanup/fallback code fails. Fix: a test with `TMPDIR` at an unwritable directory asserting stdout is bd prime's object.
3. Dead guard: `tests/test_session_start_hook.py:250-253` `.stdout.split()[0]` raises IndexError on empty output, so `if mode:` and its comment never apply. Fix: `out = ....split(); assert out and out[0] == "100755"`, or drop the comment.
4. Possible Duplicated Code: PATH/env assembly repeated in `make_factory`, `run_real_hook` and `test_the_laptop_form...` (with `.replace("bare-python", "standin")` string surgery). Fix: one `hook_env(world, **extra)` helper. [auto-mill candidate] (test file only; no fence, security, schema, CI or hook file)
5. `session-start.sh:34`: a `--setup` with no value or an unknown argument silently falls back to cloud-setup.sh (a no-op off the cloud), so a typo in the laptop hook gives silence. Fix: on a bad argument, add a `canon drift: NOT RUN (bad argument ...)` line. Not a candidate (hook script).

**Findings:** none -- no blocking finding, so no repeatable trap to record.
**Recall:** ran; relevant leads f-20261201-21f2247e (silence-as-clean), f-20261201-8a3a47f9 (bare python3 in tests); both honoured by the diff.

**Run record:** `$STAGE/agent-runs/bolter-water-mill-qdh-a13c59d4cde4.jsonl` (key `session:d6e6c00f-f89b-59b5-9b42-3e94e8733248:agent-a13c59d4cde4cf19e`, role bolter, pr 153, transcript_located true).

## Sluice (2026-12-01)

**Verdict: approve_after_fixes.** Reviewed head 61e4151; pushed 389a70d (one fast-forward to claude/focused-goodall-6ryfoz). Approving head 389a70d.

- **Spec/scope.** Goal met. Six files, the bead's list; `.claude/settings.json` changes only the SessionStart command string. No canon/, safety files, Makefile, workflows, cli.py output or bd touched. Laptop not claimed fixed: docs/AI.md says "Laptop, not yet done", owner's step.
- **Red before green.** Reproduced: the new test file on origin/main, 23 failed / 1 passed (the pass is the off-cloud case, identical by nature).
- **Real hook, real bd.** Factory `scratchpad/fac with space/` (space in CLAUDE_PROJECT_DIR): a clone of 61e4151 plus copies of cheme-solver, claudiverse, zim-dashboard-demo-cell-1b, watermill-cell-template; real bd 1.3.4, real cloud-setup.sh (built the beads dbs), CLAUDE_CODE_REMOTE=true, command taken from settings.json and run with `bash -c`. Exit 0, 13 s; stdout one JSON object (keys hookSpecificOutput, systemMessage; hookEventName SessionStart); additionalContext starts with bd prime alone's context (string and UTF-8 bytes); the rest of the object equals bd prime's; appended: both DIFFERS lines and `checked 5, 2 differ; not checked ...`; systemMessage = "Canon drift at session start:" + the two DIFFERS lines, each naming `watermill sync <name>`. Off the cloud: stdout byte-identical to bd prime. On the cloud with every copy matching: no systemMessage, context gains only the summary line (and JSON is re-encoded ASCII-escaped; decoded context identical). Laptop form `--setup sync-factory.sh` with the real sync-factory.sh: one object, both DIFFERS lines, warning set (review --lag stays on stderr only; out of the bead's scope).
- **Found and fixed (389a70d).** Silence cases in the wrapper: setup exiting non-zero before any `canon drift:` line, a `--setup` file that is not there, and unknown arguments (`--setup` alone, `--setup=x`, extra args; bolter advisory 5) each printed nothing; now each adds a `canon drift: NOT RUN ...` line (so a warning). Setup exiting 0 with no lines (cloud-setup off the cloud) still adds nothing (tested). Merge bound overridable (SESSION_START_MERGE_TIMEOUT). Unusable TMPDIR retries /tmp before the old-command fallback. Docs: CLAUDE.md and AI.md list the NOT RUN cases.
- **Mutations** (file rewrite/restore, no stash), on 61e4151: drift before JSON, drop drift lines, always/never systemMessage, setup stdout through, no setup timeout, no prime timeout, no raw fallback, no NOT RUN on timeout, settings wrong path, context order: all RED. **GREEN (gaps)**: no merge timeout, setup stdin not /dev/null, bd prime stdin /dev/null, mktemp fallback body removed, venv python not first. On 389a70d all five RED, plus the new rules (rc NOT RUN, missing file, arg note, /tmp retry) RED.
- **Break-it** (stand-in bd): bd absent, bd exit 3, two objects, array, whitespace, 5 MB (0.1 s), no hookSpecificOutput, setup stdout, setup hang (2 s bound), setup ignoring TERM (7 s with -k 5), bg child, bd hang, no timeout binary, read-only TMPDIR, no exec bit, quotes/backslashes/`</script>` in a line: all one valid object with bd's context first. Non-UTF-8 from bd and no python at all: bd prime's raw stdout (today's behaviour, drift on stderr only).
- **Bolter.** Blocking: none. Advisories all fixed here: 1 comment at WARN_MARKS + a real-chain test with cloud-setup's own NOT RUN wording; 2 tests for the no-mktemp fallback and bad TMPDIR; 3 guard replaced by an assert; 4 one `hook_env` helper; 5 the arg NOT RUN line.
- **make verify** on 389a70d: normal 941 passed; CI-like (python3 = 3.11 -S without PyYAML first, no bd on PATH, .venv from 3.11) 919 passed, 22 skipped (none in the new file: 36 passed).
- **validate:** passes the hook check on the head; renaming session-start.sh gives `water-mill: settings hook points at a missing file: scripts/session-start.sh` (and drift says DIFFERS).
- **Not fixed / concerns.** No python or non-UTF-8 bd output still loses the drift lines (degrades to today). Setup bound 420 s now kills a cloud-setup that would have finished in 420-600 s before (none seen; 13 s here). macOS has no bound. The end-to-end check in a fresh cloud session is still the orchestrator's.
- **Findings** (not written with `remember`: the main checkout is not to be edited; for tailrace to file, `--task water-mill-qdh --cause pending`):
  1. lesson, tags session-start,silence, path scripts/session-start.sh: "A session-start wrapper must turn every way its setup can fail to report (non-zero exit before any report line, a missing setup file, an argument it does not understand) into a NOT RUN line; a setup that exits 0 with nothing printed is the only silence that means nothing to report."
  2. lesson, tags tests,hooks, path tests/test_session_start_hook.py: "Every bound and fallback in a hook script needs a test that forces it (an env override for the limit, PATH without mktemp for the no-scratch path, a setup that reads stdin for the stdin routing); five such paths in session-start.sh survived mutation until they had one."
- **Auto-mill beads:** none (every advisory fixed in scope).
- **Run record:** $STAGE/agent-runs/sluice-water-mill-qdh-a0f847e0a34f.jsonl (transcript located). Bolter's section appended above from bolter-qdh.md.

## Tailrace (2026-12-01)

**LANDED** PR #153 squash-merged at 5928d6f0c6537f40e42807b537d32ed684dc19f7 (verified head 389a70d, check run `verify` completed/success; main had gained nothing since the head was cut).

- No conflict. `bd close water-mill-qdh --reason "Merged in PR #153"`: closed, no auto-export warning. Export diff (sorted) differed only on water-mill-qdh (its rewritten title/description).
- auto-mill: none.
- Findings: filed f-20261201-9e6fb205 and f-20261201-19c5c739 (millstone's raw-fallback/macOS-timeout lesson; sluice's hook-bounds-need-a-forcing-test lesson). Sluice's first lesson (wrapper must turn every failed report into NOT RUN) not filed: f-20261201-21f2247e already says it. Travel: remember wrote into the main checkout; the lines were appended to this worktree and ride `claude/focused-goodall-6ryfoz` to main with the orchestrator's session docs PR (no second PR).
- Owner/orchestrator by hand: laptop hook step (docs/AI.md), end-to-end check in a fresh cloud session.
