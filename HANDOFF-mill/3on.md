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
- "make verify is green on the owner's Mac with a supported make" is the owner's own check after this lands and is NOT claimed.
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
