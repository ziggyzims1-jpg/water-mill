# Handoff — water-mill-i9s

## Millstone (2026-12-09)

**Where things stand.** Branch `claude/i9s-bead-file-matches-bd-export`. Not blocked. `make verify` normal: 1430 passed, 295 s. Runner-like (`CI=true`, claude/codex/gmake hidden, bd on PATH, empty home): 1430 passed, 317 s, nothing skipped.

**What was tried and did not work.** First `make verify` failed ruff B905 (`zip` without `strict=`) in the new test; fixed in a second commit. Nothing else abandoned.

**Lessons for the graph.** Findings: f-20261209-94b98385 (in the session's findings pull request).

**Seams.** `scripts/make-example.sh` as a process plus the real `bd import` / `bd export` / `bd close` in a copy of the generated project. Test 1 checks the file written without bd equals the one written with bd, and that import then export gives the same bytes. Test 2 checks that closing one bead changes exactly that bead's line.

**Look here first.** The three bead lines in `scripts/make-example.sh` and `_DRIFT` in `tests/test_make_example.py`, whose failure message says what to do on the day the pinned bd changes its export.

**Open questions for the human.** None.

**Follow-ups worth a bead.** The README and STATUS still say nothing about tailrace's close step on a practice run; a first real practice run after this merge would show whether `example-1` now reads closed on main.

## Bolter (2026-12-09)

PR #205, head 33b632b, reviewed detached in its own worktree against origin/main a420a14 (diff: scripts/make-example.sh, tests/test_make_example.py, docs/STATUS.md, the millstone handoff).

**Sources used:** CODING_STANDARDS.md, docs/adr/0001-0018, CONTEXT.md, CLAUDE.md (root), the session rules. **Missing:** CONTRIBUTING.md (none in the repo); no folder CLAUDE.md under scripts/ or tests/. Recall ran (`--cell ''`); nothing on point beyond the make-example.sh lessons already in the graph.

**Blocking:** none. Checked: no bead or finding id in scripts/; docs/STATUS.md updated in the same PR and the measurement names its commit (84df8a1); the new tests sit at the seam (real bd, files on disk) with literal expected values; the new bd calls use `_env()` (BD_DOLT_AUTO_PUSH=false); conventional commit subjects; tests/ is exempt from E501.

**Advisory:**
1. Duplicated Code (judgement), tests/test_make_example.py:469 `_bd` is added, but lines 458 and 536 still spell `subprocess.run(["bd", ...], cwd=..., env=_env(), ...)` inline. Fix: move `_bd` up beside `_git` (line 76) and call it from both sites. Test-only, no fence, security, schema or CI. [auto-mill candidate]
2. Style (not covered by the documents), scripts/make-example.sh:23: the edited header comment line is 110 columns inside a paragraph wrapped at about 78. Fix: rewrap the paragraph. Too small for its own bead; fold it into any later edit of the script.
3. Style, docs/STATUS.md "The starter build" row: the new count sits in a parenthesis nested before another parenthesis ("(measured on a827751; on 84df8a1 ... again) (without `bd` 25 skip; ...)"). Fix: make the 84df8a1 count its own sentence. Not a candidate.

**Findings:** none -- no blocking finding, so no repeatable trap to record; smells are never findings.

crew commits: none (bolter is report-only).

Run record: `knowledge/agent-runs/bolter-water-mill-i9s-a24853fea889.jsonl` (written in the review worktree, copied to /tmp/claude-0/s/444373262691/scratchpad/bolter/agent-runs/ and the stage), one line:
`{"agent_kind": "mill-crew", "cost_usd": null, "detail": {"agent_id": "a24853fea889e3974", "agent_type": "bolter", "arm": null, "bead": "water-mill-i9s", "bead_hint": null, "cache_creation_1h_tokens": 0, "cache_creation_5m_tokens": 103949, "cache_creation_tokens": 103949, "cache_read_tokens": 385368, "crew_key": "crew:water-mill-i9s", "cwd_repo": "water-mill", "error_count": 0, "input_tokens": 10, "interrupted": false, "message_count": 5, "model": "claude-opus-5-5", "models": ["claude-opus-5-5"], "output_messages_final": 5, "output_messages_partial": 0, "output_tokens": 2678, "output_tokens_floor": false, "pr_number": 205, "role": "bolter", "session_id": "f85a7111-7ce4-5c8c-b185-c34b087aae6c", "sluice_rounds": null, "stopped_by_user": false, "tokens_total": 2688, "tool_call_count": 6, "transcript": "-home-user-water-mill/f85a7111-7ce4-5c8c-b185-c34b087aae6c/subagents/agent-a24853fea889e3974.jsonl", "transcript_located": true, "verdict": null}, "duration_seconds": 25.945, "ended_at": "2026-12-09T14:23:50.018Z", "fields_inferred": [], "key": "session:f85a7111-7ce4-5c8c-b185-c34b087aae6c:agent-a24853fea889e3974", "outcome": null, "project": "water-mill", "recorded_at": "2026-12-09T14:23:50+00:00", "schema": 1, "source": "recorded", "started_at": "2026-12-09T14:23:24.073Z", "subject": "water-mill-i9s", "title": null}`

## Sluice (2026-12-09)

**Verdict: approve_after_fixes.** The change does what the bead asks: the three bead lines in `scripts/make-example.sh` now carry bd 1.3.4's twelve keys in its order, and both "Done when" tests exist, run the real bd, and fail under CI without it (`needs_bd`, `tests/ci_skips_fail.py`).

**Red before green.** Reproduced: with only `scripts/make-example.sh` put back to origin/main and the new tests kept, both new tests fail (`exported == written` false; close test `[False, False, False]`), each with the `_DRIFT` message. Restored, both pass.

**Bolter.** No blocking findings. All three advisories fixed in this commit rather than filed: `_bd` moved beside `_git` and used at both former inline `bd ready` sites; the header paragraph of `scripts/make-example.sh` rewrapped to 78 columns; the 84df8a1 count in docs/STATUS.md made its own sentence. No auto-mill bead filed.

**Also fixed.** `_DRIFT` now opens by saying it is the alarm for the day the pinned bd (`BD_VERSION` in `scripts/cloud-setup.sh`) changes what `bd export` writes, then what to rewrite; before, it described the mismatch without saying what event it guards.

**Verified independently.** Built the practice project by hand without bd and with bd 1.3.4: the two bead files are cmp-identical; `bd export` in the bd copy is cmp-identical to the file; after `bd close example-1` exactly one line differs and git status stays clean. Followed the closing message's later-load route in the no-bd copy (`bd init --prefix example ... && bd import`): export is identical there too. Byte equality covers values (timestamps, priority 2, the `\n\n` and `\"` in descriptions), not only keys. The closing message, the header and README text about the bead file are still true. Starter on this tree: 281 files, 1179 tests collected, as docs/STATUS.md says for 84df8a1. Gates on the final tree: normal `make verify` 1430 passed, 290 s; runner-like (`tests/runner_path.py` header, fresh shadow folder, `CI=true`, empty home) 1430 passed, 302 s, nothing skipped; the leak check (`tests/instance/test_leakcheck.py`) runs inside both. CI `verify` on 33b632b: success.

**Not fixed / concerns.** Millstone wrote no run record for its run (`agents whoami` only, no `agents record`); none was fabricated. The starter's own gate was not rerun on this tree (only collected). Whether a real practice run now ends with the bead closed on main is unproven until one runs. Millstone's follow-up (README/STATUS say nothing of tailrace's close step on a practice run) stands.

**Findings:** f-20261209-fdad4003 (failure message of a pin-shape test must name the pin change it guards).

crew commits: attempted 1 / accepted 1 / refused 0 (counted before the push; see the orchestrator's report if that changes).
