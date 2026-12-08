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

## Bolter (2026-12-08)

Reviewed PR #187 (`claude/9cb-mill-skill`, head f2bbb3c) on the Standards axis only, in a detached worktree; cloud mode.

**Sources used:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/0001`..`0018` (0001 crew order and 0006 canon read closely), root `CLAUDE.md`, `canon/README.md`. **Missing:** `CONTRIBUTING.md` (none in this repo; not a finding).

**Mechanical checks:**
- Rendered copies match canon: `sync.check(., ., 'water-mill')` on the branch tree returns `differing=()`; `unmentioned_in_ai_doc` returns `[]`. `.claude/skills/mill/SKILL.md` and `.agents/skills/mill/SKILL.md` are byte-identical, and differ from canon only by the managed header line. `.claude/watermill-managed.json` lists both new files.
- `## Crew commit lines` is byte-identical across the four canon crew files and the four rendered copies (one md5 for all eight). The new `## Your place in the crew` section sits before it and leaves it untouched.

**Blocking:**
1. `CONTEXT.md:149-151` defines **Skill** as "A `SKILL.md` instruction set adapted from mattpocock-skills 1.2.3 for beads and delivered through canon." This diff adds `mill` and calls it a skill, while `canon/README.md` (`+The twelfth, mill, is the factory's own: it is not adapted from anything`) and `docs/AI.md` section 4 both say it is not adapted. A defined glossary term is now used for something its definition excludes. CONTEXT.md is not in the diff. A conforming change: amend the Skill entry (for example "...adapted from mattpocock-skills 1.2.3 for beads, or, for `mill`, the factory's own, and delivered through canon"), and consider a short `**Mill skill**` entry near **Orchestrator** (`CONTEXT.md:57-59`), because the orchestrator's procedure now lives in it. This is docs only.

**Advisory** (judgements, never blocking):
- **Possible stale claim (Shotgun Surgery residue)**, `canon/common/.claude/skills/mill/SKILL.md:19-21`: "Every other statement of it (`CLAUDE.md`, `AGENTS.md`, the four crew files, the factory's docs) is checked against this line". `CONTEXT.md:38` (Crew: "in order: millstone, bolter, sluice, tailrace") and `docs/OBSERVABILITY.md` state the order too, but `STATEMENTS` in `tests/test_mill_skill.py:76-82` does not cover them (millstone lists this as a follow-up). Fix: add a `"CONTEXT.md": r"\*\*Crew\*\*: .*? in order: (.*?)\. Their master"` row to `STATEMENTS` and `real_statements()`, or narrow the skill's sentence to the files actually checked. `[auto-mill candidate]`
- **Duplicated Code**, `tests/test_mill_skill.py:154-155` and `tests/test_starter_guide.py:110`: both walk `build_parser()._actions` for `argparse._SubParsersAction` to list the subcommands. Fix: one helper (for example `subcommand_names()` in a shared test module) that both call. `[auto-mill candidate]`
- **Special case in a generic check**, `tests/test_mill_skill.py:109`: `typed_order_problems` exempts any sentence starting `The **crew**`. That exemption is START-HERE's own statement of the order, written into the generic check as a string. Fix: exempt the span `STATEMENTS["docs/START-HERE.md"]` matches, so the two cannot drift apart.
- **Minor**, `tests/test_mill_skill.py:122-127`: consecutive `if not SOURCE:` / `if SOURCE:` blocks. Fix: use one `if SOURCE: ... else: ...`.
- **Ambiguous pointer**, `docs/AI.md` (section 2 hunk): "(`canon/common/.claude/skills/mill/SKILL.md`, section 4)" reads as section 4 of SKILL.md, but it means AI.md's own section 4. Fix: "(..., described in section 4 below)".
- Wrapping, `SKILL.md:43` and `:124`: two lines run past the file's wrap width after an edit. Cosmetic.

Not findings: the four copies of `## Your place in the crew` (intended, and pinned by the test). The `Running a bead through the crew` paragraph copied to root and starter `CLAUDE.md`/`AGENTS.md` (the existing pattern, where AGENTS.md carries CLAUDE.md's text). `CREW` as a literal next to `recorded.CREW_ROLES` (an independent expected value, as `CODING_STANDARDS.md` asks). ADR-0006's "11 adapted skills" (still true: eleven are adapted).

**Lessons for the graph:**
- When a change adds the first member of a category that a `CONTEXT.md` term defines narrowly (here, a skill that is not adapted from upstream), update the glossary term in the same PR. Docs that count the category (README, AI.md) get updated, but the glossary is easy to miss. (cause: incomplete-files; paths: CONTEXT.md, canon/common/.claude/skills/mill/SKILL.md)

Findings: NEEDS_MANUAL

**Run record:** `knowledge/agent-runs/bolter-water-mill-9cb-a7c04ff253f3.jsonl` (copy at `/tmp/claude-0/s/605616118842/scratchpad/agent-runs/bolter-water-mill-9cb-a7c04ff253f3.jsonl`), key `session:5e9dc05c-c7f0-5d8d-8f1b-e09617c9ada4:agent-a7c04ff253f3f4da2`, role=bolter bead=water-mill-9cb pr=187 tool_calls=13 duration_s=53.641 transcript_located=True. Sluice commits it.

crew commits: none (bolter is report-only).

## Sluice (2026-12-08)

**Verdict: approve_after_fixes.** The diff does what the bead asks: one skill holds the order and the procedure, START-HERE's two typed prompts are the one sentence, counts moved to twelve, and the agreement test turns red when the order moves in one place. Fixes pushed in one commit on top of f2bbb3c (sha in the report).

**Red before green.** Checked by mutation on the final tree (patch-file restore, no stash), each alone: skill line swapped (3 tests red), `CLAUDE.md` sentence (1), `tailrace.md` line (2), START-HERE's crew sentence (2), and, new with this review, `CONTEXT.md` Crew entry (2) and `docs/OBSERVABILITY.md` arrow line (2). Before this review those last two were unchecked: swapping them left the suite green. A typed "in this order: millstone, then bolter, then sluice" appended to START-HERE turns `test_no_guide_tells_the_reader_to_type_the_order` red. On the base the test module errors (no skill), as millstone said.

**Bolter's blocking finding: fixed.** `CONTEXT.md` **Skill** now says eleven are adapted and the **Mill skill** is the factory's own; a **Mill skill** entry follows **Orchestrator**.

**Bolter's advisories.** Fixed: (1) `CONTEXT.md` and `docs/OBSERVABILITY.md` added to `STATEMENTS`/`real_statements()`, and the skill's sentence names what is checked; (2) `test_mill_skill.py` uses `subcommands()` from `test_starter_guide.py` (the repo's existing sibling-import pattern); (3) the "The **crew**" literal exemption is now the span `STATEMENTS["docs/START-HERE.md"]` matches; (4) if/else; (5) AI.md pointer reads "described in section 4 below"; (6) SKILL.md rewrapped.

**The walks.** Walk 1 stopped at millstone because its cloud session was on `main` (millstone's cloud rule, unchanged) and the fixture had no GitHub remote. Fixed in docs: the skill's "Before the first agent" step 3 checks, in a cloud session, for a `claude/...` branch and a GitHub `origin`, and stops before millstone naming which is missing (it does not make a branch); START-HERE section 4 says the same for the reader. Walk 2's `bd show` without the prefix: step 1 now says every `bd` command in a cloud session carries `BD_DOLT_AUTO_PUSH=false`. STATUS.md and AI.md now say what was walked (two dry walks, agents not started, PR assumed) and what was not (real agents, real PR, `/mill`, Codex). The new precondition check has not been walked.

**Millstone's open questions, my view.** "and merge it" is fine: short, in the same sentence, and the skill says nothing an agent reports changes it. Looping a second review round: keep the stop. A second round is the person's call and the skill would otherwise run bolter and sluice unbounded; if the owner wants it, one bounded round is a separate bead.

**Verified independently.** Normal `make verify` 1357 passed. Runner-like gate (no bd, claude, codex, gmake; empty HOME; gh logged out) 1332 passed, 25 skipped, as on main. Built starter: 273 files, its `make verify` 1119 passed, green. `sync.check` clean after regenerating `.claude/skills/mill/` and `.agents/skills/mill/`. Name `mill`: no other skill, agent or subcommand (mod is `mill-board`). No guide tells the reader to type the order (grep of every `.md`: remaining "in this order" are descriptions, not prompts).

**Not fixed.** Projects' own `CLAUDE.md` is not synced, so the cloud precondition reaches them only through the skill. The trial's arm A brief (`watermill/trial.py`, off limits) still spells the order.

**Lessons for the graph.**
- A test that checks "every statement of X agrees" must list each file that states X; a prose doc left off the list (here `CONTEXT.md`, `docs/OBSERVABILITY.md`) stays green when changed alone, so grep for the statement before trusting the list. (cause: incomplete-files; paths: tests/test_mill_skill.py)
- A cloud session on `main` cannot run the crew (millstone refuses a non-`claude/` branch), so any procedure that starts the crew should check the branch and a GitHub remote before the first agent, not let millstone discover it. (cause: missing-context; paths: canon/common/.claude/skills/mill/SKILL.md)
Findings: NEEDS_MANUAL

crew commits: attempted 1 / accepted 1 / refused 0 (see report).

## Tailrace (2026-12-08)

**Outcome: NEEDS_MANUAL (by instruction: master session merges and closes the bead). Verified, not merged.**

- Head 2a4562f001afaa8c0e6d17337affc2718f2f29a0. Step 0b: main has gained nothing but bead updates since the head was cut (diff empty), so no merge of main was needed.
- Check-runs on the head: `verify` completed / success (job 147870115337). No other check runs listed.
- Crew commits: attempted 0 / accepted 0 / refused 0.
- Bead not closed, no PR merged, nothing pushed. auto-mill: none read by tailrace (see the Sluice section).
- Squash trailer block from branch commits: Mill-Agent: millstone, Mill-Agent: sluice, Mill-Bead: water-mill-9cb.

### Lessons for the graph
- Nothing new from landing: no conflict, check registered in time.

**Findings:** NEEDS_MANUAL -- filed from the master session, not by tailrace.

## Landed (2026-12-08)

**LANDED** PR #187 squash-merged by the master session as 21977f1991240442e0325b9daad65045df8dbc9e (verified head 2a4562f001afaa8c0e6d17337affc2718f2f29a0, check run `verify` success on that head). Tailrace confirmed main was in the head and CI green; it did not merge, by instruction. The master gated that head merged with main (`make verify`, 1357 passed) and swapped the order in sluice.md alone and in the skill alone: each turned tests/test_mill_skill.py red. Crew commits: millstone attempted 1 / accepted 1 / refused 0; sluice 1 / 1 / 0; bolter and tailrace none; one Co-Authored-By per commit. The done-when walk was two dry walks by the orchestrator in fresh subagents given only "run bead example-1 through the mill" in a built starter's practice project: walk 1 (session branch `main`) found the skill and planned the agents in order but stopped at millstone's cloud rule, which led sluice to add the skill's up-front branch and GitHub check; walk 2 (on a `claude/` branch, pull request assumed) briefed millstone, bolter and sluice in order and stopped before the merge. In walk 1 the permission system refused one read-only Bash call (a listing of the folder above the project together with `git ls-remote origin`); it was not retried. Bead closed by bead line on `claude/9cb-close-beads`. The sync pull requests to the projects are the master's. Follow-ups filed, labelled `starter`: water-mill-ao5 (run the mill skill for real: real crew, a real pull request, `/mill`, the cloud check), water-mill-n9r (point the trial's arm A brief at the skill, owner's call), water-mill-4rz (whether synced projects need the pointer in their own CLAUDE.md). Not run: real crew agents from the skill, a real pull request, `/mill`, anything in Codex.
