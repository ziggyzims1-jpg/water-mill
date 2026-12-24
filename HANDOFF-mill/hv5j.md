# Handoff — water-mill-hv5j

## Millstone (2026-12-24)

**Where things stand** — pull request 324 (https://github.com/ziggyzims1-jpg/water-mill/pull/324), branch claude/mill-fixes-u, head 526e1e6. Gate on that head: guard and lint green; suite in 4 shards, 2361 of 2361, normal (409 s) and runner-like (402 s); not run as one `make verify`. Not blocked.

**What was tried and did not work**
- A red test that asserts the exact new line is red for all seven orders on the base, so it shows nothing about which were wrong. `test_a_named_winner_is_the_one_githubs_merge_leaves_in_force` compares only the named id with the graph after the merge: red on exactly three.
- Doing GitHub's merge in the test repository itself: the committed `.gitattributes` applies `merge=union`. It is done in a clone with `merge=text` in `.git/info/attributes`.
- The first version of that helper had no git identity on the merge, and a failed merge looked like a conflict; the helper now asserts `CONFLICT` in the output.

**Lessons for the graph**
- `git merge-file` exit 1 to 127 counts conflicts; 255 is a failure to merge.
- A test of GitHub's merge must switch `merge=union` off through `.git/info/attributes`.
**Findings:** f-20261224-02621f1a, f-20261224-cec4c02c (in the session's findings pull request; uncommitted in $FW).
**Now partly untrue:** f-20261224-4d7c1800 ends "and findings-pr names the edge of the branch instead", false once pull request 324 merges; the rest holds. f-20261224-4740a51d stays true. Neither was changed.

**Seams** — `watermill findings-pr` via `cli.main` on a temporary repository (what the owner reads); `watermill recall --detail` via `cli.main` on a clone merged as GitHub merges (the named winner is what the graph does). Bug check: `pytest tests/test_findings_supersede.py -k named_winner`, red on 581740e on orders "after the cut, not merged in", "first edge", "second edge" (assert the branch's id == main's). Hypothesis that held: the order of the edges after the merge is only known from the merged text.

**Look here first** — `_merged` and `_moved_again` in `watermill/findingspr.py`. `test_two_merge_bases_name_no_winner` builds a criss-cross that the factory's squash-only main is unlikely to make.

**Open questions for the human** — none. Choices made by millstone: a named winner stays named and says which commit it holds for; a failed `merge-file` or two merge bases are "not known".

**Follow-ups worth a bead**
- The mill skill (canon) should say to fetch, merge main and print the description again after any later move of main, and before the owner merges.
- A supersede of an id that gains its first edge on main after the description is printed gets no mark and no warning.
- Two appended edges on one old id that main does not supersede still get the plain header sentence (noted by sluice on the previous bead).

crew commits: attempted 1 / accepted 1 / refused 0


## Bolter (2026-12-24)

Reviewed pull request 324 at 526e1e6 (its diff against `origin/main`: three files, none off limits). `verify` is green on that head.

**Sources** — read: `CODING_STANDARDS.md`, `CONTEXT.md` (the finding, recall and crew terms), the ADR list by title (0012 to 0014 bear on this area; the files were not opened), `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Blocking: none.**

**Advisory** (judgements; none should hold the pull request)
1. `watermill/findingspr.py:191-193`, advice that cannot work. Every "not known" line ends "merge main into this branch and print this description again". For a failed `merge-file` that changes nothing: in the PR's own `test_a_merge_file_that_fails_names_no_winner` (`tests/test_findings_supersede.py:425`) the branch already contains main, so there is nothing to merge and the same line prints again. With main moved, a probe on the same fixture had `git merge main` itself exit 1. Fix: let each `Merge.why` carry its own next step, and for the failure say to look at the file. `docs/KNOWLEDGE.md` gives the same advice and would change with it.
2. `watermill/findingspr.py:356-359` and `:382`, possible Duplicated Code. `_merged` repeats the "listed by `ls-tree`, then read, else empty" shape of `blob` in `from_git`, and bypasses `_git`: `check=True` raises `CalledProcessError`, which the command does not catch, where every other git failure here is a `FindingsPrError` and exit 3. Fix: one module-level reader returning bytes, raising `FindingsPrError`, used by both.
3. `tests/test_findings_supersede.py:392-402`, a test that can pass without asserting. `if named:` skips the check when no winner is named, and `first` and `merged_in` are unused. The next test pins the names, so nothing is uncovered. Fix: assert `(named is None) == (first is None)`.

None marked `[auto-mill candidate]`: 1 changes wording the owner reads, 2 and 3 are small enough to do here or leave.

**What failed** — the probe for item 1 stopped at `git merge main` (exit 1), so the description after a completed merge was not printed.
**Not verified** — the seven orders, the byte-for-byte comparison, the red run and the gate were not re-run; whether `merge-file` and GitHub's merge can differ beyond those orders was not examined.
**Findings:** none -- no blocking finding, and advisory points are not findings.
Run record: `/home/user/.mill-stage/water-mill/hv5j/agent-runs/bolter-water-mill-hv5j-a71f5cbdf01d.jsonl`.
crew commits: attempted 0 / accepted 0 / refused 0

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** Pull request 324, head 6d6298333c72fb24edb16c24b51a5894aa8fcfa2 (one fix commit on 526e1e6). Main (008c560) was already in the branch; no merge was needed.

**Scope** — three files, none off limits; `knowledge.fold` and the recording of a supersede are untouched; `findings-pr` refuses nothing new.

**Red before green** — reproduced on main in a second worktree: the seven-order test fails for the three orders named wrongly. As I tightened it, it fails for a fourth too (main's edge before the cut, unrelated lines after), where main's code names a finding though GitHub refuses the merge.

**The eighth order** — the finding of the last edge may itself be superseded: main supersedes f-old by f-else and f-else by f-two. 526e1e6 said "after this merge that is f-else"; `recall` returns f-two. The line now reads "f-else, itself superseded by f-two", and the first sentence is qualified when that happens to the entry's own finding. The brief asked about this chain; 43 of the first 2,800 random histories had it.

**Fixed (6d62983)**
- The chain, in `_moved_again`.
- Bolter 1: each "not known" line carries its own next step. A failed `merge-file` says to have the file looked at; `docs/KNOWLEDGE.md` says the same.
- Bolter 2: `_blob` is the one reader and raises `FindingsPrError`. The traceback could hardly be reached: `from_git` reads the same three files first. So there is no red test for it.
- Bolter 3: the test asserts silence exactly where the merge conflicts.
- "Print this description again" now says to fetch main first: without a fetch it prints the same line.
Bolter had no blocking finding.

**Verified**
- Gate on 6d62983, sharded: guard and lint green; normal 2364 of 2364 (418 s), runner-like 2364 of 2364 (424 s).
- Old against new code on 323 pull request heads, own base: 115 same, 208 refused the same, 0 differ. Against today's main: 4 differ (229, 131, 127, 126), all with an already-superseded entry. `$FW`: identical.
- 2,800 random histories each on 526e1e6 and 6d62983: no wrong winner, silent only on a conflict, no traceback. They include two edges on the branch, a re-recorded line, main taking the branch's own line, a squash merge and then more work, and a missing last newline.
- `merge-file` against `git merge` (git 2.43, attribute off): 2,800 more histories, same conflict or same text every time. Against GitHub's own result for 79 squash merges: same file each time, but only 3 had new lines on both sides.
- 11 mutations: 10 turned tests red. Swapping the two sides did not, and changes nothing: a clean merge is the same either way round.

**Not fixed**
- An entry not already superseded on main whose new finding is superseded on the same branch still gets the plain promise; the bead keeps that output byte for byte. It belongs with water-mill-keke.
- A stale `origin/main` cannot be seen; the line names the commit.

**Not verified** — GitHub merging these orders itself; a repository with more than one merge base beyond the one test.

**For the lander** — `HANDOFF-mill/gwuf.md` on main names f-20261224-4d7c1800, which is now f-20261224-94fe75bc on the findings branch (the clause about findings-pr removed). f-20261224-4740a51d is still true and was not touched.
**Findings:** f-20261224-94fe75bc, f-20261224-7a28b99e, f-20261224-fde5ae94, f-20261224-2ae11c57 (uncommitted in $FW).
**auto-mill:** none filed. Two follow-ups are in the report to the orchestrator.

crew commits: attempted 1 / accepted 1 / refused 0
Run record: `/home/user/.mill-stage/water-mill/hv5j/agent-runs/sluice-water-mill-hv5j-adf4b770bdfe.jsonl`.
CI on 6d62983: `verify` success (the only check run).

## Tailrace (2026-12-24)

**LANDED** Pull request 324 is squash merged: d82ee1ffd338b3f1fecbd9fcc39721606049a190 on main, from head 6d6298333c72fb24edb16c24b51a5894aa8fcfa2 (both confirmed by a read). The master session merged it and says it did so with the owner's leave; tailrace did not merge it. The first tailrace run did final checks only and left the landing pending (NEEDS_MANUAL: main asked for an approving review).

- `bd close`: `Closed water-mill-hv5j ... Merged in PR #324`. The import before it said `1 stale skipped`; block B then found this bead as the only changed line. No auto-export warning.
- `auto-mill: none` for this bead (`bd list -l auto-mill` shows only water-mill-etza and water-mill-tmtm, from other parents).
- No conflict in the merge of main into the session branch (main's `.beads/issues.jsonl` taken).
- f-20261224-4d7c1800, which the correction in `HANDOFF-mill/gwuf.md` names, was recorded again as f-20261224-94fe75bc without the clause this change makes untrue, before either reached main.
- The orchestrator filed water-mill-z3l3 (P2, starter, not auto-mill) and added a note to water-mill-keke.
- Not verified: GitHub itself has merged none of the orders.
- Findings are committed and pushed on `claude/mill-fixes-u-findings` at 0e7facd, for the session's findings pull request.
- `review --lag` (main's code at d82ee1f, a scratch tree off origin/main with this note and the findings file of 0e7facd): water-mill-hv5j is not listed; 16 other factory beads landed 2026-12-22 to 2026-12-24 are.

**Findings:** f-20261224-02621f1a, f-20261224-cec4c02c, f-20261224-7a28b99e, f-20261224-2ae11c57, f-20261224-fde5ae94, f-20261224-94fe75bc; none new from tailrace.

crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main, the bead close, this note with the run records)
