# Handoff — water-mill-fg5

## Millstone (2026-12-06, phases A to C in one run, directed for this run)

**Where things stand.** Branch `claude/fg5-claudiverse-triage`, one PR to main. Deliverables are all under `knowledge/reviews/` (`2026-12-06-claudiverse-triage.md`, `.jsonl`, `-mutations.jsonl`, `-method.md`), plus a one-line mention in `knowledge/README.md` and a one-line correction in `docs/AI.md` (findings.jsonl is no longer "the only one committed"). `knowledge/findings.jsonl`, the four safety files, `canon/` and `.beads/` untouched; nothing in claudiverse changed (HEAD 476c87d, status empty) and the throwaway copy is deleted. This is a report: there is no code and no new test, so "Red before green" is docs-only.

**Results.** 166 findings in scope (140 own, 26 also-in). Final: E 30, C 10, P 33, N 62, S 24, D 7. Mutation proof: 15 of 15 official E's failed as named, 25 of 25 with the extension, 1 more post hoc; 3 E's unproven. Blind agreement 26 of 30 (25 of 29 without a worked example that leaked into the sample).

**What was tried and did not work.**
- The first method text left 15 gaps (reader-notes A to O); five slice readers settled them five ways. Amendment 1 settles them once, after the slices and before the table, in the method file.
- A worked example of the method (`2d880ef5`) was in the blind sample, although the method said none was: section 6 of the method said no example id was in the blind sample, then named `2d880ef5` in a closing parenthetical as a shape. That sentence was the leak. The blind reviewer noticed.
- The slice readers ran no test and took 8 to 11 s a finding; the owner's re-check was a script (31 grep/ls commands re-run, every E's assertion located) plus reading, not a second classification. It changed 7 of 166 classes. Say so; do not read "166 classed" as "166 verified".
- Mutations were each aimed by the reader at the assertion they found. All of them bit, which says the 25 checks are alive, not that every lesson is fully guarded (`303101fd`: `main()`'s exit-code pass-through is not pinned).
- The agent-run record (`knowledge/agent-runs/millstone-water-mill-fg5-*.jsonl`) was made before the PR existed, with the PR number predicted from the latest open number plus one (157); if the PR got another number the `pr` field in that file is wrong.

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

Findings: NEEDS_MANUAL
