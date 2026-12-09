# Handoff — water-mill-aok

## Millstone (2026-12-09)

**Where things stand.** Branch `claude/aok-make-doctor-agent`, commits 1219df4 (Makefile, instruction files, README, START-HERE, test) and 16a8e7c (CODEX.md sizes and note, STATUS). Normal `make verify`: 1470 passed in 361s (6m01). Runner-like gate: see PR body. Not blocked; `watermill/preflight.py` was not touched.

**Mechanism and why.** `AGENT = claude` in the Makefile (plain `=`, not `?=`) and `doctor` passes `--agent $(AGENT)`; `make doctor AGENT=codex` is the Codex form. Plain `=` so a stray shell variable `AGENT` cannot change what doctor looks for (tested); the agent is never guessed from what is installed. The alternative (doctor reading what init.sh was told) would need state saved by init.sh or preflight changes.

**What was tried and did not work.** First test run failed with `missing: bd, claude`: the tooling check also looks for the queue's bd, so the test adds an empty stand-in bd. First START-HERE edit landed between the code block and the paragraph that refers to it; moved after that paragraph.

**Lessons for the graph.** Two findings: f-20261209-da26454c (`=` vs `?=` for command-line-only Make variables), f-20261209-3870c107 (doctor test needs a stand-in bd too). **Findings:** those two ids (in the session's findings pull request).

**Seams.** `make doctor` / `make doctor AGENT=codex` in a built starter with the practice project registered, on a runner-like PATH (`tests/instance/test_make_doctor.py`): the tooling line is what is read. Make comes from `gate_make()`, not an assumed gmake. Red before green: 2 of 5 new tests fail on the old Makefile (AGENT=codex passes through nothing; AGENT=codex without codex shows ok).

**Look here first.** `Makefile` (AGENT, doctor) and `tests/instance/test_make_doctor.py`. The plain-form refusal message still says only `missing: claude`; naming `AGENT=codex` there would need `preflight.py` (off limits) - a possible follow-up for the master.

**Open questions.** None.

**Follow-ups worth a bead.** The refusal text of the tooling check could name the Codex form (preflight.py, the master's call).

crew commits: attempted 2 / accepted 2 / refused 0.

## Bolter (2026-12-09)

**Reviewed.** PR #222, branch `claude/aok-make-doctor-agent`, head 16a8e7c (commits 1219df4, 16a8e7c), diff against the merge-base with origin/main 5650457. Recall run (no hit on this seam beyond the guide and Codex-wording lessons). Report-only; nothing pushed or committed.

**Sources.** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0001-0018), root `CLAUDE.md` conventions. Missing: `CONTRIBUTING.md` (not a finding). `CONTEXT.md` and the ADRs define nothing the diff touches (no `AGENT` term, no doctor ADR).

**Blocking: none.** Checked: red before green (CODING_STANDARDS "a PR shows the new tests failing on the base") is met: 2 of 5 fail on the old Makefile, the other 3 pin unchanged behaviour (plain form refuses without claude, passes with claude, shell variable ignored); the rule does not ask every new test to fail. STATUS.md updated in the same PR. `tests/instance/` is not in `starter/manifest.txt` (`tests/*.py` and `tests/fixtures/**` only), so the shipped test count is unchanged. No pipe-masked or always-green step. README addition has no mill words. `=` over `?=` is right for the stated aim (an environment `AGENT` loses to a makefile assignment without `make -e`), commented at `Makefile:58-62` and pinned by `test_a_shell_variable_named_agent_does_not_change_what_doctor_looks_for`. Root `CLAUDE.md` edit is two lines inside the existing command block.

**Advisory.**
1. Dangling reference in a shipped doc, `docs/CODEX.md:110`: names `tests/instance/test_make_doctor.py`, which the starter does not carry (every other test path in CODEX.md, START-HERE.md and README.md names a shipped file; `tests/test_starter_guide.py::script_problems` checks only `scripts/` paths, so nothing caught it). Fix: say "a stand-in test in this factory's own suite (not shipped in the starter)" or drop the path and keep the description. `[auto-mill candidate]` (one doc line; better fixed by sluice now).
2. `docs/CODEX.md` section 2 opens "nothing in this section needs a Codex equivalent", and its first bullet now gives one (`make doctor AGENT=codex`). Fix: soften the intro, e.g. "none needs a Codex equivalent except `make doctor`, which takes the agent command".
3. Possible Duplicated Code: the `world` fixture's build-the-starter-and-link-`.venv` steps (`tests/instance/test_make_doctor.py:44-48`) repeat `tests/instance/test_init_script.py`. Fix: a shared helper in `tests/instance/` when a third copy appears. Judgement; not a candidate.
4. `test_agent_codex_without_codex_refuses_naming_codex` asserts the text only, not `returncode != 0` as its plain-form sibling does. Fix: add the exit-code assert. Judgement.

Millstone's own follow-up (refusal text naming `AGENT=codex`, needs `preflight.py`) stands; the master's call.

**Findings:** none -- no blocking finding, nothing repeatable to record.

**Run record:** `knowledge/agent-runs/bolter-water-mill-aok-a163dfa168ce.jsonl` (copy in `$STAGE/agent-runs/` and `/tmp/claude-0/s/413881626715/scratchpad/bolter-aok-record.jsonl`; one line, metadata only).

crew commits: attempted 0 / accepted 0 / refused 0 (report-only).

## Sluice (2026-12-09)

**Verdict: approve_after_fixes.** PR #222 does what the bead asked: `make doctor` passes `--agent $(AGENT)`, `make doctor AGENT=codex` passes the tooling check with only a stand-in `codex` on a runner-like PATH, the docs a Codex reader opens give that form, and nothing says it works in Codex. `AGENT = claude` (plain `=`) instead of the bead's `?=` is a deliberate, documented and tested choice (a shell variable `AGENT` cannot change what doctor looks for); the master left the mechanism to the crew. `watermill/preflight.py` untouched; no off-limits file in the diff; `knowledge/findings.jsonl` unchanged.

**Main merged in.** origin/main 4da3672 merged with a merge commit (25fa53c), no conflict.

**Red before green.** Checked by mutation in my worktree (the test builds the starter from the worktree, so a Makefile edit reaches it): the base form (`doctor` with no `--agent`) fails 2 of 5, as the PR body says; `AGENT ?= claude` fails the shell-variable test; `--agent codex` hard-coded fails 3. Every mutation is caught.

**Bolter's findings.** Blocking: none. Advisory 1 (CODEX.md named an unshipped test path) fixed in 532bc40: now "a stand-in test in the factory's own suite (not shipped in the starter)". Advisory 2 (section 2 intro contradicted its first bullet) fixed in 532bc40: "none needs a Codex equivalent except `make doctor`, which takes the agent command". Advisory 4 fixed in 532bc40: `test_agent_codex_without_codex_refuses_naming_codex` and the shell-variable test now also assert a non-zero exit. Advisory 3 (duplicated build-and-link `world` fixture vs `tests/instance/test_init_script.py`) left: a judgement, worth a shared helper only at a third copy.

**Auto-mill beads filed:** none (the orchestrator files follow-ups; none proposed for auto-mill).

**Codex-only walk** (built starter from 532bc40, runner-like PATH: claude, codex, gmake hidden, real bd 1.3.4, an empty executable `codex` added, empty HOME with a git identity): `scripts/init.sh --agent codex --example` exit 0, the starter's gate 1238 passed none skipped in 1m56, validate green, `doctor example --gate --agent codex` all ok. Then `make doctor AGENT=codex`: `[ok] tooling all present`, exit 0. Plain `make doctor`: `[REFUSE] tooling missing: claude`, make exit 2 (doctor's 3). `./bin/watermill doctor example --gate --agent codex`: exit 0. `validate example`: exit 0. That shows the command was looked for, nothing about Codex. The claude default is pinned by the tests (plain form passes with a stand-in `claude`).

**Measurements (on 532bc40, after the merge of main; 9506462 only edits docs/CODEX.md and docs/STATUS.md, neither changes them).** Starter 284 files, 1238 tests (STATUS's line, which main had at 1237 on cbaf3e6, updated in 9506462). Starter `AGENTS.md` 9,493 B, `CLAUDE.md` 4,231 B (13,724); after `bd init --prefix water-mill --skip-hooks --skip-agents` and `bd setup codex` (real bd 1.3.4) `AGENTS.md` 9,507 B. CODEX.md now names 532bc40.

**Gates on the final tree.** Normal `make verify`: 1498 passed in 5m31 (on 9506462). Runner-like: see the report (run on the tree with this handoff and the run records).

**Not fixed.** The plain form's refusal says only `missing: claude`; naming `make doctor AGENT=codex` there needs `watermill/preflight.py` (off limits; the master's call). `scripts/init.sh`'s closing lines name `watermill doctor ... --agent codex` but not `make doctor AGENT=codex`; harmless (the instruction files and START-HERE carry it), a possible one-line follow-up.

**Findings:** f-20261209-684751c1 (shipped doc names an unshipped test path), f-20261209-0b294b49 (a section's opening claim edited with the bullet that breaks it), f-20261209-0e8c84df (a refusal test asserts the exit code too). All cause pending, in `$FW`.

**For the lander.** docs/STATUS.md line 68 (starter counts) and the First-run row are often edited by other sessions; expect conflicts there.

crew commits: attempted 3 / accepted 3 / refused 0 (25fa53c merge, 532bc40, 9506462; plus the records commit below).

## Tailrace (2026-12-09)

**LANDED** Outcome: MERGED. PR #222 squash-merged as 9b57ab6cf41c7a33a4b8cf2e17221c28f3a1d633 (verified head 9b918b9). Step 0b: main had gained HANDOFF-mill/4c9.md and four run records since sluice's head, so main was merged into the branch (clean, no conflict, docs/STATUS.md untouched), `make verify` run in a worktree (1498 passed, 6:05), pushed once, and CI `verify` went green on 9b918b9 before the merge.

What merged: `make doctor` passes `--agent $(AGENT)`, `AGENT = claude` in the Makefile; `make doctor AGENT=codex` is the Codex form; docs give both; a test drives it with a stand-in codex. Nothing was run in Codex.

**Beads.** `bd close` printed `Closed water-mill-aok ... : Merged in PR #222`, no auto-export warning. The container db was stale and `bd export` re-serialised 17 unrelated lines (34 diff lines), so as before I committed main's `.beads/issues.jsonl` with only water-mill-aok's line replaced (sorted diff: 2 lines, this bead's old and new). Close commit 62cfb51, pushed on its own.

**auto-mill:** none. Follow-up worth a bead (sluice/millstone, not auto-mill): the refusal text of the tooling check could name `AGENT=codex` (needs preflight.py, the master's call).

**Findings:** none -- landing taught nothing new (the stale-db export re-serialisation is already f-20261014-2047d7 and f-20261029-69ff35b8); the millstone and sluice findings are filed (f-20261209-da26454c, f-20261209-3870c107, f-20261209-684751c1, f-20261209-0b294b49, f-20261209-0e8c84df).

crew commits: attempted 2 / accepted 2 / refused 0.
