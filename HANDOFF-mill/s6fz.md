# Handoff — water-mill-s6fz

## Millstone (2026-12-24)

**Where things stand.** Pull request 330 (https://github.com/ziggyzims1-jpg/water-mill/pull/330), head b15b9eb, branch claude/mill-followups-a. Tests only, in `tests/test_registry.py`. The gate ran in parallel parts (guard and lint, then four test shards), not as one `make verify`: collected 2439, passed 2439, 334 s. The changed file as the runner sees it: 72 passed, no skips. No check-run on the head had appeared when last looked. Not blocked, not merged, bead left in progress.

crew commits: attempted 1 / accepted 1 / refused 0

**What was tried and did not work.** Nothing was abandoned.

**Lessons for the graph.** None new: the lesson (six text items are needed) is already f-20261223-c4cb6d7f, which is on claude/mill-fixes-z-findings and was not on main, so no supersede was proposed.
**Findings:** none -- the one lesson is already recorded.

**Seams.** `watermill validate` with a registry, and `watermill doctor app` with a contract: exit code, the refusal line, files unchanged.

**Evidence (red before green, by mutation).** One `sorted` at a time replaced by `list` in a second worktree; `tests/test_registry.py` and `tests/test_contract.py`, hash seeds 0 to 19. Red with the new tests, then with the base's: contract 20, 12; registry top level 20, 13; project entry 20, 2; unmutated 0, 0.

**Look here first.** The three six-key cases in the two parametrised lists. The older `zz, aa` cases still go red or green by seed; only the six-key ones hold the sort.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None.

## Bolter (2026-12-24)

Reviewed pull request 330 at b15b9eb, the bead's one file (`tests/test_registry.py`, +18 lines). Report-only: nothing pushed or edited.

**Sources.** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0001 to 0018, by title; none governs these tests), `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Blocking: none.** The expected values are literals, the cases go through the command line, and the red is shown by mutation, as `CODING_STANDARDS.md` asks. The c8jj note and its run records in the pull request are directed.

**Advisory**
- Possible Mysterious Name, `tests/test_registry.py:327` and `:352`: `test_unknown_registry_keys_that_are_not_text_are_refused` and `test_unknown_contract_keys_that_are_not_text_are_refused` now hold six-key cases whose keys are all text (the `zz, aa` cases already did not fit). Fix: rename to `test_unknown_registry_keys_are_refused_in_order` and `test_unknown_contract_keys_are_refused_in_order`. Not an auto-mill candidate: a rename only.

**For sluice.** Millstone's section says the bead was left in progress; `bd show` here says open.

**Checked.** Without editing any code, the set expression behind each of the three sorts, rebuilt in a small script with the six keys: under hash seeds 0 to 19 none came out sorted (0 of 20 for each), which agrees with millstone's 20 of 20 red. `ruff check` on the file: clean. **Not verified:** the tests themselves (not run), the mutations as millstone ran them, the counts for the base's tests, the gate, the runner-like shape, CI (`verify` was in progress on the head).

**What failed.** Nothing; no call was refused. `recall --detail f-20261223-c4cb6d7f` finds nothing in this session's findings worktree; the finding is on claude/mill-fixes-z-findings, as millstone says.

**Findings:** none -- no blocking finding, and f-20261223-c4cb6d7f already holds the lesson.

**Run record:** in `/home/user/.mill-stage/water-mill/s6fz/agent-runs/`, the file whose name starts `bolter-water-mill-s6fz-`.

## Sluice (2026-12-24)

**Verdict: approve**, pull request 330 at b15b9eb, as it stands. Nothing pushed. The three six-key cases do what the bead asks; `tests/test_registry.py` is the only file of the bead that changed, no code did, and nothing off limits is touched. The other bead's note (`c8jj.md`) and its run records are directed.

crew commits: attempted 0 / accepted 0 / refused 0

**Red before green, reproduced.** One `sorted` at a time replaced by `list`, each in its own worktree cut from b15b9eb, the unknown-key tests of `tests/test_registry.py` (13) under hash seeds 0 to 19. Every one of the 80 runs was checked to import that worktree's own `watermill/contract.py` and `watermill/registry.py`.

| Sort removed | Red | The six-key case itself red | An older case red too |
|---|---|---|---|
| `_reject_unknown` (contract) | 20 of 20 | 20 | 12 |
| `Registry.load`, top level | 20 of 20 | 20 | 13 |
| `Registry.load`, project entry | 20 of 20 | 20 | 2 |
| none | 0 of 20 | 0 | 0 |

The last column agrees with millstone's counts for the base's tests; the base's file itself was not run again.

**Gate on b15b9eb, in shards** (guard and lint, then every collected test in four parts), not one `make verify`: collected 2439, passed 2439, 299 s. The changed file as CI's runner sees it: 72 passed, no skips.

**Bolter.** No blocking finding. Its advisory (two test names that say "not text" over cases whose keys are text) is right and left alone: the misfit was there before with the `zz, aa` cases, the comment above the first list says what the six-key cases are for, and a rename would cost another CI run and gate for no change in what is caught. Rename them when those tests are next edited.

**What failed.** The first version of my counting script showed 0 for the six-key case of the project entry: it cut the failure line at ` - `, which that case's id contains. Corrected and run again; the table is the second run. The red and green counts were the same both times.

**Not verified.** CI on the head: `verify` was still in progress at the last look. Tailrace must see it green.

**For the lander.** Millstone says the bead was left in progress; `bd show` here says open.

**Auto-mill beads:** none. **Follow-ups:** none.
**Findings:** none -- no fix was pushed and no mutation stayed green.

## Tailrace (2026-12-24)

**LANDED** (MERGED). Pull request 330 was squash merged as 5cdf74141b816474435b406c2b3ed6a50bdde033 on main, from head b15b9eb4ea0a2c4d1f65e0b4a41c6be80e97f5dd. The master session merged it and says it did so with the owner's leave; this run merged nothing. An earlier tailrace run did final checks only. Read here before anything else: the pull request is merged with that sha and head, and the one check-run on the head, `verify`, is completed and successful (https://github.com/ziggyzims1-jpg/water-mill/actions/runs/51573446602/job/159397502234).

**Bead.** `bd close` said: `✓ Closed water-mill-s6fz — Make the unknown-key tests catch a lost sort on every run: Merged in PR #330`. No auto-export warning. Main's bead file was imported first (224 issues), and the merge script reported this bead as the only changed id.

**Merge into the session branch.** Main was merged into claude/mill-followups-a before anything was written; no conflict. It brought in `knowledge/findings.jsonl` from main.

auto-mill: none.

crew commits: attempted 3 / accepted 3 / refused 0 (this run: the merge of main, the bead close, this note with the run records; counted as made when the push succeeds).

**Findings:** none -- landing taught nothing new, and f-20261223-c4cb6d7f, on main since pull request 321, already holds the lesson.

`review --lag` (read from the worktree that holds this note) does not list water-mill-s6fz. It lists 11 other beads (736, 7k7, z9a6, 1lb4, 6yk9, c8jj, gwuf, hv5j, keke, y3t, z3l3), which this run did not touch, and says six registered checkouts were not found and so not checked.

**Left by hand.** The two test names that no longer fit all their cases stay as they are; the master agrees. No follow-up was filed. The session docs pull request is the orchestrator's.
