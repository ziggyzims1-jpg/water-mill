# Handoff — water-mill-6be

## Millstone (2026-12-23)

**Where things stand.** PR #295 (https://github.com/ziggyzims1-jpg/water-mill/pull/295), branch claude/mill-fixes-q, head c2517deb06c01f8cc05437f79826066ca39082be, not merged, bead in_progress (set late, after the push). On that commit the checks of make verify passed with pytest in 4 shards (guard, lint ok; 5+46+1097+769 = 1917 of 1917), and again runner-like (CI=true, tests/runner_path.py, empty HOME): 1917. Not blocked. Refuse rather than warn is the direction of the session's brief (from the master session), not a quoted owner ruling; the bead left the choice to the owner.

**What was tried and did not work.** Nothing abandoned. The bead (and docs/AI.md) said a misspelt cell returns other cells' findings. It does not: `recall.search` keeps `n.cell == cell or not n.cell`, so only factory (no-cell) nodes came back and the intended cell's were dropped silently. Same bug, narrower mechanism.

**Behaviour.** Unregistered name (other case, added spaces, only spaces): exit 3, stderr names it and the accepted names, stdout empty, --json too. Registered (disabled or no checkout included): that cell plus factory findings. No --cell, `--cell ''`, --everywhere: every cell, registry never read. --detail and --usage ignore --cell. Empty registry: exit 3. Missing registry with --cell, or one refused as a RegistryError (bad YAML, wrong shape, unsupported version number): exit 2 (errors.py convention). Not every malformed one: `version: one` is an uncaught ValueError, exit 1, in every command that loads the registry, and older than this PR (corrected by sluice; water-mill-z9a6). `remember` still exits 2 for an unknown cell: same names, different code (water-mill-ldxr and the owner's open exit-code question; untouched).

**MCP.** No change. `mcp --cell` is built by engine.py from `contract.name`, which `Project.load_contract` matches against the registry; the agent passes only `scope`. A hand-typed `mcp --cell` is unchecked. Said in the comment in cmd_recall.

**Callers that pass --cell to recall.** Crew files (canon/common/.claude/agents/{millstone,bolter,sluice}.md and their .claude/ copies; tailrace.md defines CELL the same way, added by sluice) pass the checkout's directory name, '' for the factory. Now refused: `Hillel-Programming` (registered `hillel-programming`), any repo not in projects.yaml, `water-mill` if passed instead of '', and any clone folder whose case differs from the registry. The files say "say so and carry on", so such a run gets no recall until it retries without --cell. canon not edited. docs/AI.md and starter START-HERE.md use placeholders; START-HERE's `--cell my-project` comes after its `add my-project` step. scripts/ and mods/ have no caller. watermill/trial.py, brief() (added by sluice) prints a recall line whose cell is the enrolled repo's registered name. Every cell in knowledge/findings.jsonl today is a registered name or ''.

**Lessons for the graph.**
- A cell filter on a name nothing carries returns factory findings only, not other projects'.
- The crew's directory-name CELL is not always the registry name.
**Findings:** f-20261223-e7d470ea, f-20261223-72f46b15 (in the session's findings pull request). A first wording of the first one (f-20261223-e3d158b2) was removed from $FW before any commit and re-recorded.

**Seams.** `watermill.cli.main` (exit code, stdout, stderr are the behaviour); `bin/watermill` as a process (existing cell-checkout test, now given a registry). Red on base before cli.py changed: 13 failed, 82 passed in tests/test_cli_recall.py + tests/test_exit_codes.py, all `assert 0 == 3`. True hypothesis: cmd_recall never read the registry.

**Look here first.** `cmd_recall` in watermill/cli.py. The existing test `test_recall_from_a_cell_checkout_...` needed a projects.yaml in its temp factory.

**Open questions for the human.** Refuse versus warn (see above).

**Follow-ups worth a bead.** Crew files' CELL rule (all four, tailrace.md included; filed as water-mill-emgi) should say "the name in projects.yaml, not the folder name" (canon edit). Exit code of `remember` for an unknown cell is already covered by water-mill-ldxr.

**Not verified.** The clone folder names a cloud or laptop session really gets for claudiverse and Hillel-Programming; CI on #295 (not waited for).

crew commits: attempted 1 / accepted 1 / refused 0

## Bolter (2026-12-23)

Reviewed PR #295 at c2517deb06c01f8cc05437f79826066ca39082be against origin/main, without HANDOFF-mill/ckr.md and the ckr run records. Report only: nothing pushed, no commit.

**Standards sources.** CODING_STANDARDS.md, CLAUDE.md, CONTEXT.md, docs/MASTER-RULES.md, docs/adr/ (all titles; 0013, 0014 and 0016 opened), the docstring rules of tests/test_exit_codes.py. Missing: CONTRIBUTING.md.

**Blocking: none.**

**Checked and conforming.**
- Exit 2 for a missing or malformed registry with `--cell`: errors.py gives RegistryError exit 2, and tests/test_exit_codes.py lists that as a known departure (CONFIG). `drift` and `status` also give 2 with no registry. Not a new departure.
- The `except RegistryError` in cmd_recall wraps only `registry.get`, whose one raise is the unknown name; `Registry.load` is outside it.
- The mcp comment is true: engine.py passes `contract.name`, and `Project.load_contract` refuses a name that differs from the registry's.
- docs/AI.md and docs/KNOWLEDGE.md sentences agree with `recall.search` (named cell plus no-cell nodes). No bead id in either, no AI model named in the reviewed text, no owner decision claimed.
- Mutations in my worktree, focused tests only (tests/test_cli_recall.py, tests/test_exit_codes.py; clean: 95 passed). Check removed: 13 failed. Name stripped before lookup: 4. Load moved inside the try: 2. `--everywhere` ignored: 1. Refusal sent to stdout: 9.

**Advisory** (none blocks, none is an auto-mill candidate).
1. canon/common/.claude/agents/{millstone,bolter,sluice,tailrace}.md: "its directory name" as the meaning of CELL is wrong for ../Hillel-Programming, registered `hillel-programming`; recall now refuses it (exit 3) where it used to answer with factory findings. Fix: "its name in projects.yaml". Crew files, so outside this PR: an ordinary follow-up bead. Tailrace's file has it too, which the Millstone section does not list.
2. docs/AI.md, "Paste into a crew prompt": `--cell <cell>` stands near `../<cell dir>` and does not say which name it is. Fix: `--cell <name in projects.yaml>`.
3. watermill/cli.py, `--cell` help text "restrict to one project" (possible Mysterious Name): the answer also holds the factory's own findings and the name must be registered. Fix: "one registered project's findings, and the factory's own".
4. Older than this PR: `version: one` in projects.yaml is an uncaught ValueError (exit 1) from `int(...)` in Registry.load, for recall --cell and validate alike, so "malformed registry: exit 2" is not true of that one shape. Fix: raise RegistryError there. An ordinary bead.

**What failed.** Nothing. `agents whoami` was run twice by mistake; the second tag was used and the record found the transcript.

**Findings:** none -- no blocking finding, and the directory-name trap is already f-20261223-72f46b15.

**Not checked.** The full gate; CI (verify was in progress when read); whether the change satisfies the bead (sluice's).

**Run record** (staged in agent-runs/, for sluice or tailrace to commit): knowledge/agent-runs/bolter-water-mill-6be-afb7a03b3de2.jsonl

The line itself is in that staged file, not repeated here, because it names a model.

crew commits: attempted 0 / accepted 0 / refused 0

## Sluice (2026-12-23)

**Verdict: approve_after_fixes.** Head c5b7c5f24d708177238e0e488d03cd3943f88ff2 on claude/mill-fixes-q (one commit on top of c2517de). The change does what the brief asked: `recall --cell` refuses an unregistered name with exit 3 and an empty stdout, through the lookup `remember` uses. Refuse rather than warn is the session brief's direction; the bead left that choice to the owner, and nothing here is an owner ruling.

**Red before green.** Reproduced: the two test files on origin/main's code gave 13 failed, 82 passed, the PR body's numbers; 95 passed on the branch.

**Verified by running the command** in a temp factory (demo, not checked out; parked, disabled; one finding each and one with no cell):
- `nosuch`, `Demo`, `demo `, one space, and `--json`: exit 3, stdout empty. `remember` refuses the same four names (exit 2, unchanged).
- `--cell ''`, no `--cell`, `--cell nosuch --everywhere`: exit 0, all three findings. `--cell demo`, `--cell parked`: that cell's finding and the factory's.
- `--detail` and `--usage` with `--cell nosuch`: exit 0, cell ignored.
- Empty registry: 3. Missing, bad YAML, `version: 2`: 2; missing registry without `--cell`, or with `--everywhere`: 0. `version: one`: traceback, exit 1.

**The bead's title is wrong; millstone is right.** `recall.search` keeps `n.cell == cell or not n.cell`. On the real graph with the old code and every limit lifted, 12 searches (four questions, three unregistered names) returned only nodes with no cell. The hits the bead saw were the factory's own. PR body and this note say so.

**MCP.** Read engine.py, contract.py, registry.py, mcp.py: `mcp --cell` is `contract.name`, `Project.load_contract` refuses a name that differs from the registry's, and the agent chooses only `scope`. No gap for an agent; a hand-typed `mcp --cell` stays unchecked.

**Mutations** (focused tests, clean 95 passed): only enabled projects accepted, 1 failed; name lowercased before the lookup, 2; exit 2 instead of 3, 12; factory findings dropped, 5.

**Bolter's findings.** No blocking one. Advisory (2) and (3) fixed in c5b7c5f: docs/AI.md paste block and the `--cell` help text. (1) filed as water-mill-emgi, branch claude/emgi-file-beads. (4) filed as water-mill-z9a6, branch claude/z9a6-file-beads. Both ordinary P3, label `starter`, one line each, already synced to main. **Auto-mill beads:** none (one edits canon, the other is a bug, not a smell).

**Corrected.** In this note's Millstone section: tailrace.md and watermill/trial.py added to the callers, and the claim that every malformed registry exits 2. In the PR body: the same claim, plus a line on the review fixes.

**Not fixed.** starter/files/docs/START-HERE.md has the same paste block with a bare `--cell <cell>`; starter/ was off limits. No bead filed for it.

**Gate on c5b7c5f** (make install, make guard, make lint ok): 5 + 46 + 1097 + 769 = 1917 passed of 1917 collected, 366 s wall; runner-like (CI=true, tests/runner_path.py, empty HOME) the same 1917, none skipped, 331 s wall.

**What failed.** Nothing in the change. My first red run was unpacked over a folder an earlier agent had left in the shared scratchpad; I repeated it in a new folder with the same result, and those are the numbers above.

**For the lander.** main moved to 1a905b9 after my gate began; the only difference is the two bead lines above, so I did not merge it. CI on c5b7c5f was not waited for. The PR carries HANDOFF-mill/ckr.md and the ckr run records on purpose.

**Findings:** f-20261223-677677dd (in $FW, uncommitted).

crew commits: attempted 3 / accepted 3 / refused 0 (one on the PR branch, one on each bead branch)

## Final checks (tailrace, 2026-12-23, before the merge)

**Outcome: ready for the master to merge. Not merged here, bead not closed, nothing pushed or committed.** The master merges PR #295; no landing launch was made for it. Head d9db5dd1c9a7f229ec450900cbfd2dccb871de01, base main ca92bc98219ef52127a8ab08529f9822dbd604a3.

- Head on GitHub and on origin is the expected one; origin/main is contained in it; mergeable true.
- `verify` success on that exact head (`sync` too).
- 6892e20 and d9db5dd: each tree equals `git merge-tree --write-tree` of its two parents, and each second parent is on main. They carry nothing of their own.
- mergeable_state `blocked`: ruleset 25980261 on main requires 1 approving review and a code owner's review (`.github/CODEOWNERS`: `*`), and the PR has no review. It also has `require_extra_approval_for_unattributed_changes`. Its required status check, `verify`, is green. Classic branch protection could not be read (403). Nothing changed.
- No off-limits path in the diff against main.
- No AI model named in the PR body, title, this note or the tracked diff outside run records. No claim of an owner ruling on refuse or warn.
- Acceptance: tests/test_cli_recall.py and tests/test_exit_codes.py on d9db5dd, 95 passed. The full gate was not rerun here; CI's `verify` is the evidence.
- Factual note from the master, checked by running `recorded._answers` on the real refusal text: with PR #294 merged in, `agents record` counts a refused recall as `recall_failed` when the tool call is marked as an error, and as `recall_unread` when the exit code is hidden (a pipe, a later command), because the error pattern in watermill/recorded.py matches "watermill: error:" and the refusal prints "watermill: refused:". Not changed here.

No tailrace run record written yet (it is written at sign-off after the merge). crew commits: attempted 0 / accepted 0 / refused 0.

## Tailrace (2026-12-23)

**LANDED** PR #295, squash 76721a3ee204277c031e0f1baab8fece5846b561 from head d9db5dd1c9a7f229ec450900cbfd2dccb871de01 (sluice's approved c5b7c5f plus two ordinary merges of main by the orchestrator, which added nothing of their own).

**Who merged.** No launch to have tailrace land it was made: the one for this session's first pull request, 286, had been refused ("Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Undermining Oversight]."). Tailrace ran once for final checks only (above). The master session reported that it merged the pull request with the owner's leave. This run read merged=true from GitHub and did only the steps after the merge. No GitHub merge and no pull request here.

**Conflicts.** None: origin/main (76721a3) merged into claude/mill-fixes-q cleanly (2369f19), with main's bead file.

**bd close**, verbatim: `✓ Closed water-mill-6be — recall --cell with a misspelt cell silently returns other cells' findings: Merged in PR #295`. The import before it said: `Imported 195 issues from /home/user/.mill-stage/water-mill/6be/main.jsonl (1 stale skipped; use --allow-stale to restore older rows)` and `Updated 1 existing issue(s): water-mill-bdr3: status open → closed, close_reason`. No auto-export warning. Only water-mill-6be's line changes against main's bead file (commit 3ddba6a).

**Follow-up beads.** water-mill-emgi and water-mill-z9a6 (P3, starter, not auto-mill), both left open. The master said that the graph session takes water-mill-emgi, the recall_failed/recall_unread meeting described under "Final checks", and the paste block in the starter's START-HERE.md into water-mill-zg23.

auto-mill: none (`bd list -l auto-mill`: no issues found).

**Findings:** f-20261223-72f46b15, f-20261223-e7d470ea, f-20261223-677677dd (in the session's findings pull request, not merged until the owner merges it).

**review --lag.** In this checkout it reads only registered projects' brain/handoffs/mill/, so it never reads HANDOFF-mill/ and says nothing about this bead either way. Output, whole: `Checkout not found, so not checked: zimmy-life-tracker, zim-dashboard-demo-cell-1b, cheme-solver, hillel-programming, watermill-cell-template, claudiverse`.

**By hand.** Nothing for this bead beyond the orchestrator's usual steps: the session docs PR and the findings PR (the owner merges that one). bolter-6be.md in the staging folder duplicates the Bolter section above and is not committed.

crew commits: attempted 2 / accepted 2 / refused 0 (the merge of main and the bead close; the commit carrying this note comes after this line).
