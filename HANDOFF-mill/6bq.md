# Handoff — water-mill-6bq

## Millstone (2026-12-25)

**Where things stand.** Pull request 373 (https://github.com/ziggyzims1-jpg/water-mill/pull/373), branch `claude/mill-batch-b`, head `e8278f81757157d3a845a464a375339be8e10a74`, base `a89d58b`. Not blocked. Guard and lint green; 2670 collected, all passed, in four shards, normal (539 + 802 + 624 + 705) and runner-like (the same counts). Both gate runs ran at the same time. CI on the pull request not looked at.

**What changed.** The README heredoc in `scripts/make-example.sh`: step 3 is plain `add`, `validate`, `doctor`, with "skip the first command" after `init.sh --example`; a paragraph names what the canon copy adds and when beads-sync.yml acts. Three tests in `tests/test_make_example.py`.

**What was tried and did not work.**
- The `gmake` sentence was not added: the practice project's Makefile has no version check, and every `make` on its README runs that Makefile, so "type gmake wherever this page says make" would claim a need that is not there. Not run on a make 3.81 (none here).
- `init.sh --example` itself was not run by hand; its two commands (`add --no-sync`, `sync example --local`) are run by a test, and `tests/instance/test_init_script.py` is in the gate.

**Lessons for the graph.**
- A step written for the practice project must also be read as it runs after `init.sh --example`.
- `add` on a checkout with no git remote takes the local route (proposed as a supersede).

**Findings:** f-20261225-41b078b9 (supersedes f-20261208-cea71ea9), f-20261225-26ed0b8a (in the session's findings pull request). Not committed by me.

**Seams.** The written README read from disk; `add`/`validate`/`doctor` against a factory root with `canon/`, using the README's own command lines; what `add` adds to git against the names the README gives. Red on `a89d58b`: the three new tests failed (3 failed, 35 passed).

**Look here first.** `test_the_readme_names_every_file_registering_adds`: a file passes if a backticked name equals it or is a `.`-folder that holds it. A new canon file outside the named folders makes it fail, which is the point.

**Commits.** crew commits: attempted 1 / accepted 1 / refused 0.

**Left in place.** The scratch worktree `/tmp/claude-0/s/300885355585/scratchpad/wt-6bq-red` holds a copied test file, so it cannot be removed without force.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None found. `scripts/init.sh`'s `add --no-sync` then `sync --local` is still right (it shows each step); `starter/files` and `docs/ONBOARDING.md` use `--no-sync` with no false reason seen in the passages read.

## Bolter (2026-12-25)

**Sources.** Used: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0004, 0006, 0009, 0010 bear on this), `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Read.** `a89d58b..e8278f8`: `scripts/make-example.sh`, `tests/test_make_example.py`. The previous bead's handoff and run records also in the diff against main were not reviewed.

**Blocking:** none.

**Advisory.**
1. The proposed supersede drops something still true (findings worktree, not the diff). f-20261208-cea71ea9 also says `add` exits 1, project registered, when there is no `gh` (or a remote that is not `origin`). `cmd_add` in `watermill/cli.py` still does that for a checkout with a remote, and `docs/ONBOARDING.md` section 1 says so. f-20261225-41b078b9 opens "In a git checkout with no git remote", so its exit 1 clause covers only that case. Superseding is right, the replacement is too narrow. It is uncommitted: remove it and its supersede line and record a wider sentence (proposed in Bolter's report).
2. Possible Mysterious Name / parsing by fragments: `_readme_commands` in `tests/test_make_example.py` splits `<this directory>` in two and the test puts it back with `"<this"` and `"directory>"`. Fix: replace the placeholder with the path before splitting. Not worth a bead.

**Checked by hand.** In a scratch factory root holding only `canon/`: `make-example.sh`, then the README's three commands. `add` exit 0, 77 files in one commit, every one covered by the new paragraph; `doctor --gate` exit 0; `validate` said the example matches canon but exited 1, because that scratch root is not itself synced (my setup, not the README). The three new tests pass. `beads-sync.yml`'s trigger and effect match the paragraph. No bead or finding id added in `scripts/`.

**What failed.** A first try of `add` was refused (exit 3): I had written the scratch registry's `projects` as a mapping. `init.sh --example` was not run. The full gate was not run (not Bolter's step).

**Findings:** none -- the one lesson here is the correction to millstone's own uncommitted line, which belongs in that line.

**Run record.** In `agent-runs/` beside this note, file name starting `bolter-water-mill-6bq-`.

**Left in place.** `/tmp/claude-0/s/300885355585/scratchpad/bolt6bq` (scratch example and factory root).

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Head `3aaf46580cc6` (one commit of mine on `e8278f8`). The README says what registering adds, and its commands work after `make-example.sh` alone and after a real `init.sh --example`. CI's `verify` on that head: success (07:00:34 to 07:17:37 UTC).

**Scope.** Only `scripts/make-example.sh` (its README) and `tests/test_make_example.py`, plus the previous bead's note and run records, by design. No bead-file line changed, no fenced or off-limits path, no bead or finding id in `scripts/`. `init.sh` is unchanged.

**Red before green.** The final test file on `origin/main` (`39d49b7`): 4 failed (millstone's three and my new one), 35 passed.

**Bolter.** No blocking finding. Advisory 1 (the supersede dropped a true clause): the two uncommitted lines removed from `$FW` by an edit of the file, and a wider one recorded. Advisory 2 (split placeholder): fixed.

**Found and fixed (`3aaf465`).**
- The README said "nothing has been run in Codex", false since 2026-12-09, and that what a Codex user does about the preflight is "not settled", though `doctor` takes `--agent codex`. It now uses the sentence `docs/ONBOARDING.md` uses, and step 3 names the flag. A new test holds the README to that sentence.
- `test_the_readme_names_every_file_registering_adds` read the whole README, where the fence row names `.github/workflows/` and the bd paragraph names `.claude/`. With `.claude/agents/` and `beads-sync.yml` both taken out of the new paragraph it stayed green. It now reads that paragraph only.

**Verified.**
- Mutations, one at a time, each red: `.claude/agents/`, `beads-sync.yml`, `beads_merge.py` or `.agents/skills/` dropped; `--no-sync` back; "any branch"; the skip sentence dropped; the stale Codex sentence.
- By hand in a built starter: `make-example.sh`, then the README's three commands: exit 0 each, 77 files in one commit; a second `add` exits 3; `doctor` with an agent that is not there is refused at tooling.
- A real `init.sh --example` in a starter built from the scratch merge (its own install and gate, 2298 passed): exit 0, README byte-identical, 77 files in one local commit, `validate` and `doctor --gate` exit 0, `add` exits 3 as the README says.
- Gate on `3aaf465`: guard and lint ok; 539 + 802 + 625 + 705 = 2671 of 2671; longest shard 703 s. Runner-like: `test_make_example.py`, `test_bd_metrics_off.py`, `test_starter_guide.py`, 142 passed.
- Scratch merge with `origin/main` (`39d49b7`, holds #371), clean: `tests/instance/test_init_script.py` and `tests/test_make_example.py`, 95 passed in 614 s. Not pushed.
- `add` on a checkout with a remote and no `gh`: exit 1, still registered (the finding's claim).

**What failed or was not done.** Nothing failed. Not run: the whole gate runner-like by me (CI did it on the head), Codex, a make 3.81, the pull-request form of `sync`. The pull request text still gives millstone's count, 2670; it is 2671 now.

**gmake.** Leaving the sentence out is right: the practice project's Makefile has no version check.

**Findings:** f-20261225-046c7e90 (supersedes f-20261208-cea71ea9, replaces millstone's f-20261225-41b078b9, which is gone), f-20261225-7375857d; millstone's f-20261225-26ed0b8a kept. The test gap is not recorded: f-20261211-015417cf already says it. All uncommitted in the findings worktree.

**Auto-mill beads:** none. **Follow-ups:** none.

**Commits.** crew commits: attempted 1 / accepted 1 / refused 0.

**Left in place** under `/tmp/claude-0/s/300885355585/scratchpad`: worktrees `merge-6bq` (clean), `mut-6bq` and `red2-6bq` (changed files); folders `hand373`, `init373`, `addtry`.

**For the lander.** Main is two commits ahead (#371 and a beads sync); neither touches this pull request's files.

## Tailrace (2026-12-25)

**LANDED.** Pull request 373 is merged: squash commit `db0e84a43fd9a125bdaf7aa37d430338ed6f78e2` on main, from head `3aaf46580cc6209f8dd88889f558905ee1c7ff6f`, at 07:20:00 UTC. The master reported it merged with the owner's leave; I confirmed the state, commit and head over REST, and `verify` on that head as success. I merged no pull request and ran only the steps after the merge.

**Not covered by the pull request's check.** The head did not hold pull request 371 (`ec38772`), merged into main at 06:43 UTC, so no full gate ran on the merged tree before the merge. #371 touches none of this pull request's files, and sluice ran `tests/instance/test_init_script.py` and `tests/test_make_example.py` on a scratch merge holding it (95 passed). I ran no tests.

**Merge of main into the session branch.** Clean, no conflicts; `.beads/issues.jsonl` came out identical to main's before the close.

**bd close**, verbatim: `✓ Closed water-mill-6bq — Practice project README says CI runs exactly the gate, but local sync also writes beads-sync.yml: Merged in PR #373`. No auto-export warning. The import before it printed `water-mill-qrwz: status open → closed, close_reason` (this container's database was behind main).

**auto-mill:** none.

**Findings:** f-20261225-26ed0b8a, f-20261225-046c7e90, f-20261225-7375857d (millstone's and sluice's, on the session's findings branch; landing taught nothing further). They reach the graph when a person merges the findings pull request.

**Commits.** crew commits: see the report to the orchestrator; this note is inside the last of them.

**Left in place.** The worktree used for these steps, `/tmp/claude-0/s/300885355585/scratchpad/wt-land-373`, if it cannot be removed without force; the others named above are untouched.

**By hand.** The session's findings and docs pull requests; the bead close reaches main through beads-sync.

**review --lag** (run through the findings worktree): exit 0; it listed ten beads landed 2026-12-24 (1lb4, 8juj, c8jj, ddgz, etza, keke, lf9i, rsbl, uskq, z3l3) and not this one. That is no check of this bead: it reads that worktree's notes, which do not hold this one. What I did check: the three findings above are in that worktree's findings file, each tied to this bead or, for the supersede line, to one of them.
