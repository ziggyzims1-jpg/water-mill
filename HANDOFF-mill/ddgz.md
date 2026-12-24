# Handoff — water-mill-ddgz

## Millstone (2026-12-24)

**Where things stand**
- Branch `claude/mill-followups-a`, pull request 333 (https://github.com/ziggyzims1-jpg/water-mill/pull/333), head 18b9120. Not merged, bead in progress, not blocked.
- Gate in parts (guard, lint, four shards): collected 2447, passed 2447, 316 s. `tests/instance/test_init_script.py` on the runner-like PATH: 51 passed, 552 s.
- The pull request also carries `HANDOFF-mill/ss5m.md` and its run records, on the master's instruction.
- crew commits: attempted 1 / accepted 1 / refused 0

**What was tried and did not work**
- `git worktree remove` of the mutation worktree was refused because it is dirty, so it is left at `/tmp/claude-0/s/291187611668/scratchpad/mut-ddgz`.

**Lessons for the graph**
- Nothing surprising.
- **Findings:** none -- a wording fix; nothing learned that a later agent would need.

**Seams**
- `scripts/init.sh` run as a process against a built starter. No test added. Mutation (`|| true` on the `wm validate example` condition) turned the renamed test red: `assert 0 == 1`.

**Look here first**
- The `scripts/init.sh` paragraph in root `CLAUDE.md`, against section 4 of `scripts/init.sh`.

**Open questions for the human**
- None.

**Follow-ups worth a bead**
- None. Seen and left as true: `starter/files/docs/START-HERE.md` and `docs/ONBOARDING.md` describe `validate` exiting 1 on the manual route before the crew files arrive; `docs/STATUS.md` tells the owner's Mac run as history.

## Bolter (2026-12-24)

Pull request 333, head 18b9120. Read, not run: `scripts/init.sh` section 4, `cmd_validate`, `_canon_targets` and `_drift_lines` in `watermill/cli.py`.

**Sources used:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0001 to 0018), root `CLAUDE.md`, the smell baseline. **Missing:** `CONTRIBUTING.md`.

**Blocking: none.** Each new sentence in `CLAUDE.md` matches the code:
- the order (make-example, add, sync --local, validate, doctor) and the `--agent` argument match section 4 of `scripts/init.sh`; a red `validate example` exits 1;
- `_canon_targets` always lists water-mill first, so drift in its own synced files makes `validate example` exit 1, as the paragraph and the test comment say;
- the test's body and assertions are unchanged, nothing else in the repository uses its old name except the bead's own text, and the new name says what the assertions check.

**Advisory (judgements; none blocks)**
1. Possible Duplicated Code, outside the diff: `docs/AI.md`, the paragraph "A newcomer's first run is one command", lists the same steps and still says the script runs `make-example.sh`, `watermill add` and `doctor --gate`, leaving out the local sync and the green `validate`. It does not say a red line is accepted, so the bead's "done when" holds. Fix: name `watermill sync example --local` and `watermill validate example` between them. [auto-mill candidate]
2. Wording, `CLAUDE.md`: "exit 1 unless it is green" sits on `validate` alone, but a failure of any of the five steps exits 1. Fix, if the line is touched again: "each of which must pass (exit 1)".

**Not verified:** no test was run here; the pass counts and the mutation result are millstone's.

**What failed:** nothing.

**Findings:** none -- a wording fix, no repeatable trap.

**Run record:** `/home/user/.mill-stage/water-mill/ddgz/agent-runs/bolter-water-mill-ddgz-af0de5dda5c1.jsonl`

## Sluice (2026-12-24)

**Verdict: approve.** Pull request 333, head 18b9120, nothing pushed by me.

**Scope.** Only the `scripts/init.sh` paragraph of root `CLAUDE.md` and the name and comment of one test. Outside those three test lines the file is byte for byte the same as on main. No fenced path. `HANDOFF-mill/ss5m.md` and its four run records ride along on the master's instruction.

**Red before green.** Docs-only in effect (prose, a test's name and comment): no behaviour changed, so nothing can be red on the base. The renamed test was shown to bite instead.

**Verified**
- Each new sentence against section 4 of `scripts/init.sh` and `cmd_validate` / `_canon_targets` in `watermill/cli.py`: all true, including that water-mill's own synced files are checked by `validate example`.
- Two mutations, one at a time, in a second worktree, each turned the renamed test red (`assert 0 == 1`): the `exit 1` after a red `validate example` removed from `scripts/init.sh`; water-mill left out of `_canon_targets`.
- My own search for text that says a red validate line is accepted: none is left. `START-HERE.md` 3.5, `docs/ONBOARDING.md` and the README that `scripts/make-example.sh` writes say `validate` is red before the crew files arrive, which is true on the manual route. `docs/STATUS.md` tells the owner's Mac run as history and says the line no longer appears.
- Gate run in parts (guard, lint, four shards), not as one `make verify`: collected 2447, passed 2447, 308 s. CI's `verify` on 18b9120: success.

**What failed**
- My first gate run: 2439 of 2447. My own fault, not the change's: I named the output folder after my role, the temporary folder sits inside it, and two scorepack tests in `tests/test_trial.py` forbid that word in text that includes the temporary path. The other six build a starter and run the same tests. The same head with a neutral folder name passed whole.

**Bolter's findings.** Blocking: none. Advisory 1 (`docs/AI.md`, "A newcomer's first run is one command", leaves out the local sync and the green `validate`): true, outside this scope, not fixed; the orchestrator files it as an ordinary follow-up, because the master allows no auto-run bead in this session. Advisory 2 ("exit 1 unless it is green" sits on `validate` alone): the sentence is true and does not mislead; left.

**Auto-mill beads:** none, by the master's instruction.

**Findings:** f-20261224-abf16b4c (temporary folder names and the scorepack tests).

**For the lander.** Nothing pushed, so the head is still 18b9120. The dirty worktree `/tmp/claude-0/s/291187611668/scratchpad/mut-ddgz` is millstone's and was left alone.

crew commits: attempted 0 / accepted 0 / refused 0

## Tailrace (2026-12-24)

**LANDED**: MERGED. Pull request 333, squash commit b2e3e1ef4fb4ff058b7c1f9e853d126c4d76529c on main, from head 18b9120fde1ce54b64716613dce8943f0aeb1950. The master session merged it and says it did so with the owner's leave; an earlier tailrace run did final checks only. This run merged nothing.

- Read after the fact: the pull request is merged at that commit and head; the `verify` check run on the head is completed with success. The squash commit differs from the head only by one line of `.beads/issues.jsonl` that main already held. Its message was not checked.
- Conflicts: none. Main was merged into `claude/mill-followups-a` before anything was written.
- Bead: `✓ Closed water-mill-ddgz — Correct CLAUDE.md on scripts/init.sh: it runs the local sync and requires validate green: Merged in PR #333`. The import before it reported `Imported 224 issues ... (1 stale skipped; use --allow-stale to restore older rows)`; the merge check then found the closed bead as the only line to change. No auto-export warning.
- auto-mill: none for this bead.
- Follow-up filed, ordinary, not auto-run: water-mill-hifi (P3, starter), the `docs/AI.md` paragraph that leaves out the local sync and the green `validate`.
- By hand: the findings branch `claude/mill-followups-a-findings` is local commits only until its pull request is opened, and f-20261224-abf16b4c reaches main only when a person merges it. The orchestrator opens the session docs pull request. This is the last bead of the session.
- Left in place: millstone's dirty worktree `/tmp/claude-0/s/291187611668/scratchpad/mut-ddgz`.

crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main, the bead close, and the commit holding this note, counted as written)

**Findings:** f-20261224-abf16b4c (sluice); landing taught nothing new.

`review --lag` (run from the findings worktree with `--root` on this note's worktree) still lists this bead: `water-mill-ddgz [water-mill] landed 2026-12-24`. The finding is on the unmerged findings branch, not in this tree, so this is expected until a person merges it. The same run also lists 1lb4, c8jj, keke and z3l3, and did not check seven projects with no checkout here.
