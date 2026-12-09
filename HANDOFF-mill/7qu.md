# Handoff — water-mill-7qu

## Millstone (2026-12-09)

**Where things stand.** PR 210, branch `claude/7qu-codex-example`, head 29fcf09. `make verify` 1432 passed in 5m44s; runner-like (CI=true, claude/codex/gmake hidden, empty HOME, fresh shadow) 1432 passed in 6m05s. Not blocked. Crew commits: attempted 1 / accepted 1 / refused 0. Run record staged in `$STAGE/agent-runs/`.

**What was tried and did not work.**
- First draft of the doctor-text edit put the word `gate` in starter/files/README.md prose; `tests/test_starter_guide.py` bans mill words in the README, which turned six first-run tests red (they run the starter's own gate). Reworded to "add `--agent codex` to the `watermill doctor` line below".
- My first test-file patch replaced a span that included the keyboard-without-claude test and silently deleted it; caught because the next assertion edit found zero matches. Restored.
- First refusal text read "(claude here; claude unless you pass --agent)" and repeated the Codex hint twice; split into `AGENT_NOTE` (the ask-mode note) and `AGENT_FIX` (the refusal).

**Lessons for the graph.** Findings: f-20261209-657f6d49, f-20261209-23a31aa8 (in the session's findings pull request).

**Seams.** `scripts/init.sh` CLI (exit code, stdout/stderr, nothing changed on refusal); `watermill doctor example --gate [--agent codex]` run on the resulting tree. Stand-in `codex` = empty executable (exit 97 if run); proves only that doctor looked for it. Red before green: 5 of the 6 new/changed tests fail on the base script (listed in the PR).

**Look here first.** `scripts/init.sh`, the block "The practice project: decide now" (AGENT_FOR_DOCTOR / AGENT_NOTE / AGENT_FIX) and the doctor call `wm doctor example --gate --agent "$AGENT"`. `test_only_codex_on_path_with_agent_codex_reaches_a_passing_doctor` also runs the printed doctor command by hand.

**Walk-through (built starter, real bd 1.3.4, empty codex stand-in, runner-like PATH).** Neither + `--example --agent codex`: exit 3, "Put codex on PATH". Only codex + `--example`: exit 3, names `--agent codex --example`, nothing changed. Only codex + `--agent codex --example`: exit 0 in 2m04s, doctor passed, note that doctor only looked for codex and `watermill run` has no Codex adapter. Then START-HERE 3.6's bare `doctor example --gate`: exit 3 `missing: claude` (the prose now says add `--agent codex`; the code block itself is unchanged); with `--agent codex`: exit 0, 12 checks ok/skip. 3.4: example `make verify` OK, `bd ready` 3 beads. Neither + `doctor --agent codex`: `missing: codex`.

**Open questions for the human.** None decided for the owner. The START-HERE 3.6 code block still shows the command without `--agent`; the prose after it gives the Codex form. A Codex-only reader copying the block gets the refusal once.

**Follow-ups worth a bead.** Any agent name other than claude/codex now passes through to doctor as well (same mechanism, untested beyond `claude`/`codex`).

## Bolter (2026-12-09)

PR 210, head 29fcf09, diff against merge-base b26b091 (7 files). Report-only; nothing pushed or committed.

**Sources.** Used: `CODING_STANDARDS.md`, `docs/adr/` (0001-0018), `CONTEXT.md`, root `CLAUDE.md` conventions, and the session rules (no bead/finding ids in scripts/, shipped docs or docs/CODEX.md; no claim that anything works in Codex beyond a stand-in). Missing: `CONTRIBUTING.md` (not a finding).

**Blocking: none.** Checked specifically: no bead or finding id added to `scripts/init.sh`, `starter/files/README.md`, `starter/files/docs/START-HERE.md` or `docs/CODEX.md` (STATUS.md's `water-mill-5xv`/`gwx`/`8p2` are pre-existing and STATUS is not shipped as is); no sentence says `watermill run` runs Codex or that anything works in Codex. The new init.sh note "The unattended engine (watermill run) has no adapter for $AGENT (docs/CODEX.md section 5)" matches CODEX.md section 5, which names "an agent adapter" as what is missing, and `run --help`. Refusal keeps exit 3 with nothing changed (tests snapshot the tree). No new quoted counts. No CONTEXT.md term touched. Bash 3.2: the changes use only `[ ]`, `case`, `${1#...}`, `command -v` and plain assignments; nothing 4.x.

**The START-HERE 3.6 open point: advisory, not blocking.** No document makes it a rule, the refusal changes nothing, exits 3 and prints `missing: claude`, and the paragraph directly below the block gives the Codex form. Fix if wanted: put both commands in the 3.6 block, the second under a `# with only Codex installed:` comment line.

**Advisory.**
1. Duplicated Code (judgement), `scripts/init.sh` ~l.284 and ~l.304: `[ "$AGENT_GIVEN" = no ] && command -v codex` is tested twice, and `command -v "$AGENT"` twice (l.279 and the `have_agent` line). Fix: compute `codex_hint=yes|no` and `have_agent` once, before the tooling block, and use them in both places. `[auto-mill candidate]` (one file, no fence/security/schema/CI).
2. Nit, `scripts/init.sh` usage heredoc l.90: one line is 110 columns, "(that check never runs it). For codex it also PRINTS ...", where the rest of `--help` wraps at about 78. Fix: rewrap that paragraph. Small enough for sluice inline.
3. Judgement, `--help` says "`--agent NAME` ... claude (the default) or codex", but any name now reaches doctor (millstone's own open point). Fix: either say "or any command" or refuse names other than claude/codex. Not auto-mill: it is a behaviour choice.
4. Test gap (judgement), `tests/instance/test_init_script.py::test_with_neither_agent_on_path_the_refusal_does_not_point_at_codex` does not assert nothing changed; the parametrized refusal test covers the same path with `--agent`, so low value.

**Findings:** none -- no blocking finding, so nothing repeatable to record.

Run record: `$STAGE/agent-runs/bolter-water-mill-7qu-afd124bae8f7.jsonl` (copy in the scratchpad as `bolter-7qu-record.jsonl`), line quoted in the report. `watermill recall` and `agents whoami` ran.

## Sluice (2026-12-09)

**Verdict: approve_after_fixes.** The bead's Done-when holds: a Codex-only machine's `--example` path is supported (owner's note picks support over refusal), labelled as proved only with a stand-in `codex`, and tests cover it. Crew commits: attempted 3 / accepted 3 / refused 0 (the merge, the fix, this handoff).

**Merge of main.** 90b4087 merges origin/main (fd6919c) into 29fcf09. One conflict, docs/STATUS.md, two adjacent table rows: main's Practice project row and this branch's First-run command row, both kept. docs/CODEX.md merged clean (main's T15 text and this branch's checklist step 3 are apart).

**Red before green.** Reproduced: base init.sh (b26b091) with the new tests, 5 failed and 2 passed of the 7 selected (the two passing are the neither-agent and keyboard-without-claude cases, which hold on the base too).

**Bolter's findings.** Blocking: none. Advisory 2 (110-column help line) and 3 (help said claude or codex while any name reaches doctor): fixed in 3d7e8ce, `--agent NAME` now says "claude (the default), codex, or any other command name", rewrapped. Advisory 1 (duplicated `command -v` checks): fixed in 3d7e8ce, `have_agent` and `codex_hint` computed once before the tooling report. Advisory 4 (neither-agent test does not assert nothing changed): not fixed, the parametrized refusal test covers that path. The START-HERE 3.6 open point: fixed in 3d7e8ce, both commands in the block, the Codex one under a comment line; the same for the README's step list and the own-project registration block (`doctor --gate my-project --agent codex`), which had the same problem.

**Verified independently.** Built starter from the tree (282 files), runner-like PATH (claude, codex, gmake hidden, real bd), empty home, CI=true: neither + `--example`: exit 3, nothing changed, names Claude Code or `--agent codex --example`; neither + `--agent codex --example`: exit 3 "Put codex on PATH"; stand-in codex only + `--example`: exit 3 naming `--agent codex --example`; stand-in codex only + `--agent codex --example`: exit 0 in 128s, starter gate 1183 passed, doctor passed, the note that doctor only looked for codex; then the guide's Codex lines `doctor example --gate --agent codex` and `doctor --gate example --agent codex`: exit 0; the plain line: exit 3 `missing: claude`. The stand-in exits 97 if run; nothing ran it. Nothing here was run in Codex.

**Mutation tests** (patch-file restore): dropping `--agent "$AGENT"` from the doctor call failed the only-codex passing test; never setting `codex_hint` failed both codex-no-flag tests; guessing `AGENT=codex` when only codex is there failed both too; removing the "doctor only looked" note failed the passing test. No gap found.

**Gates on the final tree** (3d7e8ce plus the handoff and run records): `make verify` 1438 passed in 5m50s; runner-like 1438 passed in 5m53s.

**Not fixed, follow-ups worth a bead.** `make doctor` (in the starter's CLAUDE.md and AGENTS.md quick reference, Makefile target `doctor`) runs `watermill doctor` with no `--agent`, so on a Codex-only machine it refuses on `tooling`; fix: an `AGENT ?= claude` variable passed as `--agent $(AGENT)`, and the Codex form in AGENTS.md. Ordinary bead (instruction files), not auto-mill.

**Findings:** f-20261209-cb62d2fd (both forms of an agent-dependent command go in the code block itself).

**For tailrace.** The STATUS.md First-run row is long and was the conflict point; another merge of main may conflict there again.

## Tailrace (2026-12-09)

**LANDED.** MERGED as 4e90c7a3c035f306c0c77f9bf790d48b8fdb055f (squash of PR #210, head e1e1167, verify and sync green: 1438 passed). Step 0b: main had gained only bead updates since the head was cut, so no merge before the squash; GitHub reported the PR mergeable (state "blocked" only, merged without conflict). Branch not deleted.

`bd close`: "Closed water-mill-7qu: Practice project check for a Codex user ... : Merged in PR #210". The container's bead db was stale (first export differed on many lines); re-imported from main's file, closed again, then compared per line with `jq -cS`: only this bead's line changed, plus a derived `dependent_count` 0 to 1 on water-mill-r3j.12 (noise). Committed alone as 7aa0cf6 after merging main into the branch (7104e2a, `.beads/issues.jsonl` taken from main).

auto-mill: none (`bd list -l auto-mill` empty). Follow-up sluice named, not auto-run: `make doctor` runs `watermill doctor` without `--agent` (an `AGENT ?= claude` Makefile variable).

Crew commits (tailrace): attempted 2 / accepted 2 / refused 0 (the merge commit 7104e2a carries no crew trailers).

**Findings:** f-20261209-657f6d49, f-20261209-23a31aa8, f-20261209-cb62d2fd (earlier crew) plus one tailrace lesson on stale bead db and per-line jq comparison, all in `$FW`, not yet merged; `review --lag` listed nothing for this bead.

Orchestrator: open the docs PR for this handoff and the run records; the findings PR is the owner's to merge.
