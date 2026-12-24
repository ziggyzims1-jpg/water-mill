# Handoff — water-mill-8juj

## Millstone (2026-12-24)

**Where things stand**
- Branch claude/mill-followups-b, pull request 340 (https://github.com/ziggyzims1-jpg/water-mill/pull/340), head c6f6a64, one push. Not blocked.
- Gate on the final tree, run in parallel parts: guard and lint pass, 2477 of 2477 tests pass. CI not yet read.
- crew commits: attempted 2 / accepted 2 / refused 0.
- Scratch worktrees left in place because removing them needs a forced removal: red-8juj, mut-8juj (both in the session scratchpad).

**What was tried and did not work**
- A one-call transcript in the recorded test: the counts cap at one per call, so a badly worded line could pass. The test now asks twice with one answer shown.
- Printing from knowledge or recall: the MCP tool reads through both, so the print is in cmd_recall.

**Lessons for the graph**
- A counts-unchanged test for a new recall line needs two calls and one answer.
- **Findings:** f-20261224-cfd497cd (in the session's findings pull request)

**Seams**
- cli.main for recall (stdout, stderr, exit code); mcp.Server.call (unchanged answers); recorded.recall_use (counts).

**Look here first**
- knowledge.not_a_file and its two callers, review.graph_refusal and cli.cmd_recall. A stat that fails returns None, so review still gets its old message from the open that follows.

**Open questions for the human**
- None.

**Follow-ups worth a bead**
- None.

## Bolter (2026-12-24)

Reviewed 4064cb5..c6f6a64 (the bead's two commits) of pull request 340; the tmtm files ride along and were not reviewed.

- **Sources:** CODING_STANDARDS.md, docs/adr/ (0009, 0010, 0013, 0014 bear on it), CONTEXT.md, CLAUDE.md, docs/KNOWLEDGE.md, docs/MASTER-RULES.md. Missing: CONTRIBUTING.md.
- **Ran:** tests/test_recall.py, test_record.py and test_review.py at the head: 184 passed. Not the gate.
- **Blocking:** none.
- **Advisory:**
  1. Doc disagrees with itself (judgement; describes behaviour, so not a rule). docs/KNOWLEDGE.md, "Asking by file", says a refused file question puts "the reason on stderr and nothing else". With a folder at the findings path, `recall x --path /abs` now prints the warning line and then the refusal (seen, exit 3). Fix, either: in cli.cmd_recall print the warning after the argument refusals, just before the search (and before the --detail answer), or say in the new paragraph that a refusal carries the line too. No test covers a refusal together with a bad findings path.
  2. Possible Mysterious Name: knowledge.not_a_file reads as a yes/no question but returns a sentence, and returns None for a missing path, which is also not a file. Fix: a name for what it returns, such as why_not_a_regular_file. Two callers.
  3. Wording: the new paragraph in docs/KNOWLEDGE.md says the MCP tool "answers as it did" and the exit code "stays as it was", which only makes sense beside the old version. Fix: say it answers with no findings and prints nothing, and that the line does not change the exit code.
- None is marked an auto-mill candidate: each is a line or two on this branch, cheaper for sluice to settle here.
- **Findings:** none -- nothing surprising that a later agent would repeat.
- **Run record:** /home/user/.mill-stage/water-mill/8juj/agent-runs/bolter-water-mill-8juj-aa500a6e7be4.jsonl (for sluice to commit).
- What failed: the first recall by --diff was refused for want of --repo; it worked with it.
- Left in place: the detached worktree wt-bolt-340 (session scratchpad); it holds the untracked run record, so removing it would need a forced removal, which this session forbids.

## Sluice (2026-12-24)

- **Verdict:** approve_after_fixes. The change does what the bead and the master's conditions ask; `watermill/mcp.py` is untouched and no file off limits is changed.
- **Red before green, reproduced:** the branch's tests on 4064cb5 in a second worktree: 9 failed, 118 passed, the folder and device cases among the failures. The MCP test and the new refusal test pass there, as they should.
- **Bolter's blocking findings:** none. Its three advisory points are all fixed in d39282a:
  1. `cli._warn_findings_unreadable` is called just before the `--detail` answer and just before the search, so a refused question prints its reason alone. New test, three refusals: `test_a_refused_question_gives_its_reason_and_no_findings_warning`.
  2. `knowledge.not_a_file` is now `knowledge.why_not_a_regular_file`.
  3. The paragraph in `docs/KNOWLEDGE.md` no longer describes itself beside an older version.
- **Mutations** (second worktree, one at a time, all caught): warning before the refusals; none for `--detail`; none for a search; on stdout; also for a missing file; folders only; printed from `knowledge`; ignored by `review.graph_refusal`.
- **Gate** on d39282a, in parallel parts: guard and lint pass, 2480 of 2480 tests pass. The `verify` result is in the report to the orchestrator.
- The pull request text was corrected to match (name, refusals, test count). Millstone's section above still uses the old name and head.
- **Found and not fixed:** nothing. **Auto-mill beads:** none.
- **Findings:** none -- the fixes were wording, a name and where one line prints, and no mutation survived.
- crew commits: attempted 1 / accepted 1 / refused 0.
- **What failed:** nothing.
- Scratch worktrees left in the session scratchpad because removing them needs a forced removal: wt-rev-340, rev-red-340, rev-mut-340.

## Tailrace (2026-12-24)

**LANDED**

- **Outcome:** MERGED. Pull request 340 was merged by the master session as 3ac3cd6 from head d39282a; confirmed by a read. This run merged no pull request and did only the steps after the merge.
- **bd close:** `✓ Closed water-mill-8juj — Make recall say so when the findings path is not a regular file: Merged in PR #340`. No export warning. The import before it said `1 stale skipped`; the bead merge then changed this bead's line only.
- **Session branch:** main merged in with no conflict; the bead file already equalled main's.
- **Auto-mill:** none.
- **Findings:** f-20261224-cfd497cd (on the findings branch, not on main until the owner merges it).
- **review --lag** (run through the findings worktree): water-mill-8juj is not listed; it listed water-mill-1lb4, -c8jj, -ddgz, -keke and -z3l3. It reads that worktree's notes, which lack this one; the finding above names this bead.
- crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main and the two closing commits).
- **By hand:** the owner merges the findings pull request. Scratch worktrees named above, and wt-land-340, are left in place.
