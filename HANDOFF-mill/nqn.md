# Handoff — water-mill-nqn

## Millstone (2026-12-08)

**Where things stand.** Work is in the worktree `/tmp/claude-0/s/739561838335/scratchpad/wt-nqn`, uncommitted on purpose: the session's rules made the orchestrator the committer, so no branch, no push, no PR. Crew commits: attempted 0 / accepted 0 / refused 0 (none attempted by this agent). No tool call was refused. `make verify` result and starter gate are in the report to the orchestrator.

**What was built.** A `## Crew commit lines` section, byte-identical in the four canon crew files (millstone, bolter, sluice, tailrace), placed before "When a tool call is denied"; a sentence in each denial section pointing a refused commit to it. Millstone step 5, sluice step 5 and tailrace step 3 no longer hard-code any model; tailrace gained a `## Squash message` section and passes the message explicitly (laptop `--subject/--body`, cloud REST `commit_title`/`commit_message`). Rendered copies in `.claude/agents/` were regenerated with `watermill.sync.canon_files(root, "project")` (the same render `sync` uses; `bin/watermill drift` says water-mill matches canon). Docs: `docs/AI.md` section 2 (one place, the rule, with the old rule named) plus a section 3 row; `docs/CODEX.md` row T10 and the paragraph below the table.

**What was tried and did not work.** Nothing abandoned. `watermill sync` on water-mill itself opens a pull request (`_sync_self`), so I rendered in-process instead.

**Lessons for the graph.**
- A crew commit now names its model: `Mill-Agent`, `Mill-Bead`, `Co-Authored-By: <model its own session names>`; no file, doc, test or PR text may carry a model name (owner's decision 2026-12-08).
- The squash commit replaces the crew's commits, so its `Mill-Agent: <agent> (<model>)` lines are read from the branch's commit trailers with `git log --format='%(trailers:key=...,valueonly,separator=%x20)'` and passed to the merge explicitly (`--subject/--body`, REST `commit_title/commit_message`).
- `trial.py` `by_agent` matches `co-authored-by: claude`, so a crew commit that used the fallback wording (`model not named by session`) would count as an owner correction in the trial.
Findings: NEEDS_MANUAL

**Seams.** The text of the four canon crew files and their rendered copies (what an agent is told); real `git` in a temp repo (how a commit with those lines reads back via `%(trailers:...)` and `interpret-trailers --parse`). `tests/test_crew_commit_lines.py`. Red before green: mutating `sluice.md` alone (the timestamp sentence) failed `test_the_four_canon_files_carry_one_identical_section` and the rendered-copy test; putting a literal placeholder model into `tailrace.md` alone failed the identical-section test and the no-hard-coded-model test. Both mutations were reverted.

**Look here first.** The `Crew commit lines` section of `canon/common/.claude/agents/millstone.md`, then `tailrace.md` `## Squash message`.

**Open questions for the human.** (1) The fallback wording is `Co-Authored-By: model not named by session <noreply@anthropic.com>`; a harness whose own session line is a `Co-Authored-By` would give a commit two such lines (tailrace is told to use the one under `Mill-Bead` and not told to report the other). (2) `trial.py:913`, see lessons. (3) docs/TRIAL.md line 159 ("without a `Co-Authored-By: Claude` trailer") stays true for models whose name starts with Claude and false for the fallback wording; not amended.

**Follow-ups worth a bead.** Make `trial.by_agent` detect `Mill-Agent:` as well as `co-authored-by: claude`. Whether the bolter's `## Bolter` handoff should state `crew commits: 0`; the shared section asks every agent for the count and the bolter makes none.
