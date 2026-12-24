# Handoff — water-mill-aks

## Millstone (2026-12-24)

### Where things stand
- PR 351, https://github.com/ziggyzims1-jpg/water-mill/pull/351, head 92ee94e on
  `claude/mill-batch-a1`. One file: `docs/AI.md`, section 9. Not blocked.
- Gate in parts on the committed tree: `make guard lint` exit 0; 2511 collected tests in
  four parallel shards, 628 + 627 + 629 + 627 passed, all exit 0 (590s, 54s, 29s, 24s).
  CI had not been read at sign-off.
- **The bead stays open** by the master's narrowing: a refusal from a worktree or a flag
  such as `--open-pr` is the owner's choice. Do not close it on merge.
- The branch also carries the hifi handoff and run records; not mine, untouched.
- `main` moved during the run (`docs/CODEX.md` and the bead file); not merged in, no
  file overlaps.
- crew commits: attempted 1 / accepted 1 / refused 0.

### What was tried and did not work
- Nothing abandoned. Earlier findings on `watermill/sync.py` suggest writing
  `sync.canon_files` output by hand; the doc names `make_plan`/`apply_plan` instead (the
  master's brief), which also handles removed files and the settings merge. Rehearsed on a
  scratch copy with a planted edit: listed, written, second plan empty.

### Lessons for the graph
- None new: the trap and the `--dry-run`-until-merge behaviour are already recorded.

**Findings:** none -- nothing surprising that the graph does not already hold.

### Seams
- None; docs-only.

### Look here first
- The `**Warning:**` paragraph in `docs/AI.md` section 9, against `sync_project` in
  `watermill/sync.py` and `_sync_self` in `watermill/cli.py`.

### Open questions for the human
- The second half of the bead: should a real `sync` refuse from a worktree, or need an
  explicit flag?

### Follow-ups worth a bead
- None.

## Bolter (2026-12-24)

Reviewed PR 351 at 92ee94e, the `docs/AI.md` hunk only. The hifi note and the four run
records on the branch were expected and not reviewed. No gate run (prose diff).

**Sources used:** `CODING_STANDARDS.md`, `CONTEXT.md` (Canon, Sync), `docs/adr/` (0006 bears
on this), `CLAUDE.md`, `docs/MASTER-RULES.md`, the smell baseline. **Missing:** `CONTRIBUTING.md`.

**Blocking: none.**

**Claims checked, true of the code**
- Pushes a `sync/...` branch and opens a pull request: `sync_project` in `watermill/sync.py`;
  the comparison is with the fetched remote base, so `--dry-run` lists changes until the merge.
- From a worktree too: `_sync_self` in `watermill/cli.py` passes the root through, with no
  worktree check.
- `watermill drift` checks the factory's own tree: `_canon_targets` puts `water-mill` first.
  Run in a detached worktree of the head: "checked 1, all match canon".
- The local plan: on a scratch copy with one planted edit to canon's `bolter.md`, the check
  named the rendered copy, `make_plan` + `apply_plan` wrote it, the second plan was empty.

**Advisory** (judgements; none blocks)
1. Omission, `docs/AI.md` section 9 warning: it names `sync water-mill` and `sync <project>`
   but not `sync --all`, listed just above it. `cmd_sync` runs the same route for the factory
   and every active project, so `--all` can open the most pull requests. Fix: cover every
   form in the opening words (text in item 2).
2. Longer than asked, same paragraph: six lines where the bead and the master asked for one.
   The dry-run and drift sentences are true but are extra. Possible one sentence, covering
   item 1: "**Warning:** run without `--dry-run`, `sync water-mill`, `sync <project>` and
   `sync --all` push a branch and open a pull request, from a worktree too; to refresh the
   factory's own rendered copies, use `sync.make_plan` with `sync.fs_reader`, then
   `sync.apply_plan`."
3. Contradicting advice in code, outside this docs-only diff: the paragraph sends the reader
   to `watermill drift`, but on drift `_sync_fix` (`watermill/cli.py`) prints
   `watermill sync water-mill` as the fix, the very command warned about, and the `--local`
   refusal in `_sync_one` says the same. Fix belongs with the open half of this bead, so not
   marked as an auto-mill candidate. Dropping the drift clause (item 2) avoids it here.

**Findings:** none -- the trap and the local route are already in the graph
(f-20261209-055f3cbb, f-20261209-b20c7bc1).

**What failed:** no call was refused. One `git grep` of mine was malformed and was redone.
**Not verified:** a real `sync` was not run (forbidden); the push and pull request were read
from the code. CI was not read.

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** Head a90b739. The one-line warning the bead asked for is
where `docs/AI.md` section 9 lists the command; no flag and no refusal was added, as the
master narrowed it. **The bead stays open** for that half, the owner's choice.

- **Scope:** `docs/AI.md` is the only file of this bead; the hifi note and four run records
  were expected. No fenced path, no change to `knowledge/findings.jsonl`.
- **Red before green:** docs-only.
- **Bolter blocking findings:** none to resolve.
- **Fixed (a90b739), from the advisory list:** item 1, `sync --all` is now named; item 2,
  the six-line paragraph is one sentence. `--local` is named as the other form that opens
  no pull request. The pull request text was updated to match.
- **Verified:** read `_sync_one`, `_sync_self`, `cmd_sync` and `sync_project`: all three
  named forms reach the push, with no worktree check. Rehearsed the local recipe on a scratch
  copy with one planted edit to canon's `bolter.md`: one change listed, written, second
  plan empty. `sync water-mill --dry-run`: up to date.
- **Gate on the final tree, in parts:** guard and lint exit 0; 2511 collected, shards
  448 + 677 + 713 + 673 passed, all exit 0. CI `verify` on a90b739: success.
- **Not fixed:** bolter's item 3. `_sync_fix` and the `--local` refusal in `_sync_one`
  (`watermill/cli.py`) still recommend plain `watermill sync water-mill`, the command warned
  about. Code was off limits; it belongs with the open half of this bead.
- **Not verified:** a real `sync` was not run (forbidden). No mutation test: no test here.
- **Auto-mill beads filed:** none (filing was not allowed this run).
- **For the lander:** do not close the bead. `main` moved, with no overlapping file.
  GitHub reports the pull request mergeable but `blocked`: the rules on `main` ask for one
  approving review and it has none. If the merge is refused for that, stop and report.
- **What failed:** nothing was refused. A diff request with a stray filter failed; the diff
  was read with git instead.
- crew commits: attempted 1 / accepted 1 / refused 0. Pushes: 1.

**Findings:** none -- the trap and the local route are already in the graph
(f-20261209-055f3cbb).

## Tailrace (2026-12-24)

**LANDED** pull request 351, squash commit e01da60d4e26a66b9eb99f2b4e249170ebca28ee on main, from
head a90b7394200e1896a7c8585bb3b9a2f7affd6fc9. The master merged it; this run did only the steps
after the merge and did not itself read the checks.

- **The bead is open, not closed.** The warning is in `docs/AI.md` section 9. Whether `sync`
  should refuse from a worktree or need an explicit flag is the owner's choice. With that half:
  `_sync_fix` and the `--local` refusal in `_sync_one` (`watermill/cli.py`) still recommend plain
  `watermill sync water-mill`.
- **bd, verbatim:** `Imported 227 issues from .../aks/main.jsonl (1 stale skipped; use --allow-stale
  to restore older rows)`; `Updated 2 existing issue(s): water-mill-dqk: status open → closed,
  close_reason; water-mill-sst: status open → closed, close_reason`; `✓ Updated issue:
  water-mill-aks`; `Exported 228 issues`. No auto-export warning. The bead is now open with a note.
  The merge of the export into main's file changed `water-mill-aks` only.
- **Conflicts:** none; `origin/main` merged cleanly into the session branch.
- **auto-mill:** none (`bd list -l auto-mill`: no issues found).
- **By hand:** the owner's choice on the second half of the bead.
- crew commits at writing: attempted 1 / accepted 1 / refused 0 (the merge of main); two more
  follow, the bead line and this note.

`review --lag`, run from the merged worktree after this section, lists no unrecorded bead.

**Findings:** none -- landing taught nothing the graph does not already hold.
