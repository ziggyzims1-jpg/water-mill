# Handoff — water-mill-aen

## Millstone (2026-12-25)

**Where things stand.** Branch `claude/mill-batch-b`, commit 5eb7524, PR 369
(https://github.com/ziggyzims1-jpg/water-mill/pull/369). Not blocked. Changed:
`scripts/init.sh` (the closing lines of `--codex-setup` branch on `beads_before`)
and `tests/instance/test_init_script.py`. No doc sentence became false.
Gate on 5eb7524, in shards: `make guard lint` green; 2643 passed of 2643 collected,
632 s. Runner-like (`tests/runner_path.py`, empty HOME, `CI=true`): 2643 of 2643,
564 s. Flag tests with `bd` hidden too: 15 passed, 1 skipped (an existing test that
needs a real bd). Scratch merge with main 32155af: the two init-script test files,
72 passed. Red on base 836c7d3: 2 failed (second run, other-way task list),
1 passed (the first-run pin). A first run's stdout and stderr are byte-identical
between base and head, with and without a git identity, run at the same path.

Crew commits: attempted 1 / accepted 1 / refused 0.

**What was tried and did not work.**
- An earlier millstone run was ended by a usage limit; its uncommitted draft was
  kept, with two changes: "wrote or changed a file" became "added or changed"
  (bd setup codex rewrites identically, so "wrote" sent the reader to the gate
  for nothing), and the other-way test now makes its task list with `bd init` and
  its two flags instead of an empty `.beads/`. Its scratch folders were not reused.
- A `find` over /tmp to catch writes outside the folder was too slow and was
  stopped (my own background task); `strace -f` on `bd setup codex` answered it.
- First measurement attempt failed: `starter.build(root, dest)` takes the root
  first, and refuses a non-empty destination before writing anything.

**Lessons for the graph.**
- Recorded: what `bd setup codex` rewrites, restores and keeps.
- **Findings:** f-20261225-9d9fd449 (in the session's findings pull request).

**Seams.** The script's `--codex-setup` output on a first run (must not change), on
a second run, and on a task list made by `bd init` before the script runs (plus the
folder and HOME afterwards).

**Look here first.** `scripts/init.sh`, the `if [ "$CODEX_SETUP" = yes ]` block.
`test_a_task_list_made_another_way_...` uses the recording stand-in's `init` where
there is no real bd, so only a real bd measures the home-folder line.

**Open questions for the human.** None.

**Follow-ups worth a bead.**
- The line "AGENTS.md and the Codex files are not staged" (the run that found a
  task list) is fixed text: it is false if the person staged them after the first
  run. It was there before this change.

**Left behind.** Scratch worktrees under
/tmp/claude-0/s/300885355585/scratchpad: `red-aen` and `merge-aen` (both hold
changes, so they cannot be removed without force).

## Bolter (2026-12-25)

Head 5eb7524, PR 369. Report-only; nothing pushed, no commit.

**Sources.** `CODING_STANDARDS.md`, `docs/adr/` (18), `CONTEXT.md`, `CLAUDE.md`,
`docs/MASTER-RULES.md`, `docs/CODEX.md` section 2.1. Missing: `CONTRIBUTING.md`.

**Blocking: none** (no documented rule is broken).

**For sluice's spec axis: a false sentence, reproduced.** `scripts/init.sh:564` says
"bd init is what writes ~/.dolt/config_global.json, and it did not run this time". With
`.beads/` already there and `--example --codex-setup`, `make-example.sh` runs `bd init`
in the example in that same run (the script's header says so) and the file is written.
Run with real bd 1.3.4, an empty HOME, stand-in gate and install: exit 0, the sentence
printed, HOME afterwards held `.dolt/config_global.json`. The base's sentence was true
on this path, so this change introduces it. Line 543, "bd init did not run", is loose in
the same way. Fix: say "in this folder" in both; no test covers this combination (both
new later-run tests use `--no-example`).

**Advisory.**
- Possible Repeated Switches: `beads_before` is tested four times in
  `scripts/init.sh:538-566`. One if/else around the closing lines, with the `git status`
  call in a small function, would keep each kind of run's text in one place. Judgement;
  the byte-for-byte promise for a first run is a fair reason to leave it.
- `test_the_first_run_of_the_flag_still_says_what_both_commands_wrote` does not pin the
  "done. What bd wrote (...)" line, which this change moved into a branch. Add it to the
  tuple.

**Checked.** First-run strings are the same text in the same order in the diff; no bead or
finding id in the added script lines; no new bash construct (`bash -n` passes under this
machine's bash; 3.2 itself not run); nothing says Codex works or loads the files.
**Not done.** The suite was not run; millstone's counts were not re-measured.

**What failed.** Nothing.

**Findings:** none -- the one defect is this script's wording, not a repeatable trap.

**Run record:** in /home/user/.mill-stage/water-mill/aen/agent-runs/ (the bolter file).

**Left behind.** /tmp/claude-0/s/300885355585/scratchpad/bolt369 (the reproduction,
`drive.py`, and its built starter).

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Head 1979209, PR 369; `verify` success on it (14 min 41 s).
Crew commits: attempted 2 / accepted 2 / refused 0. One push.

**Fixed, later-run branch of `scripts/init.sh` only (9a55645).**
- The sentence the bolter found false with `--example`: the "done." and "outside this
  folder" lines now say `bd init` "did not run in this folder this time".
- "AGENTS.md and the Codex files are not staged" (millstone's follow-up): now "this step
  committed nothing and staged nothing; the list below shows how these files stand."

**Tests.** New: a task list here plus a new practice project (real bd; HOME gains bd's
file, about 5 s). Extended: files staged between two runs stay staged and are listed so.
The first-run test now pins the "done." line (bolter's advisory) and the git line (1979209).

**Red before green.** Reproduced: base script, 4 failed / 10 passed; 5eb7524's script, the
same 4 failed (the new test and the staged case among them).

**Mutations** (second worktree). `beads_before` always no: 4 red. Always yes: 2 red. First
"done." line reworded: red. Script staging files on a later run: red. Half the first-run
git line dropped: **stayed green**, so 1979209 pins it (red after).

**First run.** Base 836c7d3 and head run in the same path with real bd, with and without a
git identity: `--no-example` byte-identical; `--example` identical but for the hash of the
example's own commit. The second run read by eye in all four: every sentence true.

**Gate on 1979209, in shards.** Guard and lint green; 56+862+863+863 = 2644 of 2644, 540 s.
Runner-like: 2644 of 2644, 557 s. An earlier gate on 9a55645 was stopped by me when the
mutation showed the gap.

**Bolter.** No blocking finding. The four-test `beads_before` advisory is left: a refactor
would touch first-run text for no change in output. Auto-mill beads filed: none.

**Not fixed.** On a first run with `--example`, "outside this folder bd wrote only
~/.dolt/config_global.json" is loose: bd also writes the practice project's `.beads/`.
First-run text was not to change; a follow-up if anyone wants it.

**Not verified.** bash 3.2 itself (`bash -n` here and the static scan only); anything in Codex.

**Findings:** f-20261225-d69959a1.

**For the lander.** main was still 32155af at the push. Left behind in the session
scratchpad: `mut369` (changed, needs force) and `v369` (logs, drive script).

## Tailrace (2026-12-25)

**LANDED** (MERGED). PR 369 squash-merged as 58a217c279b6914470ba3db291768014cfdb73a1
from head 1979209561dd3d34631096198a52fcc12a5bf5f7, with the owner's leave as the
master reported it. This run did the steps after the merge only; it confirmed the
merge by REST and merged no pull request.

**Bead.** `✓ Closed water-mill-aen — scripts/init.sh --codex-setup: on a second run,
say bd wrote nothing new: Merged in PR #369`. No auto-export warning. The import
before it reported 1 stale row skipped and 3 updated from main's file;
`beads_merge` then changed water-mill-aen's line only.

**Branch.** origin/main merged into `claude/mill-batch-b` with no conflict; the
merged tree equalled main's.

**auto-mill:** none (`bd list -l auto-mill`: no issues).

**Left for the orchestrator.** Sluice's follow-up (the first-run "outside this
folder" sentence with `--example`) is not filed yet. The session docs pull request
and the findings pull request are still to do.

Crew commits: attempted 3 / accepted 3 / refused 0.

**What failed.** Nothing. Landing taught no new lesson.

**Findings:** f-20261225-9d9fd449, f-20261225-d69959a1 (in the session's findings
pull request, which only a person merges).

`review --lag` (from the findings worktree, exit 0) lists ten beads landed
2026-12-24 (1lb4, 8juj, c8jj, ddgz, etza, keke, lf9i, rsbl, uskq, z3l3) and not
water-mill-aen. That worktree does not hold this note, so the run does not by itself
show this bead was checked; its two findings were read in the findings file there.
