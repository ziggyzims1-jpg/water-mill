# Handoff — water-mill-5qb

## Millstone (2026-12-11)

**Where things stand.** PR 252 (https://github.com/ziggyzims1-jpg/water-mill/pull/252), session branch claude/1ov-5qb-find-the-factory-and-project-hook, code commit 231091c. `make verify` 1683 passed in 497 s; runner-like (CI=true, hidden claude/codex/gmake, python3 -S, empty HOME) 1683 passed in 528 s. Not blocked. origin/main had nothing new to merge at the final gate.

**Decision record.** The master's choice (opt-in, off by default), shown to the owner, who answered on 2026-12-11: "Those calls are fine, keep going". Recorded as the master's decision, not the owner's own ruling.

**What was tried and did not work.** Nothing abandoned. Red before green is a collection error on base (no `SESSION_START_SETTINGS`), which is weak evidence; the guard's own red is shown by a mutation test in the file. `agents record` was run once, after the PR; the file is staged, not committed.

**Lessons for the graph.** f-20261211-c3653947 (a hook command cannot call a project script sync does not ship, so the factory lookup is inline); f-20261211-e0d95e31 (an opt-in must pass through make_plan and all its callers or validate reports drift). **Findings:** both in the session's findings pull request.

**Seams.** `sync.make_plan`/`sync_project`/`check` (what a PR carries), `watermill sync --dry-run` (CLI), `Registry.load` (opt-in key), the hook command string run in bash against a temp factory with the real scripts/session-start.sh.

**Design.** Opt-in is a registry key `session_start_hook` (bool). Entry in `canon/settings.session-start.json` (shipped in the starter manifest). `make_plan(..., session_start=False)`; the offered hook is merged into `managed` before the merge, so the manifest records it and opt-out removes it. An own SessionStart group (not in the manifest's previous entries) means the hook is skipped and a `note` line is printed (`Plan.notes`, outside the digest). No-opt-in test: plan changes, digest and CLI dry-run output equal with and without the canon file present.

**Look here first.** `make_plan` in watermill/sync.py; the command in canon/settings.session-start.json. The hook looks beside the project (`$CLOUD_SETUP_ROOT` else the parent of `$CLAUDE_PROJECT_DIR`), not at a fixed `/home/user` folder.

**Open questions.** An opted-in project that later adds its own SessionStart hook loses the managed one on the next sync (the own hook stays); judged consistent with "left alone", the owner may prefer otherwise. Water-mill's own copy is never opted in.

**Follow-ups worth a bead.** Try the hook in a real cloud session with the factory attached.

crew commits: attempted 1 / accepted 1 / refused 0.

## Bolter (2026-12-11)

PR 252, head 231091c, bead water-mill-5qb. Reviewed `git diff e905b20 231091c` only (one commit, 12 files); the PR's `HANDOFF-mill/1ov.md` and `knowledge/agent-runs/*1ov*` are the previous bead's and were skipped.

**Sources:** `CODING_STANDARDS.md`, `docs/adr/` (0001-0018; 0006 read closely), `CONTEXT.md`, `CLAUDE.md`, `canon/README.md`, the session rules in the brief. Missing: `CONTRIBUTING.md` (not a finding). Recall run (`watermill recall`, cell ''): f-20261208-7fa9d11e and f-20261201-21f2247e were relevant context, neither contradicted by the diff.

**Blocking:** none. Checked and clean: the registry still refuses unknown keys and refuses a non-boolean `session_start_hook` (registry.py:45-50, 143-144); no bead or finding id in the canon file, `canon/README.md` or `starter/files/docs/START-HERE.md`; no model named in any file; the `CONTEXT.md` **Sync** term is updated; `docs/STATUS.md` gets its row in the same commit; no number in the changed docs that needs a commit; nothing from a contract reaches a shell; no `|| true`. The cli.py and starter/manifest.txt changes are the plumbing the option needs and stay inside the bead's surface.

**Advisory** (judgements, never blocking):
1. Possible Duplicated Code, `watermill/sync.py` `make_plan` (~317-338): the new block repeats the existing read of `.claude/settings.json` (the `read(SETTINGS_REL)` / `json.loads` / `SyncError("... not valid JSON, refusing to touch it")` try/except) verbatim, and the file is read twice when opted in. Fix: one helper `_read_settings(read) -> (raw, existing)` called once before both uses. `[auto-mill candidate]`
2. Possible Mysterious Name/idiom, `sync.py` `managed = json.loads(json.dumps(managed))`: a deep copy spelled as a JSON round trip. Fix: `copy.deepcopy(managed)`, or have `managed_settings` return a fresh dict (it already does, so the copy may be unneeded). Fold into item 1 if filed.
3. Possible Data Clumps, `exempt` + `session_start` travel together through `make_plan`, `check`, `sync_local`, `sync_project` and the cli's `_canon_targets` tuple (now 4 fields: name, path, sync_exempt, session_start_hook). Fix: pass the per-project sync options as one value (or the `Project`). Not a candidate: it changes signatures across sync, cli and tests.
4. `canon/README.md` table: the new row says "the same merge" but sits above the `settings.managed.json` row it refers to. Fix: move the row below `settings.managed.json`. `[auto-mill candidate]`

**Findings:** none -- no blocking finding, and smells are never findings.

crew commits: none (bolter is report-only).

Run record: staged `/home/user/.mill-stage/water-mill/5qb/agent-runs/bolter-water-mill-5qb-aa4ccb0b9b5b.jsonl` (written by `agents record` in the review worktree as `knowledge/agent-runs/bolter-water-mill-5qb-aa4ccb0b9b5b.jsonl`), one line: key `session:840346bf-6767-5230-a67b-83e7d52b4975:agent-aa4ccb0b9b5b9ec40`, role bolter, bead water-mill-5qb, pr 252, transcript_located true.

## Sluice (2026-12-11)

**Verdict: approve_after_fixes.** The change does what the bead and the master's decision ask. Head now 56fb8b9 (one review commit on 231091c). Gate on 56fb8b9: `make verify` 1685 passed in 549 s; runner-like (CI=true, runner_path, python3 -S, empty HOME, own TMPDIR each) 1685 passed in 545 s, no skips. origin/main (45912ca) is an ancestor of the branch; no merge needed.

**Red before green.** Base: collection error (no `SESSION_START_SETTINGS`), believable for a new feature; the real red is the mutations below.

**Verified against the decision, by mutation** (tests/test_sync_session_start.py + test_sync, test_registry, test_canon_drift): always offering (ignore the opt-in) fails 6; `_own_session_start` returning False fails 2, ignoring the manifest's previous entries fails 2; dropping the water-mill-first branch fails 1; dropping the `bin/watermill` check fails 1; dropping the final `exit 0` fails 1; registry accepting a non-boolean fails 3; cli `sync_project` dropping the flag fails 1. No-opt-in byte-for-byte (plan, digest, CLI dry run) is pinned. The hook command does not trip `missing_hook_files` (no `$CLAUDE_PROJECT_DIR/` path in it). One equivalent mutant: ignoring the settings exemption when opted in changes nothing observable (the exempt branch skips settings anyway).

**Gaps found and fixed (56fb8b9).** Three mutations survived the PR's tests: the command ignoring `CLOUD_SETUP_ROOT`; cli `_canon_targets` passing False (drift/validate would report an opted-in, synced project as differing); cli `sync --local` dropping the flag. Added `test_cloud_setup_root_is_where_the_command_looks_when_it_is_set` and `test_the_cli_local_sync_installs_it_and_drift_then_reports_the_project_clean`; each now fails under its mutation.

**Bolter.** Blocking: none. Advisory 1 fixed (one helper `_read_settings` in watermill/sync.py; still read lazily so a project that did not opt in is untouched). Advisory 2 not changed: the JSON round-trip copy is the house idiom (`merge_settings` uses it). Advisory 3 (data clump) not fixed: signature change across sync, cli and tests, not a candidate. Advisory 4 fixed (canon/README.md row moved below `settings.managed.json`).

**Auto-mill beads:** none (the two candidates were fixed on the branch).

**Findings:** f-20261211-db0ecdb8 (test a registry option through the CLI commands), f-20261211-ebc8011c (a hook test that clears an env var must also run with it set), f-20261211-3b4f345c (use `_read_settings` in make_plan). f-20261208-7fa9d11e ("sync copies only the git guard") is now out of date for an opted-in project: a person may want to supersede it.

**Not fixed, for the owner.** Millstone's open question stands: an opted-in project that later adds its own SessionStart hook loses the managed one on the next sync. Not run: the hook in a real cloud session.

**For the lander.** docs/STATUS.md has one new row; the other session (ef1, bsz) may touch STATUS.md and CLAUDE.md.

crew commits: attempted 1 / accepted 1 / refused 0.

**After review (2026-12-11):** origin/main moved to 5a6ae92 (PR 251 plus a beads sync). Merged it into the session branch with an ordinary merge, 8323376e80c65607d3732dbe8f350eb8b07b0581, without conflicts (docs/STATUS.md and the guide merged automatically, both sides kept). Gate on 8323376: `make verify` 1689 passed in 696 s; runner-like 1689 passed in 693 s, no skips. Verdict unchanged: approve_after_fixes. crew commits now: attempted 2 / accepted 2 / refused 0.

## Tailrace (2026-12-11)

**LANDED** PR 252 merged as squash commit 49dc4ae664dbfaf55ee50459be5a16a37fc3e222 on main, at head 8323376e80c65607d3732dbe8f350eb8b07b0581.

What happened: tailrace ran the final checks at head 8323376; the master merged the pull request as 49dc4ae; tailrace closed the bead. No conflict was resolved by tailrace. The decision recorded above stays as worded: the master's choice, shown to the owner, who answered on 2026-12-11 "Those calls are fine, keep going".

`bd close water-mill-5qb`: "Closed water-mill-5qb ... Merged in PR #252" (status CLOSED). Importing main's bead file first also showed water-mill-ef1 as closed; `beads_merge.py` reported changed ids: water-mill-5qb only. No auto-export warning.

auto-mill: none.

Bead file: commit b4cc8c7 (one line, `.beads/issues.jsonl`) on the session branch; beads-sync carries it to main. The handoff and run records ride the session branch to the orchestrator's session docs PR.

Not done by hand: nothing for the owner beyond the open question in the Sluice section (an opted-in project that adds its own SessionStart hook loses the managed one on the next sync).

**Findings:** recorded by sluice (f-20261211-db0ecdb8, f-20261211-ebc8011c, f-20261211-3b4f345c); landing taught nothing further.

crew commits: attempted 2 / accepted 2 / refused 0 (bead close, handoff and run records).
