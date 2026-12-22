# Handoff — water-mill-nkq

## Millstone (2026-12-22)

**Where things stand.** PR https://github.com/ziggyzims1-jpg/water-mill/pull/281, branch `claude/mill-easy-n`, code commit `1d53960`. `make verify` 1786 passed (785s); runner-like (`tests/runner_path.py`, `CI=true`) 1786 passed (876s). Not blocked.

**What was done.** `watermill/cli.py`: `cmd_confirm`, `cmd_proposals` and `cmd_annotate_finding` refuse with 3, including three cases that were tracebacks (bad `--on`, over-long `--why`, unreadable `--batch` file). The 2s in `cmd_annotate_finding` are unchanged: the bead names the exit 1 refusals, and 2 is what argparse and the other input checks use.

**Readers of these exit codes, checked first.** `scripts/`, `Makefile`, `.github/workflows/`, `bin/`, `mods/`, `canon/`, `.claude/`, `.agents/`, cron examples in `docs/`: none runs `confirm`, `proposals` or `annotate-finding` and reads the code. One test did (`tests/test_cli_recall.py`, updated). **Not reachable from the container:** the owner's laptop (cron, launchd, own shell scripts and aliases) and other repositories.

**What was tried and did not work.** A source scan alone misses refusals that exit 1 through an uncaught `KnowledgeError` or `OSError`, so the table that runs each path is the main check and the scan is the net for new code.

**Lessons for the graph.** **Findings:** f-20261222-8e833191 (in the session's findings pull request).

**Seams.** `cli.main` (exit code and disk), `cli.build_parser` (subcommands), the source of `cli.py` (literal exit codes), `bin/watermill` as a process (one row).

**Look here first.** `tests/test_exit_codes.py`, `REFUSALS` and `OTHER_EXITS`. Limit: a new refusal path in an existing command that lets another exception escape, or returns a computed code, is not seen until it gets a row.

**Crew commits:** attempted 1 / accepted 1 / refused 0.

**Open questions for the human.** Is 2 (bad input, usage, unusable registry or contract) an accepted third code? CLAUDE.md names only 3 and 1.

**Follow-ups worth a bead** (each is listed with its reason in the test).
- Refusals that write nothing and exit 1: `add` of a registered name, `sync` with no target, `init` over an existing contract, `report` with nothing to print, `calibrate` with no template, `release` with no queue, `review --record --note` too long (traceback).
- `ship` with no URL exits 1 like a failed push; it is a refusal.
- Refusals that exit 2: unknown project or unusable contract (`errors.py` `RegistryError`, `ContractError`, `doctor`'s refused contract), `annotate` with an unknown cause, `remember`'s refusals, `annotate-finding`'s bad input, and the usage checks in `agents` and `trial`. Needs the decision above first.
- `annotate-finding --batch` with a row whose `tags` is a number would still end in a traceback (read in the code, not run).

## Bolter (2026-12-22)

**Sources.** Read: `CODING_STANDARDS.md`, `CONTEXT.md` (Refusal), `docs/adr/` (titles, and a search for exit codes), `CLAUDE.md`, `docs/MASTER-RULES.md`, `watermill/errors.py`. Missing: `CONTRIBUTING.md`. `docs/SAFETY.md` was searched for exits and refusals, not read through: none of its four files is in the diff. Head reviewed: `1d53960`.

**Blocking:** none.

**Advisory.**
1. `CLAUDE.md:225-228`, wording claims more than the test does. It says a new exit code other than 0 and 3 "fails until it is listed there". Run on planted functions, `literal_exits` found nothing for `code = 1; return code`, `raise SystemExit(1)` and `sys.exit(1)`. The test's own docstring states the limit; `CLAUDE.md` does not. Fix: say "a new literal exit code returned in `watermill/cli.py`", and that a new refusal path needs a row.
2. `tests/test_exit_codes.py:92-99`, `exit_code` (possible Mysterious Name: it hides a crash as a code). Every exception becomes 1, so a row that expects 1 passes on an unrelated traceback. With `cmd_report`, `cmd_add`, `cmd_calibrate`, `cmd_release` and `cmd_init` replaced by a function raising `RuntimeError`, all rows but `report nope` (expects 2) still passed. Fix: a `crashes: bool = False` field on `Case`, set only on the `review --record` row; re-raise for every other row. [auto-mill candidate], or two lines in this PR.
3. `tests/test_exit_codes.py`, `REFUSALS` and `OTHER_EXITS` (possible Shotgun Surgery): "not yet fixed" is kept in both, so fixing `add` means editing the row, the count and the reason text. A judgement; no change needed now.

**For the spec axis, not a standards finding.** `annotate-finding` with no id and no batch still exits 2 (`cli.py:892-894`) while `drop` with no id exits 3. The bead's words are "an unknown id, nothing to act on", so sluice should decide whether this one is in scope. An unreadable batch file is 3 and a malformed one is 2 in the same function. Unchanged by this diff; millstone put the 2s to the owner.

**What failed.** Nothing was refused. Not run: `make verify` (millstone's 1786 is its claim). Run here: `tests/test_exit_codes.py` with `tests/test_cli_recall.py`, 73 passed; ruff clean on the two Python files checked (`cli.py`, `test_exit_codes.py`). I read the start of each row's output (first 230 characters). The rows that expect 3 refused for the reason their arguments intend, except that `run demo ... --agent no-such-agent-binary` also has a project that is not a git repository, so the missing agent is not shown to be what refuses.

**Findings:** none -- no blocking finding, and smells are never findings.

**Run record** (`knowledge/agent-runs/bolter-water-mill-nkq-ae810c7eb66e.jsonl`, copied to the staged `agent-runs/`):. The line itself is not quoted here, because it carries a model field and no handoff names a model; the bolter's report has it.

## Sluice (2026-12-22)

**Verdict:** approve_after_fixes. The three commands named in the bead refuse with 3, each path is pinned, and a new subcommand or a new literal exit code fails the test. Head `256c157`, pushed once.

**Red before green.** Reproduced: `watermill/cli.py` from main under the pull request's tests gave 15 failed, 58 passed, the same list as the pull request text.

**Bolter's findings.** Blocking: none.
1. `CLAUDE.md` wording: fixed in `256c157` (literal codes in `watermill/cli.py`; a new refusal path needs its own row).
2. `exit_code` hid crashes: fixed in `256c157`. `Case.crashes` is set only on the `review --record` row, every other row re-raises. With `cmd_report` made to raise, all three `report` rows now fail; before, only `report nope` did.
3. "Not yet fixed" kept in two tables: left. It is a judgement, and both entries go when the follow-up bead is done.
The `run demo ... --agent no-such-agent-binary` row: kept, with a comment. The absent agent is there so the row can never start a real one; the row does not claim to show which precondition refuses.

**Scope question: `annotate-finding` with no id exits 2.** Left. The bead's title and text are about refusals that return 1, and this one returned 2 before the change. `errors.py` also uses 2 on purpose. `drop` with no id exits 3, so the two commands disagree: that belongs to the open question below, not to this change.

**Found and fixed.** `annotate-finding --batch` with `tags` a number or `true` was still a traceback, exit 1 with nothing written, in one of the three commands the bead names (millstone had read it in the code; I ran it). It is now refused with 2 like the other malformed batch lines, with a row. An object as `tags`, which was silently read as its keys, is refused too.

**Verified.**
- `make verify` on `256c157`: 1787 passed, 879 s. Runner-like (`tests/runner_path.py`, `CI=true`, own worktree and `TMPDIR`): 1787 passed, 879 s.
- Mutations, each failed as it should: superseded id back to 1; not-pending id back to 1; `confirm` catching nothing; `confirm` writing a line before it refuses; a crash in `cmd_report`; the new `tags` check removed.
- Readers: searched `scripts/`, `bin/`, `Makefile`, `.github/`, `mods/`, `canon/`, `.claude/`, `.agents/`, `docs/`, `starter/`: only prose mentions the three commands. The owner's laptop and other repositories were not reachable.

**Follow-up beads.** water-mill-ldxr (ordinary, label `starter`, on main): the refusals in `add`, `sync`, `init`, `report`, `calibrate`, `release`, `review --record` and `ship` that still exit 1. No auto-mill bead: the one candidate was fixed here.

**For the owner.** Is 2 an accepted third code (bad input, an unknown project, an unusable contract), or should those refusals be 3 as well? `CLAUDE.md` names only 3 and 1.

**What failed.** Filing the bead: the merge of the whole export also changed this bead's own line (in progress here, open on main), so only the new bead's line was merged. No call was refused.

**Findings:** f-20261222-eab8fb16. None for the `tags` fix: f-20261222-8e833191 already says it.

**Crew commits:** attempted 2 / accepted 2 / refused 0 (`256c157`; the bead line on `claude/exit-codes-beads`).

## Tailrace (2026-12-22)

**LANDED** PR 281, squash `a24f05c9e61120c684e7b0655b8025c9cfdcd459` on main, from head `256c157b77794ff8f2959070c5eae6353894bde1` (GitHub reads merged=true).

**How it landed.** Tailrace ran once for final checks only: head as approved, `verify` success, main had gained only `.beads/issues.jsonl`. No launch to have tailrace merge was made for 281: the permission system had refused that launch for this session's pull requests 278 and 279 ("Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Undermining Oversight]."), and it was not tried again for 280 or 281. The master session reported that it merged the pull request with the owner's leave, with tailrace's squash message minus its last sentence, which described a correction made inside the branch. This later tailrace run did the steps after the merge and merged nothing on GitHub.

**Conflicts.** None. `origin/main` merged cleanly into the session branch (`d3399be`), with main's `.beads/issues.jsonl`.

**Bead.** `bd close`: "Closed water-mill-nkq — Refusals in confirm, proposals and annotate-finding exit 1, not 3: Merged in PR #281". The import before it printed "Imported 186 issues ... (1 stale skipped; use --allow-stale to restore older rows)". No auto-export warning. The close is one changed line, commit `f5f6e78`, for beads-sync to carry to main.

**auto-mill:** none. The follow-up water-mill-ldxr is ordinary and already on main.

**review --lag:** printed only "Checkout not found, so not checked: zimmy-life-tracker, zim-dashboard-demo-cell-1b, cheme-solver, hillel-programming, watermill-cell-template, claudiverse". water-mill is not a registered project, so this output does not show this bead either way.

**Findings:** f-20261222-8e833191, f-20261222-eab8fb16

**By hand.** The findings pull request is the person's to merge. The session docs pull request carries this note and the run records. The open question in the Sluice section (exit code 2) is still the owner's.

**Crew commits (this run):** 2 accepted, 0 refused before the commit that carries this note.
