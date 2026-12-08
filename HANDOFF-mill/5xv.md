# Handoff — water-mill-5xv

**Crew agents made no commit in this session.** The orchestrator of the session committed their work and opened PR #183 (branch `claude/5xv-first-run`). No `watermill remember` was run (`knowledge/findings.jsonl` unchanged), `.beads/` untouched, bead not claimed or closed.

## Millstone (2026-12-08)

**Where things stand.** `make verify` green, unpiped: **1285 passed** (base 1260; +25 new). A built starter (`starter build`, `git init`, add, commit, `make install && make verify`): **264 files, 1060 passed** in 1m46s (base 262 files, 1050). Not blocked.

**What was built.**
- `scripts/init.sh [--example|--no-example] [--agent claude|codex]`; ships through the `scripts/*` line of the manifest (no manifest change was needed). Header and `--help` say it is not `watermill init`.
- Prerequisites first, all listed together, exit 3 with nothing changed: git, Python 3.11+, GNU Make 3.82+, bd. Warnings only: `gh` (login looked for with `gh auth token`, local, not `gh auth status`, which calls the network), the agent CLI, folder not named `water-mill`. bd's pin is read from `BD_VERSION=` in `scripts/cloud-setup.sh` (single source; a different installed bd is a warning, used as is, same policy as cloud-setup). The fix line for a missing bd is `npm install -g "@beads/bd@<pin>"`, printed, never run.
- Make choice: first good one of `gmake`, `make` (version parsed from `--version`, compared in portable shell); an old gmake is passed over and said so; none good: exit 3 with `brew install make`. The chosen name is printed and used in every "type this" line; make-example's own `make verify` hint line is filtered out.
- Git: no `.git` means `git init`, `HEAD` to `main`, `git add -A`; commits ("Start from the Water Mill starter") only if git has both `user.name` and `user.email`, never invents one. Measured: the four tests that fail without a repository (`test_personal_details`, `test_session_start_hook` x1, `test_skills` x2) pass after `git init` + `git add -A` with NO commit, so a commit is not needed. (The bead said three; it is four now.)
- Install skipped when `.venv` already imports yaml and pytest and has ruff. Gate output is quiet when green (last 3 lines), the whole output when red (exit 1, nothing after it runs).
- Practice project: prompt only when stdin is a terminal; otherwise skipped unless `--example`. A non-empty `../example` that is not the practice project is a prerequisite refusal (exit 3); one that is (its `watermill.yaml` says `name: example`) is reused, so a half-finished earlier run resumes. Runs `make-example.sh`, `watermill add example ../example --no-sync` (via `.venv/bin/python bin/watermill`, because the `#!/usr/bin/env python3` of `bin/watermill` may lack PyYAML), `validate` (its exit 1 is expected, the DIFFER line is cut to 110 chars and explained) and `doctor example --gate`.
- Codex (`--agent codex`): prints, performs nothing. Printed lines carry docs/CODEX.md's labels (`observed with bd 1.3.4 on 2026-12-08`, `[help]`, `to be tried`). Reason it performs nothing: measured today, `bd init` (even with `--skip-hooks --skip-agents`) created `.config` and `.dolt` in the HOME folder, so it breaks "touches nothing outside the factory folder"; `bd setup codex` itself stayed inside the folder but needs the init. Trust (`codex exec --trust`) is Codex's own saved state: printed only.
- Docs: START-HERE section 3 is now "First run" with the one command above 3.1-3.6 (kept below, for one-step-at-a-time); README "The first run"; CLAUDE.md paragraph; docs/AI.md paragraph; docs/STATUS.md (a row, and the starter counts 261/1042 -> 264/1060). `docs/CODEX.md` untouched.

**Idempotence, exactly.** A second run changes no tracked or untracked file outside `.venv`, caches and `.git`, and no git state (status, index, log, registry) — except `runs/example/doctor/gate/baseline.log` (gitignored; `doctor --gate` rewrites its log of the example's gate each time). First found by the real test; the docs and the script header now say so.

**What is real and what is a stand-in in the tests** (`tests/instance/test_init_script.py`, module docstring too).
- Real: the script, `make install`, git, bd, make-example, `watermill add/validate/doctor`, the example's gate. The module-scoped `real` fixture does the first run on a plain download (no `.git`, empty HOME, so no identity) including the starter's REAL `make verify` (~2 min of the 5 min total). The red-gate test runs the real gate too: a planted `import os` fails ruff (the gate's second step) in seconds.
- Stand-in: `make`/`gmake` shims on PATH (answer `--version`, otherwise exec the real make; with `SHIM_GATE` they answer `verify` only in the factory). The second run in `real` and the make-choice, commit/identity, Codex and prompt tests use the stand-in gate. An "old make" is a shim that says 3.81 and runs a modern make: it tests the script's choice and text, not make 3.81. The prompt test uses a pty.
- By hand, not in the suite: a REAL second gate run (run 3 of a plain download) changed nothing (hash of every file outside .venv/caches/.git, git status, index, example tree: identical).

**By hand (real runs, `/home/user/plain2`, empty HOME, no identity, plain download, `--example`):** exit 0, 1m49s for the gate. The real output:

```text
init: first run in /home/user/plain2/water-mill
init: checking what is needed:
init:   ok    git 2.43.0
init:   ok    python3 3.13.18 (needs 3.11 or newer)
init:   ok    gmake 4.3 (needs GNU Make 3.82 or newer; this is the make it will run)
init:   ok    bd 1.3.4 (the pinned version)
init:   ok    gh, with a login on this computer (not checked against GitHub: that needs the network)
init:   ok    claude is on PATH
init: git: this was a plain download, not a repository, so it is one now (branch main, every file staged)
init: git: not committed, because git has no name and email set here. To commit later: git config user.name ...; git config user.email ...; git commit -m "Start from the 
init: install: gmake install (builds .venv; this is the one step that uses the network)
init: install: done
init: gate: gmake verify (a guard, the linter, then the full suite; a few minutes)
init:   1060 passed in 109.47s (0:01:49)
init:   verify: passed
init: gate: green
init: example: scripts/make-example.sh ../example
init:   Imported 3 issues from .beads/issues.jsonl
init:   make-example: wrote /home/user/plain2/example (branch main, one commit)
init:   make-example: three ready beads (bd ready)
init: example: registered (watermill add example ../example --no-sync)
init: example: watermill validate example says:
init:   example: ok (/home/user/plain2/example/watermill.yaml)
init:       gate:    make verify
init:       branch:  main (target: branch)
init:       queue:   beads
init:       fence:   5 path(s)
init:       review:  none -- watermill land will refuse
init:       note:    no backup_check -- this project cannot prove it is recoverable
init:   water-mill: synced files match canon
init:   example: synced files DIFFER from canon: .agents/skills/MATTPOCOCK-SKILLS-LICENSE (missing), .agents/skills/co ...
init: example: the DIFFER line is expected and is the only red one. The example has no crew files yet: they
init: example: arrive when it is on GitHub and `watermill sync example` has run and its pull request is merged.
init: example: the check that matters on a first run is the next one, watermill doctor example --gate:
init:   example
init:     [    ok] project exists    /home/user/plain2/example
init:     [    ok] git repository    /home/user/plain2/example/.git
init:     [    ok] spend ceiling     $0.00
init:     [    ok] tooling           all present
init:     [    ok] not production    no production markers
init:     [    ok] disk space        58.9 GB free, needs 2.0 GB
init:     [    ok] on base branch    on 'main', contract expects 'main'
init:     [    ok] clean tree        nothing uncommitted
init:     [    ok] stale claims      none
init:     [    ok] work available    3 ready
init:     [  skip] verified restore  no backup_check in the contract -- this project cannot prove it is recoverable
init:     [    ok] baseline gate     make verify in 0s
init: example: doctor passed
init: done.
init: next: read docs/START-HERE.md, from section 4 (your first bead through the crew); section 3 explains each step above.
init: next: a crew run needs a GitHub repository for the example (gh repo create is yours to run), then ./bin/watermill sync example.
init: next: after any change to the factory itself, run gmake verify.
```

 Second run (earlier build, real gate): exit 0, "already a repository", ".venv ... not reinstalling", "already the practice project", "already registered", doctor passed, nothing changed. Codex route output: see the final report.

**What was tried and did not work.**
- `gh auth status` for "signed in": it calls the API (network). Replaced by `gh auth token >/dev/null`, local.
- ERR-trap style (like make-example) was dropped for explicit checks of each step, so that exit 3 vs 1 can never be mixed up by a command's own code.
- A first test compared the whole tree before/after the second run and failed on `runs/example/doctor/gate/baseline.log` (see above).
- First pty test version asserted the "no practice project (not at a keyboard)" note with `--no-example` given; the note only prints when no flag was given.
- Performing `bd init` + `bd setup codex` for the Codex route: rejected (HOME writes).

**Lessons for the graph.**
- `bd init`, even with `--skip-hooks --skip-agents`, writes `.config` and `.dolt` into the HOME folder, so a script that must touch nothing outside the factory folder cannot run it.
- `watermill doctor <project> --gate` rewrites `runs/<project>/doctor/gate/baseline.log` in the factory each time, so "a second run changes nothing" is false for `runs/` unless said.
- `bin/watermill` has a `#!/usr/bin/env python3` shebang: run it as `.venv/bin/python bin/watermill` from scripts that may run before or without a system PyYAML.
- A plain download needs `git init` and `git add -A` (no commit, so no identity) for the four starter tests that list files with `git ls-files` or `git check-ignore`.
- `gh auth status` makes a network call; `gh auth token` is local.
- START-HERE's prose must not use a mill word (gate, crew, bead, fence...) before its bold definition, so a new intro placed above section 3.2 has to say "checks".
Findings: NEEDS_MANUAL

**Seams.** The script's exit code and output; the folder before and after (file hashes, git status/index/log, registry); the PATH (make choice) and `INIT_BD` (a bd that is not there); `--help` and argument errors as text (static test). No private function is tested.
Red before green: the script is new, so every new test fails on the base (the file does not exist): `tests/test_init_script_static.py` fails at `scripts/init.sh` missing, and every test in `tests/instance/test_init_script.py` at its first `bash scripts/init.sh`. I did not run the base separately; the one real red seen was the idempotence test on `baseline.log`.

**NOT verified.** A real Mac. A real bash 3.2 (only `bash -n` on bash 5 and a scan for banned constructs in `tests/test_init_script_static.py`). A real GNU Make 3.81: the "old make" is a shim. Any Codex step: the script prints them and they are unrun. `gh` with no login or missing, and a missing `claude`, were not driven by a test (the code path only prints a warning). Windows. A run offline (`make install` needs the network).

**Look here first.** `scripts/init.sh` sections 1 (prerequisites) and 4 (practice project); `tests/instance/test_init_script.py::real` for what is real.

**Open questions for the owner.**
1. Codex: should an explicit flag (say `--codex-files`) be allowed to run `bd init --skip-hooks --skip-agents` and `bd setup codex` anyway, accepting that bd writes `.config` and `.dolt` in HOME? I printed them instead because of the "nothing outside the folder" rule.
2. `bd` is a hard prerequisite (exit 3) as the bead's test list requires; a person who only wants to read the docs cannot get past step 1. Intended?
3. The shipped static test and the instance tests add ~2.5 minutes to `make verify` (real starter gate run once). Acceptable, or should the real run be dropped for a shim?

**Follow-ups worth a bead.**
- `make-example.sh` prints `next: cd ... && make verify` even where only `gmake` works; init.sh filters that line, the script itself could take the make name.
- START-HERE section 3.2 (the separate commands) still says `make install` / `make verify` without the gmake note on each; section 2 explains it.
- `watermill doctor --gate` writing into the factory's `runs/` could be said in START-HERE 3.6.

## Bolter (2026-12-08)

Standards review, report-only (summary pasted by sluice from the orchestrator's brief). **Blocking:** M1 `validate`'s exit code ignored, so any red line was reported as expected; M2 "writes nothing outside the folder" is false (bd and pip write in HOME); M3 this note's opening lines were stale. **Codex route:** keep print-only, with a reason that holds. **Advisory:** A1 CDPATH; A2 Mac stub git/python3; A3 nine real `make install`s in the gate; A4 static-scan gaps; A5 the "performed" check misses `$BD`, `${BD}` and `codex`; A6 a literal `|| true`; A7 `WM=` word-split; A8 say which make ran the example's gate on success too; A9 test gaps; A10 `head -1`, and an `example` registered at another path. Findings: none; run record not written.

## Sluice (2026-12-08)

**Verdict: approve_after_fixes.** The fixes are uncommitted in `/home/user/wt-5xv`, for the orchestrator to commit. One spec point is deliberately left open (Codex, below).

**Red before green.** The new and changed tests were run against fdce718's `scripts/init.sh`. Seven fail there: the CDPATH and stub-tool refusals (static), the old-make note, the Codex reason, the second red `validate` line, the partial-example rerun, and the example registered elsewhere. Six pass there, as expected: the red-install test (a coverage gap that was already right), the space-in-path check, and the scan and help tests (text only). Mutation: with `export BD_DISABLE_METRICS` removed, the HOME test fails (bd's `.beads` metrics queue appears in HOME).

**Bolter's blocking findings.**
- M1, fixed: a non-zero `validate` is accepted only when exactly one line is `example: synced files DIFFER from canon: ...` and every other line is one validate prints for a healthy project. Anything else exits 1 and shows the output. Test: drift in the factory's own `.claude/agents/sluice.md` gives a second DIFFER line, and the script exits 1.
- M2, fixed and re-measured (bd 1.3.4, empty HOME). Without any switch, a first run left `~/.cache/pip`, `~/.dolt/config_global.json`, `~/.config/bd/config.yaml` (`metrics: disabled: false, notice_shown: true`) and `~/.beads/` (a metrics queue plus a `machine-id`). **bd also tried an outbound HTTPS post to its metrics host, which this container's proxy refused.** That breaks the bead's "no network beyond make install" rule, and the newcomer never sees bd's notice, because the script hides make-example's output. The script now exports `BD_DISABLE_METRICS=1` (bd's switch, named in its changelog and present in the binary). Measured after the change: HOME gets `.cache/pip/` and `.dolt/config_global.json` (`{}`) only, with no outbound call. Pinned by `test_outside_the_folder_the_first_run_wrote_only_pips_cache_and_bds_dolt_file` on the real fixture, after the first run and after the second. The script header, `--help`, START-HERE §3, README, CLAUDE.md and AI.md now say this. **Open for the owner:** the bead says "never touches anything outside the factory folder except the example". The two HOME writes above remain (pip's cache, and bd's `~/.dolt` file from the example's `bd init`), so the rule as worded is not met. They are said plainly, not hidden.
- M3, fixed: the opening lines of this note.
- Codex: still print-only, per the master session's instruction. **This differs from the bead's notes:** the owner answered "yes, the script also sets up for Codex when the person asks for it". The stated reason is now: `bd setup codex` edits the tracked `AGENTS.md`, trust is state Codex keeps and asks the person for, and nobody has run any of it. Every printed line keeps docs/CODEX.md's label (re-read on origin/main; §2.1, §4/T13 and §7 are unchanged there). **Open for the owner:** should a flag perform `bd init --skip-hooks --skip-agents` and `bd setup codex`?

**Advisories.** A1: fixed (`CDPATH= cd --`), with a static test. A2: fixed (present only when `--version` / `import sys` runs; the fix line is `xcode-select --install`), with a static test using stubs. A3: fixed. One real `make install` remains, in the `real` fixture; elsewhere the shim's `install` lends the repository's `.venv` (`lend_venv`, a real `.venv` folder of links, so `.venv/` stays ignored), which the module docstring documents. A4: added the listed patterns with a sample each; the docstring says BANNED is the whole list. A5: fixed (`PERFORMS` matches `"$BD"`, `${BD}`, `$BD`, `bd` and `codex` with init/setup/exec/login, and skips `say`/`err`/`add_problem` text and here-document bodies), with a sample test. A6: dropped. A7: `wm()` function. A8: one note on success, only when the PATH `make` is older than 3.82; on a machine where both are 4.x it would be noise. A9: added tests for a red install, a red make-example plus its rerun, the real `git status` shape after the first run, the redundant `or`, and exit 2 in START-HERE. A10: `head -n 1`; an `example` registered at another path is a refusal in step 1 (exit 3, nothing changed).

**Found myself and fixed.**
- A partial `../example` (make-example failed part-way) was reused as "already the practice project" because its `watermill.yaml` exists, and the rerun then failed at doctor. Millstone's note above ("a half-finished earlier run resumes") was wrong. Now an example counts as made only when its first commit is make-example's; otherwise it is a refusal saying to delete it. Tested end to end: fail, rerun refused, delete, rerun green.
- A shipped-file leak I introduced myself (a script comment naming this handoff) was caught by `test_leakcheck` 2a and removed.

**Verified independently.** A path with a space (a test). START-HERE §3 walked in a fresh starter. The full gate and the built starter's gate, with counts and the gmake/fake-3.81 run, are in the final report to the orchestrator. Not verified: a real Mac, bash 3.2, GNU Make 3.81, Codex.

**Not fixed, follow-up candidates.**
- `make-example.sh` prints `next: ... make verify` whatever make is in use. init.sh filters that line and prints its own with the chosen make; it would be better for make-example to take the make name.
- bd's metrics in `scripts/make-example.sh` and `scripts/cloud-setup.sh` when run on their own: neither sets `BD_DISABLE_METRICS`.
- Once main is merged, STATUS.md's starter counts (264 files / 1060 tests) move: main adds `tests/test_crew_commit_lines.py`.

**Lessons for the graph.**
- bd 1.3.4 sends usage metrics by default (an HTTPS post to its metrics host) and records the choice in `~/.config/bd/config.yaml`; `BD_DISABLE_METRICS=1` stops both. A script promising "no network" must set it for every bd it starts.
- A script's "already done" check must tell a finished artifact from a partial one. make-example writes `watermill.yaml` before its final commit, so a file's presence is not evidence of a finished run.
- `.gitignore`'s `.venv/` does not match a symlink named `.venv`. A test that borrows a venv must make a real folder of links, or `git add -A` stages it.

**2026-12-08, later: CI red on 8a5dcfd (17 failures in `tests/instance/test_init_script.py`), fixed.** Two causes.
- (a) The CI runner has no `bd`, and bd is a prerequisite of the script, so every run was refused. Nothing now skips. Tests whose subject is not the practice project use a STRICT stand-in bd through `INIT_BD`: it answers `--version` with the pin and refuses anything else (exit 97). Runs that make the practice project use the real bd where there is one, and otherwise a QUEUE stand-in, given as `INIT_BD` and as `bd` on PATH. It accepts make-example's `init`/`import` and writes nothing, answers doctor's `bd ready --json` from `.beads/issues.jsonl` and `bd list --status in_progress --json` with `[]`, and refuses the rest. In the `real` fixture without bd, pass-through make wrappers (real versions) keep that stand-in out of the factory's own real gate, which then sees no bd, as CI does. One assertion is conditional on a real bd: HOME after the first run is exactly `.cache/pip/` plus `.dolt/config_global.json` with real bd, and exactly `.cache/pip/` without it. The module docstring says what each stand-in replaces.
- (b) `gh auth token` wrote `~/.local/state/gh/device-id` into the empty HOME on the runner (gh installed, no login; not reproduced with gh 2.89.0 here). Fixed the cause: the script only looks for `gh` and says its login was NOT checked (`gh auth status` to check). New test `test_gh_is_looked_for_and_never_run_so_the_home_folder_is_not_written` (shipped static file; a stand-in gh that writes the file if run) is red on the old script with exactly that file.

- Lesson: the CI runner has no bd; a test that drives a script whose prerequisite is bd must skip or stand in, and the local gate cannot show this unless bd is hidden.
- Lesson: a stand-in named like a real tool, put on PATH for one step, is seen by every later step that looks for the tool (here the factory's own suite); keep it out of the steps it does not stand in for.
- Lesson: a script that promises not to write outside its folder must not run a CLI just to ask a question; even `gh auth token` can write state into HOME.

**2026-12-08, third red CI run (298fa24, 8 failures), fixed.** The runner has no `claude`. `watermill doctor example --gate` refused on `tooling  missing: claude`, after the example was already made and registered (exit 1), and the script's hint then blamed make.
- Where the `claude` comes from: not the example's contract. It is `watermill doctor`'s own `--agent` default (`claude`, cli.py), which preflight adds to the contract's tools (git, the gate's `make`, the queue's `bd`) and checks with `shutil.which`, never running it. The script already checks git, make and bd in step 1, so `claude` is hard-coded there, with that reason in a comment.
- Product: `--example` without `claude` on PATH is now a refusal in step 1 (exit 3, nothing changed). It says doctor looks for it and that `--no-example` runs everything else. At a keyboard with neither flag, the example is not offered, with one line saying why, and the run carries on (exit 0). A doctor failure now points at its own REFUSE line, and mentions make only when the REFUSE is `baseline gate`. The step-1 sentence "This script does not need it" is corrected. **Out of scope, said in the `--agent codex` output:** what a Codex user does about the practice project's check needing `claude` (follow-up bead proposed in the report to the orchestrator).
- Tests: every child's PATH is now built from `tests/runner_path.py`'s `hide(PATH, ("bd", "claude", "codex"))`, plus named stand-ins: a `claude` that is only to be found (exit 97 if run), the strict or queue bd, or the real bd as a link. In the `real` fixture, the stand-ins are kept out of the factory's own real gate. A guard test pins that no child finds bd, claude or codex unless a test put it there. New tests: the refusal (for claude and codex), the keyboard case, and a doctor refusal (`clean tree`) that does not blame make. All are red on the old script.
- `tests/runner_path.py` (ships): hides commands by shadowing only the folders that hold them. Its docstring gives the runner-like command (no bd, claude, codex or gmake; empty HOME; no gh token).

- Lesson: reproduce CI with one runner-like environment (`tests/runner_path.py`: no bd, claude, codex or gmake, empty HOME, gh logged out) before pushing; finding the runner's missing tools one red run at a time cost three CI rounds.
- Lesson: a step that will refuse later (doctor's tooling check) must be checked in the script's prerequisites, before anything is changed, or a refusal turns into a part-way failure.
Findings: NEEDS_MANUAL

## Landed (2026-12-08)

**LANDED** PR #183 squash-merged by the master session as 8fefa210b99a256b4187e69751d515ed28a6f26e (verified head df3ae3b0b2af49ee0b5b59bfbe983910eee43d6e, check run `verify` success on that head, on the fourth push: the first three were red on the runner for no `bd`, `gh` writing into the home folder, and no `claude`). No tailrace agent ran: the orchestrator read the check runs and reported. The master gated that head merged with main (1332 passed, none skipped) and, in a starter built from it (266 files) with an empty HOME and a stand-in make reporting 3.81 first on PATH with `gmake` good, ran `scripts/init.sh --example` twice: exit 0 both times, starter gate 1094 passed, ran `gmake`, the second run changed nothing git tracks, HOME held only `.cache/pip` and `.dolt/config_global.json`. With `claude` off PATH: exit 3, folder byte-identical, no `.git`, no example, HOME empty. Those runs are the master's. Crew agents made no commit in this session; the orchestrator committed. Bead closed by bead line on `claude/5xv-close-beads`. Follow-ups filed, labelled `starter`: water-mill-b64 (make-example prints `make verify` whatever make its caller chose), water-mill-rv8 (bd's usage metrics when make-example.sh or cloud-setup.sh run on their own), water-mill-7qu (the practice project's check for a Codex user).

**Still open for the owner.** Whether a flag should perform the Codex steps (the script prints them and runs none); whether pip's cache and bd's `~/.dolt/config_global.json` in the home folder satisfy "nothing outside the factory folder except the example"; whether `bd` as a hard prerequisite is intended. Not run: a real Mac, a real bash 3.2, a real GNU Make 3.81, any Codex step.
