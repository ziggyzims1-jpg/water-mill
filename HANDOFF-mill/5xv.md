# Handoff — water-mill-5xv

**The crew made no commit in this session.** The tree is left uncommitted in `/home/user/wt-5xv` (branch `claude/5xv-first-run`, from origin/main 12f639d); the new files are intent-to-add only. No pull request was opened. No `watermill remember` was run (`knowledge/findings.jsonl` unchanged), `.beads/` untouched, bead not claimed or closed.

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
