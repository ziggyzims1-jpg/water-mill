# Handoff — water-mill-2cl

## Millstone (2026-12-10)

**Where things stand.** Branch `claude/2cl-take-a-release` (the session branch is the PR head), one PR, PR #226, head 7ed9f74. Cloud mode. NOTE: I edited and committed in `/home/user/water-mill` itself (the checkout already on the session branch) and not in a separate worktree; nothing else was running in it. `make verify` green (1579 passed, 918 s in this container, which is about twice as slow as the 2026-12-09 measurements); runner-like gate 1579 passed, 0 skipped (961 s). Not blocked.

**Design.** A copy owns `projects.yaml`, `projects/`, `knowledge/agent-runs/`, `.beads/`, `runs/`, `.venv/`, and `knowledge/findings.jsonl` (append only). A release owns everything else it ships, except a file the person edited. `scripts/take_release.py` (standard library, Python 3.8 syntax, dry run by default) is run FROM the new release folder and told the copy. The base for the three-way comparison is not a git tree but a checksum list: the build now writes `releases/<commit>.sha256` (sha256sum format, every shipped file except STARTER.md, the findings and `releases/`), the copy's `STARTER.md` names the release it is on, and the copy holds its own list. For a copy sent before lists existed (the first testers, release built from cb5319c), the new release carries that list from `starter/files/releases/` (generated once from a throwaway worktree of cb5319c with the current `select`/`release_list`: 282 files; NOT the files the testers received, so a tester whose copy came from a modified tree would see conflicts). So no shared history is needed: template, mirror duplicate and plain download are one procedure. The new release is obtained as a clone of the starter repository or an unpacked download; the script is that release's own, so copies from before the script existed can use it.

**What was tried and did not work.**
- A test file `tests/test_take_release.py` next to `tests/instance/test_take_release.py`: pytest "import file mismatch" collection error (same basename). Renamed the shipped one `tests/test_take_release_rules.py`.
- Guard `git()` raising for a non-repository: my first test only checked exit 3 and the word `git`; it stayed green with the guard deleted because the later "top folder" guard refuses the same input. Now asserts the guard's own message.
- README text first said "`.beads/`" and "`knowledge/findings.jsonl`": the README word ban (bead, finding) is applied to code spans too. Reworded ("your task list's folder", "your own lessons, in `knowledge/`").
- The starter's leak check (rule 2a) reported the new `releases/<commit>.sha256` as "not selected by the manifest": added `starter.generated(root)` and used it in `leakcheck.check_built` and the two test fixtures.
- Considered a reconstructible old tree (git history of the starter repository): rejected, because the template copy has no shared ancestor and a recipient may only hold a download.

**Mutation checks (each guard deleted, its test red):** dirty tree, git failure, top-folder, same-folder, tampered release, missing list, unsafe path in a list, unknown base, no record, older release, leftover `.release-new`, folder in the way, owned paths, append-only-new findings, newline joiner, conflict keeps yours, and the `&&` between download and script in the README (both the instance test and `test_starter_guide.py` go red).

**Lessons for the graph.** Recorded in `$FW`: f-20261210-fd16f4de, f-20261210-ad8387ea, f-20261210-15aaf858, f-20261210-8034ba5f.

**Findings:** f-20261210-fd16f4de f-20261210-ad8387ea f-20261210-15aaf858 f-20261210-8034ba5f (in the session's findings pull request)

**Seams.** The script as a command, run as the docs print it (`python3 <release>/scripts/take_release.py [--apply] <copy>`), against three kinds of copy, asserting exit code, output and disk/git state against snapshots (`tests/instance/test_take_release.py`); the README and START-HERE as text, the same release block in both, chained with `&&` (`tests/test_starter_guide.py`); the pure rules `decide`, `owned`, `read_list`, `inherited_findings` (`tests/test_take_release_rules.py`, ships); the build's list (`tests/instance/test_starter.py`).

**Look here first.** `scripts/take_release.py`, `plan()` and `inherited_findings()`; then `tests/instance/test_take_release.py::make_copy` for how the three kinds are made. The one test that runs the copy's real `make verify` is the slow one (about 230 s here).

**Open questions for the human.**
- Keep the real `make verify` of a copy in the gate (it is about a quarter of the gate's time here)? It is the only proof that the taken tree passes; the alternative is a marker and a manual run.
- `.release-new` files, plain-text conflict handling with no merge: the script does not merge text (it has no base text, only a checksum). Is "yours stays, the release's beside it" the right default?
- Findings: built as the master directed (append only the ids the copy lacks; name the dropped); it is the master's call, not the owner's ruling. `APPEND_INHERITED_FINDINGS = False` makes it print-only.
- The first testers' list is rebuilt from cb5319c, not read from what they were sent: ask whether their copies were built from an unmodified tree.

**Follow-ups worth a bead.** (a) Windows / `core.autocrlf` copies: checksums are of bytes, every file would read as edited; unproven and unsupported. (b) The release process (master) should run the script once against a real copy of the previous release before sending. (c) A `--base-from <dir>` option would let a copy whose list nobody holds give the old release's folder instead.

crew commits: attempted 1 / accepted 1 / refused 0 (plus the merge of main and the later commits listed in the PR).

## Bolter (2026-12-10)

PR #226, bead water-mill-2cl, reviewed at 7ed9f74 in a detached worktree (removed after). Cloud mode: this section is staged here for sluice to append; I committed nothing.

**Sources used:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/0001`-`0018`, `CLAUDE.md` (root), `starter/files/CLAUDE.md` (the starter's own rules), `canon/common/.claude/hooks/block-dangerous-git.py`. **Missing:** `CONTRIBUTING.md` (not a finding). Recall ran (`watermill recall`, cell water-mill); nothing specific to taking a release came back.

**Blocking: none.** Exit codes are as the rule says (3 for a refusal before any write, 1 for a failed write). No `lstrip("./")`. Nothing is passed to a shell. No bead id or finding id in `scripts/take_release.py`, `tests/test_take_release_rules.py`, `starter/files/README.md` or `starter/files/docs/START-HERE.md`. The root `CLAUDE.md` names water-mill-2cl, but the overlay `starter/files/CLAUDE.md` replaces that file in the starter, so the id does not ship. The undo advice is a person-facing printout, and no documented rule covers it as written. It is advisory A1.

**Advisory (judgement calls):**
- A1 (most important). The script prints undo commands the starter's own rules forbid an agent to run. These are `git reset --hard HEAD` then `git clean -fd`, at `scripts/take_release.py:354-355` and in the OSError message at `:375-377`. The README and START-HERE point readers to that printout. `starter/files/CLAUDE.md:41-42` ("Never run `git stash`, `git reset --hard`, `git clean -f` ...") forbids both commands, and `block-dangerous-git.py:91-94` refuses them. An agent that runs the script for a person is told to do something it will be refused. Fix: print an undo the hook allows, built from the plan the script already holds. That is `git restore --source=HEAD -- <each updated/removed path>` plus `rm -- <each added path and each .release-new>` (and the `releases/` lists and `STARTER.md` it wrote). The tests should pin that the output names none of the "Always" forms. Not an auto-mill candidate: it changes what a person is told, so it is sluice's call on spec.
- A2. Duplicated Code: the owned-path list is in three places, and they already differ. `OWNED_FILES`/`OWNED_FOLDERS` (`take_release.py:57-59`) include `.venv/`. The printed line at `:334` ("Never touched: projects.yaml, projects/, knowledge/agent-runs/, .beads/, runs/.") leaves `.venv/` out. Both READMEs list `.venv/`. Fix: build the printed line from `OWNED_FOLDERS`/`OWNED_FILES`, leaving out `.git/`, `releases/` and `STARTER.md`, which the script does write. `[auto-mill candidate]`
- A3. Duplicated Code: `tests/instance/test_starter.py:81-84` works out the build's own list path again with its own `git rev-parse HEAD` subprocess. The PR adds `starter.generated(REPO_ROOT)` as "the one list of what the build writes", so the test should use `if rel in starter.generated(REPO_ROOT)` (computed once, outside the loop). `[auto-mill candidate]`
- A4. Mysterious Name / Primitive Obsession: the per-file outcome is the strings `same`/`take`/`keep`/`conflict` (`decide`), which `plan` then turns into seven action strings (`add`, `conflict-deleted`, ...). `report` matches on these with `startswith("conflict")` and a dict keyed by the same strings (`:295`, `:310-317`). A small `Enum`, or one module-level table that both `apply` and `report` read, would stop a typo from silently dropping a case. Not a candidate (design choice).
- A5. Small point: `report` numbers its next steps 1, 2?, 3, 4?, 5, so a run with no conflict and no `canon/` change prints "1, 3, 5" (`:343-355`). Number them when they are printed. `[auto-mill candidate]`
- The real `make verify` of a copy inside the gate (`tests/instance/test_take_release.py:344`) is already being taken out by sluice, as the master directed.
- The missing-list refusal (`:177-180`) is being replaced with a two-way fallback. For the new design: with no base, a file that differs from the release must never be `take`. Treat it as a conflict (`.release-new` beside it) or as keep, never as an overwrite. Pin this in `test_take_release_rules.py` as a `decide`-like rule with written-out expected values. The new released-commits check should read `starter.generated`/`release_list_path`, not run a second `rev-parse`.

**Findings:** none. No blocking finding, so none is a repeatable trap to record. A1 is close to one, but sluice judges whether it is a spec defect.

crew commits: attempted 0 / accepted 0 / refused 0 (report-only). No tool refusals.

Run record: `/home/user/.mill-stage/water-mill/2cl/agent-runs/bolter-water-mill-2cl-add4c8fb2ecc.jsonl` (one line, key `session:fd8d47c2-f0ba-59ee-8668-d15b2c1a678d:agent-add4c8fb2ecca465c`, role bolter, bead water-mill-2cl, pr 226).

## Sluice (2026-12-10)

**Verdict: approve_after_fixes.** PR #226, reviewed from 7ed9f74; one push, head now fd0e753 (7ed9f74..fd0e753, with two merges of main). CI `verify` and `sync` both success on fd0e753. Cloud mode; this section, the bolter's and the run records are staged here for tailrace.

**Scope.** Matches the bead (a procedure for taking a later release, the three kinds of copy, what a copy keeps). No fenced or off-limits file touched. Red before green: the PR body's evidence is believable (new script, so collection errors and failures on main).

**Bolter's findings.** No blocking ones. A1 fixed (the printed undo was `git reset --hard HEAD` then `git clean -fd`, which the starter's own CLAUDE.md and guardrail refuse; now built from the plan: `git restore --source=HEAD -- <changed>` && `rm -f -- <made>`, in `undo_paths`/`undo_commands`, also in the write-failure message; test runs the printed undo with bash, checks the copy is back byte for byte, and asks the real guardrail's `violation`). A2 fixed (`never_touched()` from the constants). A3 fixed (`starter.generated(REPO_ROOT)` once). A5 fixed (steps numbered as printed). A4 not done: judgement, the action strings are now read in one place per use and every case has a written-out test; an Enum is a refactor beyond this bead.

**The master's rulings, done.** (1) The copy's full `make verify` left the gate; `test_a_copy_that_took_a_release_is_sound` checks the copy file by file against an independently written promise and runs the copy's guard, lint, `watermill validate` and `SOUND_TESTS` (test_take_release_rules.py, test_starter_guide.py, test_skills.py: the script's rules against the script the copy now holds, the guides against the files they name, canon's skills against each other). About 3 s; the module fell from about 130 s to about 20 s here. (2) No list: two-way fallback (`base_list`, `decide_without_base`), names the list and `./bin/watermill starter release-list <commit>`. `starter/released-commits.txt` (cb5319c), `watermill starter release-list <commit>` (`write_release_list`, a scratch worktree of the commit; reproduces the committed cb5319c list byte for byte), build refusal `missing_release_lists`. `docs/RELEASING.md` (not shipped; STATUS points at it), its two blocks run as written by `tests/instance/test_releasing_doc.py` with a make stand-in. README and START-HERE say to run the LATER release's script, and "from <yours> to <the later one>" (pinned in test_starter_guide.py).

**Verified independently.** Final tree fd0e753: `make verify` 1613 passed (575 s); runner-like 1613 passed, 0 skipped (544 s). Before (7ed9f74, same container, alone): 1571 passed, 8 failed, 652 s (the failures are the flake below). Gate times in this container swung by half from run to run (the starter's own gate 3m39s then 6m12s an hour later), so the gate before/after numbers say little; the module numbers above are the clean measure. RELEASING step 1 run for real twice; last on ed4427b: release 289 files, its gate 1294 passed; a copy of the real cb5319c release, built by cb5319c's own code, took it (3 added, 10 replaced, no conflict) and its full gate passed, 1294. Mutation checks, each red with its guard removed: the two-way rule, RECORD in the undo, the never-touched line, the numbering, a half-applied release (canon/ updates skipped), the build refusal, and the release block's clean-tree check, `set -euo pipefail` and conflict grep.

**What failed on the way.** (a) The mirror fixture was flaky at the PR's own head: copytree keeps file times and the inode is reused, so release B's STARTER.md matched A's index entry and `git add -A` kept A's; 8 tests failed about one run in three (seen in my before gate). Fixed (`git rm -r --cached .` before `add -A`); 10 of 10 green after. My first guess, the container's global `core.checkStat=minimal`, was wrong, and finding f-20261210-f2f93266 says that: the orchestrator should not ship it, or should have it superseded by f-20261210-cf1a6841. (b) My first hook test loaded the guardrail with importlib and wrote `__pycache__` into canon/, which broke 23 sync tests; now it compiles the text. (c) Two pytest runs at once deleted each other's base folders; run them with separate TMPDIR.

**Not fixed / unproven.** The release maker has not followed RELEASING.md. 2f2af29 (2026-12-08) is not in released-commits (bead water-mill-781 asks). `git restore` decides by stat: a file rewritten in place in the same second, same size, can be skipped (only seen in the test fixture, not in the script's use). CRLF copies, the real starter repository and Codex: untouched.

**Findings:** f-20261210-081d91cb, f-20261210-f2f93266 (wrong cause, see above), f-20261210-de74539b, f-20261210-4285090e, f-20261210-cf1a6841.

**Beads filed:** water-mill-781 (label starter, no parent), on branch claude/781-beads (266b8fe), one line via scripts/beads_merge.py. No auto-mill beads.

**For the lander.** The PR body was updated (REST) to the new behaviour. docs/STATUS.md had one conflict with main (the Bead close row), resolved by keeping both rows.

crew commits: attempted 9 / accepted 9 / refused 0 (8 on the PR branch: 36aae3e, 81bee67, eac5a25, 86cb8d9, ed4427b merge, aa83ce7, 6daba8d, fd0e753 merge; 1 on claude/781-beads: 266b8fe). No tool refusals.

Run records: `agent-runs/sluice-water-mill-2cl-a7d4020ac777.jsonl` (mine) and the bolter's, both in this stage folder.

## Orchestrator: landed (2026-12-10)

**LANDED** Outcome: MERGED by the owner by hand. PR #226 squash-merged as 33c8e3d (from head fd0e753, merged 2026-12-10T20:11:11Z). Tailrace did not run: the permission system refused to start it (the Agent tool, subagent tailrace, "tailrace: land PR 226") with "Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Destructive or Unwanted Actions]." The refusal was not retried; the master put it to the owner, who merged on GitHub. So no tailrace verification ran: CI `verify` and `sync` were green on fd0e753, main had moved since that head was cut (findings and starter-list changes, #229 to #231), and the master is running the gate on main.

**Beads.** Closed by the orchestrator: main's bead file imported, `bd close water-mill-2cl --reason "Merged in PR #226"`, the closed line merged into main's file with `scripts/beads_merge.py` (changed ids: water-mill-2cl; numstat 1 1; all 173 lines parse) as 572e700 on `claude/2cl-close-beads`, for beads-sync. Follow-up filed by sluice: water-mill-781 (label starter, on `claude/781-beads`). No auto-mill beads.

**Findings:** 8 lines in findings PR #232 (branch `claude/2cl-findings`), left open for the owner: f-20261210-fd16f4de, f-20261210-ad8387ea, f-20261210-15aaf858, f-20261210-8034ba5f (millstone); f-20261210-081d91cb, f-20261210-de74539b, f-20261210-4285090e, f-20261210-cf1a6841 (sluice). A ninth, f-20261210-f2f93266, stated a wrong cause and was removed from the branch before the PR (it never reached main), at the master's direction; cf1a6841 is its correction.

**Crew commits:** attempted 12, accepted 12, refused 0 (millstone 3, sluice 9 with the bead on claude/781-beads); the tailrace start was refused before any commit.
