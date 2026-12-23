# Handoff — water-mill-ntin

## Millstone (2026-12-23)

**Where things stand**
- Branch `claude/graph-s` (PR number and head below). Both gates and `validate` recorded at the end of this section. Not blocked.
- `remember --supersedes` needs `--why` (exit 3, nothing written); `knowledge.record` builds the finding and the edge, holds both to the line cap, then appends both. The edge carries `recorded_by`; `knowledge.supersede` takes it too, one `_check_role`.
- `findings-pr` has a "Supersedes" section ahead of the findings; a branch with no supersede prints byte for byte what it did.

**What was tried and did not work**
- A test cell named after a real private project failed the starter leak check in `make verify` (rule 4), because `tests/` ships. Use `demo`.
- The first test of the crew command choked on the unquoted `<old id>` placeholders under `shlex`; the test fills them.

**Lessons for the graph**
- An instruction to copy a refused commit command's exact text copies its `Co-Authored-By` line, so it must say that line is left out.
- `tests/instance/test_master_runbook.py` counts a date in "What the owner said", so a new ruling with that date needs the count updated.
- **Findings:** f-20261223-992054d8, f-20261223-dfd5431c (in the session's findings pull request). No supersede made.

**Seams** (all public)
- `watermill remember --supersedes` through `cli.main`: exit code and lines on disk.
- `watermill findings-pr` through `cli.main` on a temporary git repository: what the owner reads.
- `watermill recall` / `--detail`: the old finding gone, its detail naming the new one.
- Crew text as a function of (name, text), and the crew's command through `cli.build_parser` (`tests/test_findings_rule.py`).

**Places the old sentence was corrected**
- Canon: the four crew files' "Findings" section; the `mill` skill ("Who merges" and a new "Proposing a supersede" paragraph, and the `findings-pr` description). Rendered: `.claude/agents/{millstone,bolter,sluice,tailrace}.md`, `.claude/skills/mill/SKILL.md`, `.agents/skills/mill/SKILL.md`.
- `docs/MASTER.md` (the sentence after the supersede check), `docs/MASTER-RULES.md` (rule 1 and "What the owner said"), `docs/KNOWLEDGE.md` ("Written by" row and "Superseding, when the world changes"), `docs/AI.md` (the Read it paragraph, the `--why` note, the command table row), `starter/files/docs/START-HERE.md` ("A finding that stops being true"), `CONTEXT.md` (Finding), `docs/STATUS.md`, `README.md` (its `--supersedes` example lacked `--why` and would now be refused).
- Left alone on purpose, read-only attach (nobody runs `remember`): the paste-in prompt in `docs/AI.md` and in `START-HERE.md`, and the sentence after it.

**Run record lines and trailers**
- `bolter.md`: step 7, the Cloud mode "Handoffs are staged" bullet, the handoff "Cover" list, the "Report" order: all give the record's path. Step 7 now copies the file to `$STAGE/agent-runs/` on a laptop too, or it would die with bolter's worktree.
- `sluice.md`: step 5b copies the file with `cp` from that path; cloud role steps expect it already in `$STAGE/agent-runs/`.
- All four crew files, "Crew commit lines": the refused command is given without its `Co-Authored-By` line.
- `mill` skill "What to report": the squash trailer block stays in the report, judged to be chat and neither a file nor pull request text, and the line now says never to copy it into either; a run record is given by path.
- `docs/AI.md` (the run record bullet) said bolter quotes its line: corrected.
- Not changed: the refused-commit handover to the orchestrator still passes the model line in the agent's report, because the orchestrator needs it to make the commit.

**Look here first**
- `watermill/findingspr.py`, `_supersedes`. A role-less supersede appears twice on purpose: in the section (with texts) and, as before, among "a person's" lines; an agent's appears only in the section.

**Open questions / gaps**
- The code does not stop `--by tailrace --supersedes`, nor a call without `--by`; only the crew text does. The section prints a notice when every finding has a role and an edge has none, which misses a session where every agent forgets `--by`.
- An old id that already has an edge on main takes a second one, and the section does not say so.
- The starter list is read from the base ref's copy; a list changed only on the findings branch cannot happen (`findings-pr` refuses other paths).
- A too-long `--why` exits 2, as other bad input to `remember` does; only the missing `--why` exits 3.
- `--supersedes` with an unknown old id and no `--why` is now refused too.
- f-20261208-887bbe12 (have bolter quote the record line) is out of date once this lands. My loaded crew file forbids a supersede, so none was made.

**Follow-ups worth a bead**
- Refuse in `remember` a supersede with `--by tailrace`, if the owner wants the limit enforced.

**Results** (head `5bebbd2`, pull request 299)
- `make verify`: 2005 passed, 1012 s. Runner-like (`tests/runner_path.py`, `CI=true`): 2005 passed, 935 s.
- `watermill validate` (run from the worktree): "water-mill: synced files match canon"; exit 1 only because the other projects have no checkout beside that folder.
- Run record: `agent-runs/millstone-water-mill-ntin-afefdbc18b79.jsonl` in this staging folder.
- crew commits: attempted 1 / accepted 1 / refused 0.
- Not verified: no real crew session has proposed a supersede; no project was synced.

## Bolter (2026-12-23)

PR 299 at 5bebbd2. Sources: CODING_STANDARDS.md, CONTEXT.md, docs/adr/ (18), CLAUDE.md, canon/README.md, docs/MASTER-RULES.md. Missing: CONTRIBUTING.md.

**Blocking**
1. watermill/findingspr.py:116-117 and :122-123 print that a supersede without recorded_by "reads as a person's". CONTEXT.md:164 (Finding) and docs/KNOWLEDGE.md:148-150 say a line without that field reads as "not recorded", not as a person; the new docstring in watermill/knowledge.py (supersede) repeats that. The bead's note settles the design (reads as a person's), so fix the text: limit the "not recorded" sentence to a finding, and say a supersede line without the field reads as a person's, in CONTEXT.md, KNOWLEDGE.md and the docstring.

**Ruling to settle (not a repository document)**
- canon mill SKILL.md:201 still asks for the squash trailer block in the report; the master ruled that such places give the path instead. Fix: ask for the squash commit's sha, whose message holds the block. Then render both copies.

**Advisory**
1. watermill/review.py:242-243 prints a remember --supersedes command with no --why, which this change refuses. Add --why "<what changed>".
2. watermill/cli.py:846: remember --supersedes '' (an unset shell variable) exits 0 and writes the finding with no edge and no warning (tried). Test "is not None" and refuse a blank id with exit 3.
3. Possible Speculative Generality: tailrace.md:124 carries the whole supersede paragraph and command for an act tailrace may not do. One sentence there, and test_findings_rule.py checks that sentence for tailrace. The paragraph in the other three is longer than the bead's one or two sentences.
4. "Never on main" and "tailrace may not" are text only: --by tailrace --supersedes works (tried), and nothing looks at the branch. findings-pr could flag a tailrace edge.
5. The crew text says a wrong lesson on the branch is "removed and re-recorded" but not that its supersede line goes too; a leftover edge still retires the old finding. Add "with its supersede line".
6. docs/MASTER-RULES.md:121-124 dates the exclusion of tailrace to the owner's answer; the owner was asked about "crew agents". Add the choice of roles to the "master's choice" sentence at :196-197, and to the skill's.
7. bolter.md:53, "Write your section ... and your run record stays in" does not read as a sentence; split it.

Checked and sound: every owner quotation matches the brief word for word; a refusal cannot leave a finding without its edge (two appends, so a crash or full disk between them could); the run record steps work in order, laptop and cloud.

Not verified: make verify and CI (verify was in progress); no Codex run. Ran 135 tests in four files, all passed.

**Findings:** none -- the graph already says a changed meaning must rewrite its glossary term (f-20261020-9b6737).
Run record: /home/user/.mill-stage/water-mill/ntin/agent-runs/bolter-water-mill-ntin-aa27d3860453.jsonl
crew commits: attempted 0 / accepted 0 / refused 0.

## Sluice (2026-12-23)

**Verdict: approve_after_fixes.** Pull request 299, head 33b64a27ddcfca6f0361dd727c608e42861c5bfe (one review commit, 33b64a2, on 5bebbd2).

**Red before green.** Reproduced: the four changed test files, as they now stand, against an export of `origin/main` 2a22fb2: 20 failed, 110 passed.

**Bolter's blocking finding: fixed.** A supersede with no `recorded_by` is "not recorded" everywhere (glossary, KNOWLEDGE.md, docstring, `findings-pr`). `findings-pr` lists it with a person's lines, because nothing marks it as an agent's; its heading and notice now say that.
**The trailer block: fixed.** The skill's "What to report" asks for the squash commit's sha; a run whose merge is left to someone else gives the proposed message in the report only.

**Advisories, all fixed**
1. The sweep's command in `watermill/review.py` carries `--why`; asserted in `tests/test_review.py`.
2. A blank `--supersedes` exits 3 and writes nothing.
3. Tailrace has a one-sentence paragraph and no command; the other three's is shorter and keeps the whole command, and the owner's quotation is in the skill. `tests/test_findings_rule.py` holds tailrace's section to the others' text plus its own exact paragraph, and names a supersede command in that file.
4. `remember --by tailrace --supersedes` exits 3 and writes nothing (`knowledge.SUPERSEDE_ROLES`).
5. "with its supersede line if it has one" is in the crew text and KNOWLEDGE.md.
6. Which roles may propose is called the master's choice in MASTER-RULES.md and the skill.
7. `bolter.md`'s cloud sentence is split.

**Verified**
- Final tree: `make verify` 2009 passed in 1012 s; runner-like 2009 passed in 1002 s.
- `validate`: "water-mill: synced files match canon"; exit 1 only because the other projects have no checkout beside the worktree.
- Eleven mutations of the refusals, the line cap, the role, the section and the sweep's command: ten failed a test. Dropping the "agents' proposals first" sort passed, so that test now writes the role-less edge first and fails without the sort.
- Every owner quotation checked against the bead's notes and the brief. No fenced or off-limits file changed.

**Not fixed**
- A supersede without `--by`, or one run against main's checkout, is stopped by text only. The notice misses a session where every agent forgets `--by`.
- An old id that already has an edge on main is not marked by `findings-pr`. Worth a bead, not filed.
- A crash between the two appends could leave a finding without its edge.

**For the lander**
- f-20261208-887bbe12 (bolter quotes its record line) is out of date once this lands. No supersede was made: this session runs on main's rules.
- `auto-mill`: none filed.
- By mistake I copied four test files into `base/` in the shared scratchpad, an export an earlier agent left; nothing in a repository was touched, and the red run above used a fresh export.

**Findings:** f-20261223-c8fc3ec9 (in the session's findings pull request).
Run record: /home/user/.mill-stage/water-mill/ntin/agent-runs/sluice-water-mill-ntin-a4618fb5acfb.jsonl
crew commits: attempted 1 / accepted 1 / refused 0.
CI: `verify` succeeded on 33b64a2. GitHub still reports the pull request as `blocked` (mergeable, not a draft): main's ruleset asks for one approving review and a code owner's. I did not look into how earlier pull requests were merged under it.

## Tailrace (2026-12-23)

**LANDED** -- PR 299 merged by the master session, which reports it had the owner's leave: squash e1c896aea728a29960f948a1b6149495ced1510f on main, from head 33b64a27ddcfca6f0361dd727c608e42861c5bfe (both confirmed on GitHub and in `git log origin/main`). The final checks before the merge were tailrace's; tailrace merged nothing.

**Final checks, before the merge.** `verify` completed with success on that head (15:43:06Z to 15:56:34Z). origin/main was then 2a22fb24, the branch's merge base: nothing gained since, no conflict. 36 files against main, none off limits. `mergeable_state` was blocked (sluice's section gives the ruleset it read); how the merge got past it was not looked into.

**After the merge.** Bead closed with "Merged in PR #299"; bd gave no auto-export warning. The bead file changes in that one line only, committed alone on `claude/graph-s` for beads-sync. origin/main merged into `claude/graph-s` with no conflict. `HANDOFF-mill/j0nn.md`: its file count for pull request 298 corrected from 12 to 13 (asked for by the master; GitHub lists 13 at that head).

**By hand:** `claude/graph-s` waits for the session docs pull request. The session's findings pull request is the owner's to merge. f-20261208-887bbe12 is now out of date; no supersede was made.

- **auto-mill:** none.
- **Findings:** none -- the landing taught nothing new; this bead's findings are in the sections above.
- crew commits: see the three commits of this run on `claude/graph-s` (merge of main, bead close, notes and run records).
- Run records: under `knowledge/agent-runs/`.
