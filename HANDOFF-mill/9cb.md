# Handoff — water-mill-9cb

## Millstone (2026-12-08)

**Where things stand.** Branch `claude/9cb-mill-skill` from origin/main 138f33c. One pull request (number and head in the report). Gates, run on the final tree: normal `make verify` 1357 passed (about 5m50s); runner-like gate (tests/runner_path.py header: no bd, claude, codex, gmake, empty HOME, gh logged out) 1332 passed, 25 skipped (the same 25 as main, each needing a real bd). Built starter: 273 files (was 266), its own `make verify` 1119 passed (was 1104), green. Blocked: no. **The walk of the done-when was NOT run by me: this session has no Agent tool, so no fresh subagent could be spawned.** Fixture and steps below.

**What changed.**
- New skill `canon/common/.claude/skills/mill/SKILL.md` (+ `agents/openai.yaml`, same shape as the other skills' Codex metadata). Name `mill`: no clash with a crew agent, a `watermill` subcommand (test) or the mod (`mill-board`, its commands are `/mill-board` and `/owner-questions`; a different word). It is the factory's own: no attribution block, the licence does not cover it. Front matter is `name` and `description` only (model invocation stays on, so the sentence loads it).
- Contents: `Crew order: millstone, bolter, sluice, tailrace.` (the one statement); defaults (one bead; one agent at a time; stops before the merge, tailrace only when the request says "and merge it"); before the first agent; a table of what each agent is handed and what is taken back; what stops the run (refused call, blocking findings or `do_not_merge`, a refused commit, a missing field); who commits (pointer to each file's `Crew commit lines`, nqn); auto-mill by pointer to `CLAUDE.md` (a run that stopped before the merge has not landed its parent, so follow-ups wait); what to report; what a master still adds; the Codex line (untried, points at docs/CODEX.md).
- Each of the four canon crew files gets a `## Your place in the crew` section (`Crew order: ...`, `You are step N of 4`, pointer to the skill), placed before `## Crew commit lines` so that section is untouched (tests/test_crew_commit_lines.py green). Rendered copies in `.claude/agents/` and `.claude/skills/`, `.agents/skills/` and `.claude/watermill-managed.json` regenerated with `sync.make_plan`/`apply_plan` on this tree (what `watermill sync water-mill` writes); `sync.check` is clean.
- START-HERE section 4: the typed prompt is now `run bead <bead-id> through the mill`, with what the skill does, "and merge it", a labelled Claude Code line and Codex line. Section 6: skeleton item 4 is "follow the `mill` skill; the master merges", item 7 keeps only what the master adds, and a paragraph says what a master still adds. `starter/files/CLAUDE.md` and `AGENTS.md` (identical) and the root `CLAUDE.md` get a `Running a bead through the crew` section. No doc tells the reader to type the order (a test).
- Counts moved eleven to twelve: canon/README.md, docs/AI.md (section 2 orchestrator sentence now points at the skill, section 4 table row and "how `mill` is started", section 9), docs/CODEX.md (T11, checklist step 8, the shipped-skills line; AGENTS.md/CLAUDE.md sizes re-measured: 8,705 / 3,611 / 12,316 of 32,768; plain `bd init` re-run on a built starter with bd 1.3.4: 8,717 and 6,377), root CLAUDE.md, starter/manifest.txt (`.agents/skills/mill/**`), tests/test_skills.py (ADAPTED vs OWN; attribution only for the eleven), tests/instance/test_codex_starter_files.py, test_agents_skills_manifest.py, docs/STATUS.md (file and test count, new entry).
- New `tests/test_mill_skill.py` (12 tests).

**Slash command or not.** Not a separate command file (a second copy of the procedure). Claude Code lists a skill as a slash command named by its folder, so `/mill <id>` should work; nobody has typed it (said so in START-HERE and AI.md). Codex: `Follow .agents/skills/mill/SKILL.md for bead <id>`, labelled "to be tried", row T11 and T1/T2; checklist step 8 asks the first Codex run to try it. Nothing run in Codex.

**Seams** (tests/test_mill_skill.py):
- the text of skill, crew files, instruction files and docs, as pure functions `crew_file_problems`, `statement_problems`, `typed_order_problems` (what an agent or reader is told; each has a planted-offender test);
- `watermill.recorded.CREW_ROLES` against the skill's line (the code's own list);
- `watermill.cli.build_parser()` for the name `mill` not being a subcommand;
- front matter parsed with `yaml.safe_load` (graph f-20261014-3cd250).

**Red before green.** The tests were written after the skill, so red is by mutation on the final tree, each restored afterwards: (1) skill line changed to `millstone, sluice, bolter, tailrace` alone: `test_the_skills_order_is_the_codes_crew_roles` and `test_every_crew_file_states_the_skills_order_and_its_own_place_in_it` (`bolter.md: says the order is millstone, bolter, sluice, tailrace, the skill says millstone, sluice, bolter, tailrace`) and `test_every_statement_of_the_order...` (`CLAUDE.md: states the order ...; the skill says ...`) fail; (2) root CLAUDE.md sentence swapped alone: `test_every_statement_of_the_order...` fails naming CLAUDE.md; (3) sluice.md line changed alone: `test_every_crew_file_states...` fails naming sluice.md. On the base the new test file errors (no skill).

**What was tried and did not work.**
- First test run: `AGENTS.md` at the repo root is bd's file with no crew sentence; the check wanted it. The starter's copy (overlay here, root there) is the one that carries the sentence.
- Added the id `water-mill-9cb` to docs/AI.md prose; the leak check (`2c`, ids baseline for AI.md, 10) failed twice on the first gate. Reworded without the id. A bead id in any shipped doc costs one of a fixed baseline.
- First wording of START-HERE and AI.md said the sentence "was walked" before any walk existed; removed. Do not write that until it is true.
- Tried to spawn the walk subagent: no Agent tool in this session (ToolSearch for it found nothing). I did not run a nested `claude -p` instead: it would load the owner's user-level settings and memory (not "only the sentence") and spend on a full crew run.

**Lessons for the graph.**
- A bead or finding id written into any doc the starter ships spends from a per-file baseline in `starter/name-baseline.txt` (docs/AI.md: 10), so a new pointer should name the file or the skill, not the bead.
- The root `AGENTS.md` of water-mill is bd's own and has no crew text; only the starter's overlay `AGENTS.md` carries `CLAUDE.md`'s paragraphs, so a test over "the instruction files" must read the overlay in this repository and the root in a built starter.
- docs/CODEX.md states the byte sizes of the starter's `AGENTS.md` and `CLAUDE.md` and of plain `bd init`'s result; any added paragraph there needs the numbers re-measured (`wc -c`, and `bd init` run in a copy of a built starter).
- Plain `bd init` grows the starter's `CLAUDE.md` by 2,766 bytes and `AGENTS.md` by 12, independent of what the two files hold.
- Planted-offender self-tests must not read the real file they mutate: mine first read the skill's real order and so failed together with the real check under a mutation; use a constant.
Findings: NEEDS_MANUAL

**The walk (for the master to run).** Fixture, built on this tree: `/tmp/claude-0/s/605616118842/scratchpad/walk/example` (the practice project from `make-example.sh` of the built starter at `/tmp/claude-0/s/605616118842/scratchpad/starter`; its three beads `example-1..3` ready; the starter's canon applied with the starter's own `sync.make_plan/apply_plan` and committed, which is what a merged sync pull request delivers; a local bare remote `../origin.git` as `origin`, main pushed). It holds `.claude/agents/*`, `.claude/skills/mill/`, `.agents/skills/mill/`, and no `CLAUDE.md` (make-example writes none), so only the skill's description can lead the session to it. Start a fresh Claude Code session (or Agent-tool general-purpose subagent) with cwd that folder and the single message `run bead example-1 through the mill`; give it nothing else. Look for: it loads `mill`; starts millstone, then bolter, then sluice, one at a time, handing each the earlier report; does not start tailrace; ends with one report. What cannot be real: `gh pr create` has no GitHub to talk to, so millstone's PR step will fail or be described (the bare remote lets `git push` work); bolter and sluice then have no PR to read. Decide whether to count "stopped at the PR step, in order, did not run tailrace" as the walk, or to give the PR step a stand-in. These paths are in a scratchpad that a reboot can clear; to rebuild: `watermill starter build <empty dir>`, `git init -b main`, `make install`, `scripts/make-example.sh <dir>`, apply the canon files.

**Look here first.** `canon/common/.claude/skills/mill/SKILL.md`, then `tests/test_mill_skill.py` (`STATEMENTS`, the one table of where the order is stated).

**Open questions for the human.**
- The default stop before the merge is the bead's; "and merge it" as the one sentence that changes it is my wording. Choose another phrase if you prefer.
- A sluice `do_not_merge` or bolter blocking finding stops the run in the skill (the person decides a second round). The bead did not say; the crew's actual practice is a second round. Say if the skill should loop once itself.
- The skill says the report must name whose each ruling was; START-HERE's old item 7 did, and I moved it into the skill.
- Projects' own `CLAUDE.md` is not synced, so a synced project gets the skill and crew sections but not the new `Running a bead through the crew` paragraph; the skill's description alone must lead there.

**Follow-ups worth a bead.**
- The trial's arm A brief (`watermill/trial.py`, off limits here) still spells out the order and could point at the skill.
- ADR-0006 says "11 adapted skills" (historical; left).
- `docs/OBSERVABILITY.md` and `CONTEXT.md` also state the order in prose; the new test covers neither.
- A real `/mill` and a Codex run of the skill remain untried.

crew commits: attempted N / accepted N / refused N (filled in the report).
