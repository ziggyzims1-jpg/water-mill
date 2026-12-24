# Handoff — water-mill-y3t

## Millstone (2026-12-24)

**Where things stand.** Branch `claude/mill-fixes-u`, head 929cb64, PR #312 (https://github.com/ziggyzims1-jpg/water-mill/pull/312). Not blocked. Gate sharded in 4 on that head: guard and lint green; 2178 collected, 51+659+768+700 = 2178 passed, normal (489 s) and runner-like (462 s). CI not read by me. `docs/STATUS.md` not changed: I judged that no position moved.

**Decisions.** `landed.py` reads `HANDOFF-mill/` under the factory root (the bead's first option). Folder and project name live there; `crewlog.py` imports them, and keeps its own source list, so nothing is counted twice. No folder is silent. `--record` beside `--lag` or `--check` exits 3. Default `--lag-since` kept: with the findings of every findings branch joined in a scratch root, nothing lags even from 2000-01-01. Waiver rule unchanged.

**Real output, on this tree (2026-12-23 and again 2026-12-24).** Before (base code): `review --lag` printed only "Checkout not found, so not checked: ..." (six projects), exit 0; `--check` "knowledge sweep last run 15 days ago", exit 0. After, `main`'s findings file (`review --lag`, exit 0): 15 beads, all `[water-mill]`; `--check` exit 0. Why each is there (its findings are on an unmerged branch, found by `git show` of each findings branch):

- `claude/mill-easy-n-findings` (PR #283): water-mill-271, nkq, t30, zs3 (landed 2026-12-22)
- `claude/graph-s-findings` (PR #302): 42ux, bdr3, j0nn, zg23 (2026-12-23)
- `claude/mill-fixes-q-findings` (PR #297): 6be, c3d8, tgj
- `claude/mill-fixes-z-findings` (no open pull request seen): qv5q
- `claude/mill-fixes-u-findings` (this session, no pull request yet): 736, 7k7, z9a6

With `$FW`'s findings file over this tree (scratch root holding this tree's notes): 12 beads, the list above less 736, 7k7 and z9a6. With `--root $FW` itself: 11, those 12 less qv5q, whose note that worktree does not hold. All exit 0, `--check` 0. So merging this session's findings pull request clears three, not the other twelve. With all five branches' added lines joined in a scratch root, `--lag` listed none.

**`--check` will go red.** It is 0 today only because of the 2-day grace. `review.check_line` with the date set, over `$FW`'s file: 2026-12-25 code 1 (271, nkq, t30, zs3), 2026-12-26 code 1 (all 12). That is what the docs promise, and matches the ruling that a bead stays listed until a person merges.

**Session start.** `sync-factory.sh` prints the lag: on this tree it goes from 1 line to 23 (the missing-checkout line included); with nothing lagging it gains none.

**What was tried and did not work.** Reading the folder alone listed `water-mill-r3j-6` and `water-mill-6zn-second-half`, ids no bead has: a colon after "Handoff" and a closing bracket in the title. Fixed in `_TITLE`. Importing the two constants as `landed.X` in `crewlog.py` broke `cmd_agents`, which reads `crewlog.FACTORY_PROJECT`; import the names.

**Seams.** `watermill.cli.main` (output, exit code, disk); `watermill.review.sweep` (which beads lag, with a set date); `watermill.landed.parse` (the id from a title). Red: new tests on the base `watermill/`, 11 failed, 198 passed.

**Findings:** f-20261223-87e05854 (proposes superseding f-20261208-6e04b0c9), f-20261223-4fb18390 (proposes superseding f-20261117-e9e73ea6), f-20261223-1643d5b4 (in the session's findings pull request; written, not committed by me)

**Look here first.** `landed.read` and `_TITLE` in `watermill/landed.py`.

**Open questions for the human.** None.

**Follow-ups worth a bead.** `review --check --lag` prints the list and exits 0, so the check is silently dropped. f-20261206-4a858e48 describes the same fixed waiver fault and was left. `agents sweep` rows stored under the three old title ids (two landed notes and `water-mill-fwm.6-water-mill-part`) would stay beside the clean ones (not checked).

crew commits: attempted 1 / accepted 1 / refused 0

## Bolter (2026-12-24)

Reviewed 929cb64 (PR #312) against main's merge-base. `HANDOFF-mill/736.md` and the 736 run records left out, as told.

**Sources.** Used: `CODING_STANDARDS.md`, `docs/adr/`, `CONTEXT.md`, `CLAUDE.md`, `docs/MASTER-RULES.md`, the smell baseline. Missing: `CONTRIBUTING.md`.

**Blocking: none.**

**Advisory** (judgements)

1. Possible Duplicated Code, `watermill/landed.py:262-282` (`read`) and `watermill/crewlog.py:158-182` (`collect`): the source list, the `RegistryError` pass and the "missing unless it is the factory" test are now the same loop twice. Fix: `landed.sources(root)` returning the readable `(name, checkout, directory)` list and the missing names, called by both. [auto-mill candidate]
2. `starter/files/docs/START-HERE.md:1024-1028` says `review --lag` reads `brain/handoffs/mill/` at the registry's path and does not mention the factory's own `HANDOFF-mill/`, which the shipped code now reads too. Fix: one clause.
3. Not new here: `landed.read` passes over a broken registry without a word, so `--lag` lists the factory's beads and does not say that no checkout was read. The new test `test_the_factorys_notes_are_read_without_a_usable_registry` pins the reading, not the silence. Near `CLAUDE.md`'s "Silence is a failure mode"; whether to report it is a choice for a bead, not this one.

**Checked by me.** `review --lag` in a worktree of 929cb64: 15 beads, exit 0, the same list as Millstone's; every landed note's id is in the bead file. The commit's trailers and the refusal's exit code follow the rules. Not run: the test suite, the gate, the red-on-base claim, the 2026-12-25 `--check` claim. CI `verify` was still in progress when read.

**What failed.** Nothing. The `recall --diff` answer was wide (65 matches), so it was asked again by words.

**Findings:** none -- no blocking finding, and the lessons on these files are already recorded by Millstone.

Run record: `/home/user/.mill-stage/water-mill/y3t/agent-runs/bolter-water-mill-y3t-a5e21d2b1f05.jsonl`

crew commits: attempted 0 / accepted 0 / refused 0

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** Head 2d69a70 (one commit on 929cb64). It does what the bead asked by its first option, and refusing `--record` beside `--lag` is a few lines. No fence path, no off-limits file; the 736 handoff and run records ride along.

**Red before green.** Reproduced: the PR's three changed test files over main's `watermill/` gave 11 failed, 198 passed, the same tests the PR lists.

**Found and fixed (2d69a70).**
- Regression in `landed.bead_of`: dropping the title's closing bracket lost an id written inside it. `# Handoff — Fix the till (demo-abc)` resolved on main and became `fix-the-till`. The bracket is now read when nothing before it is a known bead. No real note has this form; it was found by trying titles.
- `landed.read` exempted the factory by name, so a registered project called `water-mill` with no checkout went unreported (main reported it). It now compares the folder. With such a project present, both note folders are read, once each.
- Bolter's advisory 2: one clause in START-HERE.

**Mutants.** Each turned a test red: bracket always read, factory reported missing, missing checkout never reported, bead file not loaded, broken registry returns nothing, `--check --record` not refused, colon not accepted, exemption by name.

**Bolter.** No blocking finding. Advisory 1 (the same loop in `landed.read` and `crewlog.collect`) and 3 (a broken registry passed over in silence) are proposed as beads, not done. No auto-mill bead was filed by me: the orchestrator files them.

**`--record` with `--check`.** No caller in scripts, canon, docs or the workflow passes both. The documented cron line uses `--check` alone.

**Real output on 2d69a70, run 2026-12-24, `main`'s findings file.** `review --lag`: exit 0, 15 beads, all `[water-mill]`: 271, nkq, t30, zs3 (landed 2026-12-22); 42ux, 6be, 736, 7k7, bdr3, c3d8, j0nn, qv5q, tgj, z9a6, zg23 (2026-12-23); then the six registered projects as `Checkout not found`. `review --check`: `knowledge sweep last run 16 days ago`, exit 0. With `$FW`'s findings file over this tree's notes: 12 (without 736, 7k7, z9a6), exit 0. `review.check_line` with the date set: 2026-12-25 code 1 (271, nkq, t30, zs3); 2026-12-26 code 1 (15 with main's file, 12 with `$FW`'s). So `--check` goes red on 2026-12-25 unless a person has merged #283, which holds the findings of those four.

**Gate on 2d69a70**, sharded in 4: guard and lint green; 51 + 630 + 824 + 677 = 2182, the collected count; normal 443 s, runner-like 431 s. `main` moved by bead syncs only, so it was not merged in.

**CI on 2d69a70:** `verify` completed, success (2026-12-24 00:41 UTC).

**What failed.** One call was refused by the git guardrail, because I had put a needless `git stash list` in it. Nothing in that call ran. I dropped the stash command and made the edits, which did not need it, as separate calls.

**Findings:** f-20261224-0e6f996b (proposes superseding f-20261117-e9e73ea6), f-20261224-85699018, f-20261224-1408fe78. The first replaces Millstone's f-20261223-4fb18390, which I removed from the findings branch with its supersede line: it ended "a reviewer line no longer waives a landed bead", and one under a heading of its own, in a note with no Tailrace section, still does (water-mill-8qqq). f-20261223-87e05854 is true on this head and its supersede is honest.

**Follow-ups proposed.** One source list for `landed.read` and `crewlog.collect`; `--check --lag` drops the check; `--lag` says nothing when the registry cannot be read; stale `agents sweep` rows under old title ids (not checked).

**For the lander.** Nothing likely to conflict. This bead is cited by findings on `$FW`, so its own lag clears only when that pull request is merged.

crew commits: attempted 1 / accepted 1 / refused 0

## Tailrace (2026-12-24)

**LANDED** (MERGED). PR #312 is squash commit c7b170fdcf4f099af0ffe65c3e4cf491682b7ec5 on main, from head 101b6398ed85e03650ba03581883921ec08a6d99. The master session merged it (2026-12-24 00:53 UTC) and says it did so with the owner's leave; tailrace did not merge it. GitHub lists no review on the pull request.

**The head that landed.** Sluice approved 2d69a70. main then gained code (#310); the orchestrator merged main 3e29835 into the branch and pushed 101b639, and says the bead's own diff has the same patch id before and after. No agent reviewed 101b639 itself. As the orchestrator reports: a sharded gate on it was green (guard, lint, 2185 of 2185 passed, 454 s; the runner-like set was not repeated). Read by tailrace: CI `verify` and `sync` on 101b639 completed, success. An earlier tailrace run made final checks only and stopped before the merge; its record is in `knowledge/agent-runs/`.

**After the merge.** `bd close`, verbatim: `✓ Closed water-mill-y3t — Lag-check water-mill's own beads: register water-mill's HANDOFF-mill/ as a landed-handoff source: Merged in PR #312`. No auto-export warning. main was merged into `claude/mill-fixes-u` without conflict (e3bd826).

**Follow-ups** filed by the orchestrator: water-mill-tmtm (one source list for `landed.read` and `crewlog.collect`; labelled `auto-mill`, not run this session by the master's brief), water-mill-qycd (`--check --lag` drops the check), water-mill-lf9i (`--lag` silent on an unreadable registry), water-mill-rsbl (old title ids in `agents sweep` rows).

**By hand.** A person merges the findings pull request from `claude/mill-fixes-u-findings`; this bead stays on `review --lag` until then. water-mill-tmtm is waiting to be run.

**Findings:** f-20261223-87e05854, f-20261223-1643d5b4, f-20261224-0e6f996b, f-20261224-85699018, f-20261224-1408fe78, pushed on `claude/mill-fixes-u-findings` and not yet merged by a person. Landing itself added none.

`review --lag` (2026-12-24, exit 0, code of this tree). On this tree, main's findings file: 17 factory beads, y3t among them (the 16 before it plus this one). With the findings branch's file over this tree's notes, in a scratch root: 13, without 736, 7k7, y3t, z9a6. Six registered projects have no checkout here and were not checked.

crew commits: attempted 3 / accepted 3 / refused 0
