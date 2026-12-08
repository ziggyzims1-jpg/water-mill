# Handoff — water-mill-eak

## Millstone (2026-12-08)

**Where things stand.** Branch `claude/eak-starter-both-agents`, cut from origin/main 6b818aa, one pull request (number in the report). `make verify` green: 1342 passed on this repository. A built starter's own gate: 1104 passed, 266 files (file count unchanged; tests +10 = my 5 checks + 5 planted self-tests). Runner-like gate (tests/runner_path.py header: no bd, claude, codex, gmake, empty HOME): 1317 passed, 25 skipped (the same 25 as main, each "needs real bd"). Blocked: no.

**What changed.** START-HERE and the starter README speak to Claude Code and Codex: shared steps once; a `- **Claude Code:**` and a `- **Codex:**` item where they differ (instruction file, starting a role, git guard and commit lines, cloud, master session, the engine). Section 1 says plainly that nothing has run in Codex and the CODEX.md checklist has not been run, and defines the four labels (read in Codex's source / printed by `codex --help` / Codex's own account / to be tried). The Codex path to the practice project says the check looks for `claude` and is not settled (that is 7qu). `starter/files/AGENTS.md` now carries `CLAUDE.md`'s text (the "Always" rule moved into both), with `CLAUDE-ONLY` / `CODEX-ONLY` marker blocks as the only named differences. Overlay workshop CLAUDE.md, knowledge/README.md, docs/STATUS.md, root docs ONBOARDING, AI, CODEX, `--help` of `run`, `doctor`, `agents --role`, and the example README (make-example.sh) reworded. Mac note added at the first make command of every reader doc. docs/CODEX.md sizes re-measured in a built starter: AGENTS.md 8,355, CLAUDE.md 3,261, together 11,616 of 32,768; plain `bd init` (bd 1.3.4) makes 8,367 and 6,027 (the two-flag form still changes neither).

**Seams** (all in tests/test_starter_guide.py, which ships; each rule is a pure function with a planted-offender self-test):
- `agent_problems(name, text)`: split by `## `; a section naming Claude Code or `claude` but not Codex (or the reverse) fails unless a line starts `One agent only:`. Why: that is the bead's rule, stated as text.
- `codex_line_problems`: every `- **Codex` item carries one of the labels and points at CODEX.md. Wrapped labels are read after whitespace normalisation.
- `works_in_codex_problems`: `test_codex_doc.unsupported_claims` plus a wider "works/worked ... in/with/on Codex", over every reader doc.
- `pair_problems(claude, agents)`: "carries" = after removing bd's blocks and the file's own marker block, every paragraph (whitespace normalised) is equal and in order; a CODEX-ONLY block in CLAUDE.md or the reverse, or an unclosed marker, fails.
- `mac_note_problems`: a doc that quotes a factory Makefile target (`make X` or `gmake X`, in a fence or code span) must have "3.81", "gmake" and "What you need" within 15 lines of the first. Set: `reader_docs()` = root README, CLAUDE, AGENTS, STARTER, canon/README, canon/workshop/CLAUDE, knowledge/README, every docs/*.md, and in this repository also the overlay's copies. Left out on purpose: docs/STATUS.md (history), docs/TRIAL.md (protocol, off limits), docs/adr, docs/calibration, HANDOFF*, and the crew and skill files (instructions to an agent, and off limits here).

**Red before green.** I wrote the checks after the edits, so the red is shown by running the same functions on the base texts (`git show origin/main:<file>`), not by a failing test run before the code: agent check on the base guides: 3 problems in README and 6 in START-HERE, and 0 Codex lines; pair check on the base AGENTS.md/CLAUDE.md: `paragraph 1 differs. CLAUDE.md: '# Water Mill (starter)'; AGENTS.md: '# Agent instructions (Water Mill starter)'`; Mac note on base: README.md:57, CLAUDE.md:15, docs/AI.md:14, docs/CODEX.md:41, starter CLAUDE.md:17 and AGENTS.md:34 all `no Mac note within 15 lines (missing: 3.81, gmake, "What you need")` (START-HERE and ONBOARDING had one). Each check also has a planted-offender self-test.

**What was tried and did not work.**
- First run of the new tests flagged my own text: a Codex bullet wrapped "to be\ntried" (label check read per line; fixed by normalising whitespace); the word "handoff" in a Codex prompt block before its bold definition (the mill-word rule counts code blocks); the intro "one who works in Codex" tripped the works-in-Codex rule (reworded; the rule is right, "works in Codex" must not appear even in a sentence about people); the starter README's Mac note sat 20 lines from the first make command (moved).
- The Mac note first went at the top of README's first-run section; the 15-line window said no. A note belongs beside the command.
- A `## ` inside a fence is not a heading: first draft of the section splitter split there.

**Lessons for the graph.**
- A check that finds the first use of a mill word in START-HERE counts fenced code too, so a prompt quoted in a code block must not say "handoff", "gate", "fence" and so on before the bold definition.
- A label that wraps across a line in markdown ("to be\ntried") is invisible to a per-line regex; normalise whitespace before matching.
- `watermill doctor` refuses on `tooling` with `missing: claude` for a machine without the command, even for the example project; that is the `--agent` default in cli.py, not the contract (known, bead 7qu).
- Plain `bd init` in a built starter grows CLAUDE.md by about 2.7 KB and AGENTS.md by 12 bytes now that AGENTS carries CLAUDE's text; CODEX.md section 6 states the numbers and a test compares them with the overlay files, so any later change to either file goes red until the doc is re-measured.
Findings: NEEDS_MANUAL

**Look here first.** `tests/test_starter_guide.py` (`pair_problems`, `mac_note_problems`) and START-HERE section 4 ("Which file holds the instructions", "What to type", "The guard on dangerous git commands").

**Every "Claude" hit in the built starter (266 files, grep -i claude, 20 + more files; grouped).**
- Reworded for both agents: README.md, CLAUDE.md, AGENTS.md, docs/START-HERE.md (52 hits; the rest are the Claude Code half of each pair, the facts `.claude/...`, the `claude` command and `claude/*` branch, kept), docs/ONBOARDING.md, docs/AI.md (kept: harness section naming Claude Code is the Claude Code half; Codex was already there), docs/CODEX.md (kept: it compares the two, every hit names what Claude Code does), knowledge/README.md, canon/workshop/CLAUDE.md, scripts/make-example.sh (example README), `--help` of `run`, `doctor`, `agents --role`.
- Kept, a fact about Claude Code (path, env var, product behaviour): `.claude/agents/*`, `.claude/skills/**`, `.claude/hooks`, `.claude/settings.json`, `.claude/watermill-managed.json` and their copies in canon/common and canon/project (crew and skill text is off limits for this bead; `.agents/skills/**` are byte copies of the skills); canon/README.md and canon/settings.managed.json (describe what sync writes, `claude/*` branches, `.claude/` paths); scripts/cloud-setup.sh and scripts/session-start.sh (Claude Code cloud and hook behaviour); scripts/init.sh (5xv wrote both agents; its `claude` lines are the doctor check and its Codex block is already labelled; tests/test_init_script_static.py pins it, so I did not reword it); scripts/beads_merge.py (the `claude/**` branch the sync workflow watches); `.github/workflows` (same).
- Kept, the code and its docs speak about Claude Code on purpose: watermill/agent.py (default command), pricing.py (Claude prices), sessionlog.py and agentlog.py (Claude Code transcripts), contract.py (`.claude` is a protected dotfile), sync.py, trial.py, leakcheck.py (paths), cli.py (`--sessions-dir`, `--transcript auto` reads `CLAUDE_CODE_SESSION_ID`, the trial's name "crew-vs-default-Claude"); docs/OBSERVABILITY.md and docs/TRIAL.md (transcripts, prices, the trial's own protocol; TRIAL.md is off limits); docs/adr/* (16 files, historical decisions); knowledge/findings.jsonl (inherited findings; off limits).
- Kept, tests and fixtures: tests/*.py (31 files; assertions on the paths and names above) and tests/fixtures/sessions (recorded Claude Code transcripts).

**Not run here.** Codex (nothing was run in it, the guide says so); a GitHub remote (sync, `gh`, cloud sessions, section 5 and the sync pull request of section 4/7; `bd init` plain and `./bin/watermill init` in a project of my own, section 7); a Mac (no `gmake` problem to see; gmake exists here, so a Mac's refusal of make 3.81 was not reproduced). Walked in a built starter (git init, commit, `make install`, `make verify`, `projects`, `make-example.sh`, example `make verify` and `bd ready`, `add --no-sync`, `validate`, `doctor --gate`, `run --agent true --supervised`, `recall`; with `claude` and `bd` hidden `doctor` printed `REFUSE tooling missing: bd, claude`, exit 3, and `init.sh --example` refused).

**Open questions for the human.** The "One agent only:" escape in the section check is unused by the guide: keep it or drop it? The Mac-note rule exempts docs/TRIAL.md only because the bead forbids touching it; its one `make verify` line has no note.

**Follow-ups worth a bead.**
- Crew definitions and the eleven skills say `make verify`/`make install` with no Mac note (off limits here; they are agent text).
- START-HERE section 3.4 tells a reader to run `make-example.sh`, which does not set `BD_DISABLE_METRICS=1` (bead rv8 already covers).
- docs/CODEX.md T4 could now say that the starter's `AGENTS.md` already carries the `CLAUDE.md` text, so the by-hand "Read CLAUDE.md" instruction only matters for folder-level CLAUDE.md files.

## Bolter (2026-12-08)

Standards review of PR #186 (`claude/eak-starter-both-agents` at 76718ee), diff `origin/main...` (17 files, +743/-113).

**Sources.** Used: `CODING_STANDARDS.md`, `docs/adr/0001`-`0018`, `CONTEXT.md`, root `CLAUDE.md` (conventions). Missing: `CONTRIBUTING.md` (none in this repo; not a finding). Recall run (`--cell ''`): the hits on CODEX.md byte sizes and on AGENTS.md being the only file Codex reads match what the diff does.

**Blocking: none.** Checked against the rules that apply: conventional commit (`feat(starter): ...`) yes; `docs/STATUS.md` updated in the same commit, yes; no synced (managed-header) file edited (the `starter/files/` overlay is not a synced copy); no `|| true` or always-green step; no model named in a shipped file. "Red before green": the checks were written after the edits, and the millstone section shows red by running the same functions on the `origin/main` texts, quoting each failure, instead of a failing test run on the base. That meets what the rule is for, so it is not blocking. Sluice may want to re-run one of them (for example `pair_problems` on the base AGENTS.md/CLAUDE.md) itself.

**Advisory** (each one a judgement call, none blocks):
1. Possible Duplicated Code / drift risk: `tests/test_starter_guide.py` `CODEX_LABELS` (around l.275) writes out the evidence labels again, while `tests/test_codex_doc.py:52` already defines `TAGS` (`SOURCE_TAGS` + "to be tried", "no equivalent found", "none needed"). The two lists already disagree ("cannot tell" is in one, "none needed" in the other). Fix: build `CODEX_LABELS` from `test_codex_doc.TAGS` plus the guide's wordings, or move the labels to one shared constant. The module already imports `unsupported_claims` from there. [auto-mill candidate]
2. Possible Speculative Generality: `ONE_AGENT` / the `One agent only:` escape in `agent_problems` is not used by any shipped guide (millstone's open question). Fix: drop it until a section needs it, or keep it and say in the docstring that it is deliberately unused. Owner decision, not auto-mill.
3. Style: `scripts/make-example.sh:484` (100 chars) and `:517` (129 chars) are lines of the generated example README that run well past the file's ~78-column wrap. Fix: re-wrap those two heredoc paragraphs. [auto-mill candidate]
4. Coupling, a judgement: `from test_codex_doc import unsupported_claims` (`tests/test_starter_guide.py:75`) is the second test-to-test import (after `test_session_start_hook.py:32`). It works because pytest puts `tests/` on the path, and the built starter's gate is green. No change suggested. If a third appears, a `tests/_docrules.py` helper module would be the cleaner seam.

**Lessons for the graph.**
- Two tests that both check "what a Codex statement rests on" each keep their own copy of the label list, and the copies already differ. Keep the label vocabulary in one place.
Findings: NEEDS_MANUAL

**Run record.** `knowledge/agent-runs/bolter-water-mill-eak-ad8d97f05bdc.jsonl`, copied to the scratchpad `agent-runs/`. Line: `{"agent_kind": "mill-crew", ... "key": "session:5e9dc05c-c7f0-5d8d-8f1b-e09617c9ada4:agent-ad8d97f05bdcf6408", "role": "bolter", "bead": "water-mill-eak", "pr_number": 186, "tool_call_count": 8, ...}` (full line in the file).

crew commits: attempted 0 / accepted 0 / refused 0 (report-only).

## Sluice (2026-12-08)

**Verdict: approve_after_fixes.** The diff does what the bead and its notes ask: both agents in every section of START-HERE and the starter README, Codex lines labelled and pointing at `docs/CODEX.md`, `AGENTS.md` carrying `CLAUDE.md`'s text with a drift test (the owner's answer in the notes), the Mac `gmake` note at the first make command of every reader doc with a test, and section 1 still says the crew is proven in Claude Code and never run in Codex. No out-of-scope file touched (none of the off-limits list, no crew or skill text, no `.beads/`).

**Red before green.** Reproduced myself on `origin/main`'s texts with the PR's own functions: `pair_problems` on the base starter `CLAUDE.md`/`AGENTS.md` gives `paragraph 1 differs ...`; `agent_problems` gives 3 problems in the base README and 6 in START-HERE (0 Codex items); `mac_note_problems` fails on base README.md:57, CLAUDE.md:15, docs/AI.md:14, starter CLAUDE.md:17, starter AGENTS.md:34. Matches millstone's account.

**Mutation tests on the real shipped files** (each restored after): a Codex item in START-HERE section 6 with its label removed, one word changed in a shared paragraph of the starter `AGENTS.md`, the Mac note removed from the starter README, "The crew works well in Codex too." appended to docs/ONBOARDING.md, and "Codex" removed from START-HERE section 6: each turned exactly the intended test red. Gap, not fixed: the works-in-Codex rule catches "works/worked ... in/with/on Codex" only; "The crew runs in Codex." or "It is proven in Codex." pass it. I scanned the built starter's reader docs for affirmative Codex claims by hand and found none.

**Checked against `docs/CODEX.md`.** Every Codex line I read in START-HERE, the workshop page, `--help` of `run`/`doctor` and the knowledge README matches the row it cites (T4, T6, T10, T13, section 2.1, 4, 5, 6 point 1) and carries that row's label.

**Bolter's findings.** Blocking: none. Advisory 1 (label list duplicated): fixed, `CODEX_LABELS` in `tests/test_starter_guide.py` is now built from `test_codex_doc.TAGS` (plain words shared, the three bracketed tags written out as `SOURCE_WORDS`, "none needed" dropped with the reason, "cannot tell" the guide's own); same pattern as before. Advisory 3 (over-long lines in the example README of `scripts/make-example.sh`): fixed, both paragraphs re-wrapped. Advisory 2 (unused `One agent only:` escape): kept on purpose: the bead's done-when says a section "names the other or says why not", and the escape is the "says why not"; it is exercised by the planted test. Advisory 4: no action, as bolter said.

**"Claude" hits.** Spot-checked against `grep -rIl -i claude` of a built starter: every non-test file outside `.claude/`, `canon/common`, `.agents/` and `docs/adr/` is in millstone's grouped list, and the capital-C lines of README, AGENTS, CLAUDE, START-HERE, ONBOARDING, knowledge/README, the workshop page and the example README are each a Claude Code half of a pair, the proven-route statement or a path/command fact.

**Not fixed, worth a bead.** Widen the works-in-Codex rule (runs/ran/proven/tested in Codex). Millstone's three follow-ups stand. docs/TRIAL.md's one make command still has no Mac note (off limits).

**Lessons for the graph.**
- A guide rule that forbids "works in Codex" by regex catches only that verb; "runs in Codex" and "proven in Codex" pass, so the rule is a floor, not a guarantee.
Findings: NEEDS_MANUAL

**Gates on the final tree** (head after my commit): `make verify` 1342 passed; runner-like (tests/runner_path.py header: no bd, claude, codex, gmake, empty HOME, gh logged out) 1317 passed, 25 skipped, as on main. Built starter from the PR head: 266 files, its own `make verify` 1104 passed; leak check, tests/test_personal_details.py and tests/test_canon_names.py green within those gates.

crew commits: see the sluice report (one commit).

## Tailrace (2026-12-08)

**Outcome: NOT MERGED by tailrace, by the master session's instruction (it merges). Head 8b8561034fdb1c3cc1c450e334477e8d03d7a493 is ready: main is in the head, verify green.**

- Step 0b: `git diff --name-only <merge-base> origin/main` excluding `.beads/issues.jsonl` printed nothing, so main is in the head and no merge commit was needed.
- Check-runs on the head: `verify` completed / success (the only check run).
- Squash trailer block (from the branch commits):
  - `Mill-Agent: millstone`
  - `Mill-Agent: sluice`
  - `Mill-Bead: water-mill-eak`
- crew commits: attempted 0 / accepted 0 / refused 0.
- auto-mill: not read by tailrace in this run (no merge, so nothing released).
- Bead not closed, no findings recorded, by instruction.

### Lessons for the graph
None new from landing; nothing failed.

**Findings:** NEEDS_MANUAL -- tailrace did not record or push findings in this run by instruction; the master session files them.

## Landed (2026-12-08)

**LANDED** PR #186 squash-merged by the master session as 1050542da4c528719cf3ba9a6d019c61c0502abc (verified head 8b8561034fdb1c3cc1c450e334477e8d03d7a493, check run `verify` success on that head, first push of each agent green). Tailrace confirmed main was in the head and CI green; it did not merge, by instruction. The master gated that head merged with main (`make verify`, 1342 passed) and kept the "One agent only:" escape as sluice left it. Crew commits (first trial of crew agents committing their own work): millstone attempted 1 / accepted 1 / refused 0; sluice 1 / 1 / 0; bolter and tailrace none; every commit carries Mill-Agent, Mill-Bead and exactly one Co-Authored-By, then the harness's session line. Bead closed by bead line on `claude/eak-close-beads`. Follow-ups filed, labelled `starter`: water-mill-zax (Mac note in the crew definitions and the eleven skills), water-mill-sst (docs/CODEX.md row T4 now that AGENTS.md carries CLAUDE.md), water-mill-e53 (widen the no-works-in-Codex rule), water-mill-4yh (docs/TRIAL.md Mac note, owner's call). Not run: anything in Codex, a GitHub remote, a real Mac.
