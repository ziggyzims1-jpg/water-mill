# Handoff — water-mill-c8jj

## Millstone (2026-12-24)

**Where things stand.** Branch `claude/mill-followups-a`, head e20f475, pull request 329 (https://github.com/ziggyzims1-jpg/water-mill/pull/329). Pushed once. The gate ran in parts, not as one `make verify` (CI runs that one): `make guard lint` and every test in four shards, 2436 collected, 2436 passed, 663 s. Runner-like shape on `tests/test_registry.py` and `tests/test_exit_codes.py` only: 155 passed. Not blocked. CI had only just started when this was written. `main` moved by one findings commit (af1b598), not merged in.

crew commits: attempted 1 / accepted 1 / refused 0.

**What was tried and did not work.** The first gate run stopped at collection with no `.venv` in the worktree (`guard: .venv/bin/python does not exist`); `make install` in the worktree, then green. No approach to the code was abandoned. Loading after the command's own `read_text` was rejected: a file that is not UTF-8 then ends in a traceback.

**Lessons for the graph.**
- `watermill add` appends to `projects.yaml` as text, so a registry that loads but is not the block list it expects is left unloadable with exit 0.

**Findings:** f-20261224-81f7cb21 (in the session's findings pull request)

**Seams.** `cli.main` `add` (exit code, stdout, stderr, registry bytes) in `tests/test_registry.py`; `tests/test_exit_codes.py`, one new row and a `registry` field on `Case` to plant the broken file. Failing check for the bug: the new tests on 332211c in a second worktree, 13 failed, 142 passed (`assert 0 == 2` without sync, `assert 1 == 2` with it). The hypothesis that proved true: `cmd_add` never loads the file it appends to.

**Look here first.** The four new lines in `cmd_add`, `watermill/cli.py`. The condition is on the bytes stripped: the whitespace case (with a tab) is what fails if the strip goes. The three first-entry tests pass on the base by design.

**Open questions for the human.** None.

**Follow-ups worth a bead.**
- `add` leaves a loadable but unexpected registry unloadable with exit 0: comments only, `version: 1` with no `projects` key, `projects: {}`, `projects: [ ]`, a lone `---`, a byte order mark alone. Reproduced on the fixed code. One fix for all of them: write only when the appended text loads and holds the new entry. Left out because the bead covers a file that cannot be loaded.

## Bolter (2026-12-24)

Reviewed pull request 329 at e20f475, the bead's three files (`watermill/cli.py`, `tests/test_registry.py`, `tests/test_exit_codes.py`). Report-only: nothing pushed or edited.

**Sources.** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0001 to 0018, by title; none governs `add`), `CLAUDE.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`.

**Blocking: none.** Exit 2 for a refusal looks like a departure from "a refusal exits 3" (`CODING_STANDARDS.md`), but it is the documented code for an unusable registry: `RegistryError.exit_code` in `watermill/errors.py`, the `CONFIG` reason in `tests/test_exit_codes.py`, and the bead asks for it. The new refusal path has its own row there, as `CLAUDE.md` requires.

**Advisory**
- Possible Duplicated Code, `watermill/cli.py:267-270`: "does the registry have anything in it" is asked twice in five lines, once on bytes (`path.read_bytes().strip()`) and once on text (`existing.strip()`). No change advised here: the load must come before the text read (a file that is not UTF-8), and decoding the bytes instead would drop `read_text`'s newline translation, so a CRLF registry would stop matching `projects: []\n`. The follow-up millstone names rewrites this append and is the place to join them. Not an auto-mill candidate.

**Checked.** The two changed test files at e20f475: 155 passed; `ruff check` on the three files: clean. **Not verified:** the full gate, the runner-like shape, the red on the base, the seven mutations, CI.

**What failed.** Nothing; no call was refused.

**Findings:** none -- no blocking finding, and f-20261224-81f7cb21 already holds the lesson.

**Run record:** in `/home/user/.mill-stage/water-mill/c8jj/agent-runs/`, the file whose name starts `bolter-water-mill-c8jj-`; sluice commits it.

## Sluice (2026-12-24)

**Verdict: approve.** Head e20f475, nothing pushed. An unloadable `projects.yaml` ends `add` with exit 2, the message on stderr and the file unchanged; an absent or empty one takes its first entry; every registry I tried that loads gives the same bytes, output and exit code as the base.

**Scope.** `watermill/cli.py` and the two test files, plus the keke note and run records (directed). No fenced path, no findings file.

**Red before green.** Reproduced: the two test files on 332211c in a second worktree, 13 failed, 142 passed, the assertions the pull request shows.

**Bolter's findings.** No blocking one. The advisory (the same question asked on bytes, then on text) is left: its reason holds, and the follow-up rewrites that code.

**Verified**
- Gate on e20f475, run in shards, not as one `make verify`: guard and lint, then 2436 collected, 2436 passed, 779 s, exit 0. CI's `verify` on the same head: success (10 min 55 s).
- Runner-like shape on the two changed test files only: 155 passed, 2 s.
- 55 `add --no-sync` runs on base and head (45 registry files, 10 odd names or paths). They differ only on registries that cannot be loaded.
- Seven mutations, all red: no load (13), no strip (1), load always (2), load after "already registered" (4), load after the write (13), load only with sync (7), load only without sync (6).

**What failed.** Nothing. No call was refused.

**Not fixed**
- The follow-up's claim is right: all six shapes load, exit 0 and end unloadable. It is not the whole list. Registries that already have entries break too: entries not indented by two spaces, `version` after `projects`, a flow list, `...` at the end, `projects: []` inside a comment, and the same project registered as `name: "p"`, `name: p # x` or `name: p` on a last line with no newline (a duplicate). So do a project name or path YAML reads otherwise (`a: b`, `#x`, `null`, empty). In two shapes the file is untouched and `add` still says registered, exit 0: `projects: []` with no final newline, or with a comment after it. A path holding ` #` loads but is cut at the `#`. So the check must compare the loaded projects with the old ones plus the new entry's exact name, path and contract, not only that the text loads.
- A file nested thousands deep ends in a RecursionError traceback, as `Registry.load` does for every command; it is unchanged. Not worth a bead.
- A file holding only a non-breaking space was treated as empty before and is refused now; it cannot be loaded, so that is right.

**Findings:** none -- no fix pushed, no mutation stayed green, and f-20261224-81f7cb21 is true as written.

**Auto-mill beads.** None.

**For the lander.** main moved only by findings commits.

crew commits: attempted 0 / accepted 0 / refused 0

## Tailrace (2026-12-24)

**LANDED** — MERGED. Pull request 329 is squash merged as 0577a68b8488a229db5d43a1a9f23ca9849249b5, from head e20f4752b95ebfb7757fa3b4ae1c6b411020ba4f. The master session merged it and says it did so with the owner's leave; an earlier tailrace run did final checks only. This run confirmed the merge by a read (REST pull request, and the commit is on origin/main) and merged no pull request. The head's `verify` check run reads success.

**Bead** — `bd close` said: `✓ Closed water-mill-c8jj — Refuse watermill add when projects.yaml cannot be loaded: Merged in PR #329`. Before it, `bd import` of main's file said `Imported 223 issues ... (1 stale skipped; use --allow-stale to restore older rows)`; no auto-export warning. Only the c8jj line changes in `.beads/issues.jsonl`.

**Conflicts** — none; origin/main merged into the session branch cleanly, bringing findings commits.

**Follow-up** — the orchestrator filed water-mill-8kw3 (P3, starter, not auto-mill): `add` writes the registry only if the result loads and holds the new entry; it lists the shapes sluice reproduced. Not run in this session.

**Auto-mill** — none filed for this bead.

**Findings:** f-20261224-81f7cb21 (committed on claude/mill-followups-a-findings, not pushed until the session's end). Landing taught nothing new.

**review --lag** — with `--root` on the worktree holding this note it lists water-mill-c8jj (among other recent beads), exit 0: the finding is not on main, so `--lag` keeps listing the bead until the session's findings pull request is merged.

**By hand** — the orchestrator opens the session's findings pull request and the session docs pull request.

crew commits: attempted 1 / accepted 1 / refused 0 when this was written (the merge of main); the bead-close and docs commits follow it.
