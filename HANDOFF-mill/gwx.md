# Handoff — water-mill-gwx

## Millstone (2026-12-09)

**Where things stand.** Branch `claude/gwx-codex-flag`, PR in the report. Normal `make verify`: 1369 passed, 5m59s (the base's count plus 11 new tests). Runner-like `make verify` (bd, claude, codex, gmake hidden, empty HOME): see the PR body for its count. A built starter, after the real script run with the flag: its own `make verify` 1121 passed in 1m54s, 273 files. Not blocked. No `watermill remember`; `knowledge/findings.jsonl` untouched.

**What was built.** `scripts/init.sh --codex-setup` (off by default). Name: `--agent codex` already exists and only prints, so a second meaning for it would have turned a printing option into a performing one; the new flag names the thing it does and nothing else. After the gate and before the "next" lines it runs, only inside the function `codex_setup`, `bd init --prefix water-mill --skip-hooks --skip-agents` then `bd setup codex`, with `BD_DISABLE_METRICS=1` (set for the whole script). Step 1: a `.beads` that is not a folder is exit 3 with nothing changed; a `.beads/` folder is a note, and then `bd init` is skipped (a second `bd init` aborts anyway) and only `bd setup codex` runs; an existing `.codex` or `.agents/skills/beads` is a note. It prints what bd wrote, what git shows for those paths, that the gate ran before the files were written, and that trust and whether Codex loads the files stay open. With `--agent codex` as well, the "printed only" lines are replaced by one line. Docs: `--help`, header, starter README, START-HERE section 3 (and the "change the factory itself" paragraph), docs/CODEX.md section 2.1 and checklist step 2, CLAUDE.md, docs/AI.md, docs/STATUS.md.

**Measured (real bd 1.3.4, `BD_DISABLE_METRICS=1`, empty HOME, built starter).**
- `bd init ... --skip-hooks --skip-agents`: added `.beads/` and lines in `.gitignore`, and STAGED them. With a git name and email it also COMMITS them as `bd init: initialize beads issue tracking` (measured in a copy with an identity); without one, no commit. The script commits nothing itself.
- `bd setup codex`: ` M AGENTS.md` (one link line), `?? .agents/skills/beads/`, `?? .codex/`.
- A second `bd setup codex`, and a second run of the whole script with the flag: no change in tracked or untracked files (sha256 of every file outside `.git`, `.venv`, `.beads/embeddeddolt`), `git status`, or the home folder.
- A second `bd init` over `.beads/`: "Aborting." (so the skip is right).
- A hand edit appended to `.agents/skills/beads/SKILL.md` is overwritten by `bd setup codex`; a hand edit that breaks `.codex/hooks.json` makes `bd setup codex` exit 1. The script says the first; it does not guard either.
- Home folder: only `~/.dolt/config_global.json` (content `{}`), the same file the example's `bd init` writes. No `~/.config/bd`.
- The starter's own `make verify` after the flag: 1119 passed (before the new tests; by hand in a copy), 1121 passed after the script's real run (scratch dir), green both times. The AGENTS.md/CLAUDE.md drift test did not go red.

**What was tried and did not work.** (1) First version printed `git status --short` after the flag: on a plain download that is 279 lines (everything is staged), so it now lists only the paths bd touches. (2) A `git log` subject compared in a string containing `bd init:` tripped the static `performed()` scan; the check is now a `grep -q` on `initialize beads issue tracking`. (3) Bead ids and "the owner's decision" in the script header and docs/CODEX.md failed three leak checks (`test_leakcheck`, `test_real_tree_names`, `test_codex_starter_files`); removed. (4) The checklist in docs/CODEX.md section 7 did not actually tell a person to run the two commands by hand (only section 2.1 does); step 2 now points at the flag instead.

**Lessons for the graph.**
- bd 1.3.4 `bd init --skip-hooks --skip-agents` stages its files, and commits them as "bd init: initialize beads issue tracking" when git has a name and email; without an identity it only stages.
- A second `bd init` over an existing `.beads/` aborts; a second `bd setup codex` changes nothing but overwrites a hand-edited `.agents/skills/beads/SKILL.md`.
- The static scan `performed()` matches `bd init` inside any string that is not a `say`/`err`/`add_problem` call; keep such text out of tested conditions, or phrase it without the command.
- A bead id in `scripts/` or docs/CODEX.md fails three starter leak tests; ids go in handoffs and commit messages only.
- Findings: NEEDS_MANUAL

**Seams.** `scripts/init.sh` as text (the static test lets only the function `codex_setup` name the two commands, requires its two command lines verbatim, one call, guarded by `CODEX_SETUP = yes`); `--help`; the script's exit code, stdout and the folder after it, with a recording stand-in bd as INIT_BD (the exact calls, their order, the metrics variable, the folder they ran in); the home folder after a run (real bd when present: exactly `.dolt/config_global.json`); a built starter's `tests/test_starter_guide.py`, `test_session_start_hook.py`, `test_codex_doc.py` after the flag (real bd where there is one; otherwise the recording stand-in, which writes the files and the one AGENTS.md link line the real bd was measured to write, so nothing skips on the CI runner).

**Red before green.** On the base script (patch removed, tests kept): 12 failed, 1 passed, e.g. `test_help_names_what_it_is_not_and_the_exit_codes`, `test_the_flag_runs_exactly_the_two_commands_in_order_with_the_metrics_switch`, `test_an_existing_task_list_is_not_initialised_over` (the old script exits 2 on `--codex-setup`).

**Look here first.** `codex_setup()` in `scripts/init.sh`, and `test_only_the_codex_setup_function_performs_bd_and_only_the_two_commands` in `tests/test_init_script_static.py`. The existing `test_the_script_never_claims_anything_works_in_codex` now scopes `performed()` to everything outside that function; every other part of it is unchanged.

**Open questions for the human.** (1) With an identity, bd itself commits its `.beads/` files; the script says so and does not undo it. Is that acceptable, or should the script refuse the flag when git has an identity and the tree is dirty? (2) I did not make the script re-run the gate after the flag (it would add about two minutes); it tells the person to.

**Follow-ups worth a bead.** The example flow with `--codex-setup` and `--example` together was not exercised against a real bd (the example's `bd init` and the factory's `bd init` are separate folders, so no conflict is expected).

## Bolter (2026-12-09)

Standards review of PR #191 (`claude/gwx-codex-flag` at 9589431), bead water-mill-gwx. Report-only.

**Sources.** Used: `CODING_STANDARDS.md`, `docs/adr/` (0001-0018), `CONTEXT.md`, root `CLAUDE.md` conventions. Missing: `CONTRIBUTING.md` (none in this repo; not a finding). Recall run (`--cell ''`): the CI-runner finding f-20261208-1d8ccaa8 and the metrics finding f-20261208-5f21b16d apply; both are respected (no test skips for a missing tool; `BD_DISABLE_METRICS=1` asserted by the stand-in bd).

**Blocking: none.** Checked: refusal exit 3 before any change (`.beads` not a folder, step 1), failure exit 1 (`run_logged ... || exit 1`); no `|| true`; conventional commits; STATUS.md updated in the same commit; tests at the seams (stdout, tree, home folder, recorded calls) with red-before-green in the handoff; no test skips without bd (recording stand-in in `tests/instance/test_init_script.py`); no `lstrip`; nothing bash-3.2-unsafe added (no arrays, no `${x,,}`, no `local`, no `[[`).

**On the narrowed `performed()` scan** (`tests/test_init_script_static.py:179`): the guarantee "`--agent codex` performs nothing" still holds. Outside `codex_setup` the scan is unchanged; the new test pins that the function holds only the two command lines, is called once, directly under `if [ "$CODEX_SETUP" = yes ]`, and the dynamic test `test_without_the_flag_no_bd_command_runs_not_even_with_agent_codex` checks with a recording bd that no call is made. Residual gap (advisory 1).

**Advisory.**
1. `tests/test_init_script_static.py` `test_only_the_codex_setup_function_performs_bd_and_only_the_two_commands`: nothing pins that `CODEX_SETUP=yes` is set only by the `--codex-setup)` case arm (`scripts/init.sh:127`); a later `CODEX_SETUP=yes` elsewhere would pass the static test. Fix: assert the lines containing `CODEX_SETUP=yes` are exactly `--codex-setup) CODEX_SETUP=yes ;;`. Also the `inside` comprehension recomputes `outside_function(...)` once per line: hoist the set. [auto-mill candidate]
2. `scripts/init.sh:534` (`git log -1 --format=%s | grep -q 'initialize beads issue tracking'`): the message is inferred from HEAD's subject, not from what this run did. On a second run (bd init skipped) it still says "bd ... committed its .beads/ files" if that commit is HEAD; without pipefail a failing `git log` silently selects the other branch. Possible Mysterious inference rather than a Fowler smell. Fix: record `git rev-parse -q HEAD` before `codex_setup` and compare after, and say "committed" only when HEAD moved.
3. Duplicated Code / Shotgun Surgery (judgement): the measured bd 1.3.4 facts (files written, staging, self-commit, second run, home folder) are restated in the `scripts/init.sh` header (lines 28-44), `usage()` (96-106), the `codex-setup:` output lines, root `CLAUDE.md`, `docs/AI.md`, `docs/CODEX.md` 2.1, `starter/files/docs/START-HERE.md` section 3 and `starter/files/README.md`. A bd upgrade means eight edits. Fix: keep the measurement in `docs/CODEX.md` 2.1 and the help; let the script header and the other docs point there.
4. `scripts/init.sh:111` help line runs to 101 columns ("... (also with --codex-setup). bd's usage metrics"); root `CLAUDE.md` line 70 and `docs/AI.md` 1014/1028 were extended without re-wrapping. Fix: re-wrap to the surrounding width. [auto-mill candidate]
5. `docs/CODEX.md:429-430` (section 7 budget): "The factory's form of `bd init` ... leaves both unchanged" stays true, but `--codex-setup` also runs `bd setup codex`, which changes `AGENTS.md`'s byte count (one link line). Fix: add one clause measuring `wc -c AGENTS.md` after the flag, or say it changes by one line.

Checked and fine: `docs/CODEX.md` keeps its evidence labels ("Observed with bd 1.3.4 on 2026-12-09", "still to be tried"); no doc says a step works in Codex; START-HERE section 3's new paragraph says "the checks", not "gate", before the bold **gate** at 3.2; STATUS.md's 1121 and CODEX.md's 1119 are two dated measurements (before/after the new tests), not a contradiction.

**Lessons for the graph.** None new beyond millstone's; a static scan scoped by exclusion needs a matching pin on what enables the excluded region (advisory 1) if it recurs.
Findings: NEEDS_MANUAL

Run record: `knowledge/agent-runs/bolter-water-mill-gwx-a13608c52f8e.jsonl` (copy at `/tmp/claude-0/s/074081827146/scratchpad/bolter-gwx/bolter-water-mill-gwx-a13608c52f8e.jsonl`), key `session:422a7d71-e936-56f8-a22b-bd153109449b:agent-a13608c52f8e19497`.

## Sluice (2026-12-09)

**Verdict: approve_after_fixes.** The PR does what the bead asks: one flag, `--codex-setup`, off by default; the two commands only inside `codex_setup()`, after the gate, before the "next" lines, with `BD_DISABLE_METRICS=1`; never plain `bd init`; refusals in step 1; `.beads/` already there is not initialised over. CI on 9589431 was green before I pushed.

**Red before green.** Millstone's evidence (12 of 13 new tests fail on the base script) is believable: the base exits 2 on `--codex-setup`. For my own new test (`test_the_flag_says_bd_committed_only_when_this_run_moved_head`) the base script fails it (second run asserts on what this run did).

**Bolter's findings.** Blocking: none. Advisory 1 fixed (static test pins that the only `CODEX_SETUP=yes` is the `--codex-setup)` case arm; the outside set is built once; the call-site check now allows plain assignments between the guard and the call). Mutation: a stray `CODEX_SETUP=yes` after `WANT_EXAMPLE=ask` now fails the static test. Advisory 2 fixed: `scripts/init.sh` compares `git rev-parse -q --verify HEAD` before and after `codex_setup`, says bd made a commit only when HEAD moved, and on a run where bd init was skipped says so. Advisory 3 partly: the script header now points at `--help` and docs/CODEX.md 2.1 instead of restating the measurements; the other docs left as they are (shared docs, a parallel session in them). Advisory 4 fixed with minimal line breaks (help text, CLAUDE.md, docs/AI.md), not a reflow of shared paragraphs. Advisory 5 fixed: docs/CODEX.md budget item says `bd setup codex` makes `AGENTS.md` 8,719 bytes (measured, from 8,705). All in commit 407dc33. Auto-mill beads filed: none (not allowed in this run).

**Merged origin/main** (69e3cf8; #190 and bead syncs). One conflict, docs/STATUS.md's starter row: main's 274 files kept; the test count re-measured after the merge.

**Verified independently.** Starter built from the merged tree (274 files), `git init -b main`, committed, then `scripts/init.sh --no-example --codex-setup` with real bd 1.3.4, `env -i`, empty HOME: exit 0; its gate 1125 passed; inside: `.beads/{.gitignore,README.md,config.yaml,metadata.json}` and `.gitignore` staged, `AGENTS.md` one link line modified (unstaged), `.codex/` and `.agents/skills/beads/` untracked, no commit (no identity); outside: pip's cache and `~/.dolt/config_global.json`, nothing else. Then the starter's own `make verify`: 1125 passed (1m48s). Then the flag again: exit 0, index, diff, `git status` and the home folder unchanged. This repo: normal `make verify` 1374 passed in 5m28s; runner-like 1349 passed, 25 skipped (pre-existing `needs real bd` skips).

**Not fixed.** On a second run the "done" lines still list what bd writes in general and say bd wrote `~/.dolt/config_global.json`, although bd init did not run then (it wrote nothing new). Wording only; left.

**Not verified.** The flag with a git identity against a real bd (bd's own commit; only the stand-in that commits); `--codex-setup --example` together with a real bd; anything in Codex; macOS bash 3.2.

**Lessons for the graph.**
- A message about what a script just did must be derived from state captured before and after the step (HEAD before/after), never from what HEAD happens to say: on a second run the old state still looks like fresh work.
- A static scan scoped by excluding a function needs a pin on what enables that function (the one assignment of its flag), or a later assignment silently widens it.
- Findings: NEEDS_MANUAL

crew commits: attempted 3 / accepted 3 / refused 0 (counting the docs commit after this note).

## Tailrace (2026-12-09)

**Outcome: NOT MERGED by tailrace, by the master session's instruction (it merges). Head 042499e838ac49664ff5928f6ce965c09be13740 was ready: verify green.**

- PR #191 open, `mergeable` true, head exactly 042499e838ac49664ff5928f6ce965c09be13740.
- Check runs on the head: `verify` completed / success (job 148004232667), `sync` completed / success.
- Squash trailer block, read from the branch commits:
  - `Mill-Agent: millstone`
  - `Mill-Agent: sluice`
  - `Mill-Bead: water-mill-gwx`
- crew commits: attempted 0 / accepted 0 / refused 0.
- Bead not closed, no findings recorded, no run record written, by instruction.

### Lessons for the graph
None new from verifying; nothing failed.

**Findings:** NEEDS_MANUAL -- no crew agent recorded findings in this run, by the master session's instruction; the master session files them.

## Landed (2026-12-09)

**LANDED** PR #191 squash-merged by the master session as 92adf92538e037638f69ed097ae7d31627c99479 (verified head 042499e838ac49664ff5928f6ce965c09be13740, check run `verify` success on that head). Tailrace confirmed CI green and did not merge, by instruction. The master gated that head merged with main (`make verify`, 1374 passed) and ran `scripts/init.sh --no-example --codex-setup` in a built starter (274 files, real bd 1.3.4, empty HOME, no git identity): exit 0, the starter's gate 1125 passed, a second run left every file's hash unchanged, HOME held only pip's cache and `.dolt/config_global.json`. Crew commits: millstone attempted 2 / accepted 2 / refused 0; sluice 3 / 3 / 0; bolter and tailrace none. Bead closed by bead line on `claude/gwx-close-beads`. Follow-ups filed, labelled `starter`: water-mill-aen (second-run wording of the done lines), water-mill-anf (measure the flag with a git identity and with `--example` against a real bd). Not run: anything in Codex, a real Mac, bash 3.2.
