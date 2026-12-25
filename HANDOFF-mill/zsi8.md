# Handoff — water-mill-zsi8

## Millstone (2026-12-24)

**Where things stand** — Branch claude/mill-batch-c, commit 953ba7b, PR 357 (https://github.com/ziggyzims1-jpg/water-mill/pull/357). `make verify` on that commit: 2529 passed. Check-run `verify` was still running at hand-off. Not blocked. main had moved (docs and beads commits); not merged in. crew commits: attempted 1 / accepted 1 / refused 0.

**What was tried and did not work** — The bead's "Fix" (change the line whenever searched is smaller than in_scope) was not built: it turns `test_a_filter_that_leaves_items_but_no_word_match_counts_what_it_left` (tests/test_recall_paths.py) red, and that test had to stay unedited. Its setup differs from the bead's case only in whether the left-out item holds the word, so the line now changes only then. This is a departure from the bead's wording, stated in the PR body.

**Lessons for the graph** — recorded, in the session's findings pull request.
**Findings:** f-20261224-d3707030

**Seams** — `watermill recall` through `cli.main`; `mcp.Server.call("recall")`; `recorded.recall_use`. Red on base 28bacf0: 10 failed, 106 passed. Mutations each caught: count-only condition, matching outside the cell, the factory-only branch, the wrong number.

**Look here first** — `left_matching` in `recall.search` and its branch in `Answer.render`. Excluding the searched ids is redundant in the only branch that reads it; no test can tell.

**Open questions for the human** — Whether the count should appear whenever anything was left out (needs the pinned test changed).

**Follow-ups worth a bead** (noticed, not reproduced by a test except where said)
- `recall` with no query words and no `--path` lists nothing and prints "Nothing is known about this.", with or without a filter.
- With `--cell`, "Nothing is known about this." also shows when only another cell holds the word.

**Left behind** — scratch worktree /tmp/claude-0/s/063418984840/scratchpad/red-zsi8 (holds copied and mutated files; not removed, no forced removal).

## Bolter (2026-12-24)

Read pull request 357 at 953ba7b, this bead's two files only (`watermill/recall.py`, `tests/test_recall_paths.py`). Read, not run: no test was run by this role.

**Sources** — `CODING_STANDARDS.md`, `docs/adr/` (0012 and 0013 bear on this diff), `CONTEXT.md`, `CLAUDE.md`, `docs/KNOWLEDGE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Blocking: none.** Checked by reading:
- `watermill/mcp.py` is not in the diff; `Server.call` passes neither `since`, `cause` nor `kinds`, so nothing can be left out there, and a test pins its exact answer.
- The new line keeps the start `recorded._EMPTY` matches; the test also counts it through `recorded.recall_use`.
- The test diff is additions only (55 added, 0 removed), so the tests of 319 and 341 are unedited.
- `left_matching` uses the same test as `_score` (shared words of `_tokenize`), on the scope's items after the cell filter.
- "left out M more" is `in_scope - searched`, everything the filters left out; the code comment and the pull request text both say it is not the number that match. The exact-text test has M = 2 with one match.
- No document describes this line, so none is out of date.

**Advisory** (judgements, none blocks)
1. Out-of-date comment, `Answer.render` in `watermill/recall.py`, "Three different empty answers, because they mean three different things and only one of them is 'nobody knows'". It was already short before this change, and the change adds one more answer. Fix: drop the count ("Different empty answers, because they mean different things ..."). One line; not a bead.

Considered and not raised: the `searched_ids` exclusion in `search`, which millstone notes is redundant where it is read. Without it the field would be wrong on an answer that has hits, so it earns its place.

**Findings:** none -- no blocking finding, so no repeatable trap to record.

**What failed** — nothing. No call was denied. crew commits: none (report-only).

**Run record** — /home/user/.mill-stage/water-mill/zsi8/agent-runs/bolter-water-mill-zsi8-a246a17716cf.jsonl

## Sluice (2026-12-24)

**Verdict** — approve_after_fixes. Pull request 357, head aaf420a (one push).

**Red before green** — reproduced: the final test files on 28bacf0 give 11 failed, 171 passed (test_recall_paths, test_recall, test_mcp). Ten are millstone's, one is mine.

**Bolter** — no blocking finding. Its advisory held: the comment in `Answer.render` no longer counts the empty answers. Auto-mill beads: none.

**Found and fixed (aaf420a)** — `search` told left-out items apart by id. Two attempts at one task are two items under one id, so an earlier attempt holding the word, left out by `--since`, was hidden by the later one it kept, and the answer still said nothing is known. Now told apart as objects; new test red on 953ba7b. The pass runs only when a filter left something out, so an unfiltered search (the MCP tool's) does none of it.

**Verified** — `make verify` on aaf420a: 2530 passed, 17 min 24 s. A starter built from it: 2160 passed, 4 min 12 s. Ten mutations: nine caught (by id again, count-only, outside the cell, factory branch, wrong number, scope taken after `--since`, never, changed line start, always). The tenth is equivalent where the field is read. 2,400 unfiltered searches of this repository's own graph gave identical text and JSON on 28bacf0, 953ba7b and aaf420a. The word test is `_score`'s: shared words of `_tokenize`, never weighted to zero. M larger than the number that match is held by a test (M is 2, one matches). Lines and tests of 319 and 341 unedited; `mcp.py` untouched.

**What failed** — the starter's first gate run: 4 failed, 2156 passed, because I had not made the built folder a git repository, which those four tests need. Committed there, nothing else changed, it passed.

**Not verified** — a runner-like PATH run here; the pull request's own check `verify` passed on aaf420a (14 min 27 s).

**Left behind** — scratch worktrees zsi8-rev-base, zsi8-rev-mut and red-zsi8 (git refuses to remove them without force: each holds a copied test file).

**Not fixed, filed** — water-mill-de9l (label starter): `recall --detail` opens the earlier of two attempts at one task, whichever the search returned. The two follow-ups millstone lists are already water-mill-5seg and water-mill-bpaw.

**Pull request text** — the difference from the bead is stated as the master's ruling, not the owner's.

**Findings:** f-20261224-15d4bc89

**crew commits: attempted 1 / accepted 1 / refused 0**

## Tailrace (2026-12-24)

**LANDED** — MERGED. The master session merged pull request 357 as squash commit b5ad4d9a62a805e4ed1ec1ec5f99b4778120de09 from head aaf420adb36293f6577a1dc562fe33a7f2b3246d, the head sluice approved; both confirmed through the REST API, and check `verify` on that head reads completed / success. I merged and opened no pull request.

**Step 0b (main in the head)** was set aside by the master's rule for this batch, main having changed only files the pull request does not touch (the two file lists, compared here, share no path). Five test files were run on a trial merge (432 passed) because main had changed `watermill/cli.py`; that run is the master's report, not repeated here.

**After the merge** — bead closed ("Merged in PR #357"), main's bead file imported first; the bead-file commit changes that one line. claude/mill-batch-c took origin/main by a plain merge with no conflict; the role file's checkout of the bead file was not run.

**auto-mill: none** (`bd list -l auto-mill` lists no issue). water-mill-de9l, filed by sluice, is in main's bead file.

**Findings:** f-20261224-d3707030, f-20261224-15d4bc89 (on the findings branch, not yet merged). Nothing new from landing.

**What failed** — nothing. No conflict.

**Left behind** — this role's scratch worktree wt-land-357 unless git removes it without force; the worktrees named above under Millstone and Sluice. The findings pull request and the session docs pull request are the orchestrator's.

**`review --lag` after this note** — run from the landing tree it lists `- water-mill-zsi8 [water-mill] landed 2026-12-24` under "The mill landed these and the graph has not heard of them": that tree's graph lacks the two lines until the findings pull request is merged, which is intended. Run from the findings worktree it does not list the bead, but that tree holds no zsi8 note, so this shows nothing either way.

**crew commits: attempted 3 / accepted 3 / refused 0** (tailrace: the merge of main, the bead file, the handoff and records).
