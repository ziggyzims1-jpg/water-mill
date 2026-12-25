# Handoff — water-mill-wo8a

## Millstone (2026-12-25)

**Where things stand.** PR #392 (https://github.com/ziggyzims1-jpg/water-mill/pull/392), branch `claude/mill2-2`, head bc9cfd6. Not blocked. `make verify` whole, two at once: 2722 passed in 1200.03s; runner-like (`tests/runner_path.py`, empty HOME, `CI=true`) 2722 passed in 1198.72s. CI not read. `main` moved to 6965389 during the gate; none of the three files changed there, `git merge-tree` clean, gate not rerun on a merged tree. crew commits: attempted 1 / accepted 1 / refused 0.

**What changed.** `scripts/init.sh`: the "outside this folder" line branches on `example_state = new` (this run ran `make-example.sh`). Two tests in `tests/instance/test_init_script.py`, one assertion added to a third. One sentence of `docs/CODEX.md` 2.1. No `docs/STATUS.md` sentence became false.

**Measured** (bd 1.3.4, built starter, stand-in gate, own HOME, `strace -f` and file hashes):
- Fresh `--example --codex-setup`: `~/.dolt/config_global.json` is written by the `bd init` that `make-example.sh` runs; the factory's `bd init` does not write it. Outside the factory and `../example` only that file (and init.sh's own temp log). So the new line says "outside this folder and ../example", not "the bd init here wrote".
- Example made by an earlier run: `../example` is not rewritten and no file in it or in HOME changes content, but `doctor`'s `bd list` and `bd ready` rewrite `journal.idx`, `manifest` and the `vvvv...` file under `../example/.beads/embeddeddolt/example/.dolt/noms/` (mtime only) and open the lock files. So bd does write there; the line was left byte for byte, as the task said.
- Base and head at the same paths, five kinds of run: stderr identical; stdout differs only in the example's commit hash and the one new line. Not repeated with a git identity (the change reads no git state).

**What was tried and did not work.** My first strace filter matched bd by argv and found nothing; filtering by path worked. "The bd init and bd setup codex run here wrote only the global config" was the obvious wording and is false on a fresh run (they do not write it).

**Lessons for the graph.**
- **Findings:** f-20261225-ca28178a (in the session's findings pull request).

**Seams.** `init.sh` run in a built starter, stdout; the disk after it (both `.beads/`, the example's first commit, HOME). Red on 8a85185: `..._names_both_places` failed, 3 passed (the pins). Four mutations, each red.

**Look here first.** The `example_state` test inside the `if [ "$CODEX_SETUP" = yes ]` block of `scripts/init.sh`. Both new tests need a real bd (`needs_bd`).

**Open questions for the human.** Whether the earlier-example run's line should also except `../example`, given the same-bytes rewrites above.

**Follow-ups worth a bead.** None beyond that question.

**Left behind** (under `/tmp/claude-0/s/272306215536/scratchpad`): worktree `red-wo8a` (holds the new test file over the base's, so git would want force); folder `wo8a` (starters, traces, outputs, gate logs, scripts, the PR body); and `/tmp/g11` to `/tmp/g14`.


## Bolter (2026-12-25)

**Where things stand.** PR #392 at bc9cfd6, read against origin/main 6965389 (three dots). Read only: no test, `init.sh` or real bd was run; ruff on the test file and `bash -n scripts/init.sh` pass. Millstone's measurements were not repeated.

**Sources.** `CODING_STANDARDS.md`, `CLAUDE.md`, `CONTEXT.md` (Work and Crew sections), the titles in `docs/adr/` (none governs this change; none opened), `docs/MASTER-RULES.md` from "The rules" on, the evidence-label paragraph of `docs/CODEX.md`, the smell baseline. Missing: `CONTRIBUTING.md`.

**Blocking: none.**

**Advisory** (judgements, none blocks):
- Possible Mysterious Name, in prose: `scripts/init.sh`, the new line in the `example_state = new` branch. Its order (only the global config, then "a separate one" that "wrote that project's .beads/") lets a reader take the global config file as the work of the `bd init` in this folder. Millstone measured that the example's `bd init` writes it, and the script's own header says either can. Nothing in it is false. Fix if sluice wants one: end the line "it wrote that project's .beads/ and, on a first run, that file", with `OUTSIDE_WITH_A_NEW_EXAMPLE` changed to match. Needs its own check on a home that already has the file.
- Possible Duplicated Code: `tests/instance/test_init_script.py`, `OUTSIDE_THIS_FOLDER` repeats the literal already in `test_the_first_run_of_the_flag_still_says_what_both_commands_wrote`. Fix: move the constant above that test and use it there. Too small to be worth a bead.

**Findings:** none -- no blocking finding, so no repeatable trap to record.

**Run record:** `/home/user/.mill-stage/water-mill/wo8a/agent-runs/bolter-water-mill-wo8a-aac8c27b8749.jsonl`.

**What failed.** Nothing blocked. No crew commits (report-only).

**Left behind.** Worktree `/tmp/claude-0/s/272306215536/scratchpad/wt-bolt-392`, if git refuses to remove it without force (it holds the untracked original of the run record).

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Head 85bb4d4 (one commit on top of bc9cfd6). Scope: `scripts/init.sh`, its test, one sentence of `docs/CODEX.md`; no off-limits file.

**What I found and fixed (85bb4d4).** The new line was not true with a home folder that already holds `~/.dolt/config_global.json`: neither `bd init` touched the file (bytes and mtime), while the line said bd wrote it. It now reads: "codex-setup: outside this folder and ../example, bd wrote only ~/.dolt/config_global.json, and only if that file was not there yet (bd's usage metrics are off for this command). The bd init in ../example was a separate one, scripts/make-example.sh's own: it ran first and wrote that project's .beads/." New test: `test_a_home_that_already_has_bds_file_keeps_it_when_the_example_is_made`. Every other run's lines are as millstone left them; the CODEX.md sentence is still true and was not changed.

**Red before green.** Reproduced: the final test file on base 8a85185, second worktree: 2 failed (`..._names_both_places` and the new test), 3 passed (the pins).

**Bolter.** No blocking finding. Advisory 1 (who wrote the config file): answered by "it ran first" and "only if that file was not there yet". Advisory 2 (repeated literal): fixed, one constant. No bead filed, as the orchestrator asked.

**Verified.**
- `make verify` whole on 85bb4d4, two at once: 2723 passed in 1075.21s and, runner-like (`tests/runner_path.py`, empty HOME, `CI=true`), 2723 passed in 1073.45s.
- CI `verify` on 85bb4d4: success (16m54s).
- Mutations in second worktrees: condition never true, 2 red; the script made to rewrite the config file, the new test red.
- By hand, real bd 1.3.4, own HOME, stand-in gate, with and without a git identity: fresh, home with the file, example from an earlier run, `--no-example`. Outside the factory and `../example` nothing but the config file is written. `bd init` alone leaves an existing config file alone when it holds `{}` or a setting; an empty file makes it crash.

**Findings:** f-20261225-1f5edf31 (in the session's findings pull request).

**Not fixed.** The old line, kept byte for byte as asked, says the same untrue thing on a home that already has the file (`--no-example`, or an example made earlier). The text for a bead went to the orchestrator.

**Not verified.** Anything in Codex; the merged tree locally (`main` at 6965389 gained no commit touching this PR's files, so it was not merged in; `git merge-tree` is clean).

**What went wrong.** A targeted test run was cut off by my own 580 s limit; the whole gate covers it.

**For the lander.** The PR body still quotes millstone's wording of the line and the gate on bc9cfd6. crew commits: attempted 1 / accepted 1 / refused 0. Blocked calls: none.

**Left behind** (under `/tmp/claude-0/s/272306215536/scratchpad`): worktrees `wt-rev-392` (holds the untracked original of my run record), `red-392`, `mut1-392`, `mut2-392` (each changed, so git would want force); folder `slu-wo8a`; `sl-test-view.py`; and `/tmp/g21` to `/tmp/g25`.

## Tailrace (2026-12-25)

**LANDED** MERGED. PR #392 was squash-merged by the master session with the owner's leave, before this run: `dc1fd1c387788586a2ba4d97ff9520db3ac9f0d0` on main, from head `85bb4d416aa3d0240a011dcb8ee733beedf6eef3` (confirmed over REST: merged true, both shas as given). Tailrace merged and opened no pull request; it did only the steps after the merge. No conflict.

**Bead.** `bd close`: "Closed water-mill-wo8a ... Merged in PR #392". The import of main's bead file first reported "1 stale skipped" and four beads moving open to closed in the container's database (ke1, xbfb, 19nj, i2ro). `beads_merge.py` then gave changed ids `water-mill-wo8a` only, numstat 1/1. The close is a commit of its own on `claude/mill2-2`, for beads-sync.

**auto-mill:** none (sluice filed no bead; `bd list -l auto-mill` answers "No issues found.").

**By hand.** Sluice's "Not fixed" line (the older closing line is untrue on a home that already has bd's file) went to the orchestrator as bead text; it is not filed here. The session's findings pull request is a person's to merge.

**Findings:** f-20261225-ca28178a, f-20261225-1f5edf31 (both millstone's and sluice's; landing taught nothing further).

**Staged, not committed.** `bolter-wo8a.md` in the stage folder repeats the `## Bolter` section above.

crew commits: attempted 2 / accepted 2 / refused 0 when this was written (the merge of main and the bead close); this note's commit and one more merge of main follow.

**review --lag** (run through the findings worktree, exit 0): water-mill-wo8a is not on the list. That worktree holds no handoff note for this bead, so the list could not have named it either way; what shows the bead is covered is that both findings above are in that worktree's findings file and name it. The list did name 18 earlier beads (3te, 68v, 8kw3, 8rb, dqk, sst, sym, zsi8, 05m, 3472, 6bq, 9d1, aen, anf, ldxr, omp, qrwz, tby), none of them this run's.
