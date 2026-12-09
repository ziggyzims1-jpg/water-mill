# Handoff — water-mill-bvs

## Millstone (2026-12-09)

- **Where things stand**: branch `claude/bvs-manifest-once`, PR #218, head 5b72d26. `make verify` 1465 passed (5m31s) and runner-like 1465 passed (5m22s). Not blocked. Crew commits: attempted 1 / accepted 1 / refused 0.
- **What was tried and did not work**: nothing abandoned. My first draft of the characterisation test looked for the message on stderr; `sync --local` prints `app: FAILED -- ...` on stdout.
- **Lessons for the graph**: none new. **Findings:** none -- a small refactor, nothing surprising.
- **Seams**: `watermill sync <name> --local` via `watermill.cli.main` (public CLI, where exit code and message are seen). Refactor, so the new test is a characterisation test: green on base and after (malformed manifest: exit 1, `FAILED -- .claude/watermill-managed.json: not valid JSON`, no commit, clean tree).
- **Look here first**: `Plan.managed_files` and its one assignment in `make_plan` (`watermill/sync.py`). A malformed manifest raised from `make_plan` before `sync_local`'s own parse was reached, so that second parse's error branch was dead code.
- **Open questions for the human**: none.
- **Follow-ups worth a bead**: none found.

## Bolter (2026-12-09)

- **Reviewed**: PR #218, branch `claude/bvs-manifest-once`, head 5b72d26 (one commit), diff against origin/main: `watermill/sync.py`, `tests/test_sync_local.py`.
- **Sources used**: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0001-0018; 0006 is the relevant one), `CLAUDE.md`. **Missing**: `CONTRIBUTING.md` (none in the repo; not a finding).
- **Blocking**: none.
- **Standards tension, for sluice to judge (not blocking)**: `CODING_STANDARDS.md` says "a PR shows the new tests failing on the base ("Red before green"), unless it is docs-only". The new test `test_a_manifest_that_is_not_json_is_a_failure_that_names_it_and_writes_nothing` is green on base by design: the change is a behaviour-preserving refactor, and a test that failed on base would mean behaviour moved. The rule's only stated exception is docs-only, so it reads as broken literally but not in intent. Worth a normal bead (not auto-mill): add "or a behaviour-preserving refactor, whose new tests are characterisation tests green on base and after, said so in the PR" to that line of `CODING_STANDARDS.md`.
- **Glossary check**: `CONTEXT.md` lists "manifest" under _Avoid_ for **Contract**. The diff's comment on `Plan.managed_files` ("the target's manifest") means `.claude/watermill-managed.json` (`MANIFEST_REL`), sync.py's existing usage, not a contract; no misuse.
- **Advisory** (judgements, none auto-mill: this is a depth-1 bead):
  - possible Duplicated Code, `watermill/sync.py` `make_plan` (~l.285-287): `manifest.get("files", [])` is now read twice, once into `plan.managed_files` and again for the removal loop. Fix: bind `files = manifest.get("files", [])` once and use it for both (keep the loop over `files`, not over the frozenset, so the order of `removed` changes stays the manifest's).
- **Findings:** none -- no blocking finding, so no repeatable trap to record.
- **Run record**: `knowledge/agent-runs/bolter-water-mill-bvs-aa27886af36c.jsonl` (copy in `$STAGE/agent-runs/`), line quoted in the report.
- `$WM` present: recall ran (nothing specific to this refactor), whoami and record ran.

## Sluice (2026-12-09)

- **Verdict**: approve_after_fixes. The diff does what the bead asked: `make_plan` parses `.claude/watermill-managed.json` once and records `Plan.managed_files`; `sync_local` reads it and no longer re-reads or re-parses the file. Scope and fence clean (only `watermill/sync.py`, `tests/test_sync_local.py`); `tests/test_sync.py` untouched, `tests/test_sync_local.py` changed only by one added test.
- **Behaviour unchanged, checked**: `sync_local` builds the plan with `fs_reader(path)` and its old second parse read the same file through the same reader with nothing written between them, so the set is the same; a malformed manifest already raised `SyncError` in `make_plan` first, so the removed error branch was dead. `Plan.digest()` hashes only `changes`, so the new field does not move sync branch names. The exempted-file rule (recall: an exempted manifest-listed file is never removed) is untouched in the removal loop.
- **Red before green**: not applicable as written. This is a behaviour-preserving refactor; the one new test is a characterisation test, green on base by design, and the PR says so. I ran the PR's `tests/test_sync_local.py` and `tests/test_sync.py` against origin/main's `sync.py`: 77 passed. I judge the evidence adequate for a refactor: what matters is that the existing tests are unchanged and that the new one would catch a regression, which the mutation below shows it does.
- **Mutation tests** (patch-file restore, no stash), against `tests/test_sync_local.py` + `tests/test_sync.py`: `ours = frozenset()` in `sync_local` -> 1 failed; `make_plan` not setting `managed_files` -> 1 failed; removal loop over nothing -> 3 failed; malformed manifest swallowed (`manifest = {}` instead of raising) -> 1 failed, and it is the new test, so the characterisation test is not vacuous.
- **Bolter**: no blocking findings. Advisory duplicated `manifest.get("files", [])` in `make_plan`: fixed in 7211449 (bound once as `files`; the removal loop still walks the manifest's own order). The red-before-green tension: agreed with the bolter's reading; follow-up below.
- **Merged origin/main** (d9fe958) into the head as a merge commit, no conflicts.
- **Found and not fixed**: nothing.
- **Follow-up worth a bead** (normal, not auto-mill; this bead is depth 1), for the orchestrator to file: `CODING_STANDARDS.md` line 45, the rule's only exception is docs-only, so a behaviour-preserving refactor breaks it literally. Fix: add "or a behaviour-preserving refactor, whose new tests are characterisation tests green on base and after, said so in the PR" to that line.
- **Auto-mill beads filed**: none (depth 1).
- **Findings**: f-20261209-1f5f916b (in `$FW`).
- **Gates on the final tree** (8954779, fix plus origin/main merged): normal `make verify` 1465 passed, 5m45s; runner-like (claude, codex, gmake hidden, empty home, gh logged out, CI=true) 1465 passed, 5m53s.
- **Crew commits**: attempted 3 / accepted 3 / refused 0 (the fix, the merge of origin/main, this handoff and the run records).
- **Run records**: millstone's and bolter's copied from `$STAGE/agent-runs/` to `knowledge/agent-runs/`; mine is `knowledge/agent-runs/sluice-water-mill-bvs-aeb1d7645ce0.jsonl`.

## Tailrace (2026-12-09)

**LANDED**

- Outcome: MERGED. PR #218 squash-merged at head f74a160 (verify green, only check run), merge commit 2fdab15961f723b137036df7d5869167ebd6b024.
- Step 0b: main had gained nothing but bead updates since the head was cut.
- Conflicts: none in the PR. Post-merge, merging origin/main into the session branch was clean apart from `.beads/issues.jsonl`, taken from main.
- `bd close`: `Closed water-mill-bvs — sync_local parses the canon manifest a second time after make_plan: Merged in PR #218`. No auto-export warning. The container's bead db was stale, so main's file was imported first.
- Difference from the written close step: `bd export` re-serialised many unrelated lines (field order), so the committed `.beads/issues.jsonl` is main's file with only water-mill-bvs's line replaced; the sorted diff shows that one line only.
- auto-mill: none filed for this bead (it is itself an auto-mill follow-up, depth 1).
- Findings: none -- landing taught nothing new beyond the export re-serialisation already seen on the previous bead.
- By hand: nothing; the orchestrator's session docs PR carries this note and the run records.
