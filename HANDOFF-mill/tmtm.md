# Handoff — water-mill-tmtm

## Millstone (2026-12-24)

**Where things stand**
- Branch claude/mill-followups-b, commit f41d8c8, pull request 339 (https://github.com/ziggyzims1-jpg/water-mill/pull/339). Not blocked.
- Gate passed on the final tree, in parts: 2457 collected, 2457 passed. crew commits: attempted 1 / accepted 1 / refused 0.

**What was tried and did not work**
- Dropping crewlog's `from .landed import FACTORY_PROJECT` as unused would have broken `cli._sweep_sessions`, which reached the name through `crewlog`. It now takes it from `landed`.

**Lessons for the graph**
- None new: f-20261224-1408fe78 covers the folder exemption, and the change does not make it false.

**Findings:** none -- nothing beyond what f-20261224-1408fe78 already says

**Seams**
- `crewlog.collect` (public) and `watermill agents sweep` (CLI), as in the pull request.

**Look here first**
- `landed.sources`, then the `setdefault(...).extend` in `crewlog.collect`.
- `landed.registry_problem` was left as a second registry load, so `sources` keeps the bead's two-value shape.

**Open questions for the human**
- None.

**Follow-ups worth a bead**
- `cli._sweep_sessions`: `known` is keyed by name, so a registered project called water-mill replaces the factory's path there. `sessionlog.repo_name` then names factory sessions from the folder name instead. Not changed here.
- Two notes under the name water-mill that resolve to one bead id share an agentlog key, and each sweep would append both again.

## Bolter (2026-12-24)

Reviewed f41d8c8 (pull request 339) against main. The bead's own diff is `watermill/landed.py`, `watermill/crewlog.py`, one line of `watermill/cli.py` and `tests/test_crewlog.py`; the qycd note and run records were not reviewed.

- **Sources used:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0001 to 0018, by title; none bears on this change), `CLAUDE.md`, `docs/MASTER-RULES.md`. **Missing:** `CONTRIBUTING.md`.
- **Blocking:** none.
- **Advisory:**
  1. Outside the diff, already on main, reproduced: `recorded.collect` (`watermill/recorded.py`, lines 384 to 394) still has the fault this bead fixes. It does `found[name] = read_dir(directory)`, so a registered project called water-mill replaces the factory's recorded lines. With one line in the factory and an empty `knowledge/agent-runs/` in the project it returned 0 lines; without the project, 1. Fix: `found.setdefault(name, []).extend(read_dir(directory))`, and a test like the new one in `tests/test_crewlog.py`. `landed.sources` does not fit there: it lists handoff folders. This bead is itself labelled `auto-mill`, so a follow-up is filed normally and not auto-run.
  2. Judgement, documentation only: the module docstring of `watermill/crewlog.py` says `landed.py` owns the LANDED, Tailrace and waiver parsing; it now owns the list of handoff folders too. Fix: add that to the sentence.
- Checked: `tests/test_crewlog.py` and `tests/test_landed.py`, 103 passed; ruff clean on `watermill/` and `tests/test_crewlog.py`. The full gate was not run here.
- **Findings:** none -- no blocking finding, and f-20261224-1408fe78 already holds the folder rule.
- **Run record:** `/home/user/.mill-stage/water-mill/tmtm/agent-runs/bolter-water-mill-tmtm-aaa5dc5b1f8c.jsonl`, for sluice to commit.
- **What failed:** nothing.

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** The change does what the bead asks. One docstring fix pushed: a32ed2d.

- **Scope:** `landed.sources` is used by both `landed.read` and `crewlog.collect`; the factory is exempt by its folder. The one `cli.py` line only follows the moved name. No off-limits file, no `knowledge/findings.jsonl`. The qycd note and run records ride here on purpose. Existing tests are unedited.
- **Red before green, reproduced:** the new `tests/test_crewlog.py` on 1505d08 gives 2 failed (the two new tests), 26 passed.
- **Bolter:** no blocking finding. Advisory 2 (the `crewlog.py` docstring) fixed in a32ed2d. Advisory 1 confirmed, not fixed, see below.
- **Verified:** guard and lint pass; 1057 tests in the affected files pass. The whole gate was not run here on a32ed2d; the `verify` check on it is green.
- **Mutations, five, all caught:** exemption by name; no exemption; `collect` overwriting instead of extending; the registry error not caught; the factory not first.
- **Outputs compared** between 1505d08 and this branch in scratch roots with the registry absent, broken, and with one present and one missing project: `review --lag` and `agents sweep --dry-run --no-sessions` are identical, and "Registry not read" still prints for the first two.

**Found and not fixed** (all need a registered project called water-mill; files this bead does not name; the orchestrator files one ordinary bead)
- `recorded.collect`: the project's recorded lines replace the factory's (reproduced: 1 line without the project, 0 with it).
- `cli._sweep_sessions`: `known` is keyed by name, so the factory's path is lost and `sessionlog.repo_name` falls back to the folder's name (reproduced: a session in the root of a factory folder called `factory` is named `factory`, one in its subfolder `x` is named `x`).
- `agents sweep`: when a note in each folder resolves to the same bead id and the two records differ, every sweep appends both again (reproduced: 2, 4, 6 lines). This change makes it reachable, because before it only one of the two notes was read. It needs the same bead id in both repositories, so it does not hold the merge.

**Auto-mill beads filed:** none; this bead is itself auto-mill.

**Findings:** none -- no code fault was fixed and no mutation survived; f-20261224-1408fe78 already holds the folder rule

**What failed:** the first `review --lag` comparison was refused for want of a findings file in the scratch roots, so it proved nothing; it was run again with an empty one.

crew commits: attempted 1 / accepted 1 / refused 0

## Tailrace (2026-12-24)

**LANDED** Pull request 339, squash commit c79bf4ffeb4aaab5c37208b451efb1f9a9179d5b from head a32ed2d759097719872c5025e6ed7b32543feeb0. The master session merged it; this run confirmed it by a read and merged no pull request.

- Bead close: `✓ Closed water-mill-tmtm — Share one handoff source list between landed.read and crewlog.collect: Merged in PR #339`, with no auto-export warning. The import before it said `1 stale skipped`.
- Merging main into the session branch had no conflict and left `.beads/issues.jsonl` equal to main's.
- auto-mill: none for this bead. water-mill-qrwz (P4, not auto-mill) holds the three faults sluice lists.
- By hand: the session docs pull request.

**Findings:** none -- landing taught nothing new; f-20261224-1408fe78 already holds the folder rule

crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main, the bead close and the docs commit, counted as made after this note; see the report if one was refused)
