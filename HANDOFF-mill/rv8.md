# Handoff — water-mill-rv8

## Millstone (2026-12-09)

**Where things stand.** Branch `claude/rv8-bd-metrics-off`, PR #190 (https://github.com/ziggyzims1-jpg/water-mill/pull/190), head 1a09ecc41c7c. Normal `make verify`: 1361 passed, 4m16s. Runner-like: 1336 passed, 25 skipped (existing `needs real bd`, none added). Starter built, git-initialised, `make verify`: 1123 passed in 1m36s (274 files; docs/STATUS.md updated from 273/1119). Not blocked. Crew commits: attempted 2 / accepted 2 / refused 0. Run record staged in /home/user/.mill-stage/water-mill/rv8/agent-runs/ (not committed).

**Decisions.**
- CLAUDE_ENV_FILE: yes, `BD_DISABLE_METRICS=1` goes in it as well as being exported for the script's own bd calls, so every later bd in the cloud session has it (same file and reason as `BD_DOLT_AUTO_PUSH`). A cloud container is the session's own; nothing of anyone's laptop is written. Not covered: a person's own bd on their computer (START-HERE 3.4 says how to switch it off).
- `bd metrics off` removed from cloud-setup.sh: measured with real bd 1.3.4, empty HOME, it writes `~/.config/bd/config.yaml` (metrics.disabled: true) and `~/.beads/machine-id` itself, even with the env switch set; and `|| true` made it a step that cannot fail.
- session-start.sh also exports it: the setup runs as a child, so its export does not reach the hook's `bd prime`; the old `bd metrics off` used to cover that via the config file.

**What was tried and did not work.** First draft put the bead id in script comments and AI.md; `tests/instance/test_real_tree_names.py` refused it (scripts allow no bead id; AI.md has a baseline of 10). Removed. Nothing else abandoned.

**Lessons for the graph.**
- `bd metrics off` writes `~/.config/bd/config.yaml` and `~/.beads/machine-id` itself, so it cannot be used where bd must leave HOME untouched; the env switch `BD_DISABLE_METRICS=1` writes nothing.
- An export made in a setup script that a hook runs as a child process does not reach the hook's next command; each script that starts bd sets the switch itself.
- Where a bead id cannot be written (scripts/ and docs/AI.md: the leak check's baseline), say what is done and why, and attribute a ruling to the owner only when the owner made it.
- A test of "bd leaves nothing in HOME" needs only a stand-in bd that writes those files when the switch is unset; that runs on the CI runner, which has no bd.
Findings: NEEDS_MANUAL

**Seams.** `scripts/make-example.sh` (process: bd calls, HOME), `scripts/cloud-setup.sh --force` (process: bd calls, HOME, CLAUDE_ENV_FILE), `scripts/session-start.sh` (process: env of `bd prime`). Test: tests/test_bd_metrics_off.py (4 tests, stand-in bd, no skips). Red on main's scripts: all 4 fail on `BD_DISABLE_METRICS=unset` in the logged calls (and `metrics off` in cloud-setup's log).
By hand, real bd 1.3.4, empty HOME: make-example.sh and cloud-setup.sh --force (sibling repo with .beads/) left only `~/.dolt/config_global.json`; no `~/.config/bd`, no `~/.beads`; env file had both exports. Not observed: a network attempt itself (evidence is the files bd writes when metrics are on).

**Look here first.** scripts/cloud-setup.sh around the `export BD_DISABLE_METRICS=1` block; tests/test_bd_metrics_off.py `STANDIN`.

**Open questions for the human.** session-start.sh also runs on the owner's laptop hook (`--setup sync-factory.sh`): the export there affects only that hook's `bd prime` process and writes nothing. Say if the laptop should be excluded.

**Follow-ups worth a bead.** The Starter V session edits init.sh/START-HERE; a merge conflict in START-HERE is possible (my two edits: 3.4 paragraph and the cloud bullet). tests/test_cloud_setup.py is still wholly skipped without bd (bead 5p7's area).

## Bolter (2026-12-09)

**Sources.** Used: `CODING_STANDARDS.md`, `docs/adr/` (0001-0018), `CONTEXT.md`, root `CLAUDE.md` conventions. Missing: `CONTRIBUTING.md` (not a finding). Recall (`watermill recall`) not run: the master's rules allow it, I skipped it for a docs-and-scripts diff; nothing recorded.

**Blocking: none.** The removal of `bd metrics off >/dev/null 2>&1 || true` (scripts/cloud-setup.sh) brings the script into line with CODING_STANDARDS "A step that cannot fail must not be part of a green result". The new test sits at the scripts' process seam and asserts on what each bd call saw and on files in HOME, not on printed output; millstone reports it red on main (red-before-green convention).

**Advisory.**
1. False sentence, scripts/make-example.sh header (new lines): "It sets nothing for your later bd commands. Pinned in tests/test_make_example.py." The pin is in `tests/test_bd_metrics_off.py` (`test_make_example_by_hand_leaves_nothing_of_bds_metrics_in_home`); `tests/test_make_example.py` is not changed and does not mention metrics. Fix: name `tests/test_bd_metrics_off.py`. One-word fix; better done by sluice on this branch than filed.
2. Dead import, tests/test_bd_metrics_off.py:31: `from test_session_start_hook import BD_CONTEXT, make_factory, run_wrapper  # noqa: F401`. `BD_CONTEXT` is never used; the `noqa` only silences that. Fix: drop `BD_CONTEXT` and the `noqa`. Same file: that import sits above the `sys.path.insert` that the next import relies on; move it below for one consistent order. [auto-mill candidate] if not fixed here.
3. Ambiguous sentence, CLAUDE.md:27-29: "forces `BD_DOLT_AUTO_PUSH=false` and `BD_DISABLE_METRICS=1` (...; `make-example.sh` and `session-start.sh` set it too) into `CLAUDE_ENV_FILE`" reads as if those two scripts also write CLAUDE_ENV_FILE; they only export it for their own bd. Fix: move the parenthesis after `CLAUDE_ENV_FILE`, or say "set it for their own bd". Also the paragraph is no longer wrapped (line 29 is 112 columns; same unwrapped join in docs/AI.md:72 and :80). Cosmetic.
4. Duplicated Code (possible), tests/test_bd_metrics_off.py: the log line `echo "BD_DISABLE_METRICS=${BD_DISABLE_METRICS-unset} $*" >> "$BD_LOG"` appears in `STANDIN` and again in the hook test's `bd_body`. Fix: one module constant `LOG_LINE` used by both. Small; judgement only.

**Questions asked of me.**
- Stand-in fidelity: it logs each call's env and writes `~/.config/bd/config.yaml` + `~/.beads/machine-id` only when the switch is not `1`, which matches millstone's by-hand observation of real bd 1.3.4. The decisive assertion is the env on every logged call (`all(c.startswith("BD_DISABLE_METRICS=1 "))`) plus a check that the stand-in really ran (`expect` subcommands); the HOME check is then a consequence of the model. Good enough as a regression pin. It cannot prove a network call is absent: neither the test nor the by-hand run observed the network (millstone says so). Whether that meets the master's "prove by observation" is sluice's Spec call.
- Doc sentences made false: none left besides advisory 1. START-HERE:215 still suggests `bd metrics off` to a person who wants it in their own shell; that is a user's choice, consistent.
- make-example.sh: stays self-contained (plain `BD_DISABLE_METRICS=1; export BD_DISABLE_METRICS`, nothing sourced); bash-3.2-safe (no arrays, no `${x,,}`, no `mapfile`).
- Starter: `starter/manifest.txt` ships `tests/*.py` and `scripts/*`, so `tests/test_bd_metrics_off.py` ships with everything it imports (`test_session_start_hook.py`, `runner_path.py`, `test_canon_drift.py`); no manifest edit needed. 1119 -> 1123 tests matches the 4 new tests. The test docstring names a bead id; the name check bars that in scripts and AI.md only, and other test files do the same.

**Lessons for the graph.**
- A script comment that names the test pinning it should be checked against the file the test actually landed in; a test split out late leaves the comment pointing at the old file.
Findings: NEEDS_MANUAL

**Run record.** knowledge/agent-runs/bolter-water-mill-rv8-acdb4df9da48.jsonl, staged at /home/user/.mill-stage/water-mill/rv8/agent-runs/ and copied to /tmp/claude-0/s/883439911186/scratchpad/. Crew commits: none (report-only).

## Sluice (2026-12-09)

**Verdict: approve_after_fixes.** The change does what the bead and the owner's go-ahead asked: every script that starts bd on its own (make-example.sh, cloud-setup.sh, and session-start.sh for the hook's `bd prime`) sets `BD_DISABLE_METRICS=1`, cloud-setup.sh also hands it to the session through `CLAUDE_ENV_FILE`, the decision is recorded (scripts, docs/AI.md, START-HERE), and tests/test_bd_metrics_off.py pins what a by-hand make-example run leaves in HOME. Fix commit bddca82; head after this note's commit is the one pushed with it.

**Red before green.** Reproduced: main's three scripts with the PR's test file, 4 failed; the PR's scripts, 4 passed.

**Network, observed (master's requirement).** Real bd 1.3.4, empty HOME each time, `NO_PROXY` unset and `HTTPS_PROXY`/`HTTP_PROXY` pointed at a local logging proxy that records every CONNECT and refuses it:
- control, bare `bd init` without the switch: `CONNECT gastownhall-eventsapi.com:443`; HOME gets `.config/bd/config.yaml`, `.beads/machine-id`, `.beads/eventsData/*.evtq`. Same bd with the switch: no connection, HOME holds only `.dolt/config_global.json`.
- make-example.sh: main's copy CONNECTs to that host and leaves the metrics files; the PR's copy, nothing (bd did run: `.beads/` built, three ready beads).
- cloud-setup.sh --force (sibling repo with `.beads/`): the PR's script with only the export line deleted CONNECTs; the PR's script, nothing, and the sibling's db is built (`bd list` shows its issue). Main's copy made no connection here but left `.config/bd/config.yaml` and `.beads/machine-id` (its `bd metrics off`).
- session-start.sh `--setup` a no-op (so only the hook's `bd prime`): with its two export lines deleted, CONNECT; the PR's, nothing.
So the absence is observed against a control that shows the call. Not observed: whether bd ever sends later from a HOME it already wrote to (not this PR's case).

**Bolter's findings.** No blocking finding. Advisories fixed in bddca82: 1 (make-example.sh names tests/test_bd_metrics_off.py), 2 (unused `BD_CONTEXT` import and its noqa gone; the import now follows the `sys.path.insert`), 3 (CLAUDE.md says the two scripts set the switch for their own bd only; CLAUDE.md and docs/AI.md paragraphs rewrapped), 4 (one `LOG_CALL` constant used by the stand-in and the hook test). Also fixed in bddca82, my own find: docs/AI.md said cloud-setup.sh's export reaches session-start.sh's `bd prime`; it does not (the setup runs as a child), which is why session-start.sh sets it itself.

**Rulings.** Mine (sluice, spec reviewer), not the owner's: millstone's `CLAUDE_ENV_FILE` decision stands: the bead's own description names "and in CLAUDE_ENV_FILE for cloud sessions" and the owner's go-ahead released "switch it off"; the file is the container's own. The laptop-hook question: the export in session-start.sh affects only that hook's own `bd prime` process and writes no file; I see no reason to exclude the laptop, but it is the owner's to overrule and stays an open question for them.

**Adversarial checks.** `CLAUDE_ENV_FILE` naming a file that cannot be created (a path in a missing directory; root ignores file modes): main and PR both exit 1 at the first append with bash's bare error. Unchanged, pre-existing: filed water-mill-cli. No step that cannot fail was added (the removed `bd metrics off || true` was one). Mutations, each red: export removed from make-example.sh (1 failed), from cloud-setup.sh (2), from session-start.sh (1), the env-file append removed (2).

**Gates on bddca82.** Normal `make verify`: 1361 passed, 4m16s. Runner-like (tests/runner_path.py header: bd/claude/codex/gmake hidden, empty HOME, gh logged out): 1336 passed, 25 skipped, the same 25 as main; no new skip.

**Found, not fixed.** docs/AI.md's settings table still says the SessionStart hook runs `cloud-setup.sh; bd prime --hook-json`; it runs scripts/session-start.sh. Pre-existing, outside the bead: filed water-mill-84j. Both new beads: P3, label `starter`, no parent; no auto-mill bead filed.

**For the lander.** START-HERE (3.4 paragraph and cloud bullet) may conflict with the Starter V session's edits. Crew commits: attempted 2 / accepted 2 / refused 0 (bddca82 and this note's commit).

**Lessons for the graph.**
- To prove a Go CLI makes no network call, point `HTTPS_PROXY` at a local listener that logs CONNECT lines and unset `NO_PROXY`, and run a control without the switch first: bd 1.3.4 without `BD_DISABLE_METRICS=1` CONNECTs to its events host on the first command.
- Running as root, a mode-555 directory does not make a file unwritable; use a path in a directory that does not exist to test a failed write.
Findings: NEEDS_MANUAL

## Tailrace (2026-12-09)

**Outcome: VERIFIED, NOT MERGED** (the master merges). Head a6b5545728dc8ecdcda5dee83740d7887a39f91c.

- Step 0b: main has gained nothing outside .beads/issues.jsonl since the merge-base.
- PR #190 head is a6b5545; its one check run, `verify`, is completed/success. Log: 1336 passed, 25 skipped in 139.80s; ruff clean.
- Starter built from the head: 274 files; `make install && make verify` there: 1123 passed in 102.61s, exit 0.
- No synced project receives anything: no file under canon/.
- crew commits: millstone 2, sluice 2 (tailrace made none; the master's override).
- Findings: NEEDS_MANUAL -- tailrace was told not to run remember; lessons come from the millstone and sluice handoff sections.

## Landed (2026-12-09, orchestrator)

**LANDED** PR #190 squash-merged by the master session as 82cdc3ec0a33252f1293f1c859be29277e6cf2a6 on main, at head a6b5545 (CI `verify` green on that head; the master's own gate at that head merged with main: 1361 passed in 4m23s). Tailrace did not merge (the master's override). No conflict.

- Bead: water-mill-rv8 closed on branch `claude/rv8-close-beads` (one `.beads/issues.jsonl` commit, merged with scripts/beads_merge.py), which also carried the follow-ups water-mill-84j and water-mill-cli (P3, label starter, no parent). Main shows rv8 closed, 84j and cli open.
- auto-mill: none.
- Crew commits for this bead: attempted 4 / accepted 4 / refused 0 (millstone 2, sluice 2). No tool call was refused.
- Findings: NEEDS_MANUAL -- nobody ran `remember`; the lessons are in the Millstone, Bolter and Sluice sections above.
