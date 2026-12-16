# Handoff — water-mill-kbe

## Millstone (2026-12-16)

**Where things stand.** Branch `claude/kbe-remove-vendored-contracts`, PR 261 (https://github.com/ziggyzims1-jpg/water-mill/pull/261), head f346f7f. `make verify` 1711 passed in 667.85 s; runner-like gate (tests/runner_path.py, CI=true) 1711 passed in 667.61 s. The starter build and its leak check run inside that suite (tests/instance) and passed; no baseline count moved. Not blocked. Run record staged in the session stage folder.

**Precondition met.** zimmy-life-tracker: watermill.yaml on its main since its PR 377, squash 91a6986c20c5ccb214664abfa3b6ba77a5769b82. cheme-solver: since its PR 57, commit e987a4d. The master compared each with the vendored file as parsed data on 2026-12-16: equal apart from one added fence path, watermill.yaml itself (39 to 40, and 24 to 25). zim-dashboard-demo-cell-1b: own file at its main da1edd5. Those repositories are not in this container: the first "Done when" was shown with scratch repositories (tests/test_registry.py, new test), not against real checkouts. The master runs validate on the real ones after the merge.

**What was tried and did not work.** First heredoc for projects/README.md failed because `git rm` of the last file removed the empty folder; fixed with mkdir. Nothing else abandoned.

**Seams.** `watermill validate` via `watermill.cli.main` (what the owner reads); `Registry` / `Project.load_contract` (existing refusal test unchanged). The new test is a characterization: it passes on the base, there is no red to show; said so in the PR.

**Look here first.** `tests/test_registry.py::test_validate_reads_a_projects_own_file_and_nothing_under_projects`; an unparseable file under projects/ proves it is not read.

**Findings:** f-20261216-df34c8c3, f-20261216-42b4329f (in the session's findings pull request).

**Decisions not mine.** docs/CONTRACT.md, ONBOARDING.md, AI.md and CONTEXT.md describe the stop-gap generically and stay true, so I left them; the bead's "docs/AI.md where it gives a vendored contract as how these projects are driven" matched nothing. No ADR in docs/adr names a vendored contract file (grep), so none was touched and no new ADR written (master's choice). Historical HANDOFF-mill/ notes and HANDOFF-2026-10-13.md still name the deleted files; they are records, left as they are.

**Bead notes** (notes, not description edits, one line changed each, guard checked): claude/kbe-note-sds-beads 57f97de; claude/kbe-note-rxu-beads 75de91c; claude/kbe-note-736-beads 43e4fa2. No pull requests.

**Follow-ups worth a bead.** none.

## Bolter (2026-12-16)

PR 261, branch `claude/kbe-remove-vendored-contracts`, head f346f7f, bead water-mill-kbe. Report-only; nothing pushed or committed.

**Sources used:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/0001`-`0018`, root `CLAUDE.md`, `docs/CONTRACT.md` ("Where it lives"), `canon/common/.claude/agents/{millstone,sluice}.md` (Red before green). **Missing:** `CONTRIBUTING.md` (none in this repo; not a finding).

**Blocking**
- `CODING_STANDARDS.md:45`: "a PR shows the new tests failing on the base ("Red before green"), unless it is docs-only." The PR adds `tests/test_registry.py::test_validate_reads_a_projects_own_file_and_nothing_under_projects` and changes `projects.yaml`, so it is not docs-only. The PR body says plainly the test passes on the base. `sluice.md` 4a adds: "Evidence you cannot believe (a test that would pass on the base too) is no evidence." To conform: show the test can go red. A temporary mutation of `Project.load_contract` (`watermill/registry.py`) that reads a `projects/<name>.yaml` before the project's own file would turn its `alpha: ok (...)` assertion red, and that output goes under the `Red before green` heading. This matches finding f-20261014-d56283 (mutation evidence for a change that keeps behaviour). Sluice decides whether a deletion-only bead qualifies for an exemption.

**Advisory**
- Possible style inconsistency, `tests/test_registry.py:139`: `from watermill.cli import main` is imported inside the test. The other test modules (`test_canon_drift.py:33`, `test_inherited.py:20`) import it at module top. Fix: move it to the top-level imports. Too small for its own bead; not an auto-mill candidate.
- No smells from the baseline in the diff. Checked and found fine: the `CONTEXT.md:96` term "Contract" still allows a vendored `projects/<name>.yaml` (the stop-gap remains in `registry.py`). The `HANDOFF.md:287` correction is appended and dated, and the old line stays. The owner is quoted with the date. `docs/STATUS.md` moved in the same commit. The commit subject is conventional (`chore(projects):`). No code path names the deleted files.

**Findings:** f-20261216-ceb7cf40 (lesson, cause pending: a characterization test for a change that keeps behaviour still needs red evidence, and a mutation supplies it), recorded in the findings worktree.

**Run record:** `knowledge/agent-runs/bolter-water-mill-kbe-a83230cf06b1.jsonl`. One line: `{"agent_kind": "mill-crew", "key": "session:9c944ff2-b04c-59a1-86b3-ccf577a2c903:agent-a83230cf06b13418c", "role": "bolter", "bead": "water-mill-kbe", "pr_number": 261, "tokens_total": 3741, "tool_call_count": 8, "duration_seconds": 35.586, "recorded_at": "2026-12-16T15:40:02+00:00", ...}` (abridged here; the full line is in the staged file).

Recall ran (`watermill recall ... --cell ''`); nothing in it bore on this diff except f-20261014-d56283.

## Sluice (2026-12-16)

**Verdict: approve_after_fixes.** PR 261, head now 39e2692 (was f346f7f). CI `verify` on 39e2692: completed, success.

**Red before green.** Not exempt (master's instruction, 2026-12-16; the exemption question is water-mill-8hm). Mutation made in my worktree only, never committed: `Project.resolve_contract_path` (`watermill/registry.py`, what `load_contract` calls) returning `root/projects/<name>.yaml` ahead of the project's own file. `tests/test_registry.py::test_validate_reads_a_projects_own_file_and_nothing_under_projects` went red on its `alpha: ok (...)` assertion (validate printed `alpha: REFUSED -- .../projects/alpha.yaml: while parsing ...`), 1 failed in 0.14 s; reverted, 12 passed. Command and output are under "Red before green" in the PR description.

**Bolter's blocking finding:** resolved by that mutation evidence (the test does catch the precedence it claims to; no test change needed). **Advisory:** fixed, 39e2692 moves `from watermill.cli import main` to the module imports. **Auto-mill beads:** none (no smell qualified).

**Scope check.** Three files deleted; `projects.yaml` loses the two `contract:` lines and nothing else (header comment kept); `projects/README.md` added; CLAUDE.md Layout row, HANDOFF.md (tree, two sentences, dated line quoting the owner verbatim as in the bead), docs/STATUS.md cheme-solver line. `watermill/registry.py` untouched; no ADR, canon, safety file, workflow or findings file in the diff. docs/AI.md read myself: lines 262 and 1076 describe the stop-gap generically, still true. Bead notes present on water-mill-sds, -rxu, -736 (bd show). Starter does not ship `projects/`; starter build and leak check are in the green suite. Remaining hits for the deleted file names are records (HANDOFF-mill/, HANDOFF-2026-10-13.md, knowledge/sweeps/2026-12.md, findings).

**Gates on 39e2692.** `make verify` 1711 passed in 773.98 s; runner-like gate (tests/runner_path.py, CI=true, empty HOME, no GH token) 1711 passed in 772.51 s.

**What failed.** My first gate runs pointed `make` at the main checkout's venv (`VENV=`); 22 failed and 12 errored, every one an instance test looking for `.venv` inside the checkout. A worktree-local `make install` fixed it. A rerun that started with `rm -rf` of the old TMPDIR hung on the rm guard; I stopped my two shells and used fresh TMPDIRs. Finding f-20261216-e606e16e.

**Not fixed / concerns.** The existing no-contract refusal test does not plant a `projects/<name>.yaml`, so a mutation that silently defaults to `projects/<name>.yaml` when the key is absent would pass it; small, not in scope. canon's sluice/millstone fence step still names `$WM/projects/<project-name>.yaml` as the list for a repo without a contract; generic and true, but now never used (canon is off limits).

**For the lander.** main moved to 0828f82 (three .beads/issues.jsonl syncs only); no overlap with this diff. Run records staged: bolter, millstone, sluice in agent-runs/.

crew commits: attempted 1 / accepted 1 / refused 0. **Findings:** f-20261216-e606e16e (in $FW).

## Tailrace (2026-12-16)

**LANDED.** PR 261 merged as squash commit 5517e348f49fe5d5104fa4cdedc08b0081a7da77 on main, at the verified head 39e26929e0ddc24567deda10dc43d21d40759168 (verify completed, success on that head).

**How the landing went.** My first launch did the final checks only and did not merge. The master's session made the merge call at 5517e34. This second launch did the steps after the merge.

**Precondition commits.** zimmy-life-tracker: PR 377, squash 91a6986c20c5ccb214664abfa3b6ba77a5769b82. cheme-solver: PR 57, commit e987a4d. zim-dashboard-demo-cell-1b: main da1edd5. The first "Done when" was shown here with scratch repositories (tests/test_registry.py), not against the real checkouts; the master runs validate against the real checkouts after the merge.

**Conflicts.** None in the PR. The session branch had main merged into it; `.beads/issues.jsonl` was taken from main and then given the closed bead's line by block B.

**bd close.** `Closed water-mill-kbe ... Merged in PR #261 (5517e34)`; import of main's bead file: 181 issues; export: 181 issues; no auto-export warning. Block B: `beads_merge: changed ids: water-mill-kbe`, one line changed.

**auto-mill:** none.

**By hand for the orchestrator/owner:** the session branch carries the bead-close commit (beads-sync carries it to main) and this handoff plus the run records (for the session docs pull request); validate against the real project checkouts.

**Findings:** recorded this session by the crew: f-20261216-df34c8c3, f-20261216-42b4329f, f-20261216-ceb7cf40, f-20261216-e606e16e (in the session's findings pull request, not yet merged). Tailrace learned nothing new.
