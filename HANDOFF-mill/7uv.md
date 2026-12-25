# Handoff — water-mill-7uv

## Millstone (2026-12-25)

**Where things stand.** PR 383 (https://github.com/ziggyzims1-jpg/water-mill/pull/383), head ff2296e on claude/mill-batch-a2, one push. Gate run in parts (guard and lint, then 4 shards): normal 2706 passed (longest shard 355 s), runner-like 2706 passed (379 s). Not blocked. The PR also carries HANDOFF-mill/3ny.md and four run records that were on the branch.

**Measured (bd 1.3.4, built starters).**
- A commit from before, no identity: 19 files staged, none committed. Way back: name and email, the guide's new block, the old block. Guard, status, hooksPath, `bd list`, hook tests, validate good; starter gate afterwards 2314 passed.
- No commit of the person's (init.sh download without identity, or bd made the repository): the new block stops. With identity and no .git, bd's commit is the only one and the old block stops at HEAD~1. Answer in the guide: new download, global identity, scripts/init.sh there (measured: 2314 passed, then the flags form of bd init).

**What was tried and did not work.**
- Importing `newcomer_env` from tests/instance/test_init_script.py into a new module fails (KeyError PATH): it reads a value set by that module's own fixture. The new test builds its own environment.
- A check for a person's uncommitted line in CLAUDE.md made before `bd init` was not written: bd stages the whole file, so it cannot be told from bd's lines cheaply. The guide tells the person to read the staged diff first.

**Lessons for the graph.** **Findings:** f-20261225-5a620764, f-20261225-5a67b5ca, f-20261225-c81da4b1, f-20261225-b07d4e97 (in the session's findings pull request). c81da4b1 overlaps f-20261208-41687af5 and adds the HEAD~1 consequence.

**Seams.** The guide's block text run with plain bash in a git repository (tests/test_check_session_hook.py); scripts/check_session_hook.py as a command (the sentence); a built starter with the real bd and no identity (tests/instance/test_plain_bd_init_no_identity.py). Red on a23e582: the new cases fail because the guide has no second block and the sentence has no pointer.

**Look here first.** The second block in starter/files/docs/START-HERE.md, section 7.

**Open questions for the human.** None.

**Not verified.** A Mac ($PWD against the path bd writes), out of scope. Carrying a filled task list from the old folder to a new download. Whether bd's own commit, with an identity, takes in files the person had staged.

**Follow-ups worth a bead.** None filed.

**Crew commits:** attempted 1 / accepted 1 / refused 0.

**Left behind.** Scratch worktree /tmp/claude-0/s/869175561350/scratchpad/t5b (plain removal refused: copied test files in it).

## Bolter (2026-12-25)

**Sources.** CODING_STANDARDS.md, CONTEXT.md, docs/adr/ (0004, 0009, 0010), CLAUDE.md, docs/MASTER-RULES.md "The rules". Missing: CONTRIBUTING.md.

**Blocking: none.**

**Advisory** (all judgements).
1. starter/files/docs/START-HERE.md, the new paragraph and `other=`: "It stops ... if anything else is staged" is not true for a person's own staged file inside `.cursor/`, `.codex/`, `.beads/`, `.agents/skills/beads/`, or for `.gitignore`. Measured with the real bd: a staged `.cursor/mine.txt` passed, was committed as bd's, and the undo block deleted it (it stays in the earlier commit). Fix: leave out only the files bd writes in `.cursor` and `.codex` (hooks.json, rules/beads.mdc; config.toml, hooks.json), or say in the guide that everything staged in those folders counts as bd's.
2. Same paragraph: "if one of those three files changed since `bd` staged it" is not true once the person has run `git add` on the change. Measured: a line added to CLAUDE.md after `bd init` and staged goes through, and the undo takes it out. The advice to read the staged diff first covers it. Fix: "has a change you have not staged".
3. tests/test_check_session_hook.py, the changed-since guard: only CLAUDE.md is planted. With the guard cut down to `-- CLAUDE.md`, all 29 tests stay green. Fix: run the planted case for each of the three files.
4. The block has `':!...'` inside `"$( ... )"`, and the guide says to paste it into an interactive bash, where `!` can mean history. Pasted on a pty into bash 5.2 it works, with and without bracketed paste. macOS's bash 3.2 was not tried. Fix: `:^` in place of `:!`; run on Linux, git gives the same list.
5. The undo block that was already there also deletes a person's own committed files in `.cursor/` or `.codex/` (measured with `.cursor/mine.txt`). Not this change's fault; the new block leads to it.
6. docs/STATUS.md line 93 and CLAUDE.md lines 27-32 describe one undo block and do not name the second one or the new instance test. Nothing there is false. Fix: one clause in each, if sluice thinks the position moved.

No `[auto-mill candidate]`: 1 to 4 are small enough to settle on this pull request.

**Checked.** The new tests and the hook tests: 31 passed with CI=true, and 31 passed runner-like. Each guard of the new block removed from the guide in turn, and `set -eu`: red every time (2, 2, 2, 2 and 3 failures). Real bd way back in a built starter: 19 files staged, both blocks exit 0, clean status, core.hooksPath gone. Both test files set git's HOME, identity and GIT_CONFIG_NOSYSTEM themselves. The script's docstring is true. No bead id, finding id, model name or inline shell comment in the diff's guide or script. Lint clean on the three Python files.

**Not checked.** The whole gate, the built starter's whole gate, the no-commit way back from a new download, a Mac, bash 3.2. A source for bash 3.2 was refused by the session's network (403 from three GNU mirrors), so I stopped there.

**Findings:** none -- no blocking finding.

**Run record.** In /home/user/.mill-stage/water-mill/7uv/agent-runs/, the file whose name starts with bolter.

**Crew commits:** none, report-only.

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** Fix commit d80ce2d on claude/mill-batch-a2, one push. The guide does what the bead asks: the way back is measured, written and pinned. origin/main had nothing the branch lacks, so no merge was made.

**Red before green.** Reproduced on a23e582 in a second worktree: 18 passed with the old tests, then 21 failed and 17 passed with the final ones.

**Bolter.** No blocking finding. Advisory:
- 1: fixed, d80ce2d. The block in starter/files/docs/START-HERE.md now leaves out only the 19 files bd writes, by name, in `.beads/` and `.agents/skills/beads/` too. It mattered more than reported: bd init stages the whole of `.codex`, `.cursor` and `.agents/skills/beads`, so a person's untracked file there is staged by bd itself. For that reason the message now reads "not written by bd init". A bd that writes a twentieth file makes the block stop and name it; the instance test shows that when the pin moves.
- 2: fixed. The guide says "has a change you have not staged" and how to go on. It reads `git diff HEAD --`, which shows staged and unstaged changes together.
- 3: fixed. Each of the three files is planted.
- 4: fixed. `:^` in place of `:!`, and a test refuses `!` before a non-space in that block.
- 5: left, to be filed by the orchestrator. Facts below.
- 6: left. No sentence there is false.

**Verified with the real bd 1.3.4 in throwaway starters.**
- Way back pasted into bash on a pty: 19 files staged, both blocks through, guard ok, validate ok, `bd list` works, core.hooksPath gone. The starter's whole gate afterwards: 2332 passed (328 s).
- A person's own file staged in the root, docs, `.beads/`, `.beads/hooks/`, `.codex/`, `.cursor/`, `.cursor/rules/` and `.agents/skills/beads/`: the block stops, nothing changes. Untracked in the same folders after bd init, and an unstaged edit in docs: both blocks go through and the work stays.
- An unstaged edit in each of the three files: stops. A staged one: goes through and the undo takes it out, as the guide says. A staged .gitignore line stays. A task made with `bd create` before the way back is still listed after it.
- Plain download: both blocks stop. A new folder built the same way, global name and email, scripts/init.sh: committed, gate 2332 passed (332 s); then the flags form of bd init, guard ok.
- Mutations, control first and last (38 passed): `set -eu`, every guard, each of the 19 names dropped, each folder widened, each of the three files dropped from the last guard, `:!` put back, the subject, the sentence's pointer. Every one red.

**Gate on d80ce2d**, 4 shards: normal 2713 of 2713 (longest 671 s), runner-like 2713 (705 s); guard and lint ok in both.

**Facts for bolter's 5 (the undo block that was there before).** It runs `git rm -rq .beads/hooks .codex .cursor .agents/skills/beads`. With a name and email set, a person's own files `.cursor/mine.txt`, `.cursor/hooks.json`, `.codex/config.toml`, `.codex/mine.toml` and `.agents/skills/beads/mine.md` were all gone from disk after `bd init` and the block, whether committed, staged or untracked before; the block exited 0. bd's own commit takes in the untracked ones, and anything staged anywhere. They stay in history. bd adds its lines to an existing `.cursor/hooks.json` and `.codex/config.toml`, so those two hold both. The new block does not help there: on the no-name path it lets these two files through, and the undo then deletes them. Apart from that, an unstaged edit to `.cursor/hooks.json` stops the undo block half way (git rm refuses, the three files already taken back and staged, no commit, nothing lost).

**Not verified.** A Mac, bash 3.2. Carrying a filled task list to a new download.

**Auto-mill beads:** none.

**Findings:** f-20261225-2d76ba78, f-20261225-653330d6 (in $FW, not committed). Millstone's four are still true and unchanged. The one-file-of-three gap is already covered by f-20261224-f15be7c0.

**CI.** `verify` on d80ce2d: success, 10:22:53 to 10:35:12 UTC. It is the only check on that head.

**Left behind.** Scratch worktrees wt-rev-383, wt-base-383 and wt-mut-383, if plain removal refused them (each holds a linked .venv).

**For tailrace.** The pull request body is updated to these counts. Nothing else to know.

**Crew commits:** attempted 1 / accepted 1 / refused 0.

## Tailrace (2026-12-25)

**LANDED** Outcome: MERGED. PR 383 was merged by the master session with the owner's leave, as squash 0734da1f0b6f149f9b824525623758aa6f16eeba from head d80ce2d491f87d69b515fe3f0ec193c5e1676858. Confirmed by one read of the pull request. Tailrace merged and opened no pull request.

**Bead.** `bd close`: "Closed water-mill-7uv ... Merged in PR #383". The import skipped 1 stale row, as known. On the master's request a note was added before the close: the Mac $PWD against core.hooksPath question is not measured and left open. The bead change is one line in .beads/issues.jsonl, its own commit, for beads-sync to carry to main.

**Merge of main into the session branch.** Clean, no conflict. This run used no file checkout from a ref.

**auto-mill:** none.

**Left for a person.** Sluice's fact on the older undo block (it deletes a person's own files under .cursor, .codex and .agents/skills/beads) is for the orchestrator to file. The findings are in the findings worktree, not committed and not on main. Scratch worktrees still there: t5b, wt-rev-383, wt-base-383, wt-mut-383, in the session scratchpad.

**Findings:** f-20261225-5a620764, f-20261225-5a67b5ca, f-20261225-c81da4b1, f-20261225-b07d4e97, f-20261225-2d76ba78, f-20261225-653330d6 (none added by tailrace; landing taught nothing new).

**Crew commits:** attempted 3 / accepted 3 / refused 0.

**review --lag.** From the session worktree as it stands, the bead is listed ("water-mill-7uv [water-mill] landed 2026-12-25"), with 19 others, because that tree's graph does not hold the new findings. Run against this note and the findings worktree's graph (a scratch root), water-mill-7uv is not listed; 15 other beads are. It stays listed on main until the findings pull request merges, as intended. Six registered checkouts were not found, so not checked.
