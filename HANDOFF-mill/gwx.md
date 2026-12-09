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
