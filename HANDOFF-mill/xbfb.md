# Handoff — water-mill-xbfb

## Millstone (2026-12-25)

**Where things stand** — pull request 388 (https://github.com/ziggyzims1-jpg/water-mill/pull/388), branch claude/mill2-3, head 4578cb5 on main 13b936c. `make verify` 2716 passed (805 s); as on the runner (`tests/runner_path.py`) 2716 passed (801 s); the two ran at once. CI not waited for. Not blocked.

**What was tried and did not work**
- The bead and brief point at the supersede tests and the findings-pr tests. Two byte-for-byte expectations in `tests/test_findings_neighbours.py` also had to change.
- The line could not go first: many tests and the header sentence expect the count first, so it follows the first paragraph.

**Lessons for the graph** — the first point above, and what the description now names.
**Findings:** f-20261225-bbbc25be (proposes to supersede f-20261224-a3a212fd), f-20261225-163ebfc8 (in the session's findings pull request; uncommitted in $FW).

**Seams** — `watermill findings-pr` through `cli.main` on a temporary repository (the real base commit); `findingspr.render`, pure (no repository, no line). Red on the base: 5 failed, 105 passed.

**Look here first** — `from_git` in `watermill/findingspr.py`: `against` is now worked out once there and passed to both `_merged` and `render`. It is the base's tip, not the merge base.

**Open questions for the human** — none. Millstone's choices: the line's wording and place; `render` without a repository writes no line; `--base` names the ref given.

**Follow-ups worth a bead** — none. A findings pull request printed before this merges has no such line, so its merger still needs the report's commit.

**Worktrees left** — in the scratchpad: wt-xbfb and base-xbfb (each with a `.venv` link; base-xbfb also holds the three copied test files).

crew commits: attempted 1 / accepted 1 / refused 0

## Bolter (2026-12-25)

Pull request 388 at 4578cb5, read against main f5551df (the branch was cut at 13b936c).

**Sources** — `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (list only; no ADR decision is touched by name), `CLAUDE.md`, `docs/MASTER-RULES.md` "The rules". Missing: `CONTRIBUTING.md`.

**Blocking: none.**

**Advisory** (judgements; none is an auto-mill candidate)
1. Transition gap, `canon/common/.claude/skills/mill/SKILL.md:135` ("Who merges"): it says a line near the top names the commit, with no word for a description that has none. Nine findings pull requests were open at review time (360, 361, 362, 365, 367, 375, 378, 382, 386), all opened before this change is on main. Fix: add "a description without that line is older than the line: ask for it to be printed again (above)", then render the two copies.
2. Same sentence: "so `git ... fetch origin main`, then `git ... log ...`" lost its verb. Fix: "so run `git ...`".
3. Possible Mysterious Name, `tests/test_findings_supersede.py:216`, `test_a_branch_with_no_supersede_reads_as_it_did`: it no longer reads as it did. Fix: `test_a_branch_with_no_supersede_has_no_supersede_section`.
4. `docs/KNOWLEDGE.md`, "Worth reading together" and the supersede paragraph: not false, but this page describes the description in detail and names the commit only for a supersede line. "After its count" now has the new line between. Fix: one sentence there saying every description names the base and its commit.
5. Possible Data Clump, `render(..., merge, against)` in `watermill/findingspr.py`: the same text reaches `render` twice (`against` and `merge().against`). `from_git` passes one value to both, so they agree today. Leave unless a second caller appears.

**Checked** — the four findings test files (121 passed) and ruff on the changed Python; both rendered skill copies equal canon but for the header; no bead or finding id added; no off-limits file changed; commit subject and trailers. No sentence in `docs/KNOWLEDGE.md`, `docs/MASTER.md`, `docs/AI.md`, `docs/STATUS.md`, `CONTEXT.md`, the crew files or `starter/files/` became false.
**Not checked** — the full gate, red on the base, the runner-like run, whether the change meets the bead (sluice's).

**What failed** — `watermill validate` from the scratch worktree refuses the projects that are not beside it; the skill copies were compared with diff instead.

**Findings:** none -- no blocking finding.
**Run record** — `/home/user/.mill-stage/water-mill/xbfb/agent-runs/bolter-water-mill-xbfb-ae2b6778ebab.jsonl` (sluice commits it). Worktree wt-bolt-388 removed; none left.

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Pull request 388, head 9b62b04 (was 4578cb5). The bead is met: every description names the base and its commit after the first paragraph, and nothing else in it changes.

**Red before green** — repeated on main at f5551df with the three changed test files as millstone left them: 5 failed, 105 passed, the five it named.

**Verified**
- Old and new code on the three real findings branches (one with 3 supersedes): the only difference in each is the new line and its blank line.
- Mutations of `watermill/findingspr.py` in a second worktree: merge base for the base, head for the base, full sha, a fixed `origin/main`, not passed to `render`, written with no repository, put after "Worth reading together": all red. **Two stayed green: the line written only when there is no supersede, and the line put after the supersede section.** Red after the fix below.
- `make verify` on the final tree: 2716 passed, exit 0, 839 s. It builds a starter and tests it (`tests/instance`), so the shipped code is covered there.

**Fixed, one push**
- 7805d8e: bolter's advisories 1 to 4. The skill's "Who merges" (canon and both copies) says to ask for a description without the line to be printed again, and has its verb; `docs/KNOWLEDGE.md` has one sentence on the line; the misnamed test is now `test_a_branch_with_no_supersede_has_no_supersede_section`.
- 9b62b04: `test_findings_pr_shows_the_proposal_with_both_texts_and_the_reason` holds the line and its place, closing the gap above.

**Not fixed** — bolter's advisory 5 (`against` reaches `render` twice): one caller, one value; left.
**Bolter's blocking findings** — none. **Auto-mill beads** — none.

**What failed** — a first gate run was stopped when the mutations showed the gap; its tree was not the final one.

**Millstone's findings** — both true and kept, and the proposed supersede of f-20261224-a3a212fd is right once this is on main.
**Findings:** f-20261225-43d9291c (uncommitted in $FW).

**For the lander** — main moved (f5551df, then bd05b1c) but touched none of this pull request's files, so it was not merged in. Not verified: the skill steps against a real open findings pull request.

**Worktrees left** — in the scratchpad: wt-rv388, wt-rv388-base (holds three copied test files), wt-rv388-mut (holds one). Each has a `.venv` link.

crew commits: attempted 2 / accepted 2 / refused 0

## Tailrace (2026-12-25)

**LANDED** — MERGED. Pull request 388 was squash-merged as 1e34417e9d6ef6a2c072c0f9aed1138895966b9d from head 9b62b04ad09cb9ad22d38d6620c171945ed0858d, the head sluice approved. The master session merged it, with the owner's leave, not tailrace. Tailrace made a final-checks run before the merge and this run after it; this run confirmed the merge with one REST read.

**auto-mill: none** (`bd list -l auto-mill`: no issues found).

**Conflicts** — none. origin/main (at the squash commit) merged into claude/mill2-3 cleanly before anything was written; .beads/issues.jsonl came through the merge without a hand step.

**Bead close** — `✓ Closed water-mill-xbfb — findings-pr: name the main commit in every description: Merged in PR #388`. No auto-export warning. The import before it said `1 stale skipped` and closed water-mill-19nj and water-mill-w87m in the container database, as main already had them. Block B changed one line, water-mill-xbfb only.

**To do by hand** — nothing for this bead. The session still owes its docs pull request; the findings pull request is for a person to merge. The bead close is carried to main by beads-sync and is not on main yet.

**Findings:** f-20261225-bbbc25be, f-20261225-163ebfc8, f-20261225-43d9291c (committed and pushed on claude/mill2-3-findings, waiting for a person to merge the findings pull request). Landing taught nothing further.

**review --lag** — run after this section was written. From $FW (its handoffs do not hold this note) water-mill-xbfb is not listed, along with 19 earlier beads that are. From this worktree it prints "The mill landed these and the graph has not heard of them." and among its lines "water-mill-xbfb [water-mill] landed 2026-12-25". That is expected: the three findings above name water-mill-xbfb and are on the open findings branch, not in this checkout's graph, until a person merges it. Exit 0 both times.

**Run record** — made with --pr 388 before the closing commits, in knowledge/agent-runs/.

**Worktrees left** — besides those named above, wt-land-388 in the scratchpad.

crew commits: attempted 2 / accepted 1 so far / refused 0 (the bead close was accepted; the second is the commit that holds this note).
