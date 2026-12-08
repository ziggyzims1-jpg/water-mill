# Handoff — water-mill-3on

No commit and no push was made by the crew, and no pull request was opened. The tree is left uncommitted in the worktree `/home/user/wt-3on` (branch `claude/3on-make-version`); the orchestrator stages, commits, pushes and opens the PR. `knowledge/findings.jsonl` and `.beads/` are unchanged.

## Millstone (2026-12-08)

**Where things stand.** `make verify` unpiped: green, 1240 passed. A starter built with `bin/watermill starter build /home/user/starter-3on`, committed, `make install && make verify`: green, 1033 passed. Not blocked.

**What changed.**
- `Makefile`: a check before `SHELL`/`.SHELLFLAGS`. It refuses a make without `undefine` in `.FEATURES` (a 3.82 feature), in syntax 3.81 parses, with one `$(error ...)` sentence naming the version found (`$(MAKE_VERSION)`), the version needed, and the Mac fix. `FAKE_OLD_MAKE_VERSION=<v>` (command line or env) forces the refusal naming that version; it can only refuse, there is no value that makes an old make pass.
- `tests/test_makefile_shell.py`: no `--eval`; the flags are read through a temporary makefile that `include`s the real Makefile, passed with `-f`. Added: installed make passes the check; the simulated old make is refused for `verify`, `help` and `install` with non-zero exit, empty stdout (no recipe ran, run in an empty dir where `guard` would otherwise print) and the sentence parts (3.81, `GNU Make 3.82 or newer`, `brew install make`, `gmake verify`); empty `FAKE_OLD_MAKE_VERSION` does not bypass the feature test.
- Docs: `starter/files/docs/START-HERE.md` (new row in "What you need"), `starter/files/README.md`, `docs/ONBOARDING.md`.

**Refusal, by hand** (`make FAKE_OLD_MAKE_VERSION=3.81 verify`, exit 2, nothing else printed):
`Makefile:35: *** This Makefile needs GNU Make 3.82 or newer and this is 3.81. On a Mac run: brew install make, then use gmake in place of make, for example gmake verify.  Stop.`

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

**Look here first.** The check block in `Makefile` (lines 20-37) and `test_an_old_make_is_refused_before_any_recipe_runs`.

**Open questions for the human.**
- "make verify is green on the owner's Mac with a supported make" is the owner's own check after this lands and is NOT claimed.
- Whether `-e`, `-u` and `--norc` are also ignored on 3.81 is unmeasured (only pipefail was).
- For the bead's last done-when line: an earlier look found zimmy-life-tracker and claudiverse set `.SHELLFLAGS` the same way and cheme-solver does not; Hillel-Programming was not checked; those repositories are not attached to this session, so no beads were filed in them.

**Follow-ups worth a bead.**
- `scripts/make-example.sh` writes an example Makefile with no `.SHELLFLAGS`, so it has no such hole and needs no refusal; no change made.
- Scripts calling `make` literally, which a Mac user on `gmake` would still hit only if their PATH `make` is 3.81: `scripts/cloud-setup.sh` (`make -C "$HERE" install`, runs in Linux containers; not a concern there), `scripts/make-example.sh` output text and the example's CI (`make verify`, Linux), and the `gate: make verify` / `install: make install` that `watermill init` writes into contracts (the factory runs those as argv, so a Mac with a 3.81 `make` first on PATH is refused with the sentence above; users must put `gmake` first or set `gate: gmake verify`). Worth one bead on whether `init` should detect an old make.
- `docs/STATUS.md` not touched: the change does not move the position.
