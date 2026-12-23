# Handoff — water-mill-ckr

## Millstone (2026-12-23)

**Where things stand.** PR #293 (https://github.com/ziggyzims1-jpg/water-mill/pull/293), branch claude/mill-fixes-q, head 2b1f036. Checks of `make verify` in 4 shards: guard ok, ruff clean, 5 + 46 + 1012 + 818 = 1881 passed (`--collect-only` says 1881), walls 371 s normal and 355 s runner-like, both green. Not blocked. `make verify` itself was not run as one command; CI does. origin/main gained nothing this branch lacks at push time.

**The rule** (`watermill/landed.py`, `findings_waived`; also in the PR body and docs/KNOWLEDGE.md item 7). Last `Tailrace` heading decides: needs a Findings line and every one must be the waiver. No Tailrace: the last Findings line, unless under Millstone, Bolter or Sluice. NEEDS_MANUAL in the line, fenced blocks, mid-sentence mentions and an unclosed fence never waive. The waiver form is unchanged (bold `**Findings:** none -- why`, reason on that line).

**What was tried and did not work.** My first gate script used a relative log folder after `cd`, ran the full suite four times inside the worktree and failed on its own artefacts; rerun with fixed paths was green. Reading only the last line of the Tailrace section was rejected: `every line` lists more.

**Changed test.** `tests/test_review.py::test_a_none_marker_with_a_reason_covers_it_and_without_does_not` wrote the waiver under Millstone; it now writes it under Tailrace.

**Seams.** `landed.findings_waived` (the rule), `review.uncovered` (what `--lag` lists), `crewlog.parse_record` (the recorded flag; `findings_count` unchanged). Failing check for the bug: `pytest tests/test_waiver.py::test_a_reviewers_none_does_not_hide_a_bead_the_lander_left_to_be_done`, red on base with `[] == ['demo-1']`. Red on base overall: 24 failed, 40 passed (`test_waiver.py` and `test_review.py`). Hypothesis that proved true: the note-wide `_NONE.search`.

**`review --lag`, real handoffs** (scratch `--root`, project `water-mill` = copy of HANDOFF-mill/ and .beads/issues.jsonl, main's findings; `--lag-since 2000-01-01` gives the same diff).

Before: r3j-6 (unknown date), 6zn-second-half, c3d8, tgj.
After: r3j-6, 6zn-second-half, 271, nkq, t30, zs3, c3d8, tgj. Nothing leaves.

For 271, nkq, t30 and zs3 alike: the waiver was the Bolter section's `none -- no blocking finding` line; the Tailrace section (2026-12-22) lists finding ids, which sit in open findings PR #283 (271: bd6732f9, 15516bba, 027ae7e2; nkq: 8e833191, eab8fb16; t30: 67481edc, 1710f9c2, f478386c; zs3: 463a1326, ca04730f, 4c1fb64f). With that branch's findings file, old and new listings are identical. So they lag for a real reason (unmerged findings), none for a missing Tailrace Findings line, and the owner has only to merge #283.

28 of 90 landed notes are no longer waived; the other 24 are cited by a finding, so are not listed. Among them: fwm-9 and r3j-10 have no Findings line in the last Tailrace section; bvs, i9s and several r3j notes end in a plain `Findings:` line.

**Fixtures** (claudiverse is not checked out here; these are stand-ins): bolter none + tailrace NEEDS_MANUAL and a title-marked bolter-only note enter; a true Tailrace waiver does not. Old code listed none of the three.

**Lessons for the graph.** Only the bold waiver form counts.
**Findings:** f-20261223-5c28d596 (in the session's findings pull request)

**Look here first.** `findings_waived` and `_FINDINGS_LINE` in `watermill/landed.py`.

**Open questions for the human.** None needed to land. Judgement taken, change if wrong: a `## Tailrace ... follow-up` section with no Findings line un-waives an earlier Tailrace waiver.

**Follow-ups worth a bead.** None found. Edge left alone: in a note with no Tailrace section, a `## Lessons for the graph` heading written inside a crew section counts as outside it.

crew commits: attempted 1 / accepted 1 / refused 0

## Bolter (2026-12-23)

Reviewed PR #293 at 2b1f036 against the merge-base with main; the tgj handoff and its four run records left out. Report-only: nothing pushed.

**Sources used:** `CODING_STANDARDS.md`, `CLAUDE.md`, `docs/MASTER-RULES.md`, `CONTEXT.md`, `docs/adr/` (0009, 0014 and 0018 read in full, the rest by title), the smell baseline. **Missing:** `CONTRIBUTING.md`.

**Blocking (1)**

1. `tests/test_review.py:350`, `test_a_none_marker_with_nothing_after_the_dash_does_not_cover`, no longer tests what it names. Rule: `docs/MASTER-RULES.md`, rule 4, "never skip or weaken a test". Its two lines (`none --` and `none`, each followed by a bullet) go in through `_landed(..., extra)`, which writes them under `## Millstone`. After this change such a line never waives, whatever it says, and the note's Tailrace section has no Findings line, so the beads are listed for another reason. Shown by breaking the rule in a scratch copy: with the "something must follow the dash" part of `_NONE` (`landed.py:61`) removed, the four related test files (review, waiver, landed, crewlog) all pass, 159; the same break on main's `landed.py` and `test_review.py` fails exactly this test. So nothing now holds that `**Findings:** none --` with no reason is not a waiver. The sibling test at line 291 was moved under Tailrace for this very reason; this one was missed. Conforming: write both lines after the Tailrace heading, as the sibling does (one small helper would serve both), and see it fail with that part of `_NONE` removed.

**Advisory (judgements, none blocks)**

- Possible Shotgun Surgery, left half done: `watermill/review.py:394` (`render_lag`) still tells the reader "or, in the handoff: `**Findings:** none -- <why>`", and the `uncovered` docstring (line 109) says "its handoff says". A person who puts the line under Millstone, or beside a NEEDS_MANUAL line, now sees the bead stay listed. Fix: "in the handoff's last Tailrace section, in place of any other Findings line", in both. `[auto-mill candidate]`, though small enough to fix here.
- `tests/test_waiver.py`, `fence.rstrip("markdown")` strips a set of characters, not a suffix; it works for these three values. Fix: `removesuffix("markdown")`.

**Checked and clean:** no off-limits file changed; the title-marker patterns and `landing_date` are untouched; `docs/KNOWLEDGE.md` item 7 agrees with the code; crew trailers are in order. I did not run the suite or read CI.

**What failed:** nothing in the review itself.

**Findings:** f-20261223-2fce35f1 (in the session's findings pull request)

Run record: `agent-runs/bolter-water-mill-ckr-acee867b0854.jsonl` in the stage folder (path only; the line is not quoted because it names a model).

crew commits: attempted 0 / accepted 0 / refused 0

## Sluice (2026-12-23)

**Verdict: approve_after_fixes.** The code does what the bead asked; I closed one way a reviewer's line could still hide a bead and made the tests hold every clause of the rule that matters. One commit, b7ef851, pushed once.

**Scope and fence:** clean. No off-limits file changed; `knowledge/findings.jsonl` untouched; title-marker patterns untouched. tgj's note and four run records ride the PR on purpose.

**Red before green:** reproduced. `test_waiver.py` and `test_review.py` against main's `landed.py` and `review.py`: 36 failed, 42 passed, the bead's own case among them.

**Bolter's findings**
- Blocking 1: fixed in b7ef851. `tests/test_review.py` has a helper, `_landed_saying`, that writes the lander's line under Tailrace; both sibling tests use it. With "something must follow the dash" removed from `_NONE`, the test now fails.
- Advisory, hint and docstring: fixed. `render_lag` and `uncovered` say the only Findings line of the last Tailrace section.
- Advisory, `rstrip`: fixed, `removesuffix`.

**Judgements**
- Headings that name a reviewer without starting with the role: `## Re-review (sluice)` waived the bead. No real note uses such a heading, but one word settles it: `_NOT_LANDER` is searched in the whole heading. Cost: a lander's own heading like `## Orchestrator (date), after sluice` (a real one) cannot waive in a note with no Tailrace section; the bead is listed, which is the safe side.
- Millstone's open judgement (a later Tailrace follow-up with no Findings line cancels an earlier waiver): kept. It lists, the hint now says how to clear it, and none of the real notes with that shape had a waiver to lose.

**Mutations:** 37 one-clause breaks of the rule against the waiver, review, landed and crewlog tests. At first 14 survived; besides the bolter's, one more test was green for the wrong reason: `test_a_tailrace_heading_needs_no_date` passed even when the heading was not recognised as the lander's, because the fallback gave the same answer. Now pinned. Four survive and are harmless: `_NONE` crossing lines (it is given one line at a time), `None` in capitals, a level-1 heading, `Tailrace` without a word boundary.

**`review --lag`, before (main) and after (b7ef851)**, scratch `--root`, copies of the real notes plus seven claudiverse-shaped fixtures. Default flags and `--lag-since 2000-01-01` print the same. Before: r3j-6 (unknown date), 6zn-second-half, c3d8, tgj. All four stay; nothing leaves. Enter:

```
+ water-mill-271, nkq, t30, zs3                 landed 2026-12-22
+ claudiverse-bolter-only, rereview-sluice      unknown date (fixtures)
+ claudiverse-bolter-none-tail-manual           2026-11-13 (fixture, the bead's case)
+ claudiverse-followup-no-line, tail-no-line    2026-11-13 (fixtures)
```

- 271, nkq, t30, zs3: only the Bolter section's `none` line waived them; their findings are in open PR #283. With that branch's findings file, the real notes list the same four beads under old and new code.
- Fixtures: a reviewer's line only (two), the lander's NEEDS_MANUAL, a follow-up with no line, a Tailrace with no line. Not listed, rightly: a true Tailrace waiver, and a waiver under `## Landed`.
- 28 of 90 landed notes are no longer waived, as millstone said.

**Gate:** the checks of `make verify`, in 4 shards, on b7ef851: guard ok, ruff clean, 5 + 46 + 885 + 959 = 1895, the collected count. Normal 373 s, runner-like 357 s, both green, no skips in the runner-like run.

**Found and not fixed** (no bead; none occurs in a real note)
- With no Tailrace section, a `## Lessons for the graph` heading written inside a reviewer's section counts as outside it, so a `none` line there waives.
- NEEDS_MANUAL on the second line of a wrapped waiver, or in a section after the last Tailrace one, is not read.

**What failed:** my first `review --lag` calls put `--root` after the subcommand; it goes before it.

**For the lander:** origin/main gained 7fcefda (master docs and their test) and 2c07cbb (beads file) after this branch's last merge; no file this PR touches, so main was not merged in. The PR text was corrected. No auto-mill bead filed. CI's `verify` passed on b7ef851. GitHub reads the PR as mergeable but `blocked`: main's ruleset asks for one approving code-owner review, and I did not look further.

**Findings:** none -- the trap this review met again is already f-20261223-2fce35f1.

crew commits: attempted 1 / accepted 1 / refused 0

## Tailrace (2026-12-23)

**LANDED** PR #293, squash cbd7c57 from head bfb7ed5 (sluice's approved b7ef851 plus an ordinary merge of main by the orchestrator, which added nothing of its own). Read from GitHub in this run: merged=true. This run did only the steps after the merge.

**How it was merged.** No launch to have tailrace land it was made: the one for this session's first pull request, 286, had been refused ("Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Undermining Oversight]."). Tailrace ran once before the merge for final checks only (verify success on bfb7ed5, main had gained nothing further). The master session reported that it merged the pull request with the owner's leave.

**Along the way.** After bolter's blocking finding the orchestrator went on to sluice without waiting for the master, as the brief allows for a small in-scope fix.

**The open choice.** Millstone raised that a later Tailrace section with no Findings line cancels an earlier Tailrace waiver. The master kept it; that is the master's ruling, not the owner's. It and two known gaps (a "## Lessons for the graph" heading inside a reviewer's section when there is no Tailrace section; NEEDS_MANUAL on the wrapped second line, or in a section after the last Tailrace one) are in follow-up bead water-mill-8qqq (P3, label starter, not auto-mill, filed by the orchestrator at the master's request on branch claude/ckr-waiver-limits-beads).

**Bead close.** No warning about auto-export. Import skipped one stale row and closed water-mill-42ux in the local database (main's state). Output:

```
Imported 193 issues from /home/user/.mill-stage/water-mill/ckr/main.jsonl (1 stale skipped; use --allow-stale to restore older rows)
Updated 1 existing issue(s):
  water-mill-42ux: status open → closed, close_reason
✓ Closed water-mill-ckr — review --lag: a reviewer's 'Findings: none' line waives a bead the lander marked NEEDS_MANUAL: Merged in PR #293
Exported 194 issues to /home/user/.mill-stage/water-mill/ckr/db.jsonl
```

beads_merge changed only water-mill-ckr (one line out, one in, against main at 19a6783).

**auto-mill:** none. **Conflicts:** none; main merged into the session branch cleanly.

**By hand:** the owner merges the session's findings pull request; the orchestrator opens the session docs pull request.

**Findings:** f-20261223-5c28d596, f-20261223-2fce35f1 (in the session's findings pull request, not merged until the owner merges it).

`review --lag` after this section (findings read from the findings worktree) exited 0 and printed only:

```
Checkout not found, so not checked: zimmy-life-tracker, zim-dashboard-demo-cell-1b, cheme-solver, hillel-programming, watermill-cell-template, claudiverse
```

It reads only registered projects' brain/handoffs/mill/, so it never reads HANDOFF-mill/: this is no evidence either way about this bead.

crew commits (tailrace): the merge of main, the bead close and this docs commit; attempted 3 / accepted 3 / refused 0 (written before the last one; the report says if it differs).
