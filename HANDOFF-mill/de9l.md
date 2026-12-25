# Handoff — water-mill-de9l

## Millstone (2026-12-25)

**Where things stand** — Pull request 398 (https://github.com/ziggyzims1-jpg/water-mill/pull/398), head d4c1d59 on claude/mill2-1; it also carries the 5seg note and run records. Guard and lint green; all 2821 collected tests passed in four parts (589, 896, 643, 693; longest 13 min 59 s), none skipped. tests/test_recall.py also passes under the runner-like PATH (59). Pushed once. Not blocked. main (80ab08a) had not moved.

**The case** — reproduced on main before any change: two task-log lines for demo:t-1, search returned the 2026-12-09 attempt, `recall --detail demo:t-1` printed only the 2026-11-01 one.

**What was tried and did not work** — The first gate run failed one test: the starter's leak check counts test lines naming a private project, and two new lines in tests/test_recall.py used one as a made-up cell. They now use `demo` (d4c1d59); the whole suite was run again. A new test first made a proposed finding with a `status` key, which nothing reads: a proposal is a line whose `author` is the agent's.

**Lessons for the graph** — the open count only shows extra `provenance:` lines in a call that may repeat. The leak-check trap is what the check's own message says, so not recorded.
**Findings:** f-20261225-7bd78944 (in the session's findings pull request). `remember` notes it is close to f-20261224-cfd497cd; they are about different counts.

**Seams** — `recall.detail`; `watermill recall --detail` through `cli.main`; `mcp.Server.call("detail")` with `usage.stats`; `recorded.recall_use`. The check for the bug: `test_detail_shows_every_attempt_at_a_task_newest_first`, red on main (only the earlier attempt printed). True cause: `detail` took `Graph.by_id`, the first item with the id. Red on main: 11 failed, 48 passed. Sixteen mutations, each caught. The one-attempt and one-open tests pass on main too: they pin behaviour.

**Look here first** — `_several` in watermill/recall.py. It keeps one `provenance:` line per answer for `recorded._OPENED`; recorded.py and usage.py are unchanged (usage logs one row per MCP call, held by the test). `Graph.by_id` still returns the first, and the superseded-replacement line still uses it.

**Compared** — main against head for every id one item carries, on this repository's graph (1,940), the findings worktree's (1,943) and 80 made-up tasks and runs, budgets 2000, 700, 150: no difference; CLI and MCP over a sample hash the same. Script: scratchpad/same_de9l.py.

**Choices made here** — a title, reason, root cause or note that every item has is printed once on an `every attempt:` (or `every record:`) line; runs named on shown attempts are not repeated in `related`; an attempt's text is put on one line.

**Open questions for the human** — none.

**Follow-ups worth a bead** (noticed by reading, not reproduced)
- `knowledge.fold` attaches a confirm, supersede, annotation or decision to the last finding line with that id, so an earlier duplicated line has none of them.
- A supersede's `now:` line quotes the first item under the replacement id.

**Left behind** — scratch worktrees rde9l and mde9l in the session scratchpad (each holds a copied test file; not removed).

crew commits: attempted 2 / accepted 2 / refused 0

## Bolter (2026-12-25)

Report-only, pull request 398 at d4c1d59.

**Sources** — CODING_STANDARDS.md, CONTEXT.md, docs/adr/ (0012, 0013 and 0014 are the ones that bear on this), CLAUDE.md, docs/KNOWLEDGE.md. Missing: CONTRIBUTING.md.

**Blocking: none.** ADR-0013 holds: `detail` still opens one id inside one fixed budget, and the answer does not grow with the log. mcp.py, recorded.py and the ids are not in the diff.

**Advisory** (judgements, none blocks)
1. Possible Speculative Generality, watermill/recall.py `_several`. A task item is always `observed`, never stale, has no refs, destination or `detail` body. So the "records share this id" noun, "provenance differs", `same_refs`, `mechanised as`, the 900-character body slot and the "(among them: ...)" list serve only two findings under one id. Finding ids are random, and none of the 1,940 findings on this repository's graph shares one. The bead says "several items", so keeping it is defensible. Smaller alternative: attempts only in `_several`, findings left on the first item as before. Sluice's call, as it is about what the bead asked.
2. Possible Mysterious Name / Primitive Obsession, `_several`: `noun.startswith("attempts")` reads a display string back to choose between "every attempt: " and "every record: ". Fix: `tasks = all(n.kind == TASK for n in nodes)` once, and both strings chosen from it. A two-line change. [auto-mill candidate], if not simply fixed in review.
3. `_several` is about 75 lines with a nested closure, and does three jobs: what is shared, how many fit (rebuilding the whole answer for each count tried), and how the room is divided. Fix, if 1 is not taken: move the last loop into a small function that takes the texts and the room and returns the clipped texts.
4. The new meta key `parts` on a task item repeats what `text` joins, and only `_several` reads it; a one-line comment at `build` saying so would do.

**Checked** — tests/test_recall.py: 59 passed on the head; ruff clean on both files. Five made-up cases by hand (attempts with no title or reason, all text shared, title equal to reason, one empty, a 700-character budget): sensible answers, none over budget. With a long shared title and a small budget, the shared line (up to 600 characters) can push out an attempt that has only a short text; at the 2,000 both callers use it cannot matter much, so not raised.

**Not verified** — the full gate (by instruction), CI, millstone's base-against-head comparison and mutations.

**Findings:** none -- no blocking finding, so no repeatable trap to record.

**Run record** — in the stage folder's agent-runs/, for sluice to commit with its own.

**Left behind** — worktree wt-bolt-398 in the session scratchpad: it holds the untracked original of the run record, so a plain remove refuses. Also bolt_probe.py and its temporary folders there.

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Pull request 398, head bd0cb02. The bead is met: every attempt, newest first, inside the 2,000 characters; ids unchanged; an id one item carries prints as on main.

**What changed since the sections above** — they describe d4c1d59. `_several` in watermill/recall.py is now `_attempts` (task attempts only), with `_share` (dividing the room) and `_one_line`. `detail` is main's again apart from its first lines and the related line. The printed form of the bead's case and of the left-out case is the same as at d4c1d59.

**Red before green** — reproduced: the final tests/test_recall.py on main (80ab08a), in scratch worktree rde9l: 9 failed, 49 passed; the failing check is `test_detail_shows_every_attempt_at_a_task_newest_first`.

**The bolter's findings** — blocking: none. Advisory:
1. Speculative generality: taken (37b2a20). Finding ids are random and none in either graph is shared; a finding's id opens as on main even when two lines share it, held by `test_two_finding_lines_under_one_id_open_as_the_first`.
2. The display string read back: gone with 1.
3. Over-long function: `_share` is its own function.
4. The `parts` meta key has its comment.

**Found and fixed**
- An attempt whose reason was only white space added an extra blank line (37b2a20).
- Four gaps the mutations showed in the tests: too many attempts left out, the longest text served first, unused room not handed on, a line break in a reason kept (1bffd40, bd0cb02). The code was right in each.

**What failed on the way** — 1bffd40 was committed with one red test: three long attempts do not fill 2,000 characters, because each text is cut at 600. My filter over the mutation output hid the failing control run. bd0cb02 corrects the test; the two were pushed together.

**Verified** — guard and lint green; 2820 of 2820 tests in four parts (588, 893, 644, 695; longest 12 min 11 s), none skipped; tests/test_recall.py under the runner-like PATH, 58 passed. Main against the final code for every single-item id: 1,940 here, 1,944 in the findings worktree, 80 made up, budgets 2000, 700, 150: no difference; command line and MCP samples hash the same. 6,000 random several-attempt answers: none over budget; 16 differ from d4c1d59, the two printed ones by one more attempt fitting. 24 mutations: 23 caught; the other removes the 90-character floor in `_share`, which matters only at a budget too small for one attempt.

**Findings:** f-20261225-64b5763d (four long attempts are needed to test the shared room). Millstone's f-20261225-7bd78944 is still true of the final code.

**Not fixed, out of the bead** — reproduced: run ids are the second a run started, so runs of two projects started in the same second share an id, and `recall --detail` shows only the first project's. Millstone's two `knowledge.fold` and `now:` notes: not reproduced by me.

**For the lander** — main moved to e443dae without touching a file of this change, so it was not merged in. CI's verify was queued on bd0cb02 when this was written. Auto-mill beads: none filed.

**Left behind** — scratch worktrees s-de9l and x-de9l (x-de9l and rde9l hold a changed tests/test_recall.py).

crew commits: attempted 3 / accepted 3 / refused 0

## Tailrace (2026-12-25)

**LANDED** — MERGED. The master session merged pull request 398: squash 1b918269a3c17f3f4c324d3f140bd7673d4a8ba7 on main, from head bd0cb0215d91f3bfb7a373bc9e2ec0ec0023b3f7, with verify completed success on that head at 16:31:33Z. This session did the steps after the merge only, and merged and opened no pull request.

**Step 0b** — not carried out, by the master's ruling: main's new commits touched no file of the pull request.

**Merge of main into claude/mill2-1** — no conflict.

**bd close, verbatim** — `✓ Closed water-mill-de9l — recall --detail: a task attempted twice opens the earlier attempt, whichever one the search returned: Merged in PR #398`. The import before it also reported `1 stale skipped` and closed water-mill-cpg6 in the container's database from main's file. No auto-export warning. Block B changed this bead's line only.

**auto-mill:** none (`bd list -l auto-mill` finds no open one).

**To be done by the orchestrator** (by the master's ruling, two beads after this landing):
1. starter: a run id is only the second the run started, so two projects' runs can share one and `recall --detail` shows only the first project's.
2. plain: two finding lines under one id, where `knowledge.fold` attaches later records only to the last line (not reproduced; no finding id is shared today).

Also: the session docs pull request, and the findings pull request, which a person merges.

**Findings:** f-20261225-7bd78944 (millstone), f-20261225-64b5763d (sluice), both in the session's findings pull request. Landing taught nothing further.

crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main, the bead close, and the commit holding this note)

**review --lag** — run from the findings worktree: it does not list water-mill-de9l (exit 0). That is weak evidence, because the findings worktree holds no copy of this note, so the check could not see this landing. The two findings above are what tie the bead to the graph, once a person merges them. It lists other beads landed on 2026-12-24 and 2026-12-25.
