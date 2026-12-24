# Handoff — water-mill-ats

## Millstone (2026-12-23)

- **Where things stand** — Not blocked. Pull request 310 (https://github.com/ziggyzims1-jpg/water-mill/pull/310), branch `claude/mill-fixes-z`, head f6a3212409b8494b85c22e746691d0eef2dc503a. On that commit: `make verify` 2156 passed (pytest 872.12s); runner-like run 2156 passed (pytest 870.27s); both at once, each with its own TMPDIR. Ruff clean. The CI `verify` check on that head completed with success. Bead left open. `origin/main` had moved to 99105216e9aba99b7da7a66183fd55eae75c66b8; a trial merge showed no conflict, and the gates were not run on a merge with it. The worktree is removed.
- **What was refused, earlier in this run** — one Bash call that tidied the test helper, ran tests and ruff, saved a patch, restored `watermill/cli.py`, ran the new tests red, then ran `git checkout -q -- .` and `git apply ../ats.patch`. The whole call was stopped before any of it ran: `BLOCKED by the git guardrail: git checkout . (discards all working-tree changes).` / `The owner has forbidden this; do not retry or reword it. Report BLOCKED to the orchestrator if the task truly needs it.` I stopped and reported. The orchestrator then said to finish (the master agreed), with no restore, reset, clean or stash of any kind for the rest of the bead.
- **What was tried and did not work** — the whole-tree restore was never needed. The failing assertion lines were taken from a second detached worktree at the base with the two changed test files copied in, then removed. The first `agents record` exited 2 because the run tag from the first report was also in the orchestrator's transcript; a fresh tag worked.
- **The new line** — `example: synced files DIFFER from canon: 77 files missing (first three: .agents/skills/MATTPOCOCK-SKILLS-LICENSE, .agents/skills/code-review/SKILL.md, .agents/skills/code-review/agents/openai.yaml) (watermill sync example --local: this checkout has no git remote, so no pull request)`
- **Choice made** — the summary starts at four missing files, only when every differing path is missing; one to three, or a partly drifted project, keep the full list. The crew's choice, agreed by the master, not the owner's.
- **Lessons for the graph** — one recorded, below.
- **Findings:** f-20261223-a25723f4 (in the session's findings pull request)
- **Seams** — `watermill validate` through `watermill.cli.main`, because the printed line is the behaviour.
- **Look here first** — `_drift_lines` in `watermill/cli.py`, then `app_line_after` and the three tests under it in `tests/test_sync.py`.
- **Consumers checked** — `scripts/init.sh` expects `validate` green after the local sync and does not parse the line. `tests/instance/test_init_script.py` ran inside both gates.
- **crew commits: attempted 1 / accepted 1 / refused 0**
- **Open questions for the human** — none.
- **Follow-ups worth a bead** — the quiet `watermill drift` line and `_report_only_paths` in `watermill/cli.py` still list every path. The root `CLAUDE.md` paragraph on `scripts/init.sh` still says `validate`'s exit 1 is accepted for the example's DIFFER line, but the script now requires green.
## Bolter (2026-12-23)

- **Reviewed** — pull request 310 at f6a3212409b8494b85c22e746691d0eef2dc503a. Report-only: nothing pushed, edited or committed.
- **Sources used** — `CODING_STANDARDS.md`, `docs/adr/` (titles only; none was opened, 0006 is the nearest by title), `CONTEXT.md` (Canon, Sync), root `CLAUDE.md`, `docs/MASTER-RULES.md`. No `CONTRIBUTING.md`.
- **Blocking: none.** No off-limits file in the diff.
- **Advisory** (all judgements)
  1. Possible Primitive Obsession, `watermill/cli.py:185-187`: `_drift_lines` works out "missing" by testing for and stripping the ` (missing)` text that `sync.check` adds at `watermill/sync.py:750`. A change to that wording breaks the summary from another module (the new tests would catch it). Fix: give `sync.Drift` a `missing` tuple of plain paths, filled in `check`, and use it here. [auto-mill candidate]
  2. Comment, `watermill/cli.py:182`: "Never synced:" is not what the condition tests. A project never synced that already has its own `.claude/settings.json` has 77 differing paths, that one not marked missing (seen with `sync.check` on a temporary folder), so `validate` still lists all 77. This follows the bead's literal condition and `docs/ONBOARDING.md` says it. Fix: reword to "Every differing file is missing:". Whether that case should be summarised is sluice's or the master's call.
  3. Stale text, older than this change (since e3c3837): root `CLAUDE.md:121` ("explains the one red `validate` line") and `CLAUDE.md:134-135` (exit 1 accepted when the DIFFER line is the one red line). Millstone is right: `scripts/init.sh:481-489` runs `sync example --local`, then exits 1 unless `validate` is green. Fix: say it runs the local sync and requires `validate` green. The same stale idea is in the comment and test name at `tests/instance/test_init_script.py:1050-1053`.
  4. Line wrap, `starter/files/docs/START-HERE.md:362`: the edited paragraph has one line longer than its neighbours. Fix: rewrap.
- **Tests run** — `tests/test_sync.py`, `tests/test_make_example.py`, `tests/test_canon_drift.py`: 109 passed. The whole gate and the red-on-base run were not repeated.
- **What failed** — nothing; no call was refused.
- **Findings:** none -- no blocking finding, and the points above are smells or one-off stale text.
- **Run record** — `/home/user/.mill-stage/water-mill/ats/agent-runs/bolter-water-mill-ats-af2e93e5fa6a.jsonl`
- **crew commits: attempted 0 / accepted 0 / refused 0** (report-only)

## Sluice (2026-12-24)

**Verdict: approve_after_fixes.** Pull request 310 at b45f2e88717d4118981e23fd7878aa7854c22bc2.

**Scope.** The change is `_drift_lines` in `watermill/cli.py`, its tests, and one sentence each in `docs/ONBOARDING.md` and `starter/files/docs/START-HERE.md`. Nothing off limits; `knowledge/findings.jsonl` untouched. The `zfp2` note and run records are the previous bead's, expected on this branch. All parts of the bead are met: the count with three names, the fix hint kept, the full list for a partly differing project, a test for each. Listing one to three missing files in full is narrower than the bead's words; it is the crew's choice, agreed by the master.

**Red before green.** Reproduced: the two changed test files on main at 9910521 give 2 failed, 87 passed; with the change, 89 passed.

**Fixed, in one push.**
- 898a5df: the comment in `_drift_lines` now says what the condition tests (bolter's point 2), and the long line in START-HERE is wrapped (point 4).
- b45f2e8: main at 9910521 merged in. No conflict; the bead file is main's.

**Bolter.** No blocking finding. Points 1 and 3 are right and left for follow-ups, below.

**Verified.**
- On b45f2e8: `make verify` 2169 passed, 912 s; runner-like 2169 passed, 910 s, no skips. Run at once, each with its own `TMPDIR`.
- Five mutations, each caught: the limit of three moved up and down, `all` turned into `any`, four names instead of three, the fix hint dropped.
- By hand on a practice project: 77 files missing gives the short line; adding a `.claude/settings.json` of its own brings back the full list; after `sync example --local`, `validate` exits 0.

**What failed.** Nothing in the change. Known limit: a never-synced project that already has its own `.claude/settings.json` still gets all 77 paths. That is the bead's literal condition, and the master's ruling keeps it.

**Findings:** none -- the fixes were a comment and a line wrap, and no mutation showed a gap.

auto-mill: none (the session's rule). Follow-ups worth a bead, given to the orchestrator:
- Shorten the same all-missing list in `watermill drift` and `_report_only_paths`, with a `missing` field on `sync.Drift`.
- Correct root `CLAUDE.md` on `scripts/init.sh`, and one test's name and comment.

crew commits: attempted 2 / accepted 2 / refused 0.

**For the lander.** Pin the head to b45f2e8. Its `verify` check had only just started when this was written; it takes about 15 minutes.

## Tailrace (2026-12-24)

**LANDED** — MERGED. Pull request 310 squashed into main as 010a070875e89d5eb2e5846b2b8abae4e0086b4b, at the verified head b45f2e88717d4118981e23fd7878aa7854c22bc2. On that head `verify` and `sync` completed with success.

- **Main before the merge** — it had moved from 9910521 to 1fedbe7. It was read in the same call that merged, and checked just after: the two commits change only `.beads/issues.jsonl` (two lines added, the follow-up beads), so step 0b was met. The check should have come before the merge call.
- **Conflicts** — none. Merging main into the session branch afterwards was clean.
- **Bead** — `bd close` printed: "Closed water-mill-ats — validate/drift: summarise a never-synced project's DIFFER line instead of listing ~85 paths: Merged in PR #310". No auto-export warning. The import before it printed "Imported 211 issues (1 stale skipped; use --allow-stale to restore older rows)"; the merge script then confirmed that this bead's line was the only change.
- **auto-mill: none** for this bead. `bd list -l auto-mill` shows only water-mill-etza, about `recall.py`, not filed from this bead.
- **Follow-ups filed** — water-mill-ss5m and water-mill-ddgz.
- **Findings:** f-20261223-a25723f4 (recorded in the findings worktree; it reaches main only when a person merges the session findings pull request). Landing taught nothing new. `review --lag` from the findings worktree did not list this bead; its output: "Checkout not found, so not checked:" and six other projects.
- **By hand** — the orchestrator merges main into `claude/mill-fixes-z` if it is behind, keeps the bead-close commit out of the session docs pull request, and opens that pull request.
- **What failed** — no call was refused.
- **crew commits: attempted 3 / accepted 3 / refused 0** (tailrace: the merge of main, the bead close, the handoff and run records).
