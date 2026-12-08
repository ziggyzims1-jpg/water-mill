# Handoff — water-mill-3on

No commit and no push was made by the crew, and no pull request was opened. The tree is left uncommitted in the worktree `/home/user/wt-3on` (branch `claude/3on-make-version`); the orchestrator stages, commits, pushes and opens the PR. `knowledge/findings.jsonl` and `.beads/` are unchanged.

## Millstone (2026-12-08)

**Where things stand.** `make verify` unpiped: green, 1240 passed. A starter built with `bin/watermill starter build /home/user/starter-3on`, committed, `make install && make verify`: green, 1033 passed. Not blocked.

**What changed.**
- `Makefile`: a check before `SHELL`/`.SHELLFLAGS`. It refuses a make without `undefine` in `.FEATURES` (a 3.82 feature), in syntax 3.81 parses, with one `$(error ...)` sentence naming the version found (`$(MAKE_VERSION)`), the version needed, and the Mac fix. `FAKE_OLD_MAKE_VERSION=<v>` (command line or env) forces the refusal naming that version; it can only refuse, there is no value that makes an old make pass.
- `tests/test_makefile_shell.py`: no `--eval`; the flags are read through a temporary makefile that `include`s the real Makefile, passed with `-f`. Added: installed make passes the check; the simulated old make is refused for `verify`, `help` and `install` with non-zero exit, empty stdout (no recipe ran, run in an empty dir where `guard` would otherwise print) and the sentence parts (3.81, `GNU Make 3.82 or newer`, `brew install make`, `gmake verify`); empty `FAKE_OLD_MAKE_VERSION` does not bypass the feature test.
- Docs: `starter/files/docs/START-HERE.md` (new row in "What you need"), `starter/files/README.md`, `docs/ONBOARDING.md`.

**Refusal, by hand** (`make FAKE_OLD_MAKE_VERSION=3.81 verify`, exit 2, nothing else printed):
`Makefile:36: *** This Makefile needs GNU Make 3.82 or newer and this is 3.81. On a Mac run: brew install make, then use gmake in place of make, for example gmake verify.  Stop.`

**Measurement (made by the owner, not by this session).** On 2026-12-08 the owner ran, on their Mac with the stock `/usr/bin/make` (GNU Make 3.81):
`printf '.SHELLFLAGS := -eu -o pipefail -c\nSHELL := /bin/bash\nt:\n\tfalse | cat\n\t@echo RAN-PAST-FAILURE\n' > /tmp/shellflags-test.mk` then `make -f /tmp/shellflags-test.mk`. It printed `RAN-PAST-FAILURE`: on 3.81 a recipe `false | cat` does not fail, so `.SHELLFLAGS` is ignored there. The refusal therefore fixes a measured hole (the gate ran without pipefail on that make), as well as the `--eval` failure (the owner also saw exit 2 from `--eval`).
**Not measured:** only pipefail's effect was shown. `-e`, `-u` and `--norc` follow from the same ignored variable but were not separately tried. Nor was the refusal itself run on a real 3.81: this session had no Mac and was not allowed to build 3.81; the refusal is exercised on make 4.3 with the old-version condition simulated, and the feature test (`undefine` in `.FEATURES`) rests on the NEWS below.

**Second source, GNU Make NEWS** (https://raw.githubusercontent.com/mirror/make/master/NEWS, a GitHub mirror of the GNU source; savannah was unreachable), "Version 3.82 (28 Jul 2010)":
- "* New command line option: --eval=STRING causes STRING to be evaluated as makefile syntax (akin to using the $(eval ...) function). ..."
- "* New special variable: .SHELLFLAGS allows you to change the options passed to the shell when it invokes recipes.  By default the value will be "-c" (or "-ec" if .POSIX is set)."
- in the `undefine` entry: "To detect this feature search for 'undefine' in the .FEATURES special variable."

**What was tried and did not work.**
- First doc wording used the word "gate" in the START-HERE table row; `tests/test_starter_guide.py` requires the first use of a mill word to be its bold definition. Reworded to "checks".
- First version of the refusal test failed only under `make verify`: the inherited `MAKEFLAGS`/`MAKELEVEL` make the nested make print "Entering directory" on stdout, which tripped the "no recipe ran" assertion. The test now removes those variables from the child environment.
- Fix 2 of the bead (recipes safe on 3.81 without `.SHELLFLAGS`) was not attempted: it cannot be done without a per-recipe `set -o pipefail` prefix, which is not simple.

**Lessons for the graph.**
- GNU Make before 3.82 (macOS stock 3.81) has no `--eval` and ignores `.SHELLFLAGS`: a recipe `false | cat` runs past the failure (measured by the owner on 3.81, 2026-12-08).
- A test that asserts a nested make's stdout is empty must drop `MAKEFLAGS`/`MAKELEVEL`/`MFLAGS` from the child environment, or the "Entering directory" lines appear only when run under `make verify`.
- `tests/test_starter_guide.py` fails if a mill word such as "gate" is used before its bold definition, so a prerequisites row near the top of START-HERE must avoid those words.
- Findings: NEEDS_MANUAL

**Seams.** The `make` command line over the real `Makefile` (a refusal is its exit code, stdout and stderr), with `FAKE_OLD_MAKE_VERSION` as the only simulation hook; `.SHELLFLAGS` as read by an including makefile. No private helper is tested.
Red before green: the three new tests cannot pass on the base Makefile (no check exists, so `FAKE_OLD_MAKE_VERSION=3.81 make verify` would run the recipes); I did not run them on the base separately, and the first refusal test run was in fact red once for the unrelated environment reason above.

**Look here first.** The check block in `Makefile` (lines 20-37 at bde8545; 20-40 after sluice) and `test_an_old_make_is_refused_before_any_recipe_runs`.

**Open questions for the human.**
- (Answered after the merge; see the LANDED section at the end.) "make verify is green on the owner's Mac with a supported make" was the owner's own check and was not claimed by the crew.
- Whether `-e`, `-u` and `--norc` are also ignored on 3.81 is unmeasured (only pipefail was).
- For the bead's last done-when line: an earlier look found zimmy-life-tracker and claudiverse set `.SHELLFLAGS` the same way and cheme-solver does not; Hillel-Programming was not checked; those repositories are not attached to this session, so no beads were filed in them.

**Follow-ups worth a bead.**
- `scripts/make-example.sh` writes an example Makefile with no `.SHELLFLAGS`, so it has no such hole and needs no refusal; no change made.
- Scripts calling `make` literally, which a Mac user on `gmake` would still hit only if their PATH `make` is 3.81: `scripts/cloud-setup.sh` (`make -C "$HERE" install`, runs in Linux containers; not a concern there), `scripts/make-example.sh` output text and the example's CI (`make verify`, Linux), and the `gate: make verify` / `install: make install` that `watermill init` writes into contracts (the factory runs those as argv, so a Mac with a 3.81 `make` first on PATH is refused with the sentence above; users must put `gmake` first or set `gate: gmake verify`). Worth one bead on whether `init` should detect an old make.
- `docs/STATUS.md` not touched: the change does not move the position.

## Sluice (2026-12-08)

The crew made no commit: sluice's changes are left uncommitted in `/home/user/wt-3on` for the orchestrator. Corrections to the section above: the refusal at bde8545 was raised from `Makefile:36` (the quote said 35; it is line 39 now), and the red-before-green it describes was not run; sluice ran it, below.

**Verdict: approve after fixes** (uncommitted). The bead's Goal is met on make 4.3: `--eval` is gone from the tests, a make without `undefine` in `.FEATURES` is refused before any recipe with one sentence naming the version found, 3.82, `brew install make` and `gmake verify`; the docs name GNU Make 3.82. Not met here and not claimable from a container: green on the owner's Mac, and the refusal on a real 3.81.

**Bolter's findings.**
- B1 (blocking), fixed: `test_the_simulation_variable_cannot_weaken_the_check` was green on the base Makefile and with the `.FEATURES` branch deleted. Replaced by `test_a_make_without_the_3_82_feature_is_refused_naming_its_own_version`, which drives the real branch (`make FAKE_OLD_MAKE_VERSION= .FEATURES= verify|help` in an empty dir, MAKEFLAGS/MAKELEVEL/MFLAGS removed) and asserts non-zero, empty stdout, and the running make's own version from `make --version`. Red on the base and red with the branch deleted (scratch copy, run below).
- A1, fixed: measured at bde8545 on 4.3, `make FAKE_OLD_MAKE_VERSION=3.81 OLD_MAKE= help` exited 0 and env `OLD_MAKE=1` refused a good make. The check's variable is now `WATERMILL_OLD_MAKE`, set with `override` (reset to empty first, so the environment cannot set it either), tested with `ifneq ($(WATERMILL_OLD_MAKE),)`, and the conditionals are nested (no `else ifeq`). New `test_the_check_cannot_be_switched_off_from_outside` (command line, MAKEFLAGS, `make -e` + env) and `test_a_stray_variable_does_not_refuse_a_good_make` (env value, with and without `-e`); both read the variable's name from the Makefile's `$(error)` line, so a rename cannot leave them probing a dead name. Both are red at bde8545's Makefile. Not done: the `$(origin .FEATURES)` check. On 4.3 origin is `default`, and `command line` when overridden, but what 3.81 and 3.82-4.2 report is unmeasured, and a false refusal of a good make is worse than a deliberate `make .FEATURES=undefine` bypass. That bypass remains, deliberately.
- A2, fixed: `_shellflags(tmp_path, *extra, env=None)` with `timeout=60`; the refusal runs share `_make_in_empty_dir` and `_assert_refused`.
- A3, fixed: START-HERE's table row and ONBOARDING say the factory runs `make` itself from the contract, so on a Mac write `gmake verify`/`gmake install` there or put the `gnubin` folder that `brew info make` names first on PATH. Homebrew's formula (`Formula/m/make.rb`, fetched today) installs `libexec/gnubin/make` and its caveat says to add a "gnubin" directory to PATH; no absolute path is stated because the prefix differs by Mac.
- A4, fixed: README and ONBOARDING lines wrapped; README says "these docs" and points at START-HERE for the factory's own `make`; Makefile comment says "the flags set below"; handoff line quote corrected above.

**Red before green (run by sluice, scratch copy outside the worktree, removed after).** New test file against: the base Makefile: 3 failed (the two refusal tests, a recipe ran: `guard: no tests/ directory`; the bypass test), 3 passed. `.FEATURES` branch deleted: 1 failed (the B1 test). `override` removed: 2 failed. Initial reset as `?=`: 1 failed (stray variable). bde8545's Makefile: 2 failed (bypass, stray variable). Current: 6 passed.

**Verified independently on make 4.3** (scratch copy, top-level make): refused, exit 2, empty stdout, one sentence for `make`, `make verify`, `make -n verify`, `make help`, `make install`, `make -C <dir> verify` (stdout there has only make's own Entering/Leaving lines), MAKEFLAGS, `-e`. Grep: no other `--eval`, `undefine`, `else if...` or 3.82-only syntax in tests, scripts or the Makefile body. `make verify` unpiped: 1242 passed. Built starter (`bin/watermill starter build`, `git init -b main`, commit, `make install && make verify`): 1035 passed. The `tests/test_starter_guide.py` checks and the leak check are in both.

**Not verified.** The refusal on a real 3.81 (syntax per NEWS only: `override`, `$(error)`, `.FEATURES`, `filter` are 3.81 or older); a 3.82-4.2 make's `.FEATURES` containing `undefine` (NEWS says to detect it that way); green on the owner's Mac (owner's check, open); `-e`/`-u`/`--norc` ignored on 3.81 (only pipefail measured).

**Follow-up candidates (for the orchestrator to file).** One bead per sibling project whose Makefile sets `.SHELLFLAGS` (zimmy-life-tracker, claudiverse per the earlier look; Hillel-Programming unchecked; cheme-solver does not): carry the same check. One bead: `watermill init` (`watermill/scaffold/watermill.yaml`) writes `gate: make verify`; on a Mac with 3.81 first on PATH `doctor --gate` gets the refusal; decide whether `init` or `doctor` should name `gmake`.

**Lessons for the graph.**
- A Makefile check that can be satisfied by a variable must `override` that variable and reset it first: a plain `:=` loses to the command line, MAKEFLAGS and `make -e`, and an `ifdef` on it refuses whenever a stray value is in the environment (measured on make 4.3, 2026-12-08).
- A test meant to cover a branch must be shown red with that branch deleted; the first version of this bead's "cannot weaken" test was green on the base and without the branch.
- Findings: NEEDS_MANUAL

## Sluice, second round (2026-12-08)

The crew made no commit: these changes are left uncommitted in `/home/user/wt-3on` (`tests/gate_make.py` marked intent-to-add with `git add -N` only, so a starter built from the worktree ships it; no content staged). Asked by the orchestrator after the master's review found the defect below. PR #179 not merged.

**Verdict: approve after fixes** (uncommitted). **Defect:** the refusal sends a Mac user to `gmake verify`, and that went red on the same Mac because five test call sites ran `make` by name and the PATH `make` there is still 3.81. Reproduced here with the master's stand-in (PATH `make` = `exec /usr/bin/make FAKE_OLD_MAKE_VERSION=3.81 "$@"`, `gmake` = symlink to make 4.3): the two test files at 4b10d30 run through `gmake`: 3 failed, 29 passed, exit 2 (the same three tests the master named).

**Fix.**
- `Makefile`: after the refusal, `override WATERMILL_MAKE := $(MAKE)` + `export WATERMILL_MAKE`. Measured on 4.3: `gmake` gives `gmake`; `./bin/gmake` and `../bin/gmake -C ..` give an absolute path; env with `-e` and the command line cannot change it; a sub-make's own `$(MAKE)` and `MAKEFLAGS` are unchanged. Not `export MAKE`: an environment MAKE beats make's default in every make a test starts. The `install`/`guard` hints now print `$(WATERMILL_MAKE) install|verify` (`Installed. Next:  gmake verify` under gmake); not `$(MAKE)`, which would make those lines run under `make -n`.
- `tests/gate_make.py` (new, one helper): `WATERMILL_MAKE` if set, else `gmake` if on PATH, else `make`, resolved with `shutil.which`. The `gmake` fallback is beyond the brief: START-HERE tells a newcomer to run `.venv/bin/python -m pytest -q -rs tests/` by hand, which has no WATERMILL_MAKE; on a Mac with Homebrew make (or a BSD) `gmake` is the GNU one, elsewhere the same program as `make`.
- `tests/test_makefile_shell.py` (4 sites) and `tests/test_make_example.py` (`_make_verify`) use it. New tests: `test_no_test_runs_make_by_name` (scans tests/*.py for an argv list starting with the bare name make; a line with `# the PATH make, on purpose` is let through), `test_under_gmake_the_tests_that_run_make_pass_with_an_old_make_first_on_path` (the stand-in above, in tmp; checks the PATH make is refused, then runs every test file that calls `gate_make()` through `gmake` and a wrapper including the real Makefile, deselecting itself), `test_outside_make_the_tests_prefer_gmake_to_the_path_make`.

**Red before green (scratch copy outside the worktree, removed).** Current: 35 passed. 4b10d30's Makefile: stand-in test red (inner run 3 failed). Helper ignoring WATERMILL_MAKE: stand-in test red. One literal `["make", "verify"]` back in test_make_example: scan red and stand-in red. Fallback `make` only: fallback test red; a bare pytest under the stand-in: 5 failed (green with the fix: 35 passed).

**Verified (make 4.3; no real 3.81 ran).** (a) `make verify` unpiped: exit 0, 1260 passed. (b) built starter (262 files), `git init -b main`, commit, `make install && make verify`: exit 0, exit 0, 1050 passed. (c) another build under the stand-in PATH: `make help` exit 2 with the sentence; `gmake install` exit 0; `gmake verify` exit 0, 1050 passed. Before `git add -N`, (a) failed only in `tests/instance/test_real_tree_names.py` (the starter it builds lacked the untracked helper), which the commit settles.

**Elsewhere in what ships (point 3).** No other test runs `make` by name. `test_make_example::test_doctor_with_the_gate_passes` has the factory run the example's contract `gate: make verify`, the PATH make: the example `Makefile` (`scripts/make-example.sh`) has one recipe line, `$(PYTHON) -m unittest discover ...`, no pipe, no `.SHELLFLAGS`, nothing 3.81 lacks, so 3.81 runs it with the same result: no weaker gate there and no pipefail needed today. `scripts/cloud-setup.sh` `make -C "$HERE" install`: cloud containers only. `watermill/scaffold/watermill.yaml` `gate: make verify` / `install: make install`, the example's CI and printed hints, the starter docs' `make` commands: the docs already say what to do (gmake, or contract `gmake verify`, or gnubin first on PATH). Not changed.

**Docs (point 4).** With the fix, "use gmake in place of make" is enough for `gmake install && gmake verify` with 3.81 first on PATH (count c), and START-HERE's bare pytest line works through the `gmake` fallback. The factory's own runs of a contract's `make` remain the one place, and START-HERE and ONBOARDING already cover it. No doc statement made false found.

**Not verified.** A real 3.81 (refusal or this fix); Homebrew's `gmake` name on a real Mac (formula read earlier, not run).

**Follow-up candidates.** `watermill init`/`doctor` naming `gmake` when the PATH make is old (as before). The example project gets pipefail only if its recipe ever gains a pipe: no bead needed now.

**Lessons for the graph.**
- A Makefile that refuses an old make and tells the user to run `gmake` must also make its tests run `gmake`: export the running make under a name of its own (not MAKE) and have every test that runs make use it; a test that runs `make` by name meets the refused make on that machine only.
- `$(MAKE)` in a recipe line makes GNU Make run that line even under `make -n`; to print the running make's name, use a plain variable holding `$(MAKE)`.
- Findings: NEEDS_MANUAL

## Landed (2026-12-08)

**LANDED** PR #179 squash-merged by the master session as 591a822 (verified head e9cbd5096ac9316c61058255fc5db9ae297eecc0, check runs `verify` and `sync` success on that head). No tailrace agent ran: the orchestrator read the check runs and reported, and the master gated that head merged with main (1260 passed, and 1260 passed again started as `gmake` with a refusing `make` first on PATH) and merged. Crew agents made no commit in this session; the orchestrator committed. Bead closed by bead line on `claude/3on-close-beads`. Follow-up filed, labelled `starter`: water-mill-1nt (`watermill init` writes `make verify` into a contract).

**On the owner's Mac, after the merge.** The owner ran the `gmake` route on their own Mac, where the stock `make` is GNU Make 3.81, and reported in chat, verbatim: "ok gmake works!". That is the first run of the fix with a real make 3.81 on PATH. They pasted no output, so the test count, and whether plain `make` printed the refusal, are not recorded.

**Still open.** Whether `-e`, `-u` and `--norc` are also ignored on 3.81 (only pipefail was measured). The other projects whose Makefiles set `.SHELLFLAGS` the same way: nothing was filed in them from this session.
