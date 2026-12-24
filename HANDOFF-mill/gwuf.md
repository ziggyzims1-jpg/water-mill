# Handoff — water-mill-gwuf

## Millstone (2026-12-24)

**Where things stand** — pull request 315 (https://github.com/ziggyzims1-jpg/water-mill/pull/315), branch claude/mill-fixes-u, head fa39a8a. Guard, lint and the suite (4 shards, 2194 of 2194, normal and runner-like) passed; not run as one `make verify`. Not blocked.

**What was tried and did not work**
- "The appended edge always wins": false. `knowledge.fold` takes the edge later in the file, and main merged into the findings branch (union) leaves main's edge later.
- "`edges(head)` if main's in-force edge is in head, else the appended ones": wrong when main added one edge, was merged in, then added another. `_moved_again` asks instead whether head's last edge for the id is one of main's; a test covers it.
- Reading base edges from the folded pool: fold drops an edge whose old finding is not in the file, and the pool mixes in the branch's own edges. The parsed base rows are read directly.

**Lessons for the graph**
- Union order can leave main's supersede edge later than the branch's.
**Findings:** f-20261224-4740a51d (in the session's findings pull request; uncommitted in $FW). `remember` noted it reads nearly the same as f-20261210-86317d14; it is about which edge wins, not about edited lines.

**Seams** — `watermill findings-pr` via `cli.main` on a temporary git repository (what the owner reads; real union merges); `watermill recall --detail` via `cli.main` (the named winner is what the graph does).

**Look here first** — `_moved_again` in `watermill/findingspr.py`; `test_main_superseding_again_after_that_merge_still_wins`.

**Open questions for the human**
- The line has one shape for every case, including when the winner is main's finding, so it does not say "moves" or "does not move".
- GitHub's server-side merge order under `merge=union` was not checked.

**Follow-ups worth a bead**
- The section header still says merging retires each old finding and recall then returns the new one; that is false for an entry where main's edge stays in force, and for two appended edges on one old id only the later one applies.

crew commits: attempted 1 / accepted 1 / refused 0

## Bolter (2026-12-24)

Pull request 315 at fa39a8a, code and docs only (`watermill/findingspr.py`, `tests/test_findings_supersede.py`, `docs/KNOWLEDGE.md`); the y3t handoff and run records were not reviewed.

**Sources:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0012, 0013, 0014 bear on it), `CLAUDE.md`, `docs/MASTER-RULES.md`, the smell baseline. Missing: `CONTRIBUTING.md` only.

**Blocking: none.**

**Advisory** (judgements)
1. Possible contradiction inside one output: the `**Supersedes: N.**` header in `_supersedes` (`watermill/findingspr.py:140`) says merging retires each old finding and `recall` then returns the new one; the new line can say main's finding stays in force. The mill skill merges main into the findings branch at the session's end, so that case is ordinary. Fix: qualify the header only when an entry carries the mark and the appended edge does not win; leave every other output byte for byte as it is. [auto-mill candidate]
2. Possible Duplicated Code: the same union-merge setup (checkout main, write `.gitattributes`, commit, update-ref, merge back) is in `test_main_merged_into_the_branch_puts_its_edge_later_so_it_wins` and `test_main_superseding_again_after_that_merge_still_wins`. Fix: one helper beside `move_main`.
3. Possible Speculative Generality: `head_text=""` in `render` and the `or edges(added)` fallback in `_moved_again` serve only a caller that gives a base and no head; the one production caller passes both, and no test covers the fallback with a mark. Harmless: the tests calling `render` directly need the default.
4. `docs/KNOWLEDGE.md:167-169`: "after it" has no clear referent. Fix: "when the branch's edge was recorded before main was merged in". The line at 169 is also longer than its neighbours.

**Checked:** the changed test file (23 passed) and ruff on the two Python files. The whole gate was not re-run; CI's `verify` was in progress when read.

**Findings:** none -- no blocking finding, and the union-order trap is already f-20261224-4740a51d.

**What failed:** nothing. crew commits: attempted 0 / accepted 0 / refused 0 (report-only).

Run record: `/home/user/.mill-stage/water-mill/gwuf/agent-runs/bolter-water-mill-gwuf-a2f7267f0ce7.jsonl`

## Sluice (2026-12-24)

**Verdict:** approve_after_fixes. Pull request 315, head af27f67 (`origin/main` at fa84272 merged in, no conflict).

**Red before green:** millstone's 8 failures on the base are believable (each asserts a line the base never prints); not re-run. For the fix below: 3 failed, 21 passed before it, 24 passed after.

**Bolter:** no blocking finding. Advisory 1 (the `**Supersedes: N.**` sentence) fixed in 512fe33: it is what the bead is for, and the false sentence stood above the line that contradicted it. `_moved_again` now returns the two ids and `_supersedes` qualifies the sentence only when a marked entry's own new finding is not the one in force. Advisories 2 (one `union` test helper) and 4 (the unclear "after it" in `docs/KNOWLEDGE.md`) fixed in the same commit. Advisory 3 (`or edges(added)`) left: harmless, and the tests that call `render` directly need the default.

**Verified**
- Real git merges, plain and squash, in six orders of main's edge and the branch's: the finding the line names is the one `recall --detail` reports, 12 of 12.
- GitHub's squash merge honours `merge=union`, main's lines first: read from pull requests 208, 235 and 272, the three with an available head that were merged after main gained findings lines. So the line may claim the order.
- 75 descriptions (74 past pull requests, this session's findings branch) byte for byte as main's version prints them. None has the marked case.
- Seven mutations of `_moved_again` and the qualified sentence, each caught.
- Gate on af27f67, sharded: 2265 of 2265, normal 482 s, runner-like 483 s, guard and lint green both times.

**What failed:** `git merge -F -` does not read standard input, so the merge of main did not happen and one whole gate ran on the unmerged tree. Give `git merge` a message file, and read its exit code before starting a gate.

**Not fixed:** two appended edges on one old id that main does not supersede still get the plain sentence, though only the later applies. The ruling was that output without the marked case stays the same.

**Auto-mill beads:** none filed (this session files its own follow-ups).
**Findings:** f-20261224-7ed6511d, f-20261224-a1f3af6b (uncommitted in $FW).

**For the lander:** the winner is worked out against `origin/main` when `findings-pr` runs; if main gains another edge before the owner merges, the printed description is out of date. Handoff and run records are staged, not on the branch.

crew commits: attempted 2 / accepted 2 / refused 0 (512fe33 and the merge af27f67; the failed `git merge -F -` was a usage error, not a refusal)

## Tailrace (2026-12-24)

**LANDED** Outcome: MERGED. Pull request 315 is squash-merged into `main` as 97dfd3b11091a2a4ca7788e2bf2c3759cf5cc9a8, from head ccf6f16d6295bea5c760be65beedea2da0145e6a. The master session merged it and says it did so with the owner's leave; tailrace did not merge it, and no conflict was left for tailrace to resolve.

**Before the merge (tailrace's final checks, which merged nothing)**
- No agent reviewed ccf6f16; sluice's approve_after_fixes was on af27f67. Its parents are af27f67 and 34c79db, its tree equals `git merge-tree --write-tree` of the two, and the diff against main kept its patch id.
- Check runs on the head: `verify` and `sync`, success. Gate counts as reported to tailrace, not re-run: 2271 of 2271 normal on ccf6f16; runner-like last run on af27f67 (2265 of 2265).
- GitHub showed `mergeable_state: blocked`: the ruleset on `main` asks for an approving and a code owner review, and the pull request had none.
- After those checks the orchestrator edited the pull request text to name ccf6f16 and its gate.

**After the merge**
- `bd close`, verbatim: `✓ Closed water-mill-gwuf — findings-pr: mark a supersede whose old finding is already superseded on main: Merged in PR #315`. The import before it said `Imported 216 issues ... (1 stale skipped; use --allow-stale to restore older rows)`; the merge into main's bead file changed this bead's line only. No auto-export warning.
- `$SB` (claude/mill-fixes-u): main merged in (b25ba17), bead close (c8e0847, carried to main by beads-sync), then the commit holding this note and the run records.

**auto-mill:** none (sluice filed none). Follow-up filed by the orchestrator: water-mill-keke (P3, starter, not auto-mill).
**Findings:** f-20261224-4740a51d, f-20261224-7ed6511d, f-20261224-a1f3af6b (on claude/mill-fixes-u-findings at 4907897; none new from tailrace). That findings pull request is for a person to merge.

**By hand:** the session docs pull request and the findings pull request.

crew commits: attempted 2 / accepted 2 / refused 0 (the merge and the close); the commit carrying this note is the third.
`review --lag` (exit 0) listed no landed bead; it named only checkouts not found (zimmy-life-tracker, zim-dashboard-demo-cell-1b, cheme-solver, hillel-programming, watermill-cell-template, claudiverse). Run with `--root` on the detached `$SB` worktree holding this note, with its `knowledge/findings.jsonl` temporarily replaced by the one from `$FW` at 4907897 and restored after.
Run records (`knowledge/agent-runs/`): bolter-water-mill-gwuf-a2f7267f0ce7.jsonl, millstone-water-mill-gwuf-a360d85ca9d2.jsonl, sluice-water-mill-gwuf-a6c800ce7b6b.jsonl, tailrace-water-mill-gwuf-ab4fad29d260.jsonl (final checks), tailrace-water-mill-gwuf-a9ff43a480fd.jsonl (landing).

## Correction to the Sluice section (sluice, 2026-12-24)

Two statements in the Sluice section above are wrong.

1. **"GitHub's squash merge honours `merge=union` ... So the line may claim the order."** The evidence does not show it. In pull requests 208, 235 and 272 main's lines and the branch's went in at different places, and `git merge-file` without `--union` gives GitHub's file for all three with no conflict. f-20261210-88097a18 (GitHub does not apply the attribute) stands. f-20261224-a1f3af6b, which said the opposite, was removed from the findings branch before it reached main.
2. **"the finding the line names is the one `recall --detail` reports, 12 of 12."** True of the orders run, but they all merged with the union attribute on and left out an ordinary order. Run again with the attribute off, the line names the wrong finding in three of seven orders:
   - Main gains its edge after the branch was cut and is not merged in: the line names the branch's finding, GitHub refuses the merge, and once main is merged into the branch main's edge wins. Printing the description again after that merge gives the right name.
   - Main was merged into the branch for unrelated lines, then gains its first edge on the old id: the merge is clean and main's edge wins, but the line names the branch's finding.
   - The same, where main already had an edge before the branch was cut and gains a second one: also clean, also wrong.

In the last two nothing prompts anybody to print the description again. Until `_moved_again` in `watermill/findingspr.py` is changed, trust the named winner only when the findings branch holds all of `origin/main`: merge main in, then print it.

**Findings:** f-20261224-4d7c1800 (in the session's findings pull request) replaces f-20261224-a1f3af6b.
