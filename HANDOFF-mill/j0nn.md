# Handoff — water-mill-j0nn

## Millstone (2026-12-23)

**Where things stand.** PR https://github.com/ziggyzims1-jpg/water-mill/pull/298, branch `claude/graph-s`, commit 42667fc. `make verify` 1959 passed (848.88 s); runner-like 1959 passed (934.77 s). Not blocked. main gained PR 295 (`recall --cell`: `cli.py` `cmd_recall` and its help, docs; not `recall.py`) while the first gate ran; not merged here, as the coordinator allowed: **sluice merges `origin/main` into the branch** (no conflict expected, hunks are apart).

**Crew commits:** attempted 1 / accepted 1 / refused 0.

**What was tried and did not work.**
- IDF-weighted overlap separated the hand-found pairs a little better than plain shared-words-over-all-words, but its number for one pair changes with the graph, so `remember` and `findings-pr` could disagree. Not used.
- Overlap over the shorter text's words ranked the hand pairs much lower among all pairs (ranks 6 to 22). Not used.
- `SAME_FILES` 0.18 or 0.20 gives 9 lines over the six PRs in place of 24 and still lists the hand pairs; 0.15 was kept because it also lists a pair of gate timings that disagree (283), and the closest hand pair on that rule is 0.205. A judgement, easy to change in `watermill/recall.py`.
- `git apply` of a `git diff` patch that held the intent-to-add test file failed as a whole; re-applied with `--exclude`.
- My two `recall --path` calls failed (no such flag).

**Lessons for the graph.**
**Findings:** f-20261223-c2bf6dc4, f-20261223-81168407, f-20261223-c27b556d (in the session's findings pull request)

**Seams.** `watermill findings-pr` via `cli.main` on a temp git repo; `watermill remember` via `cli.main`; `findingspr.render` (bounds). All in `tests/test_findings_neighbours.py`. Red on the base: 9 failed, 10 passed (PR body).

**Look here first.** `findingspr._worth_reading` (pairs, per-finding cap, order) and `recall.neighbours`. `knowledge.read` was split into `read` + `fold` so lines from git can be folded.

**Decisions taken.** A pair is printed once, under the first new finding; new findings never exceed 3 lines, an older one may appear more. Superseded and proposed findings are never neighbours; `remember --supersedes` does not name what it replaces. "same files" needs the same cell; "nearly the same" does not. The `base` ref's tip is read for neighbours (the diff still uses the merge base). docs/STATUS.md and CONTEXT.md unchanged (position and term unchanged). The section is inserted by one line of `render`, so a section ahead of the findings (water-mill-ntin) goes beside it.

**Measurements** (1,639 findings): `remember` +about 50 ms; `findings-pr` 191 ms to 442 ms on PR 284; section for 50 appended findings about 300 ms.

**Open questions for the human.** The list reads words, not meaning: two findings that disagree in different words on different files are not listed.

**Follow-ups worth a bead.** None.

## Sections printed for the six open pull requests

Lines / `remember` notices: 277 9/2, 283 2/0, 284 4/3, 285 3/0, 289 5/1, 290 1/0. All four hand pairs listed (cbe19dfd/09ecb66e only with 284 in the base); none missed.

### 277

- f-20261222-9c18bb0d with f-20261222-2f643fa7 (says nearly the same, in this pull request): When code tells a person scrolling from its own scrolling by comparing ...
- f-20261222-5db63eb6 with f-20261222-98624d15 (says nearly the same, in this pull request): Headless Chromium pictures of one build with text typed in a field ...
- f-20261222-b98a9fee with f-20261222-9787e459 (same files, in this pull request): Reveal keyboard-focused items from behind sticky rows with scroll-margin on the items, ...
- f-20261222-65c74457 with f-20261020-92e235 (same files, already recorded): A frontend change that adds a new chart rule owes the matching ...
- f-20261222-65c74457 with f-20261222-ce3bd0e9 (same files, in this pull request): When a phone-only layout reverses a rule that a general paragraph of ...
- f-20261222-2f643fa7 with f-20261221-39fd5703 (same files, already recorded): A value the app writes on every mount, like calView in localStorage, ...
- f-20261222-ce3bd0e9 with f-20261020-92e235 (same files, already recorded): A frontend change that adds a new chart rule owes the matching ...
- f-20261222-f8e2119e with f-20261222-8556ae84 (same files, in this pull request): To keep a FullCalendar day heading and all-day row stuck while an ...
- f-20261222-88a97ac1 with f-20261222-3435d5e7 (same files, in this pull request): When a breakpoint changes which element scrolls, record the position in units ...

### 283

- f-20261222-ca04730f with f-20261216-42b4329f (same files, already recorded): In a cloud container the whole make verify takes about 11 minutes ...
- f-20261222-15516bba with f-20261210-86317d14 (same files, already recorded): A union merge of main into a findings branch that edited an ...

### 284

- f-20261222-43cff8c7 with f-20261222-ae86cc2d (says nearly the same, in this pull request): FullCalendar takes its own fc-dom ids from a counter that can differ ...
- f-20261222-43cff8c7 with f-20261223-edae12fa (says nearly the same, in this pull request): Screenshots taken with a dialog backdrop blur differ between two runs of ...
- f-20261222-49a05f4d with f-20261222-57513865 (says nearly the same, in this pull request): FullCalendar draws on the ::before and ::after of a focused event, so ...
- f-20261222-865e2d89 with f-20261222-57513865 (same files, in this pull request): FullCalendar draws on the ::before and ::after of a focused event, so ...

### 285

- f-20261223-67d0067d with f-20261223-df5ba5e8 (same files, in this pull request): The transition tokens in frontend/src/index.css carry both a duration and the shared ...
- f-20261223-67d0067d with f-20261223-65b59d43 (same files, in this pull request): The max-width 1023px block in index.css also applies at 768x1024, which phone ...
- f-20261223-3c2d1a01 with f-20261221-1c7a1415 (same files, already recorded): HabitHeatmap styles itself with --color-* variables that index.css does not define, so ...

### 289

- f-20261223-de8326a8 with f-20261219-2ccd52f1 (says nearly the same, already recorded): A freshly made detached worktree has no .venv, so symlink the main ...
- f-20261223-de8326a8 with f-20261216-569d00b8 (same files, already recorded): A CI install step that adds a pinned dev-only package to make ...
- f-20261223-3af1f9fd with f-20261219-70c64775 (same files, already recorded): A cell whose make verify runs in about 80 seconds can be ...
- f-20261223-df41b564 with f-20261219-e17a4ad1 (same files, already recorded): A viewer comment, an ADR and the code can disagree on which ...
- f-20261223-3af1f9fd with f-20261117-3157a416 (same files, already recorded): A gate for bit-identity compares two trees on the machine it runs ...

### 290

- f-20261223-cd0ce779 with f-20261223-7816de47 (same files, in this pull request): POST /api/library/merge still answers 500 for a drop value that int() overflows ...

### 285 with 284 in the base (scratch clone, pushed nowhere)

- f-20261223-09ecb66e with f-20261222-cbe19dfd (says nearly the same, already recorded): The closed menu drawer keeps its box shadow at the left edge ...
- f-20261223-67d0067d with f-20261223-df5ba5e8 (same files, in this pull request): The transition tokens in frontend/src/index.css carry both a duration and the shared ...
- f-20261223-67d0067d with f-20261223-65b59d43 (same files, in this pull request): The max-width 1023px block in index.css also applies at 768x1024, which phone ...
- f-20261223-3c2d1a01 with f-20261221-1c7a1415 (same files, already recorded): HabitHeatmap styles itself with --color-* variables that index.css does not define, so ...

## Bolter (2026-12-23)

Reviewed PR 298 at 42667fc against its merge base with origin/main. Report-only; no commits.

**Sources used:** CODING_STANDARDS.md, CONTEXT.md, docs/adr/ (0012, 0013, 0014 read in full), CLAUDE.md, docs/MASTER-RULES.md at origin/main, the smell baseline. **Missing:** CONTRIBUTING.md.

**Blocking:** none.

**Advisory:**
1. Docs and code differ (a judgement): docs/KNOWLEDGE.md:152 says "A finding is in at most three lines", but `findingspr._worth_reading` counts only appended findings (`uses` is keyed by the new ids), so an already recorded one can be in more. Shown with a planted case: one old finding beside five new ones is in five lines. Fix: "An appended finding is in at most three lines". The count line the tool prints ("3 for one finding", findingspr.py:127) has the same slip: "3 for one appended finding", with tests/test_findings_neighbours.py:162 and :176, which pin it.
2. Docs incomplete: docs/KNOWLEDGE.md:154 names superseded findings and unpromoted proposals as not listed; rejected (dropped) ones are not listed either (`status != ACTIVE`). Fix: add "rejected".
3. Possible Divergent Change: `_worth_reading` (findingspr.py:90) folds the base with the branch, picks pairs and formats lines. Not worth changing alone, see water-mill-ntin below.

**Asked to look hard at:**
- Byte for byte: findings-pr of the base code and of this branch, run on the six open branches (277, 283, 284, 285, 289, 290): identical in all six once the section is cut out.
- Notice in `remember`: exit 0 and the line kept with stderr on /dev/full and with stderr closed; the comparison is inside `except Exception`, commented as ruff.toml's B904 note asks. No path found that fails it or loses the line.
- Wording: nothing printed or documented claims a contradiction.
- Reuse: `neighbours` uses the existing `_tokenize` and `_overlap` of recall.py; `promotable` uses the same pair with its own 0.5 over whole nodes. No second tokenizer; review.py has none.
- Thresholds: the four hand pairs re-measured 0.205, 0.283, 0.250, 0.294, each on a shared path, as the comment in recall.py says; 1,639 findings on origin/main.
- water-mill-ntin: the shape does not make it hard. Its section is one more `out +=` line before `_worth_reading`, and the count line is one f-string. It needs the old finding's text, and the folded base-plus-branch pool that holds it is built inside `_worth_reading`; build it in `render` and pass it to both. A finding the branch supersedes is already left out of the pairs.

**What failed:** nothing. **Not verified:** the full `make verify`, the timings, and the 285-with-284-in-the-base run (only that pair's score). The two findings test files plus test_recall.py and test_knowledge.py: 103 passed. origin/main merges without conflict (`git merge-tree`).

**Findings:** none -- no blocking finding, and nothing the graph does not already say.

**Crew commits:** attempted 0 / accepted 0 / refused 0.

**Run record** (staged for tailrace): `knowledge/agent-runs/bolter-water-mill-j0nn-a5d0977c7d7c.jsonl`, copied to `agent-runs/` beside this file. Its line is not quoted here because it holds a model name, which a handoff may not.

## Sluice (2026-12-23)

**Verdict** -- approve_after_fixes. Merge of origin/main (b00360d) in d448513, fixes in 5af53a4 (the pushed head). The bead's four parts are met; no off-limits or fenced file and no `knowledge/findings.jsonl` is touched.

**Red before green** -- reproduced: the test file run on origin/main's code gives 10 failed, 10 passed (millstone's 9, plus one test I had added by then).

**Bolter's advisories** (none blocking)
1. Taken: "an appended finding" in `docs/KNOWLEDGE.md` and "3 for one appended finding" in the count line of `findingspr._worth_reading`, with the two tests that pin it.
2. Taken: "rejected" added to the docs.
3. Left for water-mill-ntin, as the bolter says: build the pool in `render` and pass it to both.

**The 0.15 of SAME_FILES** -- my judgement, not the owner's: keep it. I read both texts of all 24 pairs. Of the 15 lines that 0.18 would drop:
- 8 clearly worth it: ca04730f/42b4329f (16 against 11 minutes for one gate), 3c2d1a01/1c7a1415 (the recorded fault the new finding describes fixing), 88a97ac1/3435d5e7 (when to read a scroll position), 65c74457/ce3bd0e9, 67d0067d/df5ba5e8, df41b564/e17a4ad1, 3af1f9fd/3157a416, cd0ce779/7816de47.
- 2 mild: f8e2119e/8556ae84, 865e2d89/57513865.
- 5 of no use: 2f643fa7/39fd5703, ce3bd0e9/92e235, 15516bba/86317d14, 67d0067d/65b59d43, 3af1f9fd/70c64775.
The first two are what the owner asked about (contradictory, out of date), and the longest section is 9 lines. The reason is now beside the constant.

**Verified** -- `make verify` 1988 passed (904.30s) and runner-like 1988 passed (901.01s), both on 5af53a4, side by side with their own worktree and TMPDIR. Own planted cases: superseded, rejected, proposed, promoted, other project, already merged, no id, null text and paths, a base with garbage lines, both thresholds. Outside the section the output for the six branches is byte for byte that of main's code. `remember` in a temporary root, given a reworded copy of b98a9fee, named it in one stderr line, exit 0.

**Mutations** -- 25; 5 survived at first, all caught after tests I added: `NEARLY_THE_SAME` moved to 0.34, a finding superseded in its own pull request, one already merged and superseded on main, the order of neighbours, and "(and N more)".

**What failed** -- nothing was refused. My first test for the already-merged case passed with the guard removed; it now plants a second new finding.

**Not verified** -- the added times and `remember` notice counts in the pull request body; the 285 run with 284 in the base.

**For the lander** -- `HANDOFF-mill/bdr3.md`, carried by this branch from the previous bead, names AI models on its line 104 (a quoted squash message). That breaks the rule that no file names one. Out of this bead's scope, not edited.

**Auto-mill beads:** none. **Follow-up beads:** none.
**Findings:** f-20261223-be0acd19, f-20261223-80fbfe7d, f-20261223-3cfcb7d6 (in the session's findings pull request)
crew commits: attempted 2 / accepted 2 / refused 0 (one is the merge of main)

**Run record** -- `knowledge/agent-runs/`, staged under `agent-runs/` beside this file.

## Tailrace (2026-12-23)

**LANDED** -- PR 298 merged by the master session, which reports it had the owner's leave: squash 8222dacf4e6d6ceb19d47eccfdcb477314b1cd3f on main, from head 4753f522653aa2ccc4b757736ef1b03d0392aab1 (both confirmed on GitHub and in `git log origin/main`). The final checks before the merge were mine; I merged nothing. Its trailers are on the commit.

**Final checks, before the merge.** `verify` completed/success on that head; no `sync` run on it (that workflow runs only when a push changes `.beads/issues.jsonl`; it passed on 5af53a4). `mergeable_state` was then blocked: main's ruleset asks for one code-owner approval. origin/main had gained nothing since the branch merged it. 13 files changed, none off limits, no `.beads/issues.jsonl`.

**Note correction before the merge (asked for by the master).** One docs-only push while the PR was open, an exception to the cloud rule: 4753f52. It takes model names out of `HANDOFF-mill/bdr3.md` and `HANDOFF-mill/42ux.md`; no other lines changed.

**The "same files" threshold** stays at 0.15: the crew's judgement with the master's agreement, not the owner's. Of the 15 lines that 0.18 would have dropped over the six pull requests, sluice counted 8 useful, 2 mildly useful and 5 not.

**After the merge.** `bd close`, verbatim: "Closed water-mill-j0nn ... Merged in PR #298"; no auto-export warning. The import before it brought the database up to main (water-mill-6be open to closed; 1 stale row skipped). The closed line is a commit on `claude/graph-s`, for beads-sync to carry to main. No conflict: origin/main merged cleanly into the branch.

**Auto-mill:** none. **Findings:** none -- not naming a model in a handoff is already f-20261221-8fd8ad77, and the landing taught nothing else.
**review --lag:** run through the session's findings worktree with this note in place: it lists no landed bead; its only line says six registered projects have no checkout here, so they were not checked.
**By hand:** the session docs pull request still has to carry this note and the run records to main.
crew commits, final checks: 0 / 0 / 0; note correction: attempted 1 / accepted 1 / refused 0; after the merge, when this was written: attempted 1 / accepted 1 / refused 0 (the merge of main); the bead close and the commit of this note with the records come after it
