# Handoff — water-mill-1ov

## Millstone (2026-12-11)

**Where things stand:** PR #250, branch claude/1ov-5qb-find-the-factory-and-project-hook, head 5f245df. make verify 1662 passed 487 s; runner-like 1662 passed 471 s. Not blocked.

**Design (the master's decision, not the owner's):** scripts half only. Marker = the factory's own files (scripts/cloud-setup.sh + bin/watermill), not an env var or new file: a cloud environment's setup box cannot easily set a var, and a new marker file would need shipping and asking. A folder named water-mill is tried first on the one file it was always judged by (nothing new asked). Only the standalone-copy scan was name-dependent; in-place run, session-start.sh and sync-factory.sh derive the factory from their own path. Guide sentence narrowed; instruction to name the folder stays. init.sh warning left as is (still true: the crew looks at ../water-mill).

**Tried, did not work:** nothing abandoned. First draft required bin/watermill for the water-mill folder too; existing tests' fixture has none, so I kept the old one-file test for that name.

**Findings:** one lesson recorded (id in the report), in the findings pull request.

**Seams:** cloud-setup.sh run as a standalone copy with CLOUD_SETUP_ROOT (real entry point); same script run in place from a renamed checkout.

**Look here first:** is_factory in scripts/cloud-setup.sh.

**Open questions:** none.

**Follow-ups:** crew text half: "its sibling `$REPO/../water-mill`" and "`$WM` is `$REPO/../water-mill`" in all four crew agents (millstone.md lines 15 and 73, bolter.md 16 and 54, sluice.md 14 and 40, tailrace.md 21 and 38); a way to say $WM when the folder is named otherwise (e.g. the orchestrator hands it).

## Bolter (2026-12-11)

PR #250, head 5f245df, bead water-mill-1ov. Report-only; nothing pushed.

**Sources:** CODING_STANDARDS.md, docs/adr/ (0001-0018), CONTEXT.md, CLAUDE.md, the binding rules in docs/MASTER-RULES.md at 95910f5. Missing: CONTRIBUTING.md (none in this repo; not a finding).

**Blocking:** none. Checked: no bead or finding id in scripts/cloud-setup.sh or starter/files/docs/START-HERE.md; no model named; `set -euo pipefail` intact, no `|| true` added; commit is conventional (`feat(cloud-setup):`); no fenced or off-limits path touched; CONTEXT.md defines no term the diff misuses.

**Advisory (judgements):**
1. Style, CLAUDE.md:40: the added sentence is one unwrapped ~230-column line inside a paragraph wrapped near 80. Fix: rewrap to the paragraph's width.
2. Wording, starter/files/docs/START-HERE.md:176: "no longer needs the name" is history a newcomer never saw. Fix: "The cloud setup script does not need the name: ...".
3. Possible Duplicated Code, tests/test_cloud_setup.py:412-413: `aaa-other` builds `bin/watermill` by hand, repeating `_rename_factory`'s last step. Fix: a small `_add_entry_file(dir)` used by both.
4. Two factory predicates, scripts/cloud-setup.sh:65-67: `is_factory` (two files) beside the one-file check for `water-mill`. Deliberate and commented (keeps today's fixtures and setups unchanged); noted only so a later reader does not "fix" it into one.
None marked [auto-mill candidate]: all are a line or two, not worth a bead.

**Findings:** none -- no blocking finding, so no repeatable trap to record.

**Run record:** knowledge/agent-runs/bolter-water-mill-1ov-a14d0cc9861e.jsonl (staged at /home/user/.mill-stage/water-mill/1ov/agent-runs/), line quoted in the report.

## Sluice (2026-12-11)

**Verdict: approve_after_fixes.** PR #250, new head 3f1a32e (was 5f245df). The change does what the bead asks for the scripts' half (the master's decision, shown to the owner, who answered on 2026-12-11: "Those calls are fine, keep going"; not an owner ruling): a standalone copy of scripts/cloud-setup.sh finds the factory under CLOUD_SETUP_ROOT by scripts/cloud-setup.sh plus bin/watermill; a folder named water-mill is still tried first on the one file, so nothing new is asked of a working setup. In-place runs, session-start.sh and sync-factory.sh derive the factory from their own path (read, confirmed). No off-limits path touched; init.sh warning unchanged and still true.

**Red before green:** reproduced. The base script with the PR's tests: test_a_standalone_copy_finds_a_factory_whose_folder_is_not_named_water_mill fails (make never called, so make.calls is missing: FileNotFoundError on the asserted line, not an assertion message as the PR body words it; same failure).

**Mutation tests (is_factory scan):** dropping the water-mill-first branch: 2 fail (good). Emptying the scan loop: 1 fails (good). Dropping the bin/watermill half of is_factory: ALL GREEN, a gap (a project with its own scripts/cloud-setup.sh would be taken for the factory). Removing the loop's break (last factory by name wins, against the comment's "first by name"): all green, gap not fixed (two non-water-mill factories under one root is an edge case; recorded).

**Fixed (8eb60c7):** new test test_a_project_with_its_own_cloud_setup_script_is_not_taken_for_the_factory (decoy aaa-project with only scripts/cloud-setup.sh; fails on the bin/watermill mutation, passes on the PR); bolter advisories 1-3 applied as trivial and in scope: CLAUDE.md sentence rewrapped, guide "no longer needs" -> "does not need", helper _add_entry_file replaces two hand-built bin/watermill. Advisory 4 (two checks in cloud-setup.sh) left as is, deliberate. **Merged origin/main** (135de99, beads jsonl only) as 3f1a32e, ordinary merge.

**Bolter blocking findings:** none to fix or rebut. **Auto-mill beads:** none filed (no clear smell left). Crew-text half: the orchestrator's deferred bead, not filed here.

**Gate on 3f1a32e:** make verify 1663 passed, 547 s; runner-like (runner_path, CI=true, empty HOME, own TMPDIR) 1663 passed, 544 s, no skips. Run concurrently, so each is slower than alone.

**Findings:** f-20261211-cfd09deb (decoy test for a commonly named file; --destination gate), f-20261211-9b2f52f9 (first-by-name claim untested), in $FW, cause pending.

**Run records:** sluice-water-mill-1ov-a05744d06c22.jsonl and the bolter's bolter-water-mill-1ov-a14d0cc9861e.jsonl staged in agent-runs/ here (not committed: cloud mode, tailrace commits after merge).

**crew commits: attempted 2 / accepted 2 / refused 0** (8eb60c7 fixes, 3f1a32e merge).

**For the lander:** PR head moved to 3f1a32e; CI runs on it. Nothing else pending.

## Tailrace (2026-12-11)

**LANDED** PR #250, bead water-mill-1ov. Merge commit f563d7aa7b35148c14806a446913e2ab8090ddfa on main.

- Tailrace ran the final checks at head 3f1a32eac38f23e96422470b972d7affc8741971 (verify check green, every check run completed and successful in an earlier launch of this session).
- The master merged the pull request as f563d7a, at that verified head. Tailrace did not merge it, and resolved no conflict.
- Tailrace closed the bead: `bd close water-mill-1ov --reason "Merged in PR #250"` printed `Closed water-mill-1ov -- Starter: scripts/cloud-setup.sh finds the factory only in a folder named water-mill: Merged in PR #250`, after importing main's bead file (179 issues). No auto-export warning. `beads_merge.py` reported `changed ids: water-mill-1ov` and the file diff is 1 line.
- The bead-file change is commit 17bae38 on the session branch, carried to main by the repository's beads-sync workflow (never in a pull request).
- Decision recorded in this note stays as worded: the master's choice, shown to the owner, who answered on 2026-12-11 "Those calls are fine, keep going".
- auto-mill: none (sluice filed none; the crew-text half is the orchestrator's deferred bead, not filed here).
- Merge of origin/main into the session branch was left to the orchestrator, per the launch brief.

**Findings:** f-20261211-cfd09deb and f-20261211-9b2f52f9, recorded by sluice in the findings worktree, cause pending; the findings pull request is the orchestrator's and stays open for the owner, so `review --lag` lists this bead until it merges. Landing taught nothing further.

**Run records:** knowledge/agent-runs/ holds the bolter's, sluice's and tailrace's records for this bead (millstone wrote none).

**crew commits (tailrace): attempted 2 / accepted 2 / refused 0** (bead close, handoff and run records). One call was refused by the permission system: a detached worktree off the session branch with `git merge --no-commit --no-ff origin/main`; not retried, as the brief said not to merge main.
