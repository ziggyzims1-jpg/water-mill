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
