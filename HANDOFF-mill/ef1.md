# Handoff — water-mill-ef1

## Millstone (2026-12-11)

**Where things stand.** Branch claude/ef1-bsz-bd-init-in-a-starter, PR #251 (https://github.com/ziggyzims1-jpg/water-mill/pull/251), head d05a99b (code commit ae2a66f + merge of origin/main, which only added a beads line). `make verify` 1663 passed normally and 1663 under tests/runner_path.py (CI=true), run at once. Not blocked. Crew commits: attempted 1 / accepted 1 / refused 0.

**Decision (the master's choice, shown to the owner, who answered on 2026-12-11: "Those calls are fine, keep going").** The documented form stays `bd init --prefix water-mill --skip-hooks --skip-agents`; a test pins that exact command.

**Measurement** (bd 1.3.4, built from 95910f5, git init + commit, `make install`, bd init, `make verify`, `bin/watermill validate`, each form in its own fresh starter):
- Flags form: verify green (1300 passed, 179 s), validate `water-mill: synced files match canon`. bd's commit touched only .gitignore and .beads/.
- Plain `bd init`: verify red, 5 failed 1295 passed: tests/test_session_start_hook.py::test_the_wrapper_is_executable_in_git_and_named_by_the_hook, ::test_the_real_hook_command_puts_a_real_drift_line_into_the_context, ::..._with_every_copy_matching_has_no_warning, ::..._off_the_cloud_prints_bd_primes_object_alone, ::..._turns_cloud_setups_not_run_into_the_warning (hook has 2 SessionStart groups). validate still green. Ratchet, settings drift and the AGENTS.md size tests did not fail.

**What was tried and did not work.** Carrying the check on the existing real run in test_init_script.py (`real` fixture): its starter gate runs inside init.sh before any bd init, in a plain download, and bd init needs a repository; reordering would change what that fixture proves. So the new fixture runs one more starter gate (about 2m46 alone). Two full gates started at once looked wrong after I found test_codex_starter_files's size test red (AGENTS.md grew 20 bytes: docs/CODEX.md numbers re-measured: 9,513 / 13,744 / 9,527); I killed them and restarted. Gate wall time: base origin/main alone 7m46s (1659); final run 11m34s only because two gates shared 4 cores; expect about 10.5 min alone.

**Lessons for the graph.** Findings: f-20261211-88151df3, f-20261211-51573ec5 (in the session's findings pull request).

**Seams.** `bd init` as documented (what bd writes/commits), the starter's `make verify` (exit, output), `bin/watermill validate` (exit, output). Red before green: documented line changed to plain `bd init --prefix water-mill` made 3 of the 4 new tests fail (command equality, files-written, and the gate on the hook tests); flags form 4 passed.

**Look here first.** tests/instance/test_init_script.py, fixture `documented_task_list` (reads the command from docs/START-HERE.md). Skipped without a real bd (CI has it; ci_skips_fail covers it).

**Open questions for the human.** None.

**Follow-ups worth a bead.** AGENTS.md size is stated in docs/CODEX.md and enforced by a test: every AGENTS.md edit means re-measuring by hand. Plain-form docs for "your own project" unchanged (not measured here).

Run record: $STAGE/agent-runs/millstone-water-mill-ef1-a8269aae9b67.jsonl (not committed).

## Bolter (2026-12-11)

PR #251, head d05a99b, bead water-mill-ef1. Report-only; nothing pushed or committed.

**Sources:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/0001`-`0018`, root `CLAUDE.md`, the brief's binding rules (`docs/MASTER-RULES.md` at 95910f5). Missing: `CONTRIBUTING.md` (not a finding). Recall consulted (`watermill recall`, cell ''): f-20261209-c2fbb378 and f-20261209-fab278d1 agree with the PR's measurement.

**Blocking:** none. Checked: no bead or finding id added to a shipped doc (`starter/files/AGENTS.md`, `starter/files/docs/START-HERE.md`, `docs/CODEX.md`); no model named in files or PR text; `docs/STATUS.md` updated in the same commit (ae2a66f); "Red before green" shown in the PR body by mutating the documented line to plain `bd init` (the new tests pass on base by design, since they pin an existing command); conventional-commit subject; no off-limits path touched; the owner quote in STATUS.md is the owner's own words as given in the brief.

**Advisory:**
1. Cost claim (judgement, for sluice). The claim is half right. The real gate in `init.sh` (fixture at test_init_script.py:380) does run before any `bd init`, so it cannot carry the check. But `codex_setup_run` (test_init_script.py:508) already runs the same flags-form `bd init` with the real bd in a built starter, and `test_after_the_flag_the_starters_own_checks_on_agents_md_and_the_hook_still_pass` (:568) then runs `tests/test_session_start_hook.py`, the only file the plain form broke (5/5 failures). So a check costing seconds rather than ~2m46s was possible: run `validate` plus the hook, guide and codex-doc tests after the documented `bd init`, instead of the whole `make verify` in `documented_task_list` (:595-617). That would not cover `bd setup codex` being absent, and it would not prove a red elsewhere in the suite. Whether "the starter's whole gate" is what the bead requires is a spec question for sluice. Not an auto-mill candidate (it is a scope decision).
2. Duplicated Code / Data Clumps (possible): a git identity as four env vars is spelled out at test_init_script.py:604-606 and again at :875 (`ident = {...}`), with different values. Fix: one module-level `GIT_IDENTITY` dict, used by both. [auto-mill candidate] (tests only, one file, no fence/CI/schema).
3. Hard counts in a shipped page: START-HERE.md:1054-1056 ("1300 tests passed ... built from 95910f5") goes stale on the next release, because the starter's test count changes. The same count in `docs/CODEX.md` is dated, which is that page's convention. In START-HERE the sentence would stay true without the count: "stay green after it (measured with bd 1.3.4, 2026-12-11)". Judgement only; not a candidate (it is the newcomer's doc, and the wording is the owner-facing choice).

**Findings:** none -- no blocking finding, so nothing qualifies under step 5.

**Run record:** `knowledge/agent-runs/bolter-water-mill-ef1-ad4b7c1ff39b.jsonl` (staged at `/home/user/.mill-stage/water-mill/ef1/agent-runs/bolter-water-mill-ef1-ad4b7c1ff39b.jsonl`), one line: key `session:83bf0501-8a36-557e-8d96-b45924bb39d8:agent-ad4b7c1ff39bc0d83`, role bolter, bead water-mill-ef1, pr 251, tool_calls 7, transcript_located true. Sluice commits it.

## Sluice (2026-12-11)

**Verdict: approve_after_fixes.** PR #251, new head cd88626 (sluice fix 9384484, then an ordinary merge of origin/main 45912ca, which brought #250's cloud-setup change and a START-HERE edit; merged cleanly, both sides kept). Crew commits: attempted 2 / accepted 2 / refused 0 (the fix commit, the merge commit).

**Spec.** The bead's sequence (built starter made a git repo, install, bd init, make verify, validate) is in `tests/instance/test_init_script.py` (`documented_task_list` + four tests), reading the command from START-HERE, so the documented command is the tested one: "Done when" is met. No off-limits path touched; no bead or finding id in the shipped docs; no model named in files.

**Red before green, reproduced.** Changed START-HERE's line to `bd init --prefix water-mill`: 3 of the 4 new tests failed (command equality, files written, starter gate: 5 failed 1295 passed, all five in tests/test_session_start_hook.py); the validate test stayed green, as the measurement says. The flags form: 4 passed in 3m05s.

**What I fixed (9384484).**
- The fixture put `Path(REAL_BD).parent` on PATH: here that is /opt/node22/bin, which also holds the REAL `claude` (and npm, playwright...), plus it kept the claude stand-in. The starter's real gate so did not see a CI runner's PATH, against the file's own rule that no child finds bd/claude/codex unless a test names it. Now `example_bd(base)` (a folder with only bd) and `claude=False`.
- START-HERE (shipped): dropped "1300 tests passed" (bolter advisory 3), which a later release would make stale; date, bd version and commit kept. docs/CODEX.md and STATUS.md keep their dated count with the commit, per their conventions.

**Bolter.** Blocking: none. Advisory 1 (cost), decided against the brief's rule: no existing real run can carry the check. The `real` fixture's gate runs inside init.sh in a plain download, before any bd init and before any commit; moving bd init ahead of it would stop it proving a plain download's first run (weakening a test). `codex_setup_run` uses the stand-in gate and runs three test files, not the gate; the bead asks for make verify, and a subset would not catch a future red outside those files (the ratchet, settings drift, sizes the bead names). So the one extra starter gate stays (~3 min). Advisory 2 (git identity twice): not fixed, not filed; four lines in a test file, below the cost of a crew run. Advisory 3: fixed (above).

**Auto-mill beads filed:** none.

**Gate on the final tree (cd88626).** make verify 1667 passed, 10m37s wall, alone; runner-like (runner_path, CI=true, empty HOME, gh tokens unset) 1667 passed, 10m36s, run after it, not at once. Before the merge (9384484): 1663 passed, 10m54s alone; runner-like 10m26s. Base before this bead (millstone): 7m46s. So the bead costs this repo's gate about 3 minutes.

**Findings:** f-20261211-d1544f3e (bd on a starter gate's PATH through a bd-only folder), in $FW.

**For the lander.** CI on cd88626: verify completed success, sync completed success. STATUS.md row and START-HERE both had main edits nearby; merged cleanly. Run records staged: sluice-water-mill-ef1-aec57b487466.jsonl, and bolter's and millstone's.

## Tailrace (2026-12-11)

**LANDED**

- Outcome: MERGED. Tailrace ran the final checks on head cd8862643e2103b0ee3532d22528facf76dd1f28; the master merged PR 251 at 6bb668a4963602431ad3605c0f4b7e4484db4653 on main; tailrace closed the bead.
- The decision of this bead is the master's choice, shown to the owner, who answered on 2026-12-11: "Those calls are fine, keep going".
- `bd close`: `Closed water-mill-ef1 ... Merged in PR #251`. The bead file was imported from main first; `beads_merge.py` reported only water-mill-ef1 changed. bd printed no auto-export warning.
- Conflicts: none to resolve. Main was merged into the session branch before the handoff was written; `.beads/issues.jsonl` took main's side, then the closed bead's line was put back.
- auto-mill: none (sluice filed no auto-mill beads).
- Commits on the session branch: the bead close (`.beads/issues.jsonl` only), then this handoff and the run records of millstone, bolter, sluice and tailrace.
- Failed or not done: nothing failed. No findings worktree was handed to tailrace, so it recorded no finding; millstone's two and sluice's one are named above. `review --lag` printed no line for this bead; it also reported six registered checkouts not found here.
- Crew commits: attempted 2 / accepted 2 / refused 0 (as of this note).
- By hand: nothing. The bead close reaches main through beads-sync; the handoff and records wait for the session docs PR.

**Findings:** none -- tailrace's landing taught nothing new; the lessons of this bead are the millstone and sluice findings named above.
