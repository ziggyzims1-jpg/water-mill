# Handoff — water-mill-bdr3

## Millstone (2026-12-23)

**Where things stand** — PR 294 (https://github.com/ziggyzims1-jpg/water-mill/pull/294), branch `claude/graph-s`, head f4a7e9c. `make verify` 1880 passed (14m22s); runner-like gate 1880 passed (15m24s). Not blocked. Run records and this note are only in `.mill-stage`. crew commits: attempted 1 / accepted 1 / refused 0.

**What was tried and did not work**
- `runs/recall.jsonl` as the source: only the MCP tool writes it and nothing names a subagent.
- Counting command text alone: crews use `for` loops and `$B`; a literal word list is multiplied out, other loops are raised to the answers seen in the output.
- `git apply` of the whole saved patch after reverting only `watermill/` fails (docs still applied); use `--include='watermill/*'`.
- The bead's "skipped because the factory was absent" count cannot be made: a skip leaves no call and there is then no record. Only `recall_failed` exists.

**Lessons for the graph**
- The transcript is the only record of which agent asked the graph.
- Crew agents run recall in loops and through variables, with output cut by head.

**Findings:** f-20261223-acc09b3d, f-20261223-c8ea6da1 (in the session's findings pull request)

**Seams** — `agents record` (CLI, the tracked line); `recorded.recall_use` (public, the shell shapes); `recall --usage` (CLI). Red before green is in the PR body (27 failed on the base code).

**Look here first** — `watermill/recorded.py`: `_simple_commands` / `_recall_args` / `_answers`; the docstring states what is not counted. `recall_unread` is per Bash call. The output regexes mirror `recall.Hit.line`, `Answer.render`, `detail` and the CLI footer: a change to those shapes (another session is editing `recall.py` and `cli.py`) shows up in the new tests, which use the real render functions except for the footer and the CLI's error text.

**Open questions for the human** — `recall_unread` is a sixth field beyond the bead's five. STATUS.md's "Recall calls made by a real agent" row was reworded with no new figure.

**Follow-ups worth a bead**
- The finding saying `agents record` ignores `--dry-run` is out of date (`cli._record` honours it and tests cover it); superseding it is a person's call.
- Run records written before this change carry no counts; nothing backfills them.

## Bolter (2026-12-23)

**Reviewed** — PR 294 at f4a7e9c against origin/main, report only. Sources: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0013, 0014, 0018 read in full), `CLAUDE.md`, `docs/MASTER-RULES.md`, the smell baseline. Missing: `CONTRIBUTING.md`.

**Blocking:** none.

**Advisory** (judgement calls)
1. `watermill/recorded.py:103` `_simple_commands`, possible reinvented tokenizer: a hand-written shell scanner of about 80 lines. A version of about 20 lines on standard-library `shlex` (`punctuation_chars`, heredoc bodies removed first by a regex) gave the same `_asked` result on all 150 Bash commands in this session's transcripts and passes `tests/test_record.py` (51). Prototype: `sc` in `/tmp/claude-0/s/561857883177/scratchpad/shlex294.py`.
2. `watermill/recorded.py:257`: an answered call is also counted failed when another command in the same Bash call prints a traceback. The docstring (lines 34-35) does not say so.
3. `watermill/usage.py:150`: a row whose every run is `no-counts` prints 0 in `calls` to `unread`. Print `-` when `runs == no-counts`.
4. `watermill/cli.py:756`: the header says "each registered checkout", but absent checkouts are skipped silently (all six here). Name them.
5. `watermill/recorded.py:252`: the raise to answers seen applies without a loop too, so text printed by a neighbouring `cat` can inflate `recall_calls`. The docstring says loops only.
6. Undocumented misses that record zero: `export W=...; $W recall`, `bash -c '...'`, an array `"${W[@]}"`. Add to the docstring's "Not counted".
7. `docs/KNOWLEDGE.md:300`: `unread` is per Bash call; one redirected and one answered call in one command gives `unread` 0. Say so.
8. `watermill/recorded.py:18` and `docs/OBSERVABILITY.md:226`: the Privacy text says the transcript goes only through `sessionlog`'s whitelist; `recall_use` now reads tool input and output too (only integers leave it). Add a clause.
9. `watermill/recorded.py:85-99`, possible Shotgun Surgery: patterns mirror text printed in `recall.py` and `cli.py`; the CLI footer is typed by hand in the test. `recall.py` is outside this bead.

**Checked** — privacy: `recall_use` returns only integers from `_answers`, and nothing prints query text. On this session's six subagent transcripts, the commands I compared by eye were counted correctly. `tests/test_record.py` and `tests/test_usage.py`: 61 passed.

**What failed** — nothing was refused. The run record below carries no recall counts: it was made with the `$WM` checkout, which printed none of the new fields.

**Not verified** — the full `make verify`, the runner-like gate, the PR's red-before-green figures, `--usage` with project checkouts present.

**Findings:** none -- no blocking finding, and smells are never findings.

**Run record** — `/home/user/.mill-stage/water-mill/bdr3/agent-runs/bolter-water-mill-bdr3-a0adf43fc24d.jsonl` (one line; sluice or tailrace commits it).
crew commits: attempted 0 / accepted 0 / refused 0

## Sluice (2026-12-23)

**Verdict** -- approve_after_fixes. Fixes in 6274d77, merge of origin/main in 85d883c (the pushed head). Spec met, with one stated gap: calls "skipped because the factory was absent" cannot be counted (a skip leaves no trace). Off-limits files untouched.

**Red before green** -- the pull request body shows 27 failing on the base code, believable (`recall_calls: None != 0`). I did not re-run that. Each of my own changes was checked by breaking it.

**What was wrong** -- the counts missed real calls. The bolter's own transcript holds 5 searches, 25 hits and 6 opens; f4a7e9c counted 2, 10 and 6 (the 6 only through the raise). The missed three ran through `W="$PY .../watermill"`, a variable set from another. The scanner also dropped the first word after `<(`.

**Advisories**
1. Taken, differently: `_simple_commands` is now one token pattern. The `shlex` prototype was not used: it swallows the newline after a `# comment` and starts a comment inside `a#b`, so the next line's recall is missed. On the 169 Bash commands of this session old and new differ in one, the missed calls above.
2. Fixed: failures are capped at calls whose answer is not in the output.
3. Fixed: `-` from `calls` on when no run in the row has counts.
4. Fixed: `Not counted (no checkout here): ...`.
5. Fixed: raised only inside a loop the text does not spell out, or with a function defined.
6. `export` is now counted; `bash -c`, arrays and `env -u NAME` are listed as not counted.
7, 8. Docs and docstring corrected.
9. Fixed without a constant: the test takes hits, misses and opens from the command line's own output. The error shapes are still typed by hand.

**Verified** -- `make verify` 1940 passed (14m22s); runner-like 1940 passed (14m30s), both on 85d883c. Own fixture, five calls with canaries in the query and the finding text: counts as expected, no canary in the line or in what is printed. Hand-counted: the 42ux sluice transcript (4 searches, 20 hits, 3 opens), millstone's (9 calls, 1 no hit, 25 hits, 10 opens, 3 failed) and the bolter's (above). 19 mutations: 5 survived at first, all caught after test additions.

**What failed** -- nothing was refused. My first mutation round showed the heredoc test passed with the terminator check removed (its body was one line).

**Remaining** -- text shaped like recall's output, printed by another command beside a real search, is still counted as hits (in the docstring). No call through the MCP tool was seen in a real transcript. `--usage` was not run with project checkouts present, except in a test. Bolter's run record has no recall counts and 270 of 270 existing records have none.

**Auto-mill beads:** none. **Follow-up beads:** none.
**Findings:** f-20261223-8d042325, f-20261223-7b46a827, f-20261223-4abe9ded
crew commits: attempted 2 / accepted 2 / refused 0 (one is the merge of main)

**For the lander** -- three handoff sections and three run records are staged, not committed. After the gates main gained two bead-file-only commits, not merged here.

## Tailrace (2026-12-23)

**LANDED** -- MERGED. After the refusal below, the master session merged PR 294 (it reports with the owner's leave): squash 4fb7ce6101c994a0330ceadbbbf0f90b5324cfda on main, from head 85d883c. Confirmed with `gh api .../pulls/294` and `git log origin/main`; the owner's leave itself is the master's report, not checked. The squash message carries both `Mill-Agent` lines and `Mill-Bead`.

**After the merge (second run, merged nothing)** -- `bd close` printed `Closed water-mill-bdr3 ... Merged in PR #294`; the import before it said `1 stale skipped`, and the line merge changed only water-mill-bdr3. No auto-export warning. Main's bead file shows it closed only once beads-sync has carried the close commit. No conflict. `$REPO` was fast-forwarded with `git merge --ff-only origin/claude/graph-s` because `git pull --ff-only` refused (the branch tracks origin/main).

**review --lag** -- lists no bead; six projects not checked (no checkout here).

**By hand** -- the orchestrator's session docs PR carries this note and the run records.

**First run, NEEDS_MANUAL (BLOCKED)** -- at that time PR 294 was not merged and water-mill-bdr3 was not closed.

**Verified** -- head 85d883c: `verify` and `sync` check runs completed/success; origin/main had gained nothing but bead updates.

**Denied** -- the auto mode classifier refused the one merge call, reason "[Destructive or Unwanted Actions]": `gh api -X PUT repos/ziggyzims1-jpg/water-mill/pulls/294/merge -f merge_method=squash -f sha=85d883c9ac32fd5ad9bcc4ddb3db9aeab22cf963` with the title and body below. Not retried or reworded.

Title: feat(usage): count each agent's context graph calls in its tracked run record
Body trailers: the crew trailers for millstone and sluice and the bead's `Mill-Bead: water-mill-bdr3` line (model names left out here).

**Auto-mill:** none. **Findings:** f-20261223-7bde9958, f-20261223-b7d9a607 (in the findings worktree, uncommitted by me).
crew commits, first run: attempted 0 / accepted 0 / refused 0; second run: attempted 3 / accepted 3 / refused 0 (merge of main, bead close, this note)
