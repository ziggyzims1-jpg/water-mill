# Status

**As of 2026-12-25.** The single place that says where the factory actually is.

The business plan (kept privately, outside this repo) says what is being built
and why. This file says what exists. When they disagree, this file is right and
the plan is stale — **tell the owner in the same change that moves the line
here**, or the two drift again and the plan
becomes a document nobody trusts.

---

The top section, the roadmap table and the first rows of "What is green" (down to
"The context graph") were refreshed on this date from what this repository shows.
Their numbers were measured on `main` commit `abcb895` unless the line says when
an older record was made. Three of those first rows were not re-checked: "Shipping
to Loki", "Publishing to Zimmy" and "First-run command". Nor was the rest of the
page: where a sentence there disagrees with the refreshed parts, check its date.

---

## In one paragraph

The **substrate for verification** is built: a merge gate and **Water Mill**, a
repo-agnostic orchestrator that claims a task, hands it to an agent and checks
for itself what reached the repository. This page records **two supervised
calibration tasks against a real agent, both kept** (runs `20260826-231244` and
`20260827-060430`, on 26 and 27 August 2026). No tracked file records a judgement on
either: `docs/calibration/zimmy-life-tracker.md` has eight empty rows
(`abcb895`). **No unattended night is recorded here.** `runs/` is not tracked, so
what it holds is not known from this repository.

Much recorded work since then has gone through a second route, **the crew**: four
agents (millstone, bolter, sluice, tailrace) that take one bead, a task in a
project's queue, to a landed change, in that order. On `abcb895`, 139 handoff
notes in `HANDOFF-mill/` are marked LANDED. What a session learns goes into the
**context graph** (counted in its row below): a session that recorded a finding
ends with one findings pull request, which only a person merges. A master
session, the one that starts crew sessions, has a runbook (`docs/MASTER.md`,
`docs/MASTER-RULES.md`).

A **starter** copy of the factory is built for other people;
`starter/released-commits.txt` records four releases and who got them; the
fourth was built from `ff8fc86` and merged to the starter repository's main on
2026-12-28. What anyone did with a copy since is not known from this repository.
The owner has run one practice bead through the four roles in Codex (2026-12-09,
`docs/CODEX.md`). A **trial** of the crew against one default Claude is built
(`docs/TRIAL.md`, `watermill trial`). Two batches were enrolled and cancelled by
the owner before any trial session started, and this repository has no live trial
ledger (`abcb895`); the trial was to be run from a separate repo, and whether it
has been is not known here.

The plan's §14 metrics, pricing and the maintenance line remain unmeasured, as
"What is not" records, and "Counters" records no cell sold. The section "The next
unit of progress" still names the judgement on the two tasks; what the owner
intends next is not known from this repository.

---

## Roadmap position

Against the plan's roadmap, as this table quotes it. **Actual position: Phase 1
mostly done, Phase 2 started.** The fence engine and the declarative registry,
Phase-3 work, arrived early with Water Mill. Several Phase-0 items are recorded
as not started. The plan is private, so its dates and schedule are not checked
here. "Last recorded" below means this page said so when dated 2026-08-28 and
this refresh found nothing tracked that changes it; it was not re-measured.

| Phase | Plan | Actual |
|---|---|---|
| **0. Foundations** | Multi-tenant data model; append-only entries; backup + restore drill; property tests on invariants; gate runner; budget governor; model-provider seam; per-tenant credential routing | **Partial.** Gate runner: **done** (Water Mill's gate, below). Restore drill, invariants and corpus: **done** in zimmy-life-tracker, as recorded on 2026-08-26 (`HANDOFF.md`); not checkable from this repository. Budget governor: **partial**; `--max-spend` is reactive, checked between tasks, and overshoots by up to one task (`watermill/caps.py`, `abcb895`). Multi-tenant data model, model-provider seam, per-tenant credential routing: **not started**, last recorded |
| **1. Memory** | Beads; `brain/`; loop runner; bead-template linter; verification-tier taxonomy; structured-logging allowlist + scrubber; Rung-0 instrument draft | **Mostly done.** Beads and the loop runner (Water Mill): **done**. `brain/`, the bead template, 47 Tier-1 tasks and the gate (40+ Tier-1 beads): **done**, last recorded; they are not re-measurable here ("Counters" below says 48 tasks). Verification-tier taxonomy: **done**, the 8 root-cause buckets in `watermill/tasklog.py` (`abcb895`), annotated by hand. Bead-template *linter*, logging allowlist and scrubber: **not started**, last recorded. Rung-0 instrument: recorded as the plan's Appendix C; the plan is not here |
| **2. First loop** | Tier-1 loop overnight; merge-on-green; Falsifier; Boundary Falsifier; handoff skill; escalation format; ranked docket; test beds A/B/C | **Started.** Two supervised tasks run against a real agent and kept; no judgement on either is in a tracked file. **Merge-on-green: built**; `watermill land` opens the pull request, waits for CI and merges, and refuses to merge on a failed verify (`watermill/land.py`, `review.*` in the contract). Tier-1 loop overnight: no unattended night recorded. Test beds A/B/C: none recorded ("Counters" below: 0 of 3). Falsifier, Boundary Falsifier and ranked docket: no tracked file on `abcb895` but this page names them. Handoff: the practice exists (`HANDOFF.md`, `HANDOFF-mill/`, the crew files), with no skill of that name in `canon/`. Escalation: the run prompt asks for a line reading ESCALATE and what needs deciding (`watermill/agent.py`); whether that is the plan's escalation format is not known from this repository |
| **3. Governance** | Fence engine + registry; audit export; content-addressed audit index; MSA draft; counsel; 10 prospect conversations | **Fence engine: done early** (`watermill/contract.py`, enforced against `git diff`, not requested in a prompt). Registry: `projects.yaml`, 6 projects (`abcb895`). Audit export, audit index, MSA, counsel, prospects: **not started**, last recorded |
| **4. Launch + boundary proof** | Tracker live with real users; control/data split; Watchtower, Medic, Herald, Quartermaster; three free Rung-0 audits; SOC 2 window opens | **Not started**, last recorded. Zero of seven standing maintenance roles exist ("Counters" below). Whether the tracker is live with real users is not known from this repository. The starter releases above are copies of this factory, not of the tracker |
| **5. Cell one** | First paid build | **Not started**, last recorded ("Counters" below: 0 cells sold). No date set: as this page recorded, the plan requires one and does not contain one |
| **6. Prove the model** | Cells 2 and 3; positive contribution margin | **Not started**, last recorded |

## What is green

| | Evidence |
|---|---|
| Zimmy's merge gate | `make verify`, ~1m31s, and CI runs exactly that command, as recorded on 2026-08-26 (`HANDOFF.md`). Its steps, last recorded: guard, build, ruff, ESLint, both suites. Not re-measurable from this repository |
| Water Mill's own gate | `make verify`: guard, ruff, **2663 tests, about 19 minutes** for the whole gate, on `abcb895`'s code (2026-12-25, a 4-core cloud container with an existing `.venv`) |
| Restore, drilled | `scripts/backup_drill.py` in zimmy-life-tracker, heartbeat checked daily by a separate job. Last recorded; not checkable from this repository |
| Invariants and corpus | `tests/test_invariants.py` in zimmy-life-tracker over 17 synthetic personas, deterministic from one seed. Last recorded; not re-measurable from this repository |
| Work graph | 47 Tier-1 tasks in 4 epics, every one naming its files, its verification and what it must not touch. Recorded on 2026-08-26 and 2026-08-28; not re-measurable from this repository, and not the present count ("Counters" below says 48) |
| The fence | 24 declared paths in Zimmy's contract, **all present on Zimmy's merged `main`** as recorded on 2026-08-26 (`HANDOFF.md`); not re-measurable from this repository. A fence is checked against staged, unstaged, untracked *and* committed diffs |
| Every cap | Task attempts, wall clock, consecutive failures, per-task timeout, spend, unmetered — each triggered deliberately in a test |
| Every discard path | Uncommitted work, commit without the task id, fenced path touched, gate broken, agent did nothing, agent crashed |
| Shipping to Loki | `watermill ship` reads the ledger and task log and pushes what is new. Off the run loop, high-water mark advances only after a push returned. **Pointed at a real Loki, which accepted the push** — the transport is no longer a guess |
| Publishing to Zimmy | `watermill publish` assembles one status snapshot per project (queue, runs, tasks, pull requests, attention) and PUTs it to `/api/watermill`. **Met a real Zimmy once** (2026-08-28): a local zimmy-life-tracker 4.8.0 on a scratch database accepted a real snapshot via an admin API key (`published snapshot 1 ... (201)`) and its Water Mill tab rendered it -- 9 runs, 100% keep rate, five epics, the attention list. Not yet run against the Pi, and not yet on a schedule. Known gap: a pull request whose title lacks a bead id arrives with `task_id: null` (millstone titles carry the id only in the body), so the tab shows the branch instead |
| Practice project | `scripts/make-example.sh <dir>` writes an example repository (gate, fence, three beads); `tests/test_make_example.py` proves its gate passes and catches a planted bug, `validate` and `doctor --gate` accept it, and the engine's fence check discards an edit to its fenced file (stub agent). The one run of the four roles on this practice project that this repository records was in Codex, not through `watermill run`: the owner ran bead `example-1` through the four roles on 2026-12-09 (`docs/CODEX.md`, section 3.3). Its bead file is written exactly as the pinned bd exports it, so a real bd's import then export gives the same bytes and the first `bd close` changes one line; two tests with the real bd pin that |
| First-run command | `scripts/init.sh [--example] [--agent codex]` (water-mill-5xv) checks git, Python 3.11+, GNU Make 3.82+ (`gmake` first) and `bd`, makes a plain download a git repository, runs `make install` and the gate, and offers the practice project; exit 0, 3 (nothing changed) or 1. Driven in a built starter by `tests/instance/test_init_script.py` (one real run of the starter's own gate; a `make` shim for the rest). The owner ran `--example` on their own Mac on 2026-12-09, in a checkout of the starter built from e4cf54b, and sent a screenshot of the output. It shows git 2.54.0 (Apple Git-157), python3 3.13.5, gmake 4.4.1 chosen as the make it will run, bd 1.3.4 (the pinned version), gh installed and claude on PATH; the warning that the folder is not named water-mill; the folder already a repository and `.venv` already complete; `gmake verify` 1144 passed in 163.36s, "gate: green"; the practice project already there and already registered; the validate DIFFER line reported as the one expected red line; `watermill doctor example --gate` all ok; the note that the example's `make verify` ran with the make on PATH (3.81), not gmake; "done." and the three next lines. That was a later run on that Mac, not a first one: a first run on a fresh copy on a Mac is not shown. Still not shown: which bash ran it (bash 3.2 stays unverified), the exit code, `--codex-setup`, and anything in Codex. The Codex steps it prints are unrun. `--codex-setup` (water-mill-gwx) performs bd's two Codex commands on request; measured with a real bd 1.3.4 in a built starter, the starter's gate stayed green after it and a second run changed nothing; Codex has not been run on the files. The factory's documented task-list command, `bd init --prefix water-mill --skip-hooks --skip-agents` (the master's choice, shown to the owner, who answered on 2026-12-11: "Those calls are fine, keep going"), is pinned by `tests/instance/test_init_script.py` (`documented_task_list`: the command is read from START-HERE, run with a real bd 1.3.4 in a built starter made a git repository, then the starter's real `make verify` passed, 1300 tests, and `watermill validate` passed); plain `bd init` in the same place fails five tests of `tests/test_session_start_hook.py`, measured on 95910f5 on 2026-12-11. The gate does not learn to tolerate bd's second hook (the five tests stay strict; the master's choice, shown to the owner, who answered "Those calls are fine, keep going"): `make guard` runs `scripts/check_session_hook.py` first and, on a second SessionStart hook, prints one sentence that names the flags form plus a block that undoes plain `bd init` (START-HERE gives the same block; it opens with `set -eu`, acts only when the latest commit is bd's own, by its subject, so a later commit of the person's is never thrown away, and removes `core.hooksPath` only when it points at bd's `.beads/hooks`, which bd 1.3.4 sets as an absolute path). Run in a built starter after plain `bd init` and its commit, the block left `guard`, `watermill validate` and the hook-shape tests green and kept `.beads/`; the starter's whole `make verify` after the four commands it grew from was run by hand. With no git name and email, bd stages its files and does not commit them, and the block refuses with nothing changed; what that person types instead is not measured. Pinned by `tests/test_check_session_hook.py` (the guide's block run with plain bash in a repository shaped like bd's commit, each guard planted and shown red without it) and, with the real bd, `tests/instance/test_init_script.py` (`plain_task_list`: no second whole gate). A machine with only Codex is served: `scripts/init.sh --agent codex --example` passes `--agent` to the example's `watermill doctor` (which only looks for the command on PATH; `preflight.py` unchanged), with only `codex` and no flag the script refuses `--example` and names `--agent codex` rather than guessing, and the closing lines (when `example` is registered) and START-HERE give `watermill doctor example --gate --agent codex`. `make doctor` takes the same choice: the Makefile passes `--agent $(AGENT)` (`claude` unless `make doctor AGENT=codex` is typed; a shell variable `AGENT` is ignored), and the instruction files carry both forms; `tests/instance/test_make_doctor.py` proves it with an empty executable named `codex` on a runner-like PATH, which shows the command was looked for and nothing more. Proved with an empty executable named `codex` on PATH and no `claude` (`tests/instance/test_init_script.py`): that shows the command was looked for, nothing more; `watermill run` still has no Codex adapter and no Codex step has been run. The README ("Make your own copy") and START-HERE 3.1 give three routes to a copy of your own, in this order: "Use this template" (only if you were given access and the button is there; the template setting is the owner's and is not on yet), duplicating with `git clone --bare` and `git push --mirror` (copies the history; run as written, against local bare repositories, never against GitHub), a plain download. `--example` also runs `watermill sync example --local` (water-mill-gxl) between registering and validating: it writes the four crew files, the skills (`.claude/skills/` and `.agents/skills/`), the git guardrail script and its `.claude/settings.json` entry into the example and makes one local commit, with no remote and no pull request (`sync_local` in `watermill/sync.py`, the same `make_plan` and `apply_plan` as the pull-request route; refused with exit 3 and nothing written on a checkout that has a git remote (the plain sync's pull request is the route there), a dirty tree, a file of the person's own, a gitignored path, a detached HEAD or no git identity). So the first `validate` and `doctor --gate` of a built starter are green, and the red DIFFER line the owner's Mac run showed no longer appears; without the flag `validate` is still red until the local sync, and its line now names `watermill sync example --local` for a checkout with no remote. Pinned by `tests/test_sync_local.py` (temporary repositories), `tests/test_make_example.py` (`add`, `validate`, the local sync and `doctor --gate` against a factory root that carries `canon/`) and `tests/instance/test_init_script.py` (a built starter, a stand-in `codex` for the Codex-only path: that shows the command was looked for, and the files were written and checked, not that Codex reads them). The guardrail entry is a Claude Code hook; for Codex it is a file, not a running guardrail (`docs/CODEX.md`, section 4). Taking a later release into a copy is `scripts/take_release.py` (row below) |
| The knowledge surfaces | `notes` in the contract reaches the prompt; `tasklog.py` records one line per task; `watermill tasks` counts root causes across projects. On `abcb895` the zimmy-life-tracker calibration table has no filled row. No registered project's contract is tracked here (each is in that project's own repository) and the task log is under `runs/`, which is not tracked, so what `notes` and recorded root causes exist now is not known from this repository ("Counters" below records 0 for each). The fourth surface is the next row |
| The context graph | `watermill/knowledge.py` + `recall.py` + `mcp.py` + `review.py`: dated findings, superseded rather than edited, queried by words (and on the command line by file: `--path`, `--diff`) under a hard result budget, offered to the agent mid-task as an MCP tool, with a monthly sweep (one recorded, 2026-12-08). `docs/KNOWLEDGE.md`. On `abcb895` it holds 1,940 findings, 32 of them superseded; 599 carry a crew role in `recorded_by`. The `author` field reads `human` on all 1,940, so it does not show how many a person typed. **A real agent has reached the MCP tool from a `watermill run` once, as recorded on 2026-08-30** (`HANDOFF.md`: run `20260830-090740`, a supervised proof run on a throwaway clone, which escalated); see below |
| Handoff notes on the laptop | The four crew files and the `mill` skill say one thing: tailrace commits the handoff after the merge. Where the default branch takes pull requests only, tailrace does what cloud mode does: the bead-close commit alone on a `claude/<slug>-close-beads` branch for the repository's beads-sync workflow to carry (no pull request; with no such workflow it stops, NEEDS_MANUAL), the note and the run record on `docs/<slug>-handoff` with one pull request that tailrace merges itself, only if its file list is notes and run records, only on green checks, at the pinned head, and never a findings pull request. A run that stops before the merge gets the commands in the skill's report; a repository's own rule that puts handoffs on the bead's pull request wins. **What was run:** the git commands the files give, in a practice project made by `scripts/make-example.sh` against bare repositories that accept pushes and that refuse pushes to `main` (`tests/test_handoff_commit.py`): each block run with plain `bash -c`, so it stops only because its own first line (`set -euf`) says so: the direct path, the placing of a bead close, a run record and a note, the stop with nothing pushed and `main` unchanged on a commit that is none of them, on a missing beads-sync workflow and on a cherry-pick conflict, a second push that fails (main unchanged, the block names the branch already on origin and the commands to finish or remove it), and the file-list check passing and refusing (missing branch, a branch known locally but not on origin, an empty list, bead file, code file). Where the default branch is protected, the bead close waits on beads-sync, which needs the `BEADS_SYNC_TOKEN` secret. **Not run:** `gh pr create`, the wait for checks, the pull-request merge and the beads-sync workflow itself (no forge here), an agent following any of it, and anything in Codex or a laptop session. |
| Session-start hook for a synced project | `watermill sync` installs it only for a project whose `projects.yaml` entry says `session_start_hook: true` (off by default): `canon/settings.session-start.json`, one command that finds the factory beside the project by its files and runs `scripts/session-start.sh` (setup, then `bd prime`), does nothing and exits 0 when the factory is not there. A project with a SessionStart hook of its own is left alone and the dry run says so; one that did not opt in gets byte for byte what it got before. **What was run:** `tests/test_sync_session_start.py` (temp git repos; the command run in bash against a temp factory holding the real `session-start.sh`, with a stand-in `bd`). **Not run:** the hook in a real cloud session, a project that opted in on GitHub. The master chose this design and showed it to the owner, who answered on 2026-12-11: "Those calls are fine, keep going". |
| Bead close | Tailrace's close (laptop step 4 and the cloud steps) is two shell blocks in `tailrace.md`, "Closing the bead": import main's bead file, close, export to a scratch folder, then `scripts/beads_merge.py` puts the export onto main's file and the block stops (NEEDS_MANUAL) unless exactly the closed bead changed and the diff is one line out, one in. Derived counts of other beads are left to the next change of those beads. **What was run:** `tests/test_bead_close.py` runs both blocks as written with the real `bd` and git: a container whose database is behind a main that beads-sync has moved (new beads, a re-serialised line, a stale derived count), a parent and its child, each guard on its own planted case with the guard removed, and a practice project closed twice in a row, before and after its file went through the merge script (the old laptop comparison fails there). **Not run:** an agent following the file, the beads-sync workflow itself. |
| A master session's runbook | `docs/MASTER.md` (the master's steps: what a master is, starting a crew session, the check-in routine, filing a bead as one line with `scripts/beads_merge.py`, a project sync, merging a handoff-only pull request (the owner's rule: tailrace merges it, run once more at a session's end for the session docs pull request, with the master's merge only as the fallback when that launch is refused), green checks at a pinned head, refreshing a conflicting findings branch, superseding a shipped finding, a red check, a permission refusal, a tailrace launch that is refused (the master's practice: stop and report, the master merges a code pull request only with the owner's leave for that one pull request or it stays open, then the orchestrator's post-merge steps), cost, the starter release by pointer) and `docs/MASTER-RULES.md` (the one rules file every brief points at: the brief with its named blanks, the launch prompt for tailrace, the rules, the owner's words with dates, and what the master recorded). A brief always tells a session on another project to attach the factory with push access (the owner, 2026-12-11); in cloud sessions that attach has sometimes been refused by the permission system and sometimes not, for the same request (as the master recorded it, 2026-12-23), and when it is refused the session's lessons come in its report and the master records them on the factory. The `mill` skill names both ("When a master started the session") and says a master's request is the merge form under the owner's ruling of 2026-12-09, keeping the person-run default. Not shipped in the starter. **What was run:** `tests/instance/test_master_runbook.py` runs every fenced block as written with plain bash (the bead block against a practice project with real `bd`; the findings refresh against scratch repositories and the real `findings-pr`; the file-list, green-checks and red-check blocks against a stand-in `gh` that returns canned output and cuts a list into pages, the file lists read a hundred to a page until a short page, with a stray file on page two planted), each guard with a planted case. **Not run:** a master or an agent following the page, the real `gh` output for the `--jq` expressions, the session tools, the cost figure. |
| Taking a later release | `scripts/take_release.py [--apply] <copy>` (water-mill-2cl), run from the NEW release's folder (a clone of the starter repository or an unpacked download), shows from which release to which and what would change, and with `--apply` writes an uncommitted change: it never commits, stages or pushes. Per file it compares three things, with no shared git history, so a copy made with "Use this template", a duplicate and a plain download are served the same way: the checksum list of the release the copy is on (the base: `releases/<commit>.sha256`, named by the copy's `STARTER.md`, read from the copy's own `releases/` or, for a copy made before lists existed, from the new release's), the copy's file, and the new release's file. When neither holds that list it does not guess: it names the missing list and the command the sender makes it with, and compares two ways, so every file that differs from the release stays as it is (a missing one stays missing) with the release's version beside it as `.release-new`, and nothing is removed (the master's ruling, 2026-12-10). Run it from the later release's folder, never from the copy, which may be on a release that had no such script (the README says so). With `--apply` its output ends with an undo built from the change itself, `git restore --source=HEAD -- <each changed file>` and `rm -f -- <each file it made>`, which the starter's git guardrail allows. A file the copy did not change takes the release's version (added, replaced or removed); one only the copy changed stays; one both changed stays the copy's and the release's version is written beside it as `<file>.release-new`. It never writes `projects.yaml`, `projects/`, `knowledge/agent-runs/`, `.beads/`, `runs/`, `.venv/`; `knowledge/findings.jsonl` only has lines appended (the release's inherited findings the copy does not have; one place, `inherited_findings`, with `APPEND_INHERITED_FINDINGS = False` to print only), and an inherited finding the release dropped stays and is named (the master's call on 2026-12-10, not the owner's ruling; the owner may overrule). It refuses (exit 3, nothing written) on a copy with uncommitted changes or untracked files, one that is not the top of a git repository, the release folder itself, a release folder that does not match its own list, a path outside the folder in a list, a release older than the copy, a leftover `.release-new` file, and a folder where the release ships a file. Proved by `tests/instance/test_take_release.py`: two starters built from two commits of a scratch repository shaped like this one, taken into each of the three kinds of copy with a planted edit, a planted edit to every owned path and planted conflicts (each guard shown red with the guard removed), then one copy whose tree is checked file by file against what the procedure promises and in which the copy's own `guard`, `lint`, `watermill validate` and three of its test files run (`test_take_release_rules.py`, `test_starter_guide.py`, `test_skills.py`; about 3 s, the module about 45 s in all). The copy's full `make verify` is NOT in this repository's gate: the master moved it on 2026-12-10 into the release maker's steps, `docs/RELEASING.md` (build, the starter's own gate, take the new release into a copy of the release out now and run that copy's full gate, then record the release), whose two blocks `tests/instance/test_releasing_doc.py` runs as written with a `make` stand-in for the two full gates; the release maker has not followed the page yet. Step 1 was run as written by the crew on 2026-12-10, last on ed4427b (this pull request merged with main, its shipped files the same as the head's): the release built (289 files) and its own gate passed (1294 in 6m12s); a copy of the real cb5319c release, built by cb5319c's own code, took it with 3 files added and 10 replaced, no conflict and its list found, and that copy's full `make verify` passed (1294 in 6m11s); 765 s for the block in all. `tests/test_take_release_rules.py` ships. Only local repositories stood in for GitHub; never run against the real private starter repository, never by a person who was not the author, never on Windows or with `core.autocrlf` (checksums are of bytes). Which releases are out is data: `starter/released-commits.txt` (today one line, cb5319c, the release sent to the first testers), `watermill starter release-list <commit>` writes a commit's list from that commit's own tree, and `watermill starter build` refuses, writing nothing, while a named commit has no list in `starter/files/releases/`. The cb5319c list is rebuilt from that commit (`release-list` gives the same bytes as the list committed before it existed), not from the files the testers received; if they were built from a modified tree the lists will not match their files and every such file will read as a conflict. The first release built from 2f2af29 (2026-12-08) is not in that file: a copy on it would get the two-way comparison |
| The starter build | `watermill starter build <dir>` (`watermill/starter.py`, water-mill-r3j.1) writes a clean copy of this factory for somebody else's projects: the tracked files `starter/manifest.txt` lists (an allow-list), then the overlay `starter/files/` (empty registry, placeholder README, CLAUDE.md and STATUS), then the graph `knowledge/findings.jsonl`, which holds only the findings `starter/inherited-findings.txt` lists, each tagged `inherited` (water-mill-r3j.10), then `STARTER.md` and `releases/<commit>.sha256`, the checksum of every other file it copied (water-mill-2cl; `starter/files/releases/` ships the lists of releases sent before lists existed). A built starter is **289 files** (2026-12-10; the commit is named below). Its own `make verify` runs only once it is a git repository (`git init && git add -A`), because some checks list files with `git ls-files`; run that way (a built starter, `git init`, this checkout's `.venv` linked, `make verify`) it is green, **1294 tests** in 6m12s in a container about twice as slow as the one the earlier figures came from (and slower still that hour), with `bd` on PATH, none skipped (measured on ed4427b, 2026-12-10, through `docs/RELEASING.md` step 1, the shipped files being the same as at the head; before that 288 files and 1271 tests on 623fe38; the earlier figures, 284 files and 1238 tests, were measured on 532bc40 on 2026-12-09 through `scripts/init.sh --agent codex --example`). Without `bd` 25 skip (under `CI` a skip is a failure, `tests/ci_skips_fail.py`, and the starter's `verify.yml` installs the pinned `bd` before the gate). The `starter/` folder never ships, so every test that reads it lives in `tests/instance/`, which this repository's gate runs and the starter does not carry. The guide, the README and the instruction files speak to Claude Code and to Codex (water-mill-eak): a Claude Code line and a Codex line wherever the two differ, each Codex line labelled with what it rests on, `AGENTS.md` carrying what `CLAUDE.md` carries, and the Mac `gmake` note at the first `make` command of every reader doc. One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. Not published yet |

## What is not

Stated as absences, because an absence is what silence looks like from the
outside.

- **Water Mill has never driven a real agent.** Every cap was proven against a
  **stub**. That is a test of the orchestrator's control flow, not of how an
  agent behaves inside it. Neither repository is approved for unattended use and
  both say so.
- **`watermill land` has now run against a real forge, once, and found a bug on
  its first attempt.** It opened zimmy-life-tracker#98 correctly and then failed
  its own verify: `gh pr checks` was asked in the same second as `gh pr create`,
  answered "no checks reported", and exited non-zero — on a check that went
  green two minutes later. A tool that was not ready read as a red build. The
  landing was completed by hand and the window is fixed, but the wider lesson
  stands: **every one of these commands is a stub-tested guess until it has met
  a real forge once.** Nothing else in the review block has.
- **Both kept tasks have now landed.** `watermill/20260827-060430` merged as
  zimmy-life-tracker#98, and `watermill/20260826-231244`
  (`zimmy-life-tracker-jam.1`) reached `main` in zimmy-life-tracker#97. Neither
  is annotated, which is the part that still counts as missing.
- **Loki is connected; the alert on absence is the half still missing.** The
  transport was tested against a recorder, which proved the payload Loki would
  receive and nothing about whether Loki accepts it. It has now met a real one
  and the push was accepted, so `ship` is off the guess list — the second
  command here to meet its real dependency, after `land` met a real forge. What
  that does *not* yet buy is the reason the shipping exists: a night that
  silently did not run looks exactly like a quiet night, and only an alert
  firing on `count_over_time(...[24h]) == 0` can tell them apart
  (`docs/OBSERVABILITY.md`). A dashboard somebody has to remember to open is
  not that. Until that alert exists, absence is still unwatched.
- **The knowledge surfaces exist and hold nothing.** A contract can carry
  `notes` into the prompt, the task log can count root causes,
  `docs/calibration/` has a record per project, and there is now a **context
  graph** an agent can query mid-task (`knowledge/findings.jsonl`,
  `docs/KNOWLEDGE.md`) — but every one of them is empty,
  because a note is written after a task goes wrong and no task has run. They
  were built now so the first supervised session has somewhere to put what it
  finds; filling them in from either project's CLAUDE.md would put guesses in
  every prompt, and a guess is indistinguishable from a lesson once it is in the
  list.
- **The context graph's tool has been called by a real agent, once.** Run
  `20260830-090740` (supervised, `--recall`): the first attempt failed with
  `CONNECTION_CLOSED` because `engine._recall_args` put the global `--root`
  after the `mcp` subcommand -- the exact class of bug this entry predicted --
  and the test had pinned the broken order. Fixed in review (#15); the re-run
  recorded one `recall` search and one proposal. `zimmy-life-tracker`'s
  contract now carries `knowledge: {recall: true}`.
- **The graph holds its first sixteen human-written findings (2026-08-30).**
  All from the mill crew standing up `zim-dashboard-demo-cell-1b` (PRs #1–#4,
  now a registered project): every code PR was `approve_after_fixes`, and each
  defect sluice found — a 500 on malformed login JSON, a missing `SameSite`,
  a cross-session React state leak, an SPA fallback swallowing API 404s, a
  dark-mode contrast hole inherited from the template — is a dated finding
  with its task, path and commit. Three carry `--cause gate-hole` and none
  is mechanised yet; the first sweep will name them.
- **`bd` is installed and preflight is green.** `./bin/watermill doctor` reports
  zero refusals for `zimmy-life-tracker`. This was the one thing blocking a
  first run and it is no longer blocking anything.
- **Zero of the plan's seven metrics (§14) are instrumented.** Water Mill's
  ledger records cost and verdict per run, which is the seed of the cost oracle
  and nothing more. Human-minutes per cell, escalations per day and contribution
  margin have no counter anywhere.
- **The three pricing numbers do not exist.** The plan requires 90 days of
  measured maintenance before a price is set. The clock starts at the first
  successful night, not today.
- **Zero of the four Sovereign seams exist** (the plan): per-tenant
  credential routing, telemetry allowlist, content-addressed audit index,
  secrets abstraction. The plan calls these near-zero cost *if done now*, which
  means the cost is rising every week they are skipped.
- **The target sector is unchosen** (the plan), and it blocks the Phase 4
  Rung-0 audits.
- **The backup does not leave the machine.** Preflight can enforce "a restore
  was verified"; it cannot enforce "the export left the building". A mistake is
  recoverable; a dead SD card is not.
- **Two overnight loops now exist.** Zimmy's `scripts/loop.sh` and Water Mill's
  engine do the same job. Both files now say which is which; deleting the bash
  one is an open decision.

- **Canon and `watermill sync` (2026-10-14, water-mill-fwm.2).** `canon/` holds the
  master of the shared files (today only the four crew agents); `sync <project>`
  opens a CI-gated PR in that repo, merges only water-mill's marked settings
  entries, and `validate` now checks every synced file instead of the crew only.
  Hillel-Programming lost its exemption and is to be synced in full; the cell
  template is registered. Nobody has run `sync` against a real repo yet: the
  per-repo PRs and `sync workshop` (laptop) are the owner's next steps.
- **The crew is millstone -> bolter -> sluice -> tailrace (2026-10-14, water-mill-fwm.4).**
  Bolter (new, in `canon/`) is the report-only Standards review against a repo's
  CODING_STANDARDS.md, ADRs, CONTEXT.md and a Fowler smell baseline; sluice keeps
  the Spec review and independent verification, is the only reviewer that pushes,
  bounces a PR with no red-before-green evidence (docs-only excepted) and files at
  most two `auto-mill` P3 beads per parent for clearly-defined smells; millstone lists
  its test seams and pastes the red run in the PR body. The crew files read the
  handoff directory from the repo (`$HANDOFFS`; here `HANDOFF-mill/`). The
  role readers (`agentlog.CREW_ROLES`), the trial briefs and the Grafana
  descriptions know bolter. Not yet synced to sibling repos: that is the owner's
  `watermill sync` step.
- **Skills in canon (2026-10-14, water-mill-fwm.5).** `canon/common/.claude/skills/`
  ships 11 skills adapted for beads from mattpocock-skills 1.2.3 (MIT, attribution
  in every `SKILL.md`, licence text beside them): domain-modeling, grill-with-docs,
  grilling, diagnosing-bugs, code-review, tdd, codebase-design, wayfinder, wizard,
  improve-codebase-architecture, to-questionnaire. code-review reads its spec with
  `bd show`; wayfinder's map is an epic labelled `wayfinder:map` with child-bead
  tickets, `bd dep add` blocking and `bd ready --parent <map> -u` as the frontier
  (every command exercised on a scratch bd 1.2.2 repo). wayfinder, wizard,
  improve-codebase-architecture and to-questionnaire are available, not run by the
  mill. Rendered into water-mill's own `.claude/skills/` only; sibling repos get
  them on the owner's next `watermill sync`, and a target must not gitignore
  `.claude/skills/` or sync drops the files. (2026-12-08, water-mill-6zn: every
  skill file is also delivered, byte for byte, to `.agents/skills/`, the folder
  Codex's own answer names for a repository's skills; water-mill's own copies and
  the starter have both. The sibling repos get the `.agents/` copies on the next
  `watermill sync`, and until then `drift` reports each as differing. Whether
  Codex picks them up is untried, `docs/CODEX.md` row T11.)
- **The `mill` skill (2026-12-08, water-mill-9cb).** A twelfth canon skill, the
  factory's own (no attribution block, the upstream licence does not cover it):
  the procedure for the session that runs a bead through the crew. One sentence,
  `run bead <id> through the mill`, replaces the typed order. The crew order is
  stated once, in the skill's `Crew order:` line; `tests/test_mill_skill.py` fails
  when `CLAUDE.md`, a crew file (each now carries a `Your place in the crew`
  section) or the docs name it differently. Default: one agent at a time, stop
  before the merge, tailrace only when the request says "and merge it".
  **Walked dry, twice, not end to end.** In a built starter's example project a
  fresh Claude Code session given only that sentence, unable to start agents,
  wrote down each one it would start. Both walks found and read the skill,
  planned millstone, bolter, sluice and left tailrace out. Walk 1 stopped at
  millstone: its cloud session was on `main`, which millstone's cloud rule
  refuses, and the fixture had no GitHub remote; the skill now checks both
  before the first agent (not walked since). Walk 2, on a `claude/...` branch
  with the pull request assumed, briefed the three in order, each with the
  earlier reports, stopped before the merge and told the person the "and merge
  it" sentence; it ran one `bd show` without the cloud prefix. Not run: real
  crew agents, a real pull request, `/mill` as a slash command, and Codex. Reaches each synced project with its next sync pull
  request (canon changed: four crew files and the skill).
- **One findings pull request per session (2026-12-09, water-mill-crz).** Crew
  agents record into a findings worktree with `remember --by <role>` (stored as
  `recorded_by`; a person-only cause refused); a code pull request never changes
  `knowledge/findings.jsonl`; the session ends with one findings pull request whose
  description `watermill findings-pr` prints from the diff, left open, because only
  the person merges it (the owner's ruling). Tailrace no longer commits or merges
  findings. Rule in the `mill` skill, "Findings", and verbatim in the crew files;
  `tests/test_findings_rule.py` holds them together. Not yet run by a real session
  end to end; reaches each synced project with its next sync pull request.
- **A crew agent can propose a supersede (2026-12-23).** `remember --supersedes`
  needs a `--why` (exit 3, nothing written), the edge carries `recorded_by`, and
  `findings-pr` lists each supersede with both texts and the reason ahead of the
  findings; the owner's merge accepts it. Millstone, bolter and sluice only. Tested
  on temporary repositories; no real session has proposed one yet, and the code
  refuses tailrace but not a caller that gives no role or writes to main: the crew text
  and the section do.
- **`docs/AI.md` (2026-10-14, water-mill-fwm.7).** One document for the owner and
  a collaborator on every AI adaptation in the mill (harnesses and hooks, the
  crew, rules and where they live, the 11 skills, context graph, agent-run
  tracking, observability, cloud constraints, the sync model, the trial harness in
  depth with how to start a new trial, adding a project). Linked from `README.md`,
  `CLAUDE.md` and `canon/workshop/CLAUDE.md`. `watermill validate` now prints a
  `WARNING` (exit code unchanged) when a canon crew agent or skill is not named in
  it (`sync.unmentioned_in_ai_doc`). The workshop `CLAUDE.md` gained a pointer, so
  the owner runs `watermill sync workshop` on the laptop to deliver it.
- **`claudiverse` registered (2026-10-27), in-repo contract.** A cell stamped
  from `watermill-cell-template` (a Claude-inhabited 2D universe beside the kept
  Flask/React scaffold, ADR-0009 there), already crewed by cloud sessions.
  Registered on the owner's ask (claudiverse-gqu.9) so findings can reach the
  graph. `validate` needs its contract renamed from the template's name
  (claudiverse PR #6) and still reports canon drift until `watermill sync
  claudiverse` runs; `doctor --gate` against a deliberately broken test, the
  rest of gqu.9, is still to do.
- **`cheme-solver` registered (2026-10-13), vendored contract until 2026-12-16.** Already crewed
  (18 mill handoffs, 57 transcript runs) but unregistered until the owner asked;
  contract first vendored here, now `watermill.yaml` in cheme-solver itself (the vendored copy was removed 2026-12-16), gate `make verify`. CI landed
  (cheme-ir0, PR #26): a `verify` check runs `make verify` on pull requests, so the
  contract carries the standard `review` block and `watermill land` verifies on
  that check like any CI-backed project (2026-10-13, water-mill-2jp). Fence covers
  deploy files and runbooks, auth/config/db/migrations and env files. Registering links 53 more crew transcripts to beads (67 to 120).

- **The third registered project is `hillel-programming` (2026-10-06).** Hillel
  Program Tracker, stamped from the cell template and built in one session
  by the mill crew: seven beads, seven pull requests, each one millstone ->
  sluice -> tailrace, every PR `approve_after_fixes`, every landing on a
  green `verify`. Sluice found real bugs on every PR by mutation testing
  (an uncapped unit-less duration, an N/A pattern that dropped shopping
  lines, an out-of-order save that unchecked a box, an integer-overflow id
  answering HTML 500, shopping links exported twice) and 45 findings now
  name the cell. Two sightings worth promoting: `gh` was unavailable in the
  cloud container and the crew ran the forge through the GitHub MCP tools
  instead, and the auto-mode classifier denied chained `bd close; git ...`
  lines twice, so the crew now runs each as its own command. Still a
  supervised cell: no `backup_check`, no unattended night, integration branch
  not yet cut to `main`.

- **`hillel-programming` v2 (2026-10-07).** The owner's second ask -- the
  form hosted in the site and public, logins with three roles, every event
  as an expandable row with a per-team checklist -- went through the same
  crew in six beads and six pull requests, every one `approve_after_fixes`
  and every landing on green CI. Sluice closed a real authorization hole
  (an account with an unknown role could read every login-only route) and
  added a test that fails when a route is born ungated; it found a lost
  tick under concurrent checklist writes and a locked-database 500 on the
  public form under concurrent submissions. 93 findings now name the cell.
  The auto-mode classifier denied two of the lander's git commands
  (`pull --ff-only`, `pull --no-rebase`) as "CI Bypass"/"Blind Apply"; the
  crew now uses `pull --rebase` only and reports a denial instead of
  routing around it. Still supervised; four follow-up beads filed.

- **`hillel-programming` round three (2026-10-07).** Nine beads, nine pull
  requests, up to seven millstones grinding at once on disjoint files and
  landings strictly serial. Three beads turned out to be already landed by
  another session and the millstones stopped as no-ops, which is the first
  time the crew met a base it did not build on. Sluice again found what
  the gate could not: an eviction attack on the rate limiter that unlocked
  a locked username, a flash of light on reload that the bead's own spec
  had caused, POST-only routes answering 404 to a GET, a cookie forged with
  a higher session version. 132 findings now name the cell. Two landers
  sharing one checkout interleaved a rebase once; nothing was lost, and the
  lesson is on the graph.

- **`hillel-programming` round four (2026-10-07).** Six beads, six pull
  requests, five millstones at once on disjoint files, landings serial. The
  owner's three asks: one Sun/Moon theme button in place of three (the rule
  that keeps "follow the system" alive without a third button is on the
  graph and in the cell's contract); every occurrence of a repeating event
  is its own checklist, keyed by date rather than position; a Metrics page
  with the semester, school-year, year-to-date and all-time periods over an
  admin-set school-year start. Two frontend halves were written in parallel
  against a contract committed before any bead opened and merged cleanly
  with their backends, which is the pattern worth keeping. Sluice found the
  one real bug of the round in a landed PR's neighbour (every occurrence's
  calendar line named the first session's date) and it became a sixth bead
  rather than a note. The owner's contract contradicted itself once
  (`days_until_next` on the first day of a year) and was amended rather than
  coded around. 152 findings now name the cell.

- **`hillel-programming` round five (2026-10-07).** Two beads, two pull
  requests, both millstones at once (one backend, one frontend), landings
  serial. The owner trimmed Marketing's checklist to the text code, put the
  calendar and Evant lines above the budget, and asked for the form in
  steps with the Repeating step shown only when the event repeats. The
  stepper sends the byte-identical payload to the one-page form, which
  sluice pinned with a test, and sluice caught the one real bug before
  merge: a double-click on Next fell through to Submit on the last step.
  The smallest round so far, and the first where every PR merged without a
  conflict. 156 findings now name the cell.

- **`hillel-programming` round six (2026-10-07).** Seven beads, seven pull
  requests, one deferred for a human. Email notifications on every form
  submission and a no-code form editor. Email is the first third party this
  cell has touched, and the cell's own rule held: the crew built the outbox,
  the settings, the delivery job, the admin page and the SMTP transport
  module, every message is held visibly until a human sets the server's
  variables and proves it with the test button, and that proof plus the
  wiring record is the deferred bead (`hpt-6ef.5`). The editor changes
  wording, which optional questions are asked, two staff lists and adds
  extra questions, and the 25-question contract stays fixed, which is why
  the database and both views needed no rework. Sluice earned its keep
  again: saved settings that silently vanished over a size cap, deep JSON
  nesting and lone surrogates answering 500, control characters reaching an
  SMTP envelope, a cap that could be dodged with whitespace, removed keys
  reused for a different question. Two beads came out of the reviews rather
  than being noted, and one wart (a claim time stored in the sent-at
  column) was turned into a column before merge instead of after. 184
  findings now name the cell.

- **`hillel-programming` round seven (2026-10-08).** Two beads, two pull
  requests, both millstones at once (backend, frontend), landings serial. The
  owner asked for accounts made from invite codes in a `.env` file, two new
  roles (`interns`, who may log in and see nothing gated yet; `gboard`, the
  public form only), the login page as the first thing a visitor sees, and
  port 5789. The crew's model for the flow, the owner's ChemE Solver project,
  was not readable from the session, so the contract was written from this
  cell's own auth conventions and both halves built to it in parallel: the
  client's tests were green against the contract before the route existed,
  and sluice's live check ran against a throwaway merge of the two branches.
  Two fenced files took directed edits (`config.py` for the `.env` loader, the
  port and the code table; the `Makefile` to copy `.env.example` into place),
  and the orchestrator made the third fenced change itself (the Vite dev proxy
  port). Sluice found a UTF-16 length check that disagreed with the server's
  character count, and a gate hole where an unknown audience was never walked
  as the new roles. One process lesson: the previous session's 185 findings
  for this cell were on a session branch and never reached `main`, so recall
  in a fresh checkout knew nothing; `main` is now fast-forwarded. 190 findings
  now name the cell.

- **`hillel-programming` round eight (2026-10-08).** Three beads, three pull
  requests, all three millstones at once (backend; tabs and a calendar page;
  the Form editor), landings serial. The owner wanted a Monthly Calendar tab
  that a logged-out visitor and an `interns` user see and nothing else, an
  admin-only upload of the calendar as an image or PDF, the form moved behind
  `gboard`/`admin`, and the Form editor collapsed to one line per question.
  The upload is the first file this cell stores outside SQLite, and the
  reviews earned their keep on exactly that: the file response lacked the
  header that stops a browser sniffing a PDF-headed polyglot into HTML, a
  tampered stored name could reach a neighbouring file or crash a delete, a
  file removed between lookup and send answered 500, and the Upload button
  read "Uploading" during a removal. Every one was fixed before merge. The
  three PRs edited the same one-line `frontend/` row of CLAUDE.md; the lander
  spliced both frontend edits into one line by anchored substring and
  asserted nothing was lost, which is now a finding. 201 findings name the
  cell.

- **`hillel-programming` round nine (2026-10-08).** Eight beads, eight pull
  requests: five new (a section switcher and a prettier Form editor; custom
  sections, server then editor; a drag-and-drop calendar box with the
  calendar centred; deletable CSV imports that undo what the import wrote)
  and the three follow-ups of rounds seven and eight run in the same wave.
  Seven millstones at once on a four-core box, and the first lesson was the
  machine's: unrelated Vitest tests timed out at 10 s under a load average
  past 20 and passed alone, so the per-test timeout is now 30 s (a fenced
  file, the orchestrator's edit). The reviews earned their keep again: the
  import undo promoted the highest row id where the importer's own rule is
  the latest submission time, a drop during an upload could navigate the
  browser away because `inert` elements are not hit-tested, a sticky save
  bar hid keyboard focus, and a save count missed extras removed with their
  section. The one-line `frontend/` row of CLAUDE.md conflicted on four of
  eight landings and was spliced each time with nothing dropped; the lander
  recorded the recipe. One contract wording was amended by the reviewer
  rather than coded around. 225 findings now name the cell.

- **`hillel-programming` round ten (2026-10-08).** Two beads, two pull
  requests, both millstones at once. The Form editor grew from a 52rem card
  at the left to a centred column of up to 76rem that the Settings page's
  panels share, measured centred to the pixel at three widths; the admin's
  Settings tab left the strip for a header link, a gated route like login,
  so the strip shows six tabs. Small round, two lessons worth keeping: a
  pull request that conflicts with its base runs no CI at all, so a
  reviewer who needs the gate of record has to merge the base first; and a
  bead that names one clause of a long doc row leaves the other clauses to
  go stale (the "Settings tab" wording survived the move until the reviewer
  caught it). 229 findings now name the cell.

- **`hillel-programming` round eleven (2026-10-13).** Five beads, five pull
  requests, three millstones at once and then two. Three tabs: Shabbat
  Sign-ups for every signed-in role (the first routes `interns` and `gboard`
  may call, under a new `any_login_required`), Previous Engagements and a
  Coffee Chat List for interns and admins, three tables, eleven routes, and a
  "Send reminder" button that is deliberately dormant until SMTP is proven
  (hpt-qt8.6, deferred, with the owner's decisions listed). Every review
  found something the suite let through: a `date.today()` bypass passes
  when the frozen day is the real day, a broken MIGRATIONS entry passes
  because SCHEMA built the table first, a reload that reads the filter at
  POST time rather than reload time. Each is now a test in the cell and a
  finding here, and the migration one became a bead for a generic check
  (hpt-qt8.8). The cell had no `main` until the end of the round: the
  contract's base branch was the session's branch, landings went through
  the GitHub MCP tools on the exact head sha, and `main` was then cut from
  that branch and made the default, with the contract pointed at it.
  263 findings now name the cell.

## Counters

Every number that should be climbing and is currently zero.

| | Now |
|---|---|
| Nights run, supervised | **2** |
| Nights run, unattended | **0** |
| Supervised calibration tasks (of 8) | **2** |
| Consecutive clean nights (Phase 2 gate needs 5) | **0** |
| Foreign test beds stood up (of 3) | **0** |
| Standing maintenance roles built (of 7) | **0** |
| Cells sold | **0** |
| Tasks with a recorded root cause | **0** -- the gap that matters |
| Contract notes carried into a prompt | **0** |
| Findings in the context graph | **1,113** (13 of them superseded in the 2026-12 sweep) |
| Recall calls made by a real agent | **1** through the MCP tool (run `20260830-090740`); crew agents' command-line calls are counted in their tracked run records from this change on (`watermill recall --usage`), no figure yet |
| Monthly knowledge sweeps recorded | **1** (2026-12-08; the advice and missing-structure lists were not worked) |
| Tier-1 tasks queued and ready | **48** |
| Fenced paths enforced | **24** |

## The next unit of progress

Two tasks have run and been kept. Neither has a judgement on it, and the
judgement is the deliverable — the code was always going to be checked by the
gate without anybody's help.

```bash
./bin/watermill tasks --unannotated
```

Then read `runs/zimmy-life-tracker/<run-id>/REPORT.md` **and** the prompt that
was actually sent (`prompts/<task>.txt`). The prompt is the most common root
cause of a bad task, which is why it is written to disk.

Then record what you concluded, while it is still fresh:

```bash
./bin/watermill annotate zimmy-life-tracker <task-id> <root-cause> --note "..."
```

That is the first row of `docs/calibration/zimmy-life-tracker.md` and the first
line in the task log with a judgement on it. Both are empty right now, and the
counters above stay at zero until one task has been watched and named.

Anything that judgement teaches which is worth carrying to the *next* task goes
into the context graph in the same sitting, while it is still fresh:

```bash
./bin/watermill remember zimmy-life-tracker lesson "..." --cause <root-cause|none|pending> --tag <tag> \
    --path <file> --task <id>
```

Nothing in the plan past Phase 2 can be honestly worked on before that number
stops being zero.
