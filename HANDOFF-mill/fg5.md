# Handoff — water-mill-fg5

## Millstone (2026-12-06, phases A to C in one run, directed for this run)

**Where things stand.** Branch `claude/fg5-claudiverse-triage`, one PR to main. Deliverables are all under `knowledge/reviews/` (`2026-12-06-claudiverse-triage.md`, `.jsonl`, `-mutations.jsonl`, `-method.md`), plus a one-line mention in `knowledge/README.md` and a one-line correction in `docs/AI.md` (findings.jsonl is no longer "the only one committed"). `knowledge/findings.jsonl`, the four safety files, `canon/` and `.beads/` untouched; nothing in claudiverse changed (HEAD 476c87d, status empty) and the throwaway copy is deleted. This is a report: there is no code and no new test, so "Red before green" is docs-only.

**Results.** 166 findings in scope (140 own, 26 also-in). Final: E 30, C 10, P 33, N 62, S 24, D 7. Mutation proof: 15 of 15 official E's failed as named, 25 of 25 with the extension, 1 more post hoc; 3 E's unproven. Blind agreement 26 of 30 (25 of 29 without a worked example that leaked into the sample).

**What was tried and did not work.**
- The first method text left 15 gaps (reader-notes A to O); five slice readers settled them five ways. Amendment 1 settles them once, after the slices and before the table, in the method file.
- A worked example of the method (`2d880ef5`) was in the blind sample, although the method said none was: section 6 of the method said no example id was in the blind sample, then named `2d880ef5` in a closing parenthetical as a shape. That sentence was the leak. The blind reviewer noticed.
- The slice readers ran no test and took 8 to 11 s a finding; millstone's re-check was a script (31 grep/ls commands re-run, every E's assertion located) plus reading, not a second classification. It changed 7 of 166 classes. Say so; do not read "166 classed" as "166 verified".
- Mutations were each aimed by the reader at the assertion they found. All of them bit, which says the 25 checks are alive, not that every lesson is fully guarded (`303101fd`: `main()`'s exit-code pass-through is not pinned).
- The agent-run record (`knowledge/agent-runs/millstone-water-mill-fg5-*.jsonl`) was made before the PR existed, with the PR number predicted as 157. The PR is #157, so the `pr` field is right. The file has two lines with one key; `agentlog` keeps the latest, which is harmless.

**Lessons for the graph** (plain text, for sluice and tailrace to file; this agent files nothing):
- A triage of a cell's lessons into "a check holds it / could hold it / cannot" found 6 percent checkable-and-not-enforced, 18 percent enforced, 37 percent process or environment: most lessons that look checkable are already enforced, so the open work is annotation, not CI.
- A finding that claims `destination: gate` is only a claim: 11 of 24 in claudiverse have no check behind them (6 are stale), so a destination must be verified by naming the test, not by the word.
- A worked example in a method must be drawn after, and excluded from, the blind sample, or the blind sample is blind on fewer findings than it says.
- A finding that records its own gap and its closure (a hole found by a mutation, then the added run) is E, and a later finding that only restates the gap is a duplicate of it, not stale.
- In a rewritten repository most pre-restart lessons about tests, reviews, beads and the cloud stay true (N), and only lessons whose subject is a gone symbol or constant are stale (S).
- A mutation proof run in a throwaway copy that keeps its `.git` lets `tests/fingerprints.py --compare HEAD` use the copy's HEAD as the base, so the fingerprint step can be mutated too.

**Seams.** None: no code. (The method's "seams" are its decision order D, S, E, C, P, N and its schema, checked by `check_schema.py`, not committed.)

**Look here first.** `knowledge/reviews/2026-12-06-claudiverse-triage.md` sections 1, 2 and 13 ("Not verified"); then the Amendment at the end of the method file.

**Open questions for the human.** (1) Run the `annotate-finding --destination gate` command in section 9? (2) Fold Amendment 1 into the method before another cell? (3) The 11 `destination: gate` findings without a check: re-annotate or leave? (4) The three unproven E's (`7bc04af5`, `b28d95ff`, `caa5c05f`) want a mutation if anyone relies on them.

**Follow-ups worth a bead.** The 10 C checks (section 5), the first being a one-line pin on `.SHELLFLAGS --norc` and a one-line pin on `view.Handler` (`wbufsize`, `disable_nagle_algorithm`); `landed.findings_waived` waiving a bead on a reviewer's routine line (`e9e73ea6`, water-mill, still open); the `World.step` docstring omitting `ground` and `reactions` (`8d87e71b`).

## Bolter (2026-12-06)

PR #157, head e2508b5, bead water-mill-fg5. Report-only; nothing pushed, edited or commented.

**Sources.** Used: root `CLAUDE.md` (Conventions), `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/0001-0018`, `docs/KNOWLEDGE.md`, `knowledge/README.md`, and the master session's run rules for this PR. Missing: `CONTRIBUTING.md` (not a finding). Recall ran (`watermill recall`, cell water-mill); no prior finding on this wording.

**Mechanical checks (all pass).** The table `.jsonl` has 166 lines, every line parses, 166 unique ids, every id is in `knowledge/findings.jsonl`, classes only E C P N S D, counts E 30 C 10 P 33 N 62 S 24 D 7 equal report section 1 (and the reader and before-mutation columns: 29/9/33/62/26/7 and 29/10/33/63/24/7). All 7 D's point at an in-scope id that is not D. The 25 mutation ids are unique and all E; all 25 `failed-as-named`, exit 1, `restored_clean` true; the 5 unmutated E's are the 3 named as unproven plus `70442d38` (post hoc) and `038777f3` (covered). `destination: gate` 24 = 13 E + 11 (6 S, 2 P, 1 C, 1 D, 1 N), as section 8 says. Blind agreement 26 of 30 recomputed. Nothing reads `knowledge/reviews/` (`knowledge.py` reads the fixed path `knowledge/findings.jsonl`; `recorded.py` globs only `knowledge/agent-runs/*.jsonl`; no test or workflow globs `knowledge/`). `findings.jsonl`, the four safety files, `canon/` and `.beads/` untouched. No model name in any file, the commit message or the PR text except the attribution trailer and the agents-record `model` field (the recorder's schema). No "ruling". The handoff ends `Findings: NEEDS_MANUAL`. Every "Measure and report" and "Deliver" item of the bead is present; the one partial is cost per finding, given as agent-minutes and as tokens for millstone only, with the gap stated (section 10, section 13).

**Blocking (the master's run rule; repo usage of "owner" is the human throughout: `CLAUDE.md` "owner's rule", `CONTEXT.md:16`, ADR 0002, 0003, 0008, 0009).**
1. "The owner" names the implementing agent, so the agent's decisions read as the human owner's. Report `2026-12-06-claudiverse-triage.md:69` ("That the owner wrote the amendment"; the method says every Amendment 1 item is the crew's choice), `:74` ("The owner then went through all 166 lines" and changed 7 classes), `:77`, `:174` ("B3: owner:"), `:180` twice ("the owner's re-check", "the owner's check"), `:194` ("the code is the one the owner can mutate", ambiguous); method `-method.md:282` ("Facts the owner checked"); `HANDOFF-mill/fg5.md:12` ("the owner's re-check"). The same file uses "the owner" for the person at `:3`, `:159`, `:161`, `:196`, `:214`. Fix: write "millstone" (or "the implementer") wherever the agent is meant; keep "the owner" only for the person.

**Advisory.**
2. Truncated prose. Report section 5 "what" column (`:86`, `:88`, `:91`, `:93`, `:94`) and every section 8 bullet (`:147`-`:157`) stop mid-word ("NEEDS_", "temperat", "(C"). Fix: give the full sentence, or end each with "... (full text in the .jsonl)". [auto-mill candidate: no; it is in this PR]
3. Headline stronger than its evidence. `:22` says the 10 C's "add about 0.23 s"; section 5 and 13 say the runtimes are estimates, none written or run. Fix: "would add an estimated 0.23 s".
4. The class table at `:12` labels all 30 E "enforced already"; 27 were seen to fail under a mutation, 3 rest on reading. Fix: add "(27 proven by mutation, 3 unproven, section 2)" to the row or a note under the table.
5. `-method.md:240`, `:241` say "Committed script `draw.py ...`"; no `draw.py` or `check_schema.py` is in the repo (the header comment and report `:213` say so). Fix: "Script (in the run's scratch directory, not kept)".
6. Mutations file: 22 of 25 `command` values start with `-m pytest` (interpreter dropped), and one names a scratch path (`mut/water-mill/bin/watermill`). Fix: prefix `python` so the command is runnable as written, or say in report section 14 that `command` omits the interpreter.
7. `HANDOFF-mill/fg5.md:14` warns the record's `pr` may be wrong; the PR is #157, so the field is right. Fix: say so, or drop the bullet. (The record file has two lines with one key; `agentlog` keeps the latest, so this is harmless.)

**Smells:** none beyond the above that the baseline names for documents and data files.

Findings recorded by bolter: nothing (no finding filed). `watermill remember` for finding 1 (cause pending, tags bolter and wording) was denied by the permission classifier; not retried (owner's rule 2026-09-24). Sluice or tailrace may file it. This line is worded so that `landed.findings_waived` cannot read it as a waiver (the defect in `e9e73ea6`).

**Run record:** `/home/user/.mill-stage/water-mill/fg5/agent-runs/bolter-water-mill-fg5-aa661dbd4023.jsonl` (key session:47d0a30d-a4fb-55f2-8089-0b3b73fa401e:agent-aa661dbd402317407, role bolter, bead water-mill-fg5, pr 157, 23 tool calls, 151 s; metadata only).

## Sluice (2026-12-06)

**Verdict: approve_after_fixes.** The report is honest in outline, and its numbers mostly recount. It had one inconsistency in how a class was applied, one extrapolation that did not reproduce its own cell, the agent called "the owner", truncated cells, and claims that were stronger than their evidence. Each is fixed in this commit, and the report says what changed.

**Red before green.** Docs and data only. No code changed and no test was added.

**Bolter's blocking finding (the implementing agent called "the owner"): fixed.** The report, the method file and this handoff now say "millstone" or "the implementing agent" wherever the agent is meant. "The owner" now means only the person. The `.jsonl` uses "owner" for the person throughout, which is right.

**Bolter's advisories, all taken.**
- The truncated cells in sections 5 and 8 now carry the full text from the table.
- "Add about 0.23 s" now says the figure is estimated and that no check was written or run.
- The E row says how many are proven (27 seen to fail under a mutation, 3 unproven).
- "Committed script draw.py" was untrue. The scripts were not committed, because they read the scratch directory. The method now says so and gives each draw in full, and review reproduced both draws.
- The mutations file's `command` regained its interpreter (`.venv/bin/python`) on 24 lines, and section 14 says how to run it.
- The note about the `pr` field now says the PR is #157 and the field is right.

**Auto-mill beads filed:** none. Every follow-up here touches the gate, the crew text or water-mill's own `landed.py`, or is the owner's decision.

**Verified independently.**
- **The draws.**
  - Blind sample (seed 20261206): reproduced byte for byte.
  - `table-v1.jsonl` sha256: matches `858308bc...`.
  - Mutation sample (seed 20261207, over the 29 sorted E ids of v1): the same 15 and 10, in order.
- **Raw evidence for the mutations.** The raw files hold 24 of the 25 results. The 25th, `7ce462`, exists only as its line in the mutations file. Section 2 says so.
- **Re-run of 7 mutations** in my own copies of claudiverse (`476c87d`) and water-mill.
  - The draw: `Random(20261208)` took 6 of the sorted official 15 (`3157a416`, `60e6bba5`, `8eb10222`, `7ce462`, `715aeee6`, `ec8c706f`). I added `5455df0c` for the fingerprint step, since the draw had none.
  - Each check passed before the edit, failed after it, and failed on the named assertion. No collection or import error occurred.
  - After each run, `git status --short` was empty and `__pycache__` was deleted.
  - Five of the 7 break the lesson itself. Two (`8eb10222`, `715aeee6`) only edit the pinned string.
- **Three alternative breaks of my own.**
  - `60e6bba5` (own-kind value rounded to float32): caught by the named test.
  - `3157a416` (an rng-only move treated as declared): caught, but by a different test.
  - `715aeee6` (the page uses the device-pixel box without its check): **survived all 827 tests**.
  - So 1 of 3 survived, and the report now carries this.
- **Spot-check of 15 lines I had not seen.**
  - The draw: seed 20261209, 2 from each of N, P, S, C and D, then 5 more.
  - I would change 1: `2804ffde`, P to N, low confidence, because it measures the environment. I did not apply it; it stands as a disagreement.
- **All 10 C's.**
  - Red on day one: `8d87e71b`, and `e9e73ea6` until `landed.py` is fixed.
  - Green, run in my copy: `0a9da6` and `438d025e`.
  - Green by reading: the other six.
  - I changed no risk rating.
- **All 7 D's.** Each survivor is right and none is itself D.
- **The 3 unproven E's** are now named as unproven wherever a count of E appears.
- **Amendment 1, topics A, B, C, E and F** (36 ids).
  - B was applied unevenly. `e6631d03` moved from P to N, so P is now 32 and N 63. `bbd92e27`'s `also` moved from N to P. Both lines carry a `review_change` field.
  - In topic A, `15975d1d` (S) against `f75371` (N) is a close call, and I left it.
- **The numbers.**
  - Every table recounts from the `.jsonl`.
  - Agreement recomputed: 26/30 against v1, 25/29, 25/28, and 26/30 against the readers.
  - The lower bounds are 0.05^(1/n): 82% and 89%.
  - The C runtime sums to 0.233 s.
  - The cost was wrong in two places, both fixed. The total was 53.9 agent-minutes, so 0.32 a finding, not 0.33. The formula 31 + 0.25 n predicted 72.5 for claudiverse itself, against 53.9 measured. It is replaced by 26.1 + 0.17 n, derived from the measured phases. The extrapolations are now about 70, 95 and 61, labelled with their four assumptions, and both reviews are added to the cost.
- **The blind settlements.** `038777f3` and `d6fb816a` agree. I accept `edd44f` and `f75371` under Amendments K and A. I accept `715aeee6` as E by the letter of the method, with a standing reservation: its pin holds a string, not the page's behaviour.
- **The gate:** `make verify` on this tree: `942 passed`, `verify: passed`. `watermill validate`, run from a copy of this tree placed beside the sibling checkouts, exits 1. Its output is identical, line for line, to the same command on main. The refusals are the registered projects that have no checkout in this container (zimmy-life-tracker, hillel-programming, cheme-solver, zim-dashboard-demo-cell-1b, watermill-cell-template), and both `water-mill` and `claudiverse` report "synced files match canon".
- **Unchanged:** `knowledge/findings.jsonl`, the four safety files, `canon/` and `.beads/` (checked with `git diff --stat origin/main`). Claudiverse is still at `476c87d` with empty status.

**Not verified.**
- The 62 N homes beyond the 5 already checked against their home's text.
- The P `pinned_by` lines beyond those in my 15.
- The cost of the readers in tokens.
- The other three cells.
- `watermill validate`: see the gate line above.

**Lessons (plain text, not filed).**
- A source-text pin proves the text exists, not that the code uses it. An E held by a pin needs a mutation that keeps the text and breaks the use, before anyone relies on it.
- A cost extrapolation must reproduce the cell it came from before it is applied to another.
- An amendment that settles a reading gap must be applied by listing every id the gap covers, or it gets applied to the examples and not to their neighbours.

**For tailrace.** Docs and data only. The run records for bolter and sluice are in `knowledge/agent-runs/`. Review time: 13.6 minutes of wall clock (20:07:46 to 20:21 UTC), plus the 5.1-minute blind read counted earlier.

## Tailrace (2026-12-06)

Tailrace confirmed CI on the final head and did not merge; the master session merged. This section was written by the crew's orchestrator after the merge.

**LANDED** PR #157 squash-merged by the master session at df8236de891debe98b09c4ea56f3f97db0a02d48 (verified head 0dc79db, check run `verify` 146233725512 success; main had gained nothing since the head was cut). Bead closed by bead line on `claude/fg5-beads`. Three stale counts in the report (sections 12 and 13) and one sentence in section 2 were corrected, and the master's spot-check added as section 2a, in the docs pull request that carries this line.

Findings: NEEDS_MANUAL
