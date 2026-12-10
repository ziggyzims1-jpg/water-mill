# Handoff — water-mill-gxl

## Millstone (2026-12-09)

**Where things stand.** Branch `claude/gxl-local-canon`, cut from origin/main and rebased onto 9a0da55 (water-mill-tgk's landing) before the one push. Three commits (the feature, and two STATUS re-measure commits); PR 216.

**What was tried and did not work.**
- A first draft of the first test built the "pull request" project by a clumsy `tmp_path / "pr" if mkdir() ...` expression and fished the sync branch name out of Outcome lines; replaced by a plain bare remote and `git branch --list`. Not a product problem.
- `WatermillError` has exit code 1, so `--local --all` and `--no-commit` without `--local` first exited 1; these are refusals, so they raise `SyncRefusal` (exit 3).
- 15 instance tests went red at once on the first run of `tests/instance/test_init_script.py`: the cause was one word, "crew", in the starter README (`test_the_readme_uses_no_mill_word` runs inside the first-run fixture's real gate). Ten more failed in a worktree that had no `.venv` (FileNotFoundError); `make install` in the worktree fixes that.
- Rebase onto main conflicted in docs/CODEX.md (checklist step 3, which tgk had rewritten) and docs/STATUS.md (the starter count row); both resolved by keeping main's text and re-adding the local-sync sentences.

**Lessons for the graph.** Recorded with `remember` into the findings worktree: the README mill-word cascade, the worktree-needs-.venv trap, and what `sync --local` does and refuses. **Findings:** f-20261209-fa267165, f-20261209-7945bbb3, f-20261209-5f6aa7a6 (in the session's findings pull request).

**Seams.** `watermill sync <project> --local` through `cli.main` (exit code, files on disk, git history; public CLI); `validate` and `drift` through `main` (what a newcomer reads next); `sync.sync_project` against a bare repository, used only to compare bytes with the local route; the generated example plus a throwaway factory root that carries a copy of `canon/` (`tests/test_make_example.py`); `scripts/init.sh --example` in a built starter (`tests/instance/test_init_script.py`). No test of a private helper. Red before green: the new tests fail on the base (21 failed: `SystemExit: 2`, the argparse refusal of `--local`; plus the `validate` hint and `--local` assertions).

**Design.** `sync.sync_local` plans with `make_plan(fs_reader)` and writes with `apply_plan`: same bytes as the PR route (a test compares them against what `sync_project` pushes). One local commit by default, `git add` of exactly the written paths, message `chore(sync): water-mill canon, local (N file(s))`; `--no-commit` leaves them. Already-synced is reported up to date before any refusal. Refusals, exit 3, nothing written: not git, dirty tree (incl. untracked), a changed file that no earlier sync wrote (read from `.claude/watermill-managed.json`; settings.json and the manifest are exempt because they are merged), gitignored path, detached HEAD or no git identity (only when committing). Runs no git command that talks to a remote. `validate` and `drift` print `watermill sync <name> --local: this checkout has no git remote, so no pull request` in the DIFFER line for a checkout with no remote. `scripts/init.sh --example` runs it between `add` and `validate`, so a newcomer's `validate` and `doctor --gate` are green with no extra step; the "expected red line" logic was deleted. I made that choice because the bead's second option (a sentence saying red is expected) does not give a Codex-only person the crew files.

**Look here first.** `watermill/sync.py`, `sync_local`. The test that pins the bytes: `tests/test_sync_local.py::test_it_writes_the_bytes_a_pull_request_would_carry`.

**Open questions for the human.**
- Should plain `watermill add <name> <path>` (no `--no-sync`) fall back to the local route when the project has no remote, instead of exiting 1 with "sync did not run"? I only added a hint line pointing at `--local`.
- The local commit is made on whatever branch is checked out; a practice project is on `main`. That seems right here, but a person who runs `--local` on a real project's `main` gets a commit on `main`; `--no-commit` is the alternative.
- The DIFFER line for a never-synced project is an ~85-path wall of text on one line; shortening it is a separate change.

**Follow-ups worth a bead.** (1) `validate`'s DIFFER line: summarise as "N files missing (first three: ...)" when all are `(missing)`; file `watermill/cli.py` `_drift_lines`. (2) `add` without `--no-sync` falling back to `--local` (see above). (3) `.github/workflows/beads-sync.yml` and `scripts/beads_merge.py` are written into the practice project by the local sync; harmless there, but the practice project's own README line "CI runs exactly the gate" now describes only `verify.yml`.

## Bolter (2026-12-09)

Standards review of PR 216 (`claude/gxl-local-canon`, head cecb2a6, merge-base 9a0da55), report-only. Diff: 14 files, +685/-85.

**Sources used:** `CODING_STANDARDS.md`, `docs/adr/` (0006 on canon and sync read closely), `CONTEXT.md`, `CLAUDE.md` (Conventions), and the opening rule of `docs/CODEX.md` (lines 17-38) for the Codex statements. **Missing:** `CONTRIBUTING.md` (not a finding).

**Checked and clean:** the local route uses the same `make_plan` and `apply_plan` as `sync_project`, with no second planner (`watermill/sync.py` `sync_local`). Every precondition raises `SyncRefusal` (exit 3) before `apply_plan`. A commit that fails after the write raises `SyncError` (exit 1). That matches the refusal/failure rule. The flag-combination refusals in `cli.cmd_sync` raise `SyncRefusal` too. No contract value reaches a shell: git runs as argv through `_git`. There is no `lstrip("./")`. The only git commands in `sync_local` and `has_remote` are local (`status`, `check-ignore`, `symbolic-ref`, `var`, `add`, `commit`, `rev-parse`, `remote`), with no fetch or push, so `--local` cannot reach a remote. CONTEXT.md's **Sync** entry is updated. `tests/test_sync_local.py` ships through `tests/*.py` in `starter/manifest.txt`. No bead id or finding id was added in `scripts/`, `starter/files/` or `docs/CODEX.md`; the ids added in `docs/STATUS.md` follow that file's existing style. The STATUS counts name 558074e, and cecb2a6 changes only STATUS. Writing `.github/workflows/beads-sync.yml` into a project with no remote follows ADR 0006 (one master, the same files whichever route is used) and is not a standards breach. Millstone already named it as a follow-up.

**Blocking**
1. `docs/CODEX.md` §4, new paragraph "What a Codex-only person gets from the sync" (around line 514). The rule it breaks is at `docs/CODEX.md:17`: "Every statement about Codex here carries a tag that says what it rests on." The paragraph says "Nothing here shows Codex reading `.claude/settings.json`, so no hook is wired for Codex by this" and "Wiring it into `.codex/hooks.json` is the step above, and unproven", and it has no tag. To conform: tag it from what §4 already cites for the hook locations (lines 485-488: `[answer] [S12] [S2]`), using the page's own wording: "Codex's own answer and the source name `.codex/hooks.json` and `config.toml` as hook places, not `.claude/settings.json` [answer] [S12] [S2]; to be tried." No new tag kind is needed.

**Advisory** (judgement calls, none blocking)
- Possible Duplicated Code: `sync_local` parses `MANIFEST_REL` again (the `manifest_raw`/`json.loads`/`SyncError` block), which `make_plan` already parses (sync.py:277-281). Fix: give `Plan` the manifest's file list (for example `plan.managed_files`), filled in by `make_plan`, and read that in `sync_local`. `[auto-mill candidate]`
- Possible Mysterious Name: `has_remote()` returns True for a folder that is not a git checkout, which its name does not say. Fix: move the not-git case into `cli._sync_fix` (`if name == "water-mill" or not (path/".git").exists() or sync.has_remote(path)`) so that `has_remote` means what it says. `[auto-mill candidate]`
- Wording close to an overclaim, `starter/files/docs/START-HERE.md` 3.5: "The crew files and skills are in the example, where `docs/CODEX.md` says Codex would read them". CODEX.md says Codex reads `AGENTS.md` and `.agents/skills/`, and that the role files reach Codex through the first message (T4), not from `.claude/agents/`. Fix: "The skills are in `.agents/skills/`, the folder Codex's own answer names; the role files are in `.claude/agents/`, which Codex is not shown to read, so your first message to each role carries them." This is for sluice. It is not an auto-mill candidate, because it is shipped docs and Codex accuracy.
- Millstone's open question 2 (committing on a real project's base branch). This is not a breach of any written standard. A possible guard: when `has_remote(path)` is true, `--local` could refuse, or say that the PR route exists, because the local route exists for checkouts with no remote. That is a behaviour decision for the owner or sluice, so it is not an auto-mill candidate.

**Findings:** f-20261209-9120a374 (lesson: a sentence added to docs/CODEX.md about what Codex reads needs a section-8 tag or "to be tried").

**Run record:** `knowledge/agent-runs/bolter-water-mill-gxl-afa30b4f511d.jsonl` (staged at `/home/user/.mill-stage/water-mill/gxl/agent-runs/`, and copied to `/tmp/claude-0/s/413881626715/scratchpad/bolter-gxl-record.jsonl`); key `session:cef820ec-906d-5f16-a545-445bb6484580:agent-afa30b4f511d058f8`, transcript_located=True. Sluice commits it.

## Sluice (2026-12-09)

**Verdict: approve_after_fixes.** The change does what the bead asks: from a built starter, a Codex-only newcomer (stand-in `codex` on PATH, no `claude`) and a Claude Code newcomer (stand-in `claude`) both reach a green `validate` and `doctor --gate`, and `tests/test_make_example.py` drives add, validate, `sync --local` and doctor --gate for a generated example against a factory root carrying `canon/`. Three review fixes were needed, one of them the bolter's blocking finding.

**Red before green.** Reproduced: the PR's tests against main's `watermill/` gave 22 failed, 29 passed (`tests/test_sync_local.py`, `tests/test_make_example.py`). My two new tests fail on cecb2a6 (mutation below).

**Bolter's blocking finding (fixed, 6b10d5e).** `docs/CODEX.md` section 4, "What a Codex-only person gets from the sync": now "Codex's own answer and the source name `.codex/hooks.json` and `config.toml` as hook places, not `.claude/settings.json` [answer] [S12] [S2]; whether Codex reads that entry is to be tried", and wiring into `.codex/hooks.json` is "also to be tried". No new tag kind. Section 7 step 3 now says the example has no instruction file of the starter's for Codex to load [S1] [S2] (the tags row T4 uses), and that `--local` refuses a checkout with a remote.

**The master's decisions, carried out (6b10d5e).**
- `sync --local` refuses a checkout that has a git remote (exit 3, nothing written, all of commit, `--no-commit` and `--dry-run`), naming `watermill sync <name>`. Placed after the up-to-date check, so a practice project synced locally and then given a GitHub remote still reruns `init.sh --example` green while canon has not moved; once canon moves it is refused with the plain-sync advice. Tests: `test_a_project_with_a_git_remote_is_refused_and_pointed_at_the_pull_request`, `test_a_project_synced_locally_and_then_given_a_remote_reruns_clean_until_canon_moves` (replacing the test that synced a project with an unreachable remote).
- `has_remote` now means what it says (False for a folder that is not git); `cli._sync_fix` keeps the plain-sync advice for a non-git folder (asserted in `test_a_folder_that_is_not_a_git_checkout_is_refused`). That was the bolter's second smell, fixed here rather than filed.
- START-HERE 3.5 and section 4: no sentence implies Codex reads `.claude/agents/`. The skills are in `.agents/skills/` (Codex's own account; to be tried, row T11); the first message to each role names its role file (`docs/CODEX.md`, section 3); hook places per section 4. The old section 4 line "`docs/CODEX.md` says Codex would read the same files, and nobody has run that" (from main) went too.
- Docs that said "a project with no GitHub repository" for `--local` now say "a checkout with no git remote" and name the refusal: AI.md section 9, CONTEXT.md **Sync**, ONBOARDING, START-HERE 3.5 and section 7, STATUS.

**Verified independently.** Built a starter from ff2a8f4 (283 files). `scripts/init.sh --agent codex --example` on a runner-like PATH (claude, codex, gmake, bd hidden; a stand-in `codex` and the real bd 1.3.4 put back; empty HOME; CI=true): starter gate 1209 passed, `sync example --local` committed 77 files, validate green, doctor --gate all ok, exit 0; then validate 0, doctor --gate --agent codex 0, a rerun of `--local` "up-to-date". Same with a stand-in `claude`: exit 0. The by-hand route of the README in a fresh copy: `validate` exit 1 naming `--local`, `sync example --local` 77 files, `validate` 0, `doctor --gate --agent codex` 0; after `git remote add origin ...` a rerun is `up-to-date`, exit 0. Nothing was run in Codex. Mutation: dropping the remote refusal turns the two new tests red; dropping the non-git branch of `_sync_fix` turns the non-git test red.

**Measurements on ff2a8f4.** Starter 283 files, 1209 tests (STATUS updated; the run names ff2a8f4). Starter `AGENTS.md` 9,377 bytes and `CLAUDE.md` 4,115 bytes, as `docs/CODEX.md` says. Gates on the final tree (with this handoff and the run records): normal `make verify` 1464 passed in 6m09s; runner-like 1464 passed.

**Not fixed, worth a bead.** (1) auto-mill candidate: `watermill/sync.py` `sync_local` parses `MANIFEST_REL` a second time after `make_plan` already did; fix: `make_plan` puts the manifest's file list on `Plan` (for example `plan.managed_files`) and `sync_local` reads it. (2) `watermill/cli.py` `_drift_lines`: for a never-synced project the DIFFER line is ~85 paths on one line; summarise as "N files missing (first three: ...)" (ordinary bead: it changes what validate prints). (3) The example README's "CI runs exactly the gate" now sits beside a written `beads-sync.yml`. (4) `init.sh --example` on an example that has a remote and is behind canon exits 1 with the refusal; the message names the fix.

**For the lander.** A guardrail hook blocked a `git reset --hard` I aimed at a throwaway copy of the practice project; not retried, not needed. `knowledge/findings.jsonl` is untouched by the PR.

**Findings:** f-20261209-497ed372 (the remote refusal), f-20261209-1133e8b0 (START-HERE and `.claude/agents/`).

crew commits: attempted 3 / accepted 3 / refused 0 (the fix 6b10d5e, the merge of main ff2a8f4, STATUS plus handoff and run records).

## Tailrace (2026-12-09)

**LANDED** PR #216 squash-merged as e3c38375b9cf78e4e458a8d72715b58dc76a1a2a (verified head 1b83f6f: `verify` and `sync` success; step 0b clean, main had gained only a beads line since the head's merge base). No conflict. Branch `claude/gxl-local-canon` kept (it is the session branch).

`bd close` result: `Closed water-mill-gxl — Starter: validate is red on a practice project that cannot be synced (no remote): Merged in PR #216`, no auto-export warning. Pushed alone as 31fd4fb (`chore(beads): close water-mill-gxl`).

auto-mill: none filed or labelled (`bd list -l auto-mill`: no issues). Sluice and bolter named one candidate in prose (sync.py `sync_local` re-parses the manifest after `make_plan`; give `Plan` the file list) for the orchestrator to file.

**Where the written close step did not work as written, and what I did:**
1. The container's bead db and the main checkout were stale (checkout detached at b26b091). `bd close` on that db would have been exported over a stale base, so before closing I imported main's `.beads/issues.jsonl` (`bd import -i <copy of origin/main's file>`, 161 issues). Water-mill cloud container specific (stale db, detached checkout); a newcomer on a normal clone with one db would not hit it, though the crew file step 4 (`pull --ff-only`, `bd import`, then `bd export`) already covers it for a local checkout.
2. After the merge `$SB` still holds the old unsquashed commits and `.beads/issues.jsonl` conflicts with main (beads-sync rewrote line order), so I merged `origin/main` into a detached worktree first and took main's side of that file, as the crew file says; that worked as written. Needed only because beads-sync workflow merges into main from many branches: particular to water-mill; a newcomer with one branch and no sync workflow would not meet it.
3. The comparison `diff <(show HEAD:.beads/issues.jsonl | sort) <(sort exported)` did not show only the bead's line: `bd export` re-serialised 15 other lines (key order or escaping; parsed as JSON they are equal) and `water-mill-r3j.12` gained `dependent_count` 0 to 1. Compared as parsed JSON the only semantic differences were gxl (status, closed_at, updated_at, close_reason) and that derived count. I did not commit the export: I took main's file and replaced only the gxl line with the exported one, so the committed diff is exactly one line. Because the file here was last written by beads-sync, whose serialisation differs from `bd export`, this is water-mill specific; a newcomer whose only writer of the file is `bd export` would see an exact one-line diff.
4. The crew file's step 3 says `bd export -o "$WT/.beads/issues.jsonl"` then compare; the line-for-line replace in item 3 is the one place I improvised, and I am reporting it as asked.
Everything else (check-run polling, REST merge with sha, close, push) worked as written.

crew commits (tailrace): attempted 3 / accepted 3 / refused 0 (the merge of main into the branch 7e499b2, the bead close 31fd4fb, this handoff and run record).

**Findings:** none -- landing taught nothing new beyond the three findings millstone, bolter and sluice already recorded for this bead (f-20261209-fa267165, f-20261209-7945bbb3, f-20261209-5f6aa7a6, f-20261209-9120a374, f-20261209-497ed372, f-20261209-1133e8b0); the stale-db and line-order points above repeat the 7qu landing's lesson.
