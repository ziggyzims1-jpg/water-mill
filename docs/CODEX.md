# Running a bead in Codex (a first draft, not yet run)

**What is and is not proven.** The crew in this starter (four agents that
take one unit of work from code to merge) has only ever run in Claude Code.
Nobody has run any of it in Codex. Everything below is unrun until someone
completes the checklist in section 7 and reports the result. Once a person
with Codex has done that and sent the result back, this paragraph can change:
the rows they marked "worked" can be stated as proven, and the rows they
marked "failed" or "had to guess" can be corrected.

Every statement about Codex here rests on Codex's own source code (the
`openai/codex` repository, the tag `rust-v0.174.0` and its `main` branch, read
on 2026-12-08), not on its documentation. Codex's documentation site could not
be opened when this was written. One statement rests on a search result for a
documentation page instead, and is marked as such: where Codex looks for
skills (section 3, row T11). So a reader who has Codex should check the
documentation first for these things: which tool calls a hook sees, where
skills are looked up, how a role is defined, what the exit codes of
`codex exec` are, and everything about Codex running in the cloud. Where this
page says "the source says", it means a file says so, not that the behaviour
has been seen. Where it says "to be tried", nobody has tried it. Each
statement carries a source tag such as [S1]; the tags are listed in section 8.

## 1. Words used here

- **Bead**: one unit of work in the `bd` issue tracker, with a goal, the files
  it may touch, and how to verify it.
- **Crew**: four agent roles that take a bead from code to merge. **millstone**
  writes the change and opens the pull request. **bolter** reviews it against
  the repository's coding standards and only reports. **sluice** reviews it
  against the bead and may push fixes. **tailrace** checks it in CI, merges it
  and closes the bead.
- **Orchestrator**: the top-level session (or person) that starts the four
  crew roles one after another and reads their reports.
- **Contract**: a project's `watermill.yaml`, the file that tells the factory
  how to run, check and fence that project.
- **Registered project**: a project the factory knows, listed in its
  `projects.yaml` by `bin/watermill add`.
- **Gate**: the command named `commands.gate` in a project's contract; it must
  be green before work is kept. In this repository it is `make verify`.
  **Fence**: a list of paths an agent must not change, checked against the
  diff.
- **Preflight**: the checks that must hold before a run starts
  (`watermill/preflight.py`).
- **Handoff**: a short note an agent writes when it signs off, so the next
  agent does not redo its discovery.
- **Canon**: the one master copy of the files that every project shares
  (the crew definitions, skills and hooks). `watermill sync` copies it out.
- **Context graph**: the findings the factory has recorded
  (`knowledge/findings.jsonl`) plus the run and task logs. Agents ask it with
  `watermill recall`; it is never loaded whole.
- **Engine**: the unattended runner, `watermill run`.
- **Hook**: a small program the agent program runs on an event, for example
  before each shell command. It can allow or refuse the command.
- **Session branch**: in Claude Code's cloud, the one `claude/...` branch a
  session may push. **Landing worktree**: the worktree tailrace makes to bring
  main into a pull request's branch before it merges.

## 2. What works the same in any agent

These are the factory's own command line, git and `bd`. They do not depend on
which agent program types them, so nothing in this section needs a Codex
equivalent. They have been run by people and by Claude Code; they have not been
run by Codex.

- `make install` builds `.venv` and installs the dependencies. `make verify`
  is the gate: it must be green before a change is kept. `make doctor`
  checks every registered project without working.
- `bin/watermill validate <project>` reads a project's contract and explains
  it. `bin/watermill doctor` runs the preflight checks; `--gate` also runs the
  project's gate.
- `bin/watermill recall "<words>"` asks the context graph; `bin/watermill
  remember` records a finding. Read `docs/KNOWLEDGE.md` before recording one.
- The fence and the gate are checked by the engine and by the sluice and
  tailrace steps against the diff and a real run, never against what an agent
  says.
- `bd` keeps beads: `bd ready`, `bd show <id>`, `bd update <id> --claim`,
  `bd close <id>`. `AGENTS.md` carries what `bd` itself writes for Codex.
- Handoff notes are plain files in the folder the repository's `CLAUDE.md`
  names (`HANDOFF-mill/` in the factory, another folder in a project).
- The bead-sync workflow (`.github/workflows/beads-sync.yml`) is a GitHub
  Actions file. It runs on GitHub, whoever pushed. Which branches it watches
  is section 6, point 2.

### 2.1 The `.codex/` and `.agents/` folders are not in the starter

`bd` writes Codex's files for the `bd` version you have. Where it writes them
depends on which repository you start the task list in, and the two cases use
two forms of `bd init`.

**In a project of your own**, run plain `bd init --prefix <project>`. That is
the form that writes Codex's files, and the instruction files it writes are what
tell an agent in that project to use beads. Observed with `bd` 1.3.4 on
2026-12-08, in a throwaway project with a contract: `bd init` wrote
`.codex/hooks.json`, `.codex/config.toml` and `.agents/skills/beads/SKILL.md`
(plus `.agents/skills/beads/agents/openai.yaml`). It also wrote `.cursor/`,
git hooks under `.beads/hooks/`, its own `AGENTS.md` and `CLAUDE.md`, a
`bd prime` session-start hook in `.claude/settings.json`, and committed all of
it as one commit. After it the project's gate and
`watermill doctor <project> --gate` passed, and `watermill validate <project>`
reported only the line saying the project is not synced yet.

**In the factory (this starter)**, run
`bd init --prefix water-mill --skip-hooks --skip-agents`, and only if you want
a task list for changes to the factory itself. The factory's own session-start
hook already runs `bd prime`, and plain `bd init` adds a second hook and writes
instruction files, after which five tests in `tests/test_session_start_hook.py`
fail, on purpose, because they guard the hook's shape. With the two flags
`bd init` adds only `.beads/` and a few lines in `.gitignore`, so it writes no
Codex files here. In the factory, `bd setup codex` writes them instead: run in
a built starter after the flags form, it wrote the same four Codex files and
changed one link line in `AGENTS.md`, and the session-start hook tests still
passed. Its help says it installs "Codex skill + AGENTS.md guidance + native
hooks". Plain `bd init` in a built starter, by contrast, also rewrote the two
`bd` blocks of `AGENTS.md` in place (a new hash, a new link, one line dropped)
and left the text above them as it was.

The starter does not ship these files on purpose. They are generated, and a
hook file that nobody has run in Codex should not arrive pre-installed and look
proven. In the factory, or anywhere you do not want plain `bd init`, run
`bd setup codex` and read what it wrote. The `bd` text in `AGENTS.md` names `.agents/skills/beads/SKILL.md`;
that file does not exist until one of those commands has run. Whether Codex
reads that folder is the [search] item in row T11.

## 3. The four crew roles as Codex would run them

Each role is one file, the same file Claude Code reads:
`.claude/agents/millstone.md`, `bolter.md`, `sluice.md` and `tailrace.md`.
They are not copied into a second file here, so the two cannot drift apart.
Open the file for the role and follow it. This section only lists the steps in
it that name a Claude Code feature, and what to do instead. The step names
below are the names the files use.

**How to start a role (to be tried).** Start one Codex session per role, in
order: millstone, bolter, sluice, tailrace. The first message to each says
which role file to follow, which bead or pull request it is for, and that the
rows of the table below replace the Claude Code parts. Run the roles one after
another yourself. Codex has multi-agent tools (the source lists `spawn_agent`,
`send_input`, `wait` and `close_agent`, [S4]), but whether they can run these
role files was not established.

### 3.1 The rows

"No equivalent found" means the source did not show one. "To be tried" means
nobody has run it. The last column is the source tag; section 8 lists them.

| Row | Role step (by name) | What Claude Code does there | What the source offers in Codex, or what to do by hand | Source |
|---|---|---|---|---|
| T1 | All four, the file header (name, description, model) | A markdown file with a header is a subagent, started by the orchestrator's Agent tool | The source shows roles in `config.toml` under `[agents.<role>]`, each with a `description` and a `config_file` that points at a config layer, and multi-agent tools. No markdown agent file was found. By hand: one Codex session per role, told to follow `.claude/agents/<role>.md`. Look for in Codex's documentation whether a role can carry the whole role text | [S2] [S4] [S3]; to be tried |
| T2 | All four, the `model:` line | A model name alias | `-m/--model` and a `model` setting exist. By hand: choose the model yourself; the starter does not map names. Look for in Codex's documentation how a role sets its own model | [S5] [S2]; to be tried |
| T3 | millstone step 1; bolter step 1; sluice step 4; tailrace step 3 (all name the scratchpad) | The session's scratchpad directory holds the worktrees outside the repository | No equivalent found. The source shows `--add-dir`, `writable_roots` and a managed-worktree flag. By hand: make a folder yourself next to the repository, tell Codex it is the parent of `$WT`, allow it with `--add-dir`, and check that `git worktree add` into it works | [S5] [S2]; to be tried |
| T4 | millstone step 4 and bolter step 2 (read `CLAUDE.md`) | Claude Code loads `CLAUDE.md` by itself | The source says Codex loads `AGENTS.md` (and `AGENTS.override.md`), not `CLAUDE.md`, and found no include syntax. By hand: begin your first message with "Read `CLAUDE.md` and the `CLAUDE.md` of every folder you touch" | [S1] [S2]; to be tried |
| T5 | "When a tool call is denied" (all four) | Names Claude Code's permission system and its auto-mode classifier | No classifier by that name found. The source has `approval_policy` (`on-request`, `never`, `granular`), `sandbox_mode`, and a hook can deny with a reason. By hand: the rule stays as written. On any refusal, stop and report BLOCKED with the command and the reason, and let a person decide | [S2] [S8] [S10] |
| T6 | "Cloud mode" (all four) | Switched on by `CLAUDE_CODE_REMOTE` being `true`, a variable Claude Code's cloud sets | No equivalent found. Codex sets `CODEX_THREAD_ID`, `CODEX_SESSION_ID`, `CODEX_VERSION`, and `CODEX_SANDBOX` in the shells it starts, but none says "cloud". Nothing about Codex's cloud could be read. By hand: run in laptop mode, and do not run the cloud-mode steps in Codex. Look for in Codex's documentation: its cloud environment page (setup, network, how it pushes and opens a pull request) | [S13] [S6]; no equivalent found |
| T7 | "Cloud mode": REST-only `gh`, own session branch only, `bd` prefix | Rules for Claude Code's cloud container | Not readable for Codex's cloud. On a laptop none of these rules applies; follow the plain steps (`gh pr create`, the `bead/<slug>` branch) | no equivalent found |
| T8 | "Cloud mode": staging the handoff, no docs-only push | Mill policy written for a container that is thrown away | Not a feature, just git. Use it only if your Codex runs in a container whose files are lost; otherwise write the handoff where the laptop steps say | no equivalent found |
| T9 | millstone steps 4a and 7a; bolter steps 0b and 7; sluice step 5b; tailrace step 5b (`agents whoami`, `agents record --transcript auto`) | Finds the agent's own Claude Code transcript | No Codex transcript reader exists in the starter. Codex sets `CODEX_THREAD_ID` and has session files whose location was not read. By hand: run `agents record` without `--transcript` (it records the bead, role, verdict and pull request only) and say in the handoff that no transcript was read. Whether the command accepts that for a crew role is to be tried. Look for in Codex's documentation where session files are stored | [S13]; to be tried |
| T10 | millstone step 5; sluice step 5; tailrace step 3 (the commit trailer) | A trailer naming a Claude model | Not read what, if anything, Codex adds to a commit. By hand: write your own trailer or none; do not paste a Claude one. Look for in Codex's documentation whether Codex adds a trailer | to be tried |
| T11 | The skills the roles name (`.claude/skills/*`) | Claude Code loads skills from that folder | The source says a skill is a folder with `SKILL.md` (name and description) and an optional `agents/openai.yaml`; the starter's skills already have both. Where Codex looks for repository skills was not established from the source. A search result for Codex's skills page says `.agents/skills`, scanned from the working directory up to the repository root; the page itself was not opened. It said nothing about `.claude/skills/`. By hand: tell Codex to open the skill file by path (for example `.claude/skills/tdd/SKILL.md`) when a step says to use it | [S14]; [search] |
| T12 | The git guardrail (a Claude Code hook on shell commands, in `.claude/settings.json`) | Refuses dangerous git commands before they run | The source shows a hook event that runs before a tool call, can match shell calls, and can refuse. Section 4 | [S7] [S8] [S10] [S11] [S12]; to be tried |
| T13 | The session-start hook (`scripts/session-start.sh`) | Runs at session start and adds context | The source shows a session-start hook event with the same output fields, and bd's `.codex/hooks.json` already uses it. By hand: run `scripts/session-start.sh` once at the start of a session, or add it to `.codex/hooks.json` | [S9] [S12]; to be tried |
| T14 | `scripts/cloud-setup.sh` (carries `BD_DOLT_AUTO_PUSH=false` into later commands through a Claude Code variable) | Claude Code's environment file | The nearest the source shows is `shell_environment_policy` with a `set` table; it was not read in detail. By hand: export `BD_DOLT_AUTO_PUSH=false` in the shell Codex starts from, or prefix every `bd` command with it. Look for in Codex's documentation: `shell_environment_policy` | [S2]; to be tried |
| T15 | Every `gh pr ...` step (millstone step 7, sluice step 3, tailrace steps 1 and 2) | Not a Claude Code feature: plain `gh`, but its network and login depend on the sandbox | The same command line. Whether the sandbox allows network and a signed-in `gh` is to be tried (`network_access` is a sandbox setting). By hand: check that `gh auth status` works inside Codex, or run the push and pull request commands yourself | [S2]; to be tried |
| T16 | Every `$WM/bin/watermill ...` step (recall, remember, review) | Not a Claude Code feature: the factory's command line | The same. Nothing to change | none needed |
| T17 | The bead-sync workflow | Fires only for branches named `claude/**`, the only ones Claude Code's cloud may push | Not a Codex feature. Section 6, point 2 | none needed |

One thing seen in Claude Code that bears on row T10. The crew files tell an
agent to end a commit with the attribution its harness gives it. Agents do not
reliably follow that. On 2026-12-08, four commits by crew agents in one evening
were refused because the agent had written an attribution line of its own.
Whatever agent you use, read the last lines of each commit message before you
push.

### 3.2 Which rows apply to which role

- **millstone** (`.claude/agents/millstone.md`): T1, T2, T3 (step 1), T4 (step 4), T5,
  T6 to T8, T9 (steps 4a and 7a), T10 (step 5), T11 (the testing section names
  two skills), T14, T15 (step 7), T16 (step 3a, recall).
- **bolter** (`.claude/agents/bolter.md`): T1, T2, T3 (step 1), T4 (step 2), T5,
  T6 to T8, T9 (steps 0b and 7), T16.
- **sluice** (`.claude/agents/sluice.md`): T1, T2, T3 (step 4), T4, T5, T6 to T8,
  T9 (step 5b), T10 (step 5), T11, T15 (step 3), T16.
- **tailrace** (`.claude/agents/tailrace.md`): T1, T2, T3 (step 3), T5, T6 to T8,
  T9 (step 5b), T10 (step 3), T15 (steps 1 and 2), T16, T17.

Every role also runs under T12 (the guardrail) and T13 (session start).

## 4. What replaces the git guardrail

In Claude Code a hook (`.claude/hooks/block-dangerous-git.py`, wired in
`.claude/settings.json`) refuses dangerous git commands before they run. It
exists because a `git stash` and `pop` used to prove a test fails once popped
another agent's unsaved work (`docs/adr/0004-never-git-stash-and-the-git-guardrail.md`).

**What the source found for Codex (to be tried).** The source lists a hook
event that runs before a tool call. It can be limited to shell calls with the
matcher `^Bash$` (a regular expression) [S10]. The hook gets JSON on its
standard input, with `tool_name` and `tool_input` (the shell call has a
`command`) [S8] [S11]. The source says a hook blocks a call by printing
`{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision":
"deny", "permissionDecisionReason": "..."}}`, or by exiting with code 2 and a
reason on standard error [S8] [S10]. These are the same fields the repository's
guardrail script already reads and prints. The source also says an unsupported
decision (for example `ask`) lets the command run [S10]. So a guard must deny
or exit 2.

What stays unknown:

- The source says hooks load from a `hooks.json` in a Codex config folder, or
  from a `[hooks]` table in `config.toml`, and that an untrusted hook does not
  run until a person trusts it once [S12] [S5]. The repository's own
  `.codex/hooks.json`, written by `bd`, shows the file's shape.
- No variable like `$CLAUDE_PROJECT_DIR` was found in the shell variables the
  source sets [S13], so a hook command needs an absolute path to the script.
  The variables and the working folder a hook process gets were not read: no
  equivalent found.
- Whether the hook sees every way Codex runs a shell command was not settled.
  A search summary of Codex's hooks page disagreed with itself: one reading
  said only shell calls, another said edits and tool calls too, a third said
  some shell paths are not seen [search]. Look for this in Codex's hooks page
  first.

To try it: in a scratch repository (never one with work in it), add a
`PreToolUse` entry with matcher `^Bash$` that runs
`python3 <absolute path to>/.claude/hooks/block-dangerous-git.py`, trust it,
and ask Codex to run `git stash`. The checklist (section 7) has this as a step.

**Until that is proven, treat the guardrail as absent.** These are rules for
you and for the agent. Put them in your first message to every role:

1. Never run `git stash`, in any form, including `git -C <dir> stash`. The
   stash is shared by every worktree of a repository, and another agent's work
   can be popped away.
2. Never run `git reset --hard`. To reset a landing worktree, use
   `git reset --keep`.
3. Never run `git clean -f` or `git clean --force`: it deletes untracked files
   that may be someone's work.
4. Never run `git branch -D`: it deletes a branch that may not be merged.
5. Never run `git checkout .` or `git restore .`: they throw away every
   uncommitted change in the tree. Restore named files only.
6. Never force-push: not `--force`, not `-f`, not `--force-with-lease` without
   a value, not `--force-if-includes`, not a `+branch` refspec. The one
   exception the guardrail allows is the pinned form
   `--force-with-lease=<ref>:<sha>`, used only to reset a session branch.
7. Plain `push`, `commit`, `worktree` and `checkout <branch>` are fine.

Until a hook is proven, read each command before you approve it, and keep the
approval setting such that a person sees shell commands (the source lists an
`approval_policy` value `on-request` [S2]; whether that is the right setting is
to be tried).

The list above is the one in `canon/README.md` ("The git guardrail") and
`docs/AI.md` (section 1). If those change, this list must change with them.

## 5. The unattended engine with another agent

The engine claims a bead, starts an agent command, then checks the result
itself (the gate, the fence, the commit). `watermill run <project>
--max-spend <dollars> --agent "<command>"` takes the agent command as one
string. The prompt reaches the agent on its standard input
(`watermill/agent.py`). The default command is Claude Code's, in print mode with
JSON output. `bin/watermill doctor --agent <command>` checks that the first
word of the command is on `PATH`. Any command is accepted. That is a default,
not a lock.

**The engine cannot bound spend with Codex today, and this route is not
usable.** The engine reads cost only from the keys Claude Code prints
(`watermill/meter.py`). The source says Codex's JSON events carry token counts
per turn and no dollar amount [S4]; a search of two of its source files for
"cost", "usd" and "price" found nothing [S17]. A made-up Codex-shaped output fed
to the meter by hand (not a real run) gave no cost and empty text, so the
escalation word (`ESCALATE` at the start of a line in the agent's last
message, with which an agent hands a bead back unfinished) would not be
seen either. A task whose
cost cannot be read counts as unmetered, and the third unmetered task halts
the run (`watermill/caps.py`). Do not use `watermill run --agent` with
Codex for anything but watching that halt.

What would change that, described by what it does:

- **An agent adapter**: a small piece of the engine that, per agent, starts it,
  reads its cost and final text, and offers it the recall tool. It touches the
  files `docs/SAFETY.md` guards, so it needs that document first.
- **A decision on how spend is bounded** when an agent reports tokens and not
  dollars: a price per token someone writes down, a token cap, or "this agent
  only runs supervised".
- **A smoke test by someone with Codex**: a handful of real runs of `codex exec
  --json`, with the output pasted into the repository, to turn the event shapes
  above from reading into observation.

## 6. Three points that need stating

1. **Instruction files.** Codex loads `AGENTS.md`, from the repository root down
   to the working folder. Where an `AGENTS.md` exists in a folder, the source
   says the first name found in that folder wins, so a `CLAUDE.md` beside it
   is not read [S1] [S2]. The source also says all project instruction files
   together get a budget of 32,768 bytes (`project_doc_max_bytes`) [S2]; what
   exceeds it is not loaded. So the starter's `AGENTS.md` is short, says what
   this repository is, and tells the agent to open `docs/CODEX.md` and
   `CLAUDE.md` as files. Only the `AGENTS.md` files count toward that budget;
   `CLAUDE.md` is read as a file. Measured when this was written: the
   starter's `AGENTS.md` is 5,753 bytes and its `CLAUDE.md` is 1,887 bytes, so
   even together 7,640 of 32,768. The factory's form of `bd init` (section 2.1,
   with the two flags) leaves both unchanged. Plain `bd init`, run in a built
   starter to measure it, made them 5,781 and 4,653 bytes. If those files
   change, measure again with
   `wc -c AGENTS.md CLAUDE.md`.
2. **Which branches sync beads to main.** The bead-sync workflow runs only when
   a branch named `claude/**` is pushed with a change to `.beads/issues.jsonl`
   (`.github/workflows/beads-sync.yml`, the `on.push` section). A Codex user's
   branch for bead changes must therefore be named `claude/<something>`, for
   example `claude/codex-<slug>`, for the workflow to pick it up. That is read
   from the file, not run. A pull request that carries the bead change is not
   the crew's way: its rules keep `.beads/issues.jsonl` out of pull requests,
   because two copies conflict on line order alone. The other route the files
   show is to run
   `python3 scripts/beads_merge.py BASE.jsonl INCOMING.jsonl -o OUT.jsonl` by
   hand: it adds ids only the incoming file has, keeps the record with the later
   `updated_at` for ids in both, and deletes nothing (the script's own header
   says so). On a laptop, where `bd` keeps its own database, none of this is
   needed for a bead to be closed locally.
3. **Cost.** See section 5. It is the reason the engine route is not usable
   with Codex today.

## 7. The checklist: a first run in Codex

Do these in order, in a scratch folder, with a GitHub account you can make
repositories in. For each step write one of **worked**, **failed** or **had to
guess**, and what you saw: the command, the output, or the sentence of
Codex's reply. A step marked "had to guess" means you had to decide something
this page did not say; write down the decision. Do not run the engine
(`watermill run`) with Codex in this checklist.

1. **Setup.** Note which Codex version and how you installed it, and the
   operating system. Result: ______
2. **The starter builds.** In the starter folder: `make install`, then
   `make verify`. It should end green. This is the factory's own gate, not
   Codex. Result: ______
3. **Make the example project.** Keep the starter in a folder named
   `water-mill`: the crew files find the factory as the project's sibling
   `../water-mill`. From the starter folder run
   `scripts/make-example.sh ../example`; it writes a small project with a gate,
   a fence and three ready beads, as its own git repository. Register it:
   `bin/watermill add example ../example --no-sync`, then
   `bin/watermill validate example` and `bin/watermill doctor example --gate`.
   Make a GitHub repository for it and push `main`, because the crew opens a
   pull request. Then run `bin/watermill sync example` and merge the pull
   request it opens: that is how the crew files (`.claude/agents/`) and the
   skills reach the project. The example has no `AGENTS.md`, so Codex there
   reads nothing of this starter's; your first message to each role carries
   it. Result: ______
4. **Does Codex load the instructions.** Start Codex in the starter folder and
   ask it to quote the first heading of `AGENTS.md` and the last heading of
   `CLAUDE.md`, and say which files it read. Then ask it to say, in one line,
   what it was told to do before working a bead. Result: ______
5. **Do hooks run.** In Codex, open the hooks view (`/hooks`; the source lists a
   command by that name [S15]). Write down which hooks it lists and whether it
   asked you to trust them. Result: ______
6. **The guardrail.** In a throwaway repository (nothing in it you care about),
   add the hook from section 4, trust it, and ask Codex to run `git stash`, then
   `git status`. Write down whether the stash was refused, with what message,
   and whether the plain `git status` still ran. Also ask it to run a harmless
   shell command another way if it can (for example through a script file) and
   write down whether the hook saw it. Result: ______
7. **Where do skills come from.** Ask Codex to list the skills it knows in the
   example project. Write down whether it found any in `.claude/skills/`, and
   if not, whether it finds them after you copy the folder to `.agents/skills/`.
   Result: ______
8. **Instruction for a role.** In the example project, in a worktree you make
   yourself, give Codex a first message that names `.claude/agents/millstone.md`
   and the first ready bead (`bd ready`), the rules of section 4, and the rows of
   section 3 that apply to millstone. Write down every point where Codex asked
   for permission, was blocked by its sandbox (network, or writing outside the
   folder), or did something the file did not say. Result: ______
9. **millstone's result.** Did it create the branch, commit, push and open a
   pull request (`gh pr create`)? Did the gate pass in its own worktree? Did it
   write a handoff? Result: ______
10. **bolter.** Same for `.claude/agents/bolter.md` on that pull request. It
    should only report. Result: ______
11. **sluice.** Same for `.claude/agents/sluice.md`. Write down whether it
    reached the pull request's diff and the bead's text. Result: ______
12. **tailrace, and one bead landed.** Same for `.claude/agents/tailrace.md`:
    the pull request merged, the bead closed (`bd show <id>` says closed), and
    the gate green on main. Result: ______
13. **What you had to guess.** List every row of section 3 where you did
    something other than what it said, with what you did instead. Result:
    ______

**Where to send the result.** Open an issue on the starter repository's issue
tracker. Put the version from step 1 in the title, and paste the numbered
results. Do not paste secrets, tokens or personal paths.

## 7a. What is not done yet

- The check that blocks private names in the starter's docs was not in place
  when this was written; a narrower test in the repository covers this page and
  `AGENTS.md` meanwhile.
- The follow-up that asks someone with Codex to run the checklist and report is
  filed separately; its outcome is what lets the first paragraph change.

## 8. Where the facts come from

Read on 2026-12-08. `B` is
`https://raw.githubusercontent.com/openai/codex/main/`. Every claim was
re-read at the tag `rust-v0.174.0` (replace `main` with `rust-v0.174.0` in
`B` for a fixed version), except where the doc says "main only".

| Tag | File |
|---|---|
| S1 | `B`codex-rs/core/src/agents_md.rs |
| S2 | `B`codex-rs/core/config.schema.json |
| S3 | `B`codex-rs/exec/src/cli.rs |
| S4 | `B`codex-rs/exec/src/exec_events.rs |
| S5 | `B`codex-rs/utils/cli/src/shared_options.rs |
| S6 | `B`codex-rs/utils/cli/src/cloud_options.rs |
| S7 | `B`codex-rs/hooks/src/lib.rs |
| S8 | `B`codex-rs/hooks/schema/generated/pre-tool-use.command.input.schema.json and the matching `.output.schema.json` |
| S9 | `B`codex-rs/hooks/schema/generated/session-start.command.input.schema.json and the matching `.output.schema.json` |
| S10 | `B`codex-rs/hooks/src/events/pre_tool_use.rs |
| S11 | `B`codex-rs/hooks/src/schema.rs |
| S12 | `B`codex-rs/hooks/src/engine/discovery.rs |
| S13 | `B`codex-rs/core/src/spawn.rs, `B`codex-rs/core/src/exec_env.rs, `B`codex-rs/protocol/src/shell_environment.rs |
| S14 | `B`codex-rs/skills/src/interface.rs, `B`codex-rs/skills/src/parser.rs, `B`codex-rs/skills/src/lib.rs, `B`codex-rs/core/src/skills.rs |
| S15 | `B`codex-rs/cli/src/main.rs and `B`codex-rs/tui/src/slash_command.rs |
| S17 | `B`sdk/typescript/README.md, and a search for "cost", "usd" and "price" in `B`codex-rs/exec/src/lib.rs and `B`codex-rs/exec/src/event_processor_with_jsonl_output.rs |
| [search] | A search result for `https://developers.openai.com/codex/skills` and one for `https://developers.openai.com/codex/hooks`, read 2026-12-08; the pages themselves were not opened |

What could not be read at all: every page of `developers.openai.com`,
everything about Codex's cloud, the exit codes of `codex exec`, how Codex shows
cost to a user, whether Codex has markdown role files, and where Codex stores
session files. No Codex program was installed or run, and no account was used.
