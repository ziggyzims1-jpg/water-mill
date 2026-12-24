# Handoff — water-mill-keke

## Millstone (2026-12-24)

**Where things stand** — pull request 328 (https://github.com/ziggyzims1-jpg/water-mill/pull/328), branch claude/mill-followups-a, head be4e30c. `make verify` passed on it (2417 tests, 796 s); the two findings-pr test files pass under the runner PATH with `CI=true` (76, 6 s). Not blocked. Main moved only by findings commits and was not merged in.

**What was tried and did not work**
- Computing the chain from the branch's own lines when the merge is not known: not done. One merge answers for every entry, so an entry that needs one says "not known" as the on-main entries do, even where only the branch's own edges are involved.
- The comparison script over pull request heads failed at first: some pull request heads share no history with main (`git merge-base` exits 1); they are skipped.

**Lessons for the graph**
- `recall --detail` names only the direct successor; follow it to learn what is in force.
- The "another edge" line names the main commit too, so the older lesson saying only the on-main line does was proposed as superseded.
**Findings:** f-20261224-115f5a5b, f-20261224-b398d53e (supersedes f-20261224-8e904de7); uncommitted in $FW, for the session's findings pull request.

**Seams** — `watermill findings-pr` via `cli.main` on a temporary repository (what the owner reads); `watermill recall --detail` via `cli.main` on a clone merged as GitHub merges, followed to the end of the chain (what the graph does).

**Look here first** — `_moved` and `_in_force` in `watermill/findingspr.py`: `_moved` decides whether an entry needs a line at all (and so whether a merge is worked out). `test_the_finding_named_is_where_recalls_chain_ends`.

**Open questions for the human** — none. Choices made by millstone: main superseding an entry's new finding gets the same line; the line starts "another edge" so the first sentence can quote it.

**Follow-ups worth a bead**
- Nothing new beyond those hv5j named (the mill skill's print-again step; a first edge on main after the description is printed). The second of those now also covers an entry with no line.

crew commits: attempted 2 / accepted 2 / refused 0

## Bolter (2026-12-24)

Reviewed pull request 328 at be4e30c against main (three-dot diff); the bead's files only (`watermill/findingspr.py`, `tests/test_findings_supersede.py`, `docs/KNOWLEDGE.md`).

**Sources** — used: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0004, 0009, 0012, 0014 bear on this), `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Blocking: none.**

**Advisory** (judgements)
1. Possible Primitive Obsession, `watermill/findingspr.py:145-155` (`_in_force`) and `:188`, `:205`. The chain is returned as one joined string and compared whole with the entry's new finding, so an entry whose new finding IS the end of the chain still counts as different. Reproduced through `cli.main`: edges f-old to f-else, f-old to f-two, f-two to f-else. The f-old to f-else entry says "superseded by f-two, itself superseded by f-else", and the first sentence says a line like it means "a different finding is in force"; following `recall --detail` ends at f-else. The line's own chain is true; the first sentence, and the module docstring (`:40-42`, "`recall` will not return its new finding"), are not true of that entry. `test_the_first_sentence_names_both_kinds_of_line` pins the line on such an entry (`both` for f-else). Fix: have `_in_force` return the list, compare its last item where main does not supersede the old id, join only in `_moved_line`, and change that test's expectation. Leave the comparison for entries main already supersedes alone: their output is to stay byte for byte. Whether the bead wants it is sluice's call.
2. `docs/KNOWLEDGE.md:188-193`, wrapping only: "description again. Where main" is followed by a short line, and "known where the merge is not. A" ends another. Fix: rewrap the paragraph.

Noted, no change asked: a hand-written edge that supersedes a finding by itself gets the "another edge may change this" line where the merge conflicts, although there is no other edge (`:181` finds the edge itself). `watermill` refuses to write such an edge.

**Checked** — the two findings-pr test files (76 passed, in 6 s) and ruff on the two Python files, on be4e30c. Main's file for this feature had no `docs/STATUS.md` change in the two pull requests before it; none is asked for here.

**Not verified** — the full gate, the runner-like run, red on the base, the mutations, the old-against-new comparison, the random histories: millstone's word. CI was not looked at.

**What failed** — nothing.

**Findings:** none -- no blocking finding, and a smell is not a finding.

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** Head 39158aa. The change does what the bead and its note ask; one overstatement was fixed.

**Red before green** — reproduced on 0049eff in a second worktree with only the test file copied in: 15 failed, 41 passed with the final tests (`assert {} == {'f-else': ...}`). Four tests are red on be4e30c, the head before the fixes.

**Bolter's findings** — no blocking one. Both advisories fixed in 9a6d3ed.
- 1: agreed. `recall` does return that entry's new finding, so its promise is true, and the bead says to print nothing new otherwise. `_in_force` returns a list, `_moved` compares its end, `_moved_line` joins it. Comparing the last item alone is not enough: in a circle the last item is where the walk is cut off, and `recall` returns none of them, so `_moved` also asks that nothing supersedes it. Entries main already supersedes are compared as before.
- 2: paragraph rewrapped, and it says when a line appears.
- Its note on an edge that supersedes a finding by itself: that edge no longer counts as "another edge" for its own entry.

**Verified** — `make verify` on 39158aa: exit 0, 2420 passed, 807 s. The two findings-pr test files under the runner PATH with `CI=true`: 79 passed, 6 s. 20,000 random in-memory histories against `knowledge.fold`: a line exactly where the graph does not end at the entry's own finding, the end named rightly, on-main lines the same as on the base, no violation. The nine main commits in this shallow clone that changed the findings file print the same as on the base (one has a supersede).

**What failed** — two of 11 mutations stayed green at first: without the circle check, and without the first sentence's qualification where a new finding supersedes itself. 39158aa pins both; all 11 are red now. A first gate run was stopped for that change, and is not counted.

**Not fixed** — nothing. An entry main already supersedes whose own finding ends the chain through another one still qualifies the first sentence; that output was to stay as it is.

**Findings:** f-20261224-a3a212fd. The two lines by millstone that said this before (f-20261224-8e904de7, f-20261224-b398d53e) and the supersede between them were removed from $FW, since none was on main; millstone's section above names them still. No finding for the mutation gaps: the tests hold them.

**Auto-mill beads** — none.

**For the lander** — nothing likely to conflict; main moved only by findings commits.

crew commits: attempted 2 / accepted 2 / refused 0

## Tailrace (2026-12-24)

**LANDED** — MERGED. Pull request 328 is squash merged as ad9b58b6c2156aa6bde2a88c2fbda280b59bd7b4, from head 39158aa17baecd17b672cf445b6f2b571da83a57. The master session merged it and says it did so with the owner's leave; an earlier tailrace run did final checks only. This run confirmed the merge by a read (REST pull request, and the commit is an ancestor of origin/main) and merged no pull request.

**Bead** — `bd close` said: `✓ Closed water-mill-keke — findings-pr: say when a later supersede on the same branch overrides an earlier one: Merged in PR #328`. Before it, `bd import` of main's file said `Imported 222 issues ... (1 stale skipped; use --allow-stale to restore older rows)`; no auto-export warning. Only the keke line changes in `.beads/issues.jsonl`.

**Conflicts** — none; origin/main merged into the session branch cleanly (29eba97), bringing the findings commits.

**Comparison by the orchestrator (its word, not rerun here)** — output of 0049eff and 39158aa in a full clone, 453 cases (pull request heads that touch the findings file and share history with main, against their merge base and against main, and main commits that changed the file): 0 differ, 24 with a supersede, 62 refused alike. 94 old heads share no history with main and were skipped.

**Auto-mill** — none filed for this bead.

**Old ids** — f-20261224-a3a212fd also replaces z3l3's f-20261224-8e904de7, removed before it reached main; `HANDOFF-mill/z3l3.md` still names the old id.

**Findings:** f-20261224-115f5a5b, f-20261224-a3a212fd (committed on claude/mill-followups-a-findings, not pushed until the session's end), f-20261224-d6b287c4 (from this landing, uncommitted in $FW for the orchestrator). None is on main, so `review --lag` reading main's graph lists this bead until the session's findings pull request is merged.

**review --lag** — with `--root` on the worktree holding this note it says `- water-mill-keke [water-mill] landed 2026-12-24` (z3l3 is listed too); with $FW's default root keke is not listed only because this note is not in that checkout, which shows nothing.

**By hand** — the orchestrator commits f-20261224-d6b287c4 in $FW, opens the session's findings pull request and the session docs pull request.

crew commits: attempted 1 / accepted 1 / refused 0 when this was written (the merge above); the bead-close and docs commits follow it.
