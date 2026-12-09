# Handoff — water-mill-crz

## Millstone (2026-12-09)

**Findings:** f-20261209-055f3cbb, f-20261209-3c2d490e, f-20261209-024569ce (in the session's findings pull request). Recorded without `--by`: the findings worktree runs main's code, which has no such flag yet.

**Where things stand.** Branch `claude/crz-findings-rule`. Normal `make verify` ran green except one expected failure (CODEX.md measured sizes), fixed after; the final-tree gates are quoted in the PR and the report. Not blocked.

**What was tried and did not work.**
- `watermill sync water-mill` to refresh the rendered copies: it opened a sync pull request on GitHub (#198, branch `sync/water-mill-6f52bd53`) built from my then-partial canon, and left the worktree unchanged. I wrote the rendered files from `sync.canon_files` instead. #198 is stale and should be closed by the master.
- A `git branch -D` in a scratch clone was denied by the guardrail; I did not retry it and used a fresh clone for the walk.
- First design had a `CREW_RECORDS_ACTIVE` switch (master's ask); the owner's ruling removed it.

**Lessons for the graph.** Filed above (sync opens a PR; starter byte sizes break the CODEX.md test late; compare findings against the merge base).

**Seams.** `watermill findings-pr` via `cli.main` on a real temp git repo (the boundary a session uses; sees a real merge base); `findingspr.appended_lines`/`render` (pure: refusal and listing); `remember --by` via `cli.main` (the crew's boundary); the text of the skill, crew files and docs (`tests/test_findings_rule.py`, with planted offenders).

**Look here first.** `canon/common/.claude/skills/mill/SKILL.md`, section "Findings" (the one place the rule is carried out), then `watermill/findingspr.py`.

**Open questions for the human.** The owner's ruling says only a person merges; this is a rule agents follow, nothing prevents a token holder, and the docs say so. `review --lag` lists the bead until the person merges: intended per the ruling.

**Follow-ups worth a bead.** (1) Close or rebase stale PR #198. (2) `docs/STATUS.md` was not updated (another session edits it). (3) The "8,719" figure in docs/CODEX.md was adjusted by +14 from the earlier measure, not re-measured with `bd setup codex`. (4) A sluice check that a code PR does not touch `knowledge/findings.jsonl` could be a gate test.

crew commits: attempted 1 / accepted 1 / refused 0 (see report).

## Bolter (2026-12-09)

PR #199, branch `claude/crz-findings-rule`, head f6775fe, bead water-mill-crz. Standards axis only, report-only; no verdict.

**Sources.** Present: `CODING_STANDARDS.md`, `docs/adr/` (0001-0018), `CONTEXT.md`, root `CLAUDE.md`, `canon/README.md` conventions as summarised in `CODING_STANDARDS.md`. Missing: `CONTRIBUTING.md`, `docs/CODING_STANDARDS.md` (root one used). The session rules file was applied as the master's overrides.

**Blocking**
1. Stale cloud-mode text contradicts the new rule. `CLAUDE.md` (new "Findings" paragraph, repeated in every crew file): "Findings go into the session's findings worktree (`$FW`), never into the code branch". `canon/common/.claude/agents/sluice.md:43` (and its rendered copy `.claude/agents/sluice.md`), unchanged by the diff, still says: "`remember` goes to `$WM` only if attached; write the same findings as lines in your handoff section so tailrace can file them." In water-mill `$WM` is `$REPO`, so a cloud sluice following it writes `knowledge/findings.jsonl` in the code checkout, and tailrace now files only millstone's lessons. This is exactly the "cloud in water-mill" situation the skill says follows one rule. Conforming: "`remember` goes to `$FW` (step 5a's command) only if one was handed; with none, write the findings as lines in your handoff section and `**Findings:** NEEDS_MANUAL`."
2. `docs/STATUS.md` not updated. `CODING_STANDARDS.md` / `CLAUDE.md` "Where things are": "A change that moves the position updates STATUS.md in the same commit". The PR changes how every session's findings reach main (tailrace no longer merges them; a person must) and adds a command, `watermill findings-pr`; millstone left STATUS.md alone because another session edits it. Conforming: one dated bullet in STATUS.md's position list, or a sluice rebuttal that a process rule is not "the position".

**Advisory**
- Possible Duplicated Code: `watermill/knowledge.py` `CREW_ROLES` restates `recorded.CREW_ROLES`, held together only by a test. Fix: `from .recorded import CREW_ROLES` (or the reverse). `[auto-mill candidate]`
- Possible Mysterious failure path: `watermill/findingspr.py` `from_git.blob()` turns any `git show` failure into an empty file, so a bad ref after the merge base reads as "loses line 1". Fix: treat only a missing path as empty (`git cat-file -e`) and raise `FindingsPrError` with git's stderr otherwise. `[auto-mill candidate]`
- Wording: mill skill "Four situations": "A laptop session does the same with a plain worktree and `gh pr create`" follows the read-only/NEEDS_MANUAL sentence, so "the same" can be read as "keeps lessons in the handoff". Fix: "A laptop session makes `$FW` the same way, with a plain worktree, and opens the pull request with `gh pr create`".
- The skill commits `knowledge/agent-runs` in `$FW` and CONTEXT.md/findingspr allow it in a findings PR, while every crew file routes run records through the code branch / `$STAGE`. Not wrong, but say which route run records take, or drop agent-runs from the `$FW` add.

Merge ruling checked: no text in the diff lets any agent, orchestrator or master merge a findings PR (skill "Who merges", all four crew "Findings" sections, tailrace step 5 and cloud step 5, CLAUDE.md, starter CLAUDE.md/AGENTS.md, KNOWLEDGE.md, AI.md agree). No bead or finding id, and no model name, in canon, starter docs or CODEX.md.

**Findings:** f-20261209-9fda8706 (in the session's findings pull request). Recorded without `--by`: the findings worktree runs main's code.

Run record: `knowledge/agent-runs/bolter-water-mill-crz-ab3e7d8fde01.jsonl` (one line, quoted in the bolter report; sluice commits it).

## Sluice (2026-12-09)

**Verdict: approve_after_fixes.** The diff does what the bead and the owner's ruling ask (one findings PR per session, left open for a person; crew `remember --by` with `recorded_by`; HUMAN_ONLY refused for crew lines; a reader that prints the description from the diff; agreement test). One real bug fixed, both bolter blocking findings fixed, the master's notes folded in.

**Red before green.** Millstone's tests reference `findingspr` and `--by`, absent on main (import/argparse failure). My own fix: `test_main_merged_into_the_branch_by_union_is_still_only_appended_lines` and `test_a_line_inserted_between_older_lines_is_an_addition_but_a_reordering_is_not` failed on f6775fe (`changes line 2`), pass after 72087ec; the beads test failed on the old `render` (source_task ignored).

**Found and fixed.**
- 72087ec `findingspr.appended_lines`: compared only the tail, so after the skill's own `git merge origin/main` (union puts the branch's lines before main's new ones) every branch whose main gained findings was refused as "changes line N". Now the base's lines must appear in order and everything else is an addition. Mutation (tail-only matching restored) turns the union test red.
- 72087ec bolter blocking 1: sluice's cloud role steps now send `remember` to `$FW`, or `**Findings:** NEEDS_MANUAL` with none; the other three crew files had no such stale text (grepped). Advisory (c) reworded in the skill.
- 72087ec + final commit, bolter blocking 2: one dated STATUS.md bullet after the `mill` skill bullet; starter counts re-measured (281 files, 1177 tests, on a827751).
- f892184 merged origin/main (PR #197) cleanly; CODEX.md sizes re-measured on a827751: starter `CLAUDE.md` 4,115, `AGENTS.md` 9,209 bytes, unchanged.
- a827751, the master's notes: skill hands each agent the exact `remember` form (sentence in single quotes) and the cause rule in its first message, `$FW` made before the first agent; `--task` fills `refs.tasks`, which `findings-pr` reads (falls back to `source_task` only when empty, tested); run records stay on the code PR, `$FW` commits only `findings.jsonl` (advisory (d): the reader still lets `knowledge/agent-runs/` through, as the bead's point 1 allows).

**Not fixed (advisory, follow-ups).** (a) `knowledge.CREW_ROLES` duplicates `recorded.CREW_ROLES` (import it) [auto-mill candidate]. (b) `findingspr.from_git.blob()` reads any `git show` failure as an empty file (use `git cat-file -e`, raise otherwise) [auto-mill candidate]. (c) A gate test that a code PR's diff does not touch `knowledge/findings.jsonl` (millstone's follow-up 4). (d) Stale sync PR #198. Not filed (the orchestrator files).

**Verified.** CI `verify` on f6775fe: success. Final tree: normal `make verify` 1428 passed (5m04s), runner-like 1428 passed; built starter from a827751: 281 files, its gate 1177 passed. Rendered copies written from `sync.make_plan`/`apply_plan`; a second plan is empty.

**Findings:** f-20261209-d6a3f91d, f-20261209-d48f219b (in the session's findings pull request). Recorded without `--by` (`$FW` runs main's code).

**For the lander.** `docs/STATUS.md` and `CLAUDE.md` also change in the other session's work; merged clean at f892184. A `git stash list` I ran (read-only) was blocked by the guardrail; not retried, not needed.

crew commits: attempted 4 / accepted 4 / refused 0.

## Tailrace (2026-12-09)

**VERIFIED** (verify only; nothing merged, closed, committed or pushed). PR #199, head e6406c98a4dfab6a78e29cbcce708f0834def884 (sluice's bb10927 plus the orchestrator's merge of origin/main, which added only `HANDOFF-mill/skb.md`).

- CI check-runs on the head: `verify` completed/success (job 148303235584), the only check run. Log: ruff "All checks passed!", `1428 passed in 304.78s (0:05:04)`, no skipped or failed count, then `verify: passed`; `tests/ci_skips_fail.py` active.
- Crew lines on origin/main..branch, the two merges of main (f892184, e6406c9) excluded: f6775fe (Mill-Agent millstone), 72087ec, a827751, bb10927 (Mill-Agent sluice); Mill-Bead water-mill-crz on all four; one Co-Authored-By line each. Squash trailers: `Mill-Agent: millstone`, `Mill-Agent: sluice`, `Mill-Bead: water-mill-crz`.
- `knowledge/findings.jsonl` is not in the diff against origin/main or against the merge base; the only `knowledge/` files are the bolter's and sluice's run records.
- **Findings:** none -- landing verification taught nothing new.

## Landed (2026-12-09, orchestrator)

**LANDED** PR #199 squash-merged by the master session as a49d81d on main, at head e6406c9. CI `verify` on e6406c9: 1428 passed, none skipped. The orchestrator's gates on e6406c9: normal `make verify` 1428 passed (4m22s wall), runner-like (`tests/runner_path.py`, empty HOME, `CI=true`) 1428 passed, none skipped. The master's own gate at that head: 1428 passed in 5:21, and the agreement test went red when one crew file was changed alone.

- Starter on a827751 (sluice, the last commit changing shipped files): 281 files, 1177 tests passed, about 1m51s; docs/STATUS.md says the same.
- Bead: water-mill-crz closed on branch `claude/crz-close-beads`. Follow-ups, label `starter`, P3, no parent, on `claude/crz-followups-beads` (on main): water-mill-zs3, water-mill-271, water-mill-agw, water-mill-aks.
- auto-mill: none.
- Findings: six, in the session's findings pull request (branch `claude/crz-findings`), which only the owner merges: f-20261209-055f3cbb, f-20261209-3c2d490e, f-20261209-024569ce (millstone), f-20261209-9fda8706 (bolter), f-20261209-d6a3f91d, f-20261209-d48f219b (sluice). Recorded with main's code before the merge, so they carry no `recorded_by`; the pull request's description names the agent. `review --lag` lists this bead until that pull request merges, as the rule intends.
- Crew commits for this bead: attempted 5 / accepted 5 / refused 0 (millstone 1, sluice 4). Two tool calls were refused by the git guardrail and not retried: millstone's `git branch -D` in a scratch clone, sluice's `git stash list` check.
- Incident: millstone ran `watermill sync water-mill` without `--dry-run`, which pushed `sync/water-mill-6f52bd53` and opened PR #198; the master closed it. Recorded as f-20261209-055f3cbb; follow-up water-mill-aks.
