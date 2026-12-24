# Handoff — water-mill-hdjv

## Millstone (2026-12-24)

**Where things stand.** Branch claude/mill-fixes-z, head bd58b18, PR https://github.com/ziggyzims1-jpg/water-mill/pull/318. `make verify` 2316 passed (903 s); runner-like 2316 passed (950 s); `test_bolter.py`, `test_skills.py`, `test_sync.py`, `test_git_guardrail.py` in a built starter 295 passed; `watermill validate` says `water-mill: synced files match canon`. PR checks were not waited for. Not blocked. main had gained only a bead update when pushed.

crew commits: attempted 1 / accepted 1 / refused 0

**Every place the recipe or a discard was found.**
- `canon/common/.claude/agents/millstone.md`, "Show the red in the PR body": rewritten (second worktree).
- Same file, the "Prove your test catches" paragraph: patch-file recipe replaced by the no-discard sentence.
- `canon/common/.claude/agents/sluice.md`, step 4: mutations now in a second worktree; step 4a's reproduction too.
- `.claude/agents/millstone.md`, `sluice.md`: re-rendered with `sync.make_plan` + `apply_plan` on the worktree.
- `CODING_STANDARDS.md`, written conventions, and `docs/AI.md` section 2: updated.
- `tailrace.md`: `reset --keep` line only explains; unchanged. Its merge step takes main's `.beads/issues.jsonl` with a checkout of a ref and that one path. Kept: it resolves a conflict in a throwaway worktree, both sides are committed, no work is lost. The test excuses that exact command only.
- `bolter.md`, the `mill`, `tdd`, `diagnosing-bugs` and other canon skills, `CONTEXT.md`, `docs/STATUS.md`: no recipe. `docs/STATUS.md` unchanged.
- Not canon, not touched: `starter/files/docs/START-HERE.md` tells a person to put a practice file back with a checkout of that file.

**What was tried and did not work.** Running two of the changed test files in a freshly built starter fails twice until the folder is `git init`ed (the two tests ask git whether files are ignored); unrelated to this change. `watermill sync water-mill` would push and open a pull request, so the copies were rendered with the sync functions.

**Red evidence.** By the new recipe: committed, second worktree at d27d5cd, only `tests/test_bolter.py` copied in: 1 failed (three canon lines named), 69 passed. The planted cases check the test's own rule, so they pass there; their red is 12 mutations of the check in a second worktree (each forbidding word, "use", "run", adjacency, the bead-file excuse removed and widened, first match only), each failing at least two cases.

**Mutation method.** A second worktree; it discards nothing because nothing in the review or work tree is touched, and the mutation is made in a copy that is removed whole.

**Seams.** `discard_instructions(canon)` in `tests/test_bolter.py` (real canon and planted folders); `watermill validate` for the copies.

**Lessons for the graph.** One recorded.
**Findings:** f-20261224-f155cce7 (in the session's findings pull request). No supersede proposed: f-20261028-99137e, f-20260925-aad44a and f-20261217-cda5f875 describe patch-file or reverse-patch remedies the crew no longer uses, but their warnings are still true.

**Look here first.** `discard_instructions` and its three patterns at the end of `tests/test_bolter.py`. It reads line by line: a forbidding word on the previous line of a wrapped sentence does not excuse (strict on purpose). It only knows the forms the bead lists: `checkout -f`, `switch --discard-changes` and a checkout of a bare path without `--` pass.

**Open questions for the human.** None.

**Follow-ups worth a bead.** None filed. The owner's starter guide line above, if the guide should follow the same rule.

## Bolter (2026-12-24)

PR 318, head bd58b18, reviewed against base d27d5cd (this bead's own commit) and `origin/main` (the pull request's file list).

**Standards sources.** Used: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0004, 0005 and 0009 bear on this), `canon/README.md`, root `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md` (not a finding).

**Checked.** `tests/test_bolter.py`, `test_skills.py`, `test_sync.py`: 177 passed in a detached worktree. The two crew copies differ from canon only by the managed header. No off-limits path is in the pull request. The gate was not rerun.

**Blocking: none.**

**Advisory.**
1. `canon/common/.claude/agents/sluice.md:20` (and its copy), with step 5 at line 23. A defect, not a smell; advisory only because no repository document states the rule it breaks. "Commit your fixes first" stands in step 4, where the laptop worktree is on a detached HEAD (`worktree add "$WT" origin/<branch>`). An agent that commits there and then runs step 5's `checkout <branch>` leaves the commit behind, and the push sends nothing. Reproduced in a temp repository: git warned "you are leaving 1 commit behind" and the fix was gone from the tree. Cloud mode is not affected (it stays detached and pushes `HEAD`). Fix: "commit your fixes first, on the PR branch as step 5 says (cloud: on the detached HEAD)".
2. `canon/common/.claude/agents/millstone.md:31`, part (3). "Copy only the new or changed test files" leaves out what they import: a changed `conftest.py`, helper or fixture. The run then fails on an import or fixture error, which is red for the wrong reason. Fix: "the new or changed test files and any changed test helper or fixture they need; the red must be the assertion, not an import error the missing helper causes".
3. `millstone.md:31` and `sluice.md:20`. "First making sure what runs is the base's code" does not say how. Fix: "run from inside `<new path>` and print the imported module's `__file__`". In water-mill itself the import does resolve to the current worktree.
4. `docs/adr/0004-never-git-stash-and-the-git-guardrail.md:6` still gives "snapshot with a patch file instead" as the rule, which `CODING_STANDARDS.md` no longer says. Fix: one dated sentence saying the alternative is now a commit and a second worktree. The hook's own message says the same old thing, but the hook is off limits here (water-mill-axi).
5. `tests/test_bolter.py`, `_GIT` and `FORBIDDEN`. Two gaps the handoff does not name: `_GIT` knows only `-C` and `-c`, so a discard after `--no-pager` passes; and "if not" directly before a discard excuses it. Fix: allow any leading option in `_GIT`, exclude "if not" in `FORBIDDEN`, one planted line each.

No `[auto-mill candidate]`: items 1 to 3 are small wording fixes in this bead's own scope, and 4 and 5 fit here too.

**Findings:** none -- no blocking finding, and the traps above are wording to correct in this pull request.

**What failed.** Opening f-20261223-81168407, which the bead names, answered "No such id" in this checkout.

Run record: `/home/user/.mill-stage/water-mill/hdjv/agent-runs/bolter-water-mill-hdjv-a828f8c97436.jsonl`

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** PR 318, head 4769370 (fix 1189d89, then main merged in). The five things the bead asks for are there, no off-limits path is changed, and the recall step's CELL sentence is untouched in every crew file.

**Red before green.** Reproduced: `origin/main` in a second worktree with only the new `tests/test_bolter.py`: 1 failed, 75 passed, naming the same three canon lines millstone quoted.

**Bolter's findings.** None blocking. All five advisories fixed in 1189d89:
1. `sluice.md` step 4: fixes are committed on the PR branch as step 5 says (cloud: on the detached HEAD).
2. `millstone.md`: changed helpers and fixtures are copied in too; the red must be the assertion.
3. Both files: run from inside the new worktree and, in Python, print the module's `__file__`.
4. ADR 0004: one dated amendment.
5. `tests/test_bolter.py`: any leading git option is seen through, "if not" no longer excuses; three planted lines.

**Verified.**
- Both recipes followed in a throwaway repository, laptop and cloud route. The fix reached the branch on the remote, the mutation did not, and the work trees were clean afterwards. Copying the test without its changed helper did give the wrong red (a missing attribute), and with it the assertion.
- Five mutations of the check in a second worktree, each red: old option pattern (4 failed), options without values (4), "if not" excused (2), bead-file excuse widened (4), adjacency dropped (10).
- `make verify` on 4769370: 2332 passed, 825 s. Runner-like: 2332 passed, 827 s. Before the merge of main, on 1189d89: 2322 passed both ways (838 s, 836 s).
- Built starter: the four changed or neighbouring test files, 301 passed after `git init`.
- `watermill validate`: `water-mill: synced files match canon`. No `watermill sync` was run.

**Tailrace's exception.** Acceptable: a merge in a throwaway worktree, both sides committed. It excuses that exact command only, though in any crew file, not just `tailrace.md`.

**What failed.** My first starter test run used a folder an earlier agent had left in the scratchpad (its build was refused as not empty) and proved nothing; rebuilt in my own folder. Main gained code while the first gate ran, so the gates were run twice.

**Not fixed.** The check does not see `checkout -f`, `switch --discard-changes`, or a checkout of a bare path without `--`; the bead does not list them. The guardrail hook's own message still recommends a patch file; the hook is off limits here (water-mill-axi). `starter/files/docs/START-HERE.md` tells a person to put a practice file back with a checkout; it is not a crew instruction.

**For the lander.** The PR body is updated to the new head. Its checks were still to run on 4769370 when this was written. Main gained nothing beyond the head at push time.

**Auto-mill beads:** none (not allowed this session).
**Findings:** f-20261224-ed4e3bab, f-20261224-8e50e88e. No supersede.

crew commits: attempted 2 / accepted 2 / refused 0

Run record: `/home/user/.mill-stage/water-mill/hdjv/agent-runs/`, the file starting `sluice-`.

## Tailrace (2026-12-24)

**LANDED** -- MERGED. PR 318 squashed into main as 42f1211, at the head sluice approved (4769370). Both check runs on that head (`verify`, `sync`) were completed and success before the merge. Main had gained only one bead update beyond that head. No conflict: the later merge of main into the session branch was automatic, and main's bead file was taken for it.

**Bead close.** `bd close` answered: "Closed water-mill-hdjv — Millstone shows the red on the base in a second worktree, never by discarding its own change: Merged in PR #318". The import before it said "1 stale skipped". No auto-export warning. `beads_merge` changed this bead's line only.

**Follow-ups.** auto-mill: none (the two open `auto-mill` beads, water-mill-etza and water-mill-tmtm, are not this bead's). One ordinary bead is on main already: water-mill-1lb4, the discard check also catching the forced forms.

**Findings:** f-20261224-f155cce7, f-20261224-ed4e3bab, f-20261224-8e50e88e. Landing added none. `review --lag` run from the findings worktree did not list this bead; it listed only checkouts it could not find. That worktree does not hold this note, so the run does not prove the note was read. The findings pull request is the person's to merge.

**By hand.** The session docs pull request (this note and the run records on `claude/mill-fixes-z`), and the project syncs, which are the master's.

crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main, the bead close, this note with the run records)
