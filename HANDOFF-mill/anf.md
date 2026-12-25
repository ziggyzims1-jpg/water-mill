# Handoff — water-mill-anf

## Millstone (2026-12-25)

**Where things stand.** PR #379 (https://github.com/ziggyzims1-jpg/water-mill/pull/379), branch `claude/mill-batch-b`, head 8cd38d5 (base cdad682). Docs-only: one paragraph added to `docs/CODEX.md` section 2.1. Not blocked. The gate was run in parts on 8cd38d5: `make guard lint` passed; 2677 collected tests in four shards (556 + 798 + 610 + 713), all passed, normally (longest shard 611 s) and as the CI runner would (longest 609 s). `main` moved to 5777399 during the work; it does not touch `docs/CODEX.md`, so nothing was merged. `crew commits: attempted 1 / accepted 1 / refused 0`.

**Measured** (bd 1.3.4, real make, starters built from cdad682, new HOME each):
- A `--no-example --codex-setup` with identity: exit 0, 2298 passed; bd commit `bd init: initialize beads issue tracking` holds `.gitignore` and `.beads/{.gitignore,README.md,config.yaml,metadata.json}`; status ` M AGENTS.md`, `??` `.codex/` and `.agents/skills/beads/`.
- B `--example --codex-setup` with identity, B2 without: both exit 0, `sync --local`, `validate`, `doctor` green. B2: no commit in the factory; the example committed as `Example Maker`.
- A: `gmake verify` afterwards 2298 passed, nothing changed. Second run on A and on B: exit 0, nothing changed (files without `.git`/`.venv`/caches, log, status, HOME without pip cache).
- Commands: `scripts/init.sh <flags>` under `env -i` with HOME and TMPDIR per starter. Raw logs and snapshots: `/tmp/claude-0/s/300885355585/scratchpad/anf/logs/` (script `.../anf/scripts/run.sh`, `snap.py`).

**Closing lines of B, one by one.** True: the list of what bd wrote; bd made the commit; the `git status` list; the gate ran before the files existed; trust and Codex untried; example holds the crew files in one local commit. False on an `--example` run: "outside this folder bd wrote only ~/.dolt/config_global.json" (it also wrote `../example/.beads/`). The HOME half is true.

**What was tried and did not work.** Nothing abandoned. `claude` was on PATH, so no stand-in was used.

**Lessons for the graph.** A gate run by plain `make verify` with a real bd leaves metrics on for some of the suite's bd commands.
**Findings:** f-20261225-5341221a (in the session's findings pull request).

**Seams.** None (no code, no test).

**Look here first.** The new paragraph in `docs/CODEX.md` section 2.1.

**Open questions for the human.** None.

**Follow-ups worth a bead.**
- `scripts/init.sh`, the `codex-setup: outside this folder ...` line: on `--example` it leaves out the practice project (confirmed).
- `scripts/init.sh --agent codex --no-example` prints `./bin/watermill doctor example --gate --agent codex`; run as printed there it says `unknown project 'example'. Registered: none registered`, exit 2 (confirmed).
- The test suite: plain `gmake verify` posts bd usage metrics from throwaway test homes (`disabled: false` in their `.config/bd/config.yaml`; 18 refused connections to `gastownhall-eventsapi.com:443`). `init.sh`'s own gate exports the switch.

## Bolter (2026-12-25)

**Reviewed.** PR #379 at 8cd38d5, the `docs/CODEX.md` paragraph; the previous bead's note and run records ride by design and were not reviewed. Sources: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/`, `docs/MASTER-RULES.md`, the root `CLAUDE.md`, the tag rules at the top of `docs/CODEX.md`. Missing: `CONTRIBUTING.md`.

**Checked against the evidence.** Each new sentence against the run logs, the file snapshots and (read only) the starters themselves: exit codes, the five files of `bd`'s commit, no commit without an identity, `Example Maker`, `beads.role`, the example's first commit, the home folders, `make verify` after, and the second runs (snapshots byte-identical). All hold. No bead or finding id, and nothing reads as if Codex ran.

**Blocking: none.**

**Advisory.**
1. `docs/CODEX.md`, "in starters built from cdad682": a squash merge leaves that commit out of main. 8a57811 is on main, is its parent, and differs only in `HANDOFF-mill/6bq.md` and four `knowledge/agent-runs/` files, none of which the starter's manifest ships. Name 8a57811 without claiming the build ran from it, for example "in starters whose shipped files are those of 8a57811". Only the generated `STARTER.md` and the `releases/` list name differ.
2. Same paragraph, "(`.venv` and tool caches not compared)": the snapshot also skipped `.git`, so the git configuration, which the paragraph has just said `bd` writes, was not compared. Add `.git` to the exception.
3. Same paragraph, "With `--example` it ran in `../example` too": this reads as if `--codex-setup` reached the example. That `bd init` is `scripts/make-example.sh`'s own, runs without the flag, and writes no Codex files there (none in the snapshot). Name the script.

**Millstone's finding f-20261225-5341221a.** Its logs keep neither the 18 refused connections nor the homes. Running `tests/test_cloud_setup.py` and `tests/test_bd_metrics_off.py` without the switch (dead proxy) left `disabled: false` in four throwaway homes, so the metrics half is confirmed; the count of 18 is not.

**Findings:** none -- the three points are wording in one paragraph, not a repeatable trap.

**What failed.** Nothing. The gate was not run (sluice verifies). This checkout is shallow, so `git merge-base --is-ancestor` can say no for an old commit that is on main (95910f5).
**Left behind.** Test output in `/tmp/claude-0/s/300885355585/scratchpad/bolt-anf/`.
**Run record.** `/home/user/.mill-stage/water-mill/anf/agent-runs/` (the bolter file).

## Sluice (2026-12-25)

**Verdict: approve_after_fixes.** The bead asked for two real runs and their record in `docs/CODEX.md` 2.1 with date and `bd` version; the paragraph gives them, and every sentence holds against the run logs, the snapshots and the starters' own git (read again by me). Nothing reads as if Codex ran; no bead or finding id. In scope: one doc file, plus the previous bead's note and records, by design. Red before green: docs-only.

**Fixed (6e07675), bolter's three advisory points, all agreed:** the starters are described by their shipped files (those of 8a57811, on main; the builds ran from cdad682, whose diff to it is only `HANDOFF-mill/` and `knowledge/agent-runs/`); `.git` is named among what the second run's snapshot skipped, with the git log and status compared; the `bd init` in `../example` is `scripts/make-example.sh`'s own. Bolter had no blocking finding.

**Gate on 6e07675, in parts.** `make guard lint` ok. All 2677 collected tests, normal run, four shards: 556 (73 s) + 798 (583 s) + 610 (136 s) + 713 (102 s), all passed. No local runner-like run; CI is that run. No mutation test: no code.

**What failed.** The first try of the second shard had 23 failures: preflight's own "disk space, needs 2.0 GB" refusal, because this container's disk was at 99% (0.9 GB free). The same shard with TMPDIR on `/dev/shm` passed whole. The disk is still that full: the next gate here must use another TMPDIR or space must be freed.

**Fault 3, measured.** The whole suite run without `BD_DISABLE_METRICS`, with a `bd` wrapper logging each call and a local proxy that refuses and logs. The files whose own `bd` calls ran with metrics on:
- `tests/test_cloud_setup.py`: 4 homes (`_build_world`'s environment).
- `tests/test_make_example.py`: 7 homes (`_env`); the file is run again inside a nested run by `tests/test_makefile_shell.py`, and once more in a nested run in its own shard (which test starts that one was not traced).
- `tests/instance/test_init_script.py`: 2 homes, `test_only_codex_on_path_with_agent_codex_reaches_a_passing_doctor` and `test_the_closing_make_line_checks_the_registered_practice_project_for_codex` (`newcomer_env`; they start `watermill doctor` by hand).
27 homes with `disabled: false` and 27 refused connections to `gastownhall-eventsapi.com:443` in all. 4 + 7 + 7 is the 18 millstone saw in a starter, which carries no instance tests (my reading, not measured there). `tests/test_bd_metrics_off.py` is not one of them. CI and `scripts/init.sh` set the switch around the gate, which hides it.

**Not fixed, for beads (not filed, as asked; `bd search` finds no open bead on any).** Fault 3; the closing line of `scripts/init.sh` that leaves out the example; `--agent codex --no-example` printing `doctor example`, which exits 2 there.

**Findings:** f-20261225-a9311199 (replaces f-20261225-5341221a, which was removed from the findings branch before any commit: its count rested on nothing saved).

**Auto-mill beads:** none. **For the lander:** main has moved (nothing in this pull request's files or in the scripts it measured). `crew commits: attempted 1 / accepted 1 / refused 0`.

**Left behind.** `/tmp/claude-0/s/300885355585/scratchpad/sl-anf/` (4 GB, logs in `logs/`) and `/dev/shm/anf-*`.

## Tailrace (2026-12-25)

**LANDED** (MERGED). PR #379 was merged by the master with the owner's leave; squash commit 13fe24a on main, from head 6e07675. Tailrace ran the post-merge steps only, opened and merged no pull request, and confirmed the merge over REST. The gate and the checks of that head were not read again by tailrace.

**Conflicts.** None. `origin/main` merged cleanly into `claude/mill-batch-b` (162c24d; that tree equals main's).

**Bead.** `bd close`: "Closed water-mill-anf — Measure scripts/init.sh --codex-setup with a git identity and with --example against a real bd: Merged in PR #379". The import before it said "1 stale skipped; use --allow-stale to restore older rows" and updated water-mill-9d1 and water-mill-tby to closed in this container's database; no auto-export warning. Block B found water-mill-anf to be the only changed line.

**Findings:** f-20261225-a9311199 (in the session's findings pull request). It is the current one; it replaces f-20261225-5341221a, which the Millstone section still names and which was never committed. Landing taught nothing further.

**auto-mill:** none (`bd list -l auto-mill`: no issues).

**By hand.** The orchestrator opens the session docs pull request from `claude/mill-batch-b`. The three follow-ups in the Sluice section are not filed as beads.

**review --lag** (run through the findings worktree): exit 0; water-mill-anf is not on it, but that checkout holds no anf note, so this proves nothing. The finding above names water-mill-anf in its tasks (read from the findings file). The list it printed, landed 2026-12-24 with no finding it can see: water-mill-1lb4, 8juj, c8jj, ddgz, etza, keke, lf9i, rsbl, uskq, z3l3 (all water-mill-). Six registered checkouts are absent here and were not checked.

crew commits: attempted 3 / accepted 3 / refused 0 (tailrace: the merge of main, the bead close, these notes and records).
