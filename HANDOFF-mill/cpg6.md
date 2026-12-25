# Handoff — water-mill-cpg6

## Millstone (2026-12-25)

**Where things stand.** PR 396 (https://github.com/ziggyzims1-jpg/water-mill/pull/396), branch claude/mill2-3, head cac0c6f, pushed once. Gate on that tree, in parts: guard and lint passed; 2764 tests in four parallel shards, 901 + 901 + 900 + 62 passed (tests/instance/test_init_script.py alone: 665 s; the run as a whole 666 s). `test_master_runbook.py` 60 passed with CI=true and 60 under the runner_path PATH. CI on the PR not yet read. Not blocked. Neither changed file ships. origin/main had moved (non-overlapping files) and was not merged in.
crew commits: attempted 2 / accepted 2 / refused 0 (one of the two by the earlier run below).

An earlier millstone run on this bead was cut off by a usage limit. It left one unpushed commit (aa4b8a4, a finished-looking change) in a worktree and a second worktree with mutated copies; no handoff, record, finding or PR. This run checked that commit, kept it, and added cac0c6f on top: a plainer id filter (stdin to stdout, no FOUND variable), the same ending on the stop messages, and cases for the filter removed and for a taken branch name. All red and mutation evidence in the PR body was run again here.

**What was tried and did not work.**
- A "line removed" case for the early message that asserted the bare id stayed green on a taken branch name: `scripts/beads_merge.py` had already printed the id in "changed ids". It asserts the block's sentence now.

**Lessons for the graph.** The two findings below.
**Findings:** f-20261225-c2993de1, f-20261225-ae9c71e7 (in the session's findings pull request)

**Seams.** The fenced block of docs/MASTER.md, "File or note a bead", run as written with `bash -c`, real bd 1.3.4 and git, local bare forge. Bug check: `test_a_bead_the_database_holds_and_main_lacks_is_not_filed_with_the_new_one[as written]` and `test_a_changed_bead_file_stops_the_block_before_it_creates_anything[as written-*]`, red on e9dab1f with "2 lines added and 0 removed" and "would be overwritten by checkout". Hypothesis that held: `bd export` holds every bead in the database and the block merged all of it.

**Look here first.** The block itself; then `unfiltered()` in tests/instance/test_master_runbook.py, which removes the filter by its first and last text, so a reworded filter breaks the helper rather than passing.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None found.

**Left behind.** Scratch worktrees under the session scratchpad: cpg6-red (mutation copies) and cpg6-base (red run), both with modified files, so plain `git worktree remove` refuses them.

## Bolter (2026-12-25)

**Sources.** CODING_STANDARDS.md, CONTEXT.md (first 90 lines), docs/adr/ 0003 and 0004 (the others by title only), CLAUDE.md, docs/MASTER-RULES.md "The rules" at cac0c6f. Missing: CONTRIBUTING.md. ke1.md and the four ke1 run records not reviewed, as briefed.

**Blocking: none.**

**Advisory** (judgements)
1. docs/MASTER.md:130, older than this PR: `[ "$ADDED" != 1 ] || [ "$REMOVED" != 0 ]` compares text, and a `wc -l` that pads its number (macOS's does, from general knowledge, not run there) never equals "1". With a stand-in padding `wc` in a scratch world the as-written block stopped: "bead:        1 lines added and        0 removed, not one and none", with the bead left in the database. So there no run would file a bead. The new guard at line 122 uses `-ne` and passes the same shim. Fix: `-ne 1` and `-ne 0` at line 130, and a planted case with a padding `wc` first on PATH. [auto-mill candidate]
2. docs/MASTER.md:97-100: the page says a stop leaves the bead in the database and that a new run files only the new one; it does not say what becomes of the one left. Fix: one sentence saying it stays local and unfiled, and what to do with it.
3. Possible Duplicated Code, tests/instance/test_master_runbook.py, test_the_line_count_stop_names_the_bead_left_in_the_database: builds the same example-2 clash as the older line-count test. A shared helper would mean editing that older test, which the brief holds unedited; leave it unless that is lifted.

**Checked.** Prose against block, sentence by sentence: no claim found beyond what the block does. No discard command in the block or its messages. Each new guard has a planted case and a removed or weakened form. No existing test line changed. ruff clean on the test file. Test file with CI=true: 56 passed, 4 failed; all four failures are "No such file" for .venv/bin/python, which my scratch worktree lacks, in the findings-pr tests, not the bead block.
**Not checked.** Millstone's mutation table and red-on-base run (read, not repeated); macOS itself; the full gate. CI's verify was in progress when last read.

**What failed.** Nothing beyond the four environment failures above.
**Findings:** none -- no blocking finding.
**Run record:** /home/user/.mill-stage/water-mill/cpg6/agent-runs/bolter-water-mill-cpg6-a9d55bb9d2b0.jsonl
**Left behind.** Scratch files only, /tmp/claude-0/s/133323213036/scratchpad/b396 and /tmp/claude-0/s/133323213036/scratchpad/tp396.

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Head e94b973, pushed once. The block does what the bead asks: it files only its own bead, checks the bead file before `bd create`, and its later stops name the bead left. scripts/beads_merge.py, tailrace.md and the rest of the page are untouched; no fenced path; no discard command in the block or named by it. Main's newer commits touch neither changed file, so main was not merged in.
crew commits: attempted 1 / accepted 1 / refused 0.

**Red before green, reproduced.** The new test file on e9dab1f in a second worktree: 15 failed, 45 passed, with "2 lines added and 0 removed" and "would be overwritten by checkout".

**Bolter's findings** (none blocking).
1. Fixed in e94b973: the line-count guard in docs/MASTER.md compares with `-ne`; new test `test_a_wc_that_pads_its_number_does_not_stop_the_block` (two cases).
2. Fixed in e94b973: one sentence says the bead left behind stays local and unfiled, and that a bead close from that database stops at tailrace's second block. Run by hand: block B stopped with "changed ids: example-1 example-a8s".
3. Left: the older test stays unedited.

**What I verified.** Both planted cases by hand in scratch projects (local bare forge added after `bd init`): after a run stopped by a taken branch name, the next run filed only its own bead, 1 added and 0 removed; with a changed bead file, unstaged and staged, exit 1 and the database held the same three beads. Mutations of the final page: counts as text 2 red; line-count guard off 2; changed-file guard off 4; that guard moved after `bd create` 2; whole export merged 2. Pull request 370's tests pass unedited.
Gate on e94b973, in parts: guard, lint, 2766 tests in four parallel shards, 902 + 901 + 901 + 62 passed (longest 574 s); the changed file 62 passed under tests/runner_path.py. CI's verify on e94b973: completed, success.

**What failed.** My first form of the guard fix (`if ! [ ... -eq 1 ]`) broke the older `test_a_line_main_already_holds_...`, which cuts the guard by the text `if [ "$ADDED"`; a reworded guard must keep that opening. Caught before the commit.

**Not verified.** macOS itself (the padded `wc` is a stand-in); a `bd create` that makes the bead and fails before printing its id; the `cp` after the switch failing.

**Auto-mill beads filed:** none. **Follow-ups:** none.
**Findings:** f-20261225-8ea838d0. Millstone's two are right and stay: f-20261225-c2993de1 is about filing a new bead, f-20261210-dd9d9696 about closing one.
**For the lander.** The branch carries the previous bead's handoff and run records on purpose. ke1.md is not mine to touch.
**Left behind.** Scratch worktree wt-rv396-mut (modified files) under the session scratchpad; wt-rv396 is removed.

## Tailrace (2026-12-25)

**LANDED** (MERGED). The master session merged PR 396, with the owner's leave; this agent did not. Squash commit 0e46a65c50443bf659645f1e86eabfe4ce4bc6b3 from head e94b973be1bf9b045f94bf3fc29b7e68a8cb0347, the head sluice approved (confirmed with one REST read). A final-checks tailrace run was made before the merge; this run came after it and did the post-merge steps only.

**Bead.** Block A: "Closed water-mill-cpg6 ... Merged in PR #396". Its import also printed "1 stale skipped". No auto-export warning. Block B: changed ids water-mill-cpg6 only, 1 line added and 1 removed.
**Branch.** origin/main merged into claude/mill2-3 with no conflict, before anything was written. The bead close and these docs are two commits after it, one push, no pull request.
**auto-mill:** none.
**Left to do by hand.** The orchestrator files one follow-up bead: a bead left behind by a stopped filing run blocks the bead close from the same database. The session docs pull request and the findings pull request are still to come.
**Left behind.** The crew's earlier scratch worktrees under the session scratchpad are untouched.
crew commits: attempted 3 / accepted 3 / refused 0 (the merge commit counted).
**Findings:** f-20261225-c2993de1, f-20261225-ae9c71e7, f-20261225-8ea838d0 (committed on claude/mill2-3-findings, waiting on the findings pull request). Landing taught nothing further.
**review --lag.** Run from this worktree, which holds the note: "water-mill-cpg6 [water-mill] landed 2026-12-25" is listed under "The mill landed these and the graph has not heard of them". Expected: the three findings are not on this branch until a person merges the findings pull request. Run from the findings worktree, cpg6 is not listed only because that tree has no cpg6 note, so it verifies nothing. Three lines in that worktree's findings file name water-mill-cpg6.
