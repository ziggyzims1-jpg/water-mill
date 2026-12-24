# Handoff — water-mill-3te

## Millstone (2026-12-24)

**Where things stand.** Branch `claude/mill-batch-a1`, head fc5fe5f, pull request 359 (https://github.com/ziggyzims1-jpg/water-mill/pull/359). Pushed once. CI's result was not read. Gate run in parts, not as one `make verify`: `make guard lint` clean; 2624 collected, four shards at once, 5 + 46 + 319 + 2254 = 2624 passed, none skipped, longest 248 s. `tests/test_add_local.py` and `tests/test_exit_codes.py` under the runner-like PATH: 104 passed. `origin/main` had not moved past the session branch at the push. Not blocked.

crew commits: attempted 2 / accepted 2 / refused 0.

**What was tried and did not work.**
- The first failure message for a local commit that fails ("files may be written there and not committed", then "Run it later: ... --local") was misleading: the rerun says `up-to-date` and commits nothing. Found by running it; fc5fe5f says so.
- `from .test_sync_local import ...` fails: `tests/` is not a package; tests import each other by bare module name.

**Lessons for the graph.**
- A `sync --local` whose commit fails leaves the files uncommitted, and a rerun calls the project up to date.

**Findings:** f-20261224-7f02c94c (proposes to supersede f-20261208-cea71ea9, which said `add` exits 1 with no origin remote), f-20261224-bb01b4bc (in the session's findings worktree, uncommitted). The tool noted 7f02c94c is near f-20261209-497ed372; that one is about `--local` refusing a remote, so both stand.

**Seams.** `cli.main` `add` then `validate` (exit code, output, registry, project files and history), in `tests/test_add_local.py`. Red on base b91d8d7: 13 failed, 3 passed (the three are unchanged behaviour). Eleven mutations of `cmd_add`, each red; they ran on fe5843e, before the last wording change.

**Look here first.** The sync step at the end of `cmd_add` in `watermill/cli.py`: `local` needs a `.git` AND no remote, because `has_remote` is also False for a folder that is not git.

**Open questions for the human.**
- Plain `add` now commits on whatever branch a no-remote checkout has checked out. `--no-sync` is the way to say no.

**Follow-ups worth a bead.**
- `sync_local` after a failed commit: a rerun reports up to date over uncommitted files (`watermill/sync.py`, not changed here).
- A failed `git commit` error in `sync._git` prints the whole multi-line commit message and, with a silent hook, no reason.
- A project registered under the name `workshop` or `water-mill` syncs that target, not its path (seen by reading `_sync_one`, not run; older than this bead).

**Not changed.** `scripts/init.sh` and `make-example.sh` call `add` with `--no-sync`, so they are unaffected (read, and the init-script tests are in the gate above).

**Left behind.** Worktree `base-3te` (holds the copied test file) and the folder `try3te`, in `/tmp/claude-0/s/936953195673/scratchpad/`; the worktree is not removable without force.

**Run record:** `/home/user/.mill-stage/water-mill/3te/agent-runs/millstone-water-mill-3te-adcf43da47b2.jsonl`; sluice commits it.

## Bolter (2026-12-24)

Reviewed PR 359 at fc5fe5f against its merge-base with main. Report-only: nothing pushed or committed.

**Sources used:** `CODING_STANDARDS.md`, `docs/adr/` (0001 to 0018, by title; none is about `add`), `CONTEXT.md`, `CLAUDE.md`, `docs/MASTER-RULES.md`. **Missing:** `CONTRIBUTING.md`.

**Blocking: none.** Checked and conforming: exit 1 when the sync step refuses (the registry was already written, so it is not a refusal in `CONTEXT.md`'s sense); real git in the tests, asserting on history, tree and registry; no bead id, finding id or model name in the shipped guide; `knowledge/findings.jsonl` untouched by the branch.

**Advisory** (judgements, none blocks)
1. An assertion that can no longer fail: `tests/test_add_local.py`, `test_a_refused_local_route_leaves_the_project_alone_and_registered`, last line, `assert "may be written" not in out`. The program stopped printing those words in fc5fe5f. Shown in a scratch copy: with `if local and isinstance(exc, sync.SyncError):` in `cmd_add` changed to `if local:`, so that every refusal also prints the hint, all 16 tests still pass. The handoff's eleven mutations ran before that rewording. Fix: assert on the present words, `"a rerun does not" not in out`, and show it red with that mutation. Close to the rule "A step that cannot fail must not be part of a green result", which is written about gate steps, so not called a breach. Small enough for sluice to fix here.
2. Out-of-date sentence in a shipped guide: `starter/files/docs/START-HERE.md`, section 3.5, lines 348 to 349, still says `--no-sync` skips copying canon "by a pull request, because the example has no GitHub repository yet". Plain `add` would now make one local commit there, as the same file's later paragraph says. Fix: say it skips the step that copies canon into the project, which the guide runs separately as `sync example --local`.
3. Unwrapped lines left by the edit: `docs/AI.md` line 1105, and the short line in `START-HERE.md`'s "The sync pull request". Cosmetic.

**What failed or was not verified:** nothing was refused. The full gate was not run (by instruction); CI's `verify` was still in progress when read. `tests/test_add_local.py` passes here, 16 of 16.

**Findings:** none -- no blocking finding, and only a blocking one is recorded.

**Left behind:** the folder `/tmp/claude-0/s/936953195673/scratchpad/bolt-3te-mut` (scratch copy with the mutation applied; not a worktree).

**Run record:** `/home/user/.mill-stage/water-mill/3te/agent-runs/bolter-water-mill-3te-a99a258cabf5.jsonl`; sluice commits it.

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** Head 7d2d1d7, pushed once. `origin/main` (41452d0) had not moved past the branch, so nothing was merged in.

**Scope.** The change does what the bead asks and the pull request says plain `add` now makes one local commit. No off-limits or fenced path is touched; the branch does not change `knowledge/findings.jsonl`.

**Red before green, reproduced** on 41452d0 in a second worktree: 13 failed, 3 passed; the three are unchanged behaviour.

**Bolter's findings.** No blocking one. All three advisory ones fixed in 67d8bca: the assertion on words no longer printed, the stale reason for `--no-sync` in `START-HERE.md` section 3.5, and the unwrapped lines.

**Found and fixed.** With the "commit them there yourself" advice printed for a failed pull-request route too, all 16 tests passed. `test_a_failure_with_a_remote_names_the_plain_sync_only` now holds it (7d2d1d7).

**Mutations.** Fifteen different ones on the final code, all red. `watermill/cli.py` is as millstone left it.

**Gate, in parts, on 7d2d1d7.** `make guard lint` clean; 2624 collected, 5 + 46 + 159 + 2414 = 2624 passed, none skipped, longest 271 s. `tests/test_add_local.py` and `tests/test_exit_codes.py` under the runner-like PATH: 104 passed.

**Found, not fixed.**
- `sync --local` after a failed commit: reproduced. A repository with no remote and a failing pre-commit hook: `sync app --local` exits 1 with the files staged; remove the hook, run it again: `app: up-to-date`, exit 0, files still uncommitted (`sync_local`, `watermill/sync.py`).
- `add workshop <path>` registers the project, then its sync is refused, and the retry line it prints (`sync workshop --local`) is always refused too. The names `workshop` and `water-mill` should be refused before the registry is written.
- `scripts/make-example.sh`, the README it writes, "Register it with the factory": still gives "no GitHub repository yet to open the canon pull request on" as the reason for `--no-sync`. The commands beside it are right. Off limits here.

**Findings:** f-20261224-7944a570, f-20261224-d5d56701, f-20261224-7a6f5f79. Millstone's f-20261224-7f02c94c (and its supersede of f-20261208-cea71ea9) and f-20261224-bb01b4bc were checked against the final code and are true. All uncommitted in the session's findings worktree.

**Auto-mill beads:** none filed, by instruction.

**For the lander.** Plain `add` commits on whatever branch the no-remote checkout has checked out; that is the owner's to know, not a defect against the bead.

crew commits: attempted 2 / accepted 2 / refused 0.

**Left behind:** see the report; worktree `base-3te` and folders `try3te`, `bolt-3te-mut`, `sl3try` in the session's scratch folder.

## Tailrace (2026-12-24)

**LANDED** (MERGED). Pull request 359 is squash commit `8ff8f5aafa1992ab887bb8bd2d5727e805a2e79b` on main, from head `7d2d1d7c52475ffd617e59c0720264154c22a6a5`. The master merged it; this launch did the steps after the merge only, and merged and opened no pull request. Checked here: the forge reports it merged at that head, the commit is on `origin/main`, and `verify` on the head is `completed success`. No merge conflict.

**Bead close.** `bd close` output: `✓ Closed water-mill-3te — watermill add: fall back to the local canon route when the project has no git remote: Merged in PR #359`. The import before it printed `1 stale skipped` and updated `water-mill-zsi8` (open to closed, from main). No auto-export warning. The committed `.beads/issues.jsonl` changes one line, this bead's.

**auto-mill:** none (`bd list -l auto-mill`: no issues found).

**Sluice's three "found, not fixed" items.** The first two (the rerun of `sync --local` after a failed commit, and the names `workshop` and `water-mill` in `add`) are being filed by the orchestrator as beads. The third (`scripts/make-example.sh`) goes to another session's bead, `water-mill-6bq`, by the master's word.

**By hand.** Nothing for this bead beyond the session docs pull request. The findings are uncommitted in the session's findings worktree, for the orchestrator's findings pull request. Plain `add` now commits on whatever branch a no-remote checkout has checked out.

crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main into the session branch, its message amended before the push to carry the crew lines; the bead close; this note with the run records).

**Findings:** f-20261224-7f02c94c, f-20261224-bb01b4bc, f-20261224-7944a570, f-20261224-d5d56701, f-20261224-7a6f5f79. None recorded or superseded by this launch.

`review --lag` (the session's findings worktree) does not list this bead; it listed three others (`water-mill-c8jj`, `water-mill-dqk`, `water-mill-sst`, landed 2026-12-24) and named six checkouts as not found. That worktree does not hold this note, so the ids above, each naming this bead, are the check.
