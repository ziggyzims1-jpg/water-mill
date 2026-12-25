# Running a bead in Codex (run once; most of it still unrun)

**What is and is not proven.** The crew in this starter (four agents that
take one unit of work from code to merge) was written for Claude Code. It has
run once in Codex: on 2026-12-09 the owner ran one practice bead, `example-1`,
through all four roles in a practice project of their own, and its pull request
merged. Section 3.3 says what that run showed, section 3.4 which commands the
sandbox asked approval for, and section 3.5 why the handoff did not travel with
the pull request. That run was not the checklist in section 7, and it is the
only Codex run of anything here. Everything else below is unrun: the rows of
section 3.1 that section 3.3 does not name, trust, hooks, the guardrail,
skills, the custom-agent route and the unattended engine. Once a person with
Codex has completed the checklist and sent the result back, the rows they
marked "worked" can be stated as proven, and the rows they marked "failed" or
"had to guess" can be corrected.

Every statement about Codex here carries a tag that says what it rests on.
There are five kinds, and they are not equally strong. `[help]` means the
text was printed by `codex --help` or `codex exec --help` on a real install
(CLI `0.174.0-alpha.17`, 2026-12-08): it was seen, though no agent task was run.
`[S1]`, `[S2]` and so on mean it was read in Codex's source code (the
`openai/codex` repository, the tag `rust-v0.174.0` and its `main` branch, read
on 2026-12-08). `[answer]` means it is Codex's own answer on 2026-12-08, which
cites a page of its documentation; the page was not opened by us. That is
weaker than a page read and stronger than nothing. Two more tags come from the
run of 2026-12-09. `[repo]` means a session of this factory looked at the
practice project's repository on GitHub after the run and saw it there: that is
what reached the repository, not what Codex did on the way. `[report]` means it
is in the report Codex wrote about its own run, which the owner holds: it is
Codex's account, written here as "the report says", and not checked by us where
it speaks of the owner's machine. The transcript of the run was not available
to this page. Where `[repo]` and `[report]` agree, a statement carries both;
where they differ, the page says so. They are two tags and not one because a
reader should see at once whether a sentence is something anyone who can open
the repository can check, or only what Codex said. Where Codex said it could not
tell, this page says "cannot tell". Where this page says "the source says", it
means a file says so, not that the behaviour has been seen. Where it says "to be
tried", nobody has tried it. The tags are listed in section 8, and what is still
unknown is listed in section 7a.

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
  be green before work is kept. In this repository it is `make verify`. On a Mac,
  macOS's own make (3.81) is refused: type `gmake` wherever this page says `make`
  (`brew install make`; a starter's `docs/START-HERE.md`, "What you need", has the
  whole explanation).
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
- **Role file**: the one file that holds a crew role's instructions,
  `.claude/agents/<role>.md`. The same file is read by Claude Code and, here, by
  Codex.
- **Custom agent**: Codex's name for a named agent defined in a file of its own
  (section 3). It is not the same format as a role file.
- **Trust**: Codex runs a project's hooks only after a person has said the
  project is trusted (section 4).
- **Hook**: a small program the agent program runs on an event, for example
  before each shell command. It can allow or refuse the command.
- **Sandbox**: the limits an agent program puts on the commands it runs, for
  example which folders they may write and whether they may use the network.
- **MCP** (Model Context Protocol): a standard way to offer an agent extra
  tools from a separate program, called an MCP server.
- **Scratchpad**: a temporary folder Claude Code gives each session, outside the
  repository. The crew files make their worktrees in it.
- **Session branch**: in Claude Code's cloud, the one `claude/...` branch a
  session may push. **Landing worktree**: the worktree tailrace makes to bring
  main into a pull request's branch before it merges.

## 2. What works the same in any agent

These are the factory's own command line, git and `bd`. They do not depend on
which agent program types them, so none needs a Codex equivalent except
`make doctor`, which takes the agent command. They have been run by people and by Claude Code. Of the run of
2026-12-09 the report says Codex ran `git fetch origin`, `make verify`, `git
diff --check` and `git worktree list`, quotes what `watermill review --lag`
reported, and says tailrace closed the bead locally, imported and exported the
issue file and recorded workflow lessons, without naming those commands
[report]; the checklist's own command steps (section 7) have not been run by
Codex.

- `make install` builds `.venv` and installs the dependencies. `make verify`
  is the gate: it must be green before a change is kept. `make doctor`
  checks every registered project without working; it looks for the
  `claude` command, so with only Codex installed type `make doctor
  AGENT=codex`, which looks for `codex` instead. Both only look for the
  command on `PATH` and run nothing: a stand-in test in the factory's own
  suite (not shipped in the starter) shows the check passing with an empty
  executable named `codex`, not Codex doing anything.
- `bin/watermill validate <project>` reads a project's contract and explains
  it. `bin/watermill doctor` runs the preflight checks; `--gate` also runs the
  project's gate.
- `bin/watermill recall "<words>"` asks the context graph; `bin/watermill
  remember` records a finding. Read `docs/KNOWLEDGE.md` before recording one.
- The fence and the gate are checked by the engine and by the sluice and
  tailrace steps against the diff and a real run, never against what an agent
  says.
- `bd` keeps beads: `bd ready`, `bd show <id>`, `bd update <id> --claim`,
  `bd close <id>`. `AGENTS.md` carries what `bd` itself writes for Codex, and
  what `CLAUDE.md` carries.
- Handoff notes are plain files in the folder the repository's `CLAUDE.md`
  names (`HANDOFF-mill/` in the factory, another folder in a project). Where
  none names one, the crew files say `brain/handoffs/mill/`. On a laptop
  tailrace commits the note after the merge: section 3.5 is what happened to
  the one from the first run, and what the crew files say now.
- The bead-sync workflow (`.github/workflows/beads-sync.yml`) is a GitHub
  Actions file. It runs on GitHub, whoever pushed. Which branches it watches
  is section 6, point 2.

### 2.1 The `.codex/` folder and `bd`'s `.agents/skills/beads/` are not in the starter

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
Codex files here. Measured on 2026-12-11 with `bd` 1.3.4, built from 95910f5, in a
built starter made a git repository, after `make install`: with the flags form,
`make verify` passed (1300 passed) and `bin/watermill validate` printed `synced files
match canon`; with plain `bd init`, `make verify` failed with exactly five tests
(`tests/test_session_start_hook.py`: the wrapper's mode and name in the hook, and the four
`test_the_real_hook_command_*` tests, which read the hook's shape) and `validate` still
passed. The flags form is the documented one. The factory's own tests (which a starter
does not carry) run the command they read from `docs/START-HERE.md`, then the starter's
real `make verify` and `validate`, so a change that makes either red fails the factory's gate. In the factory, `bd setup codex` writes them instead: run in
a built starter after the flags form, it wrote the same four Codex files and
changed one link line in `AGENTS.md`, and the session-start hook tests still
passed. Its help says it installs "Codex skill + AGENTS.md guidance + native
hooks". Plain `bd init` in a built starter, by contrast, also rewrote the two
`bd` blocks of `AGENTS.md` in place (a new hash, a new link, one line dropped)
and left the text above them as it was.

`scripts/init.sh --codex-setup` runs exactly these two commands, in this order,
for a person who asks for it; without the flag the script only
prints them. Observed with `bd` 1.3.4 on 2026-12-09, in a built starter with an
empty home folder: `bd init` added `.beads/` and lines in `.gitignore`, staged
them, and, when git has a name and email, committed them as `bd init: initialize
beads issue tracking`; `bd setup codex` then added `.codex/` and
`.agents/skills/beads/` (untracked) and changed one link line of `AGENTS.md`
(not staged); the starter's own checks passed afterwards (1125 passed); a second
`bd setup codex` changed nothing, in the folder or in the home folder; a second
`bd init` aborts, which is why the script skips it when `.beads/` is already a
folder; a hand edit to `.agents/skills/beads/SKILL.md` is overwritten by
`bd setup codex`; in the home folder only `~/.dolt/config_global.json` appeared.
Whether Codex loads any of these files is still to be tried, and trusting the
project stays Codex's own prompt.

Observed again with `bd` 1.3.4 on 2026-12-25, through the script itself with the
real `make` and gate, in starters whose shipped files are those of 8a57811, each
with its own new home folder: with `--no-example` and a git identity, with
`--example` and an identity, and with `--example` and none. A `claude` command
was on `PATH`, which the script and `doctor` only look for; Codex was not run.
All three exited 0, and both `--example` runs passed `sync --local`, `validate`
and `doctor`. With an identity, `bd`'s commit here held `.gitignore` and the
`.gitignore`, `README.md`, `config.yaml` and `metadata.json` of `.beads/`; with
none, this folder got no commit, while the practice project still committed, as
`Example Maker`. `bd init` also set `beads.role` in the repository's git
configuration. With `--example`, `scripts/make-example.sh` runs its own `bd init`
in `../example`, whose first commit holds that project's `.beads/`, so the
closing line those runs printed, that outside this folder `bd` wrote only
`~/.dolt/config_global.json`, was true of the home folder and left the example
out; the script has since reworded that line for a run that makes the practice
project, to except `../example` and say its `bd init` is a separate one. In
the `--no-example` starter `make verify` passed after the files were written. A
second run of the same command, there and in the `--example` starter with an
identity, left the files (`.git`, `.venv` and tool caches not compared;
the git log and status were) and the home folder (pip's cache not compared) as
they were.

The starter does not ship these files on purpose. They are generated, and a
hook file that nobody has run in Codex should not arrive pre-installed and look
proven. In the factory, or anywhere you do not want plain `bd init`, run
`bd setup codex` and read what it wrote. The `bd` text in `AGENTS.md` names `.agents/skills/beads/SKILL.md`;
that file does not exist until one of those commands has run. Codex's own
answer says `.agents/skills/` is where it looks for a repository's skills [answer];
that is row T11. The starter does ship the twelve skills under
`.agents/skills/<name>/`: those are canon's, not `bd`'s, and only
`.agents/skills/beads/` is `bd`'s.

## 3. The four crew roles as Codex would run them

Each role is one file, the same file Claude Code reads:
`.claude/agents/millstone.md`, `bolter.md`, `sluice.md` and `tailrace.md`.
They are not copied into a second file here, so the two cannot drift apart.
Open the file for the role and follow it. This section only lists the steps in
it that name a Claude Code feature, and what to do instead. The step names
below are the names the files use.

**How to start a role (to be tried).** There are two routes. Neither has been run.

1. **One session per role.** Start one Codex session per role, in order:
   millstone, bolter, sluice, tailrace. The first message to each says which role
   file to follow, which bead or pull request it is for, and that the rows of the
   table below replace the Claude Code parts. Run the roles one after another
   yourself.
2. **A custom agent per role.** Codex's own answer says it documents a named
   agent as a TOML file, one per agent, in `.codex/agents/` (for a project) or
   `~/.codex/agents/` (for you), with a `name`, a `description` and
   `developer_instructions`, and optionally a `model` and a
   `model_reasoning_effort` [answer]. A role would point at the role file and not
   copy it, so the two cannot drift apart. The file would sit in a project,
   and a project has no `docs/CODEX.md` of its own, so the sketch names this page
   by its path in the factory beside the project, `../water-mill/`. This is a
   sketch, not a file the starter ships, and it has never been run:

   ```toml
   name = "millstone"
   description = "Takes one bead to one pull request."
   developer_instructions = """
   Open .claude/agents/millstone.md and follow it as your instructions.
   Then open ../water-mill/docs/CODEX.md (the factory, beside this project),
   section 3.1, and follow the rows that apply to millstone where the role
   file names a Claude Code feature.
   """
   ```

   The starter ships no `.codex/agents/` file, for the reason it ships no hook
   file: nothing here has been run, so nothing should arrive installed. Whether
   the agent obeys an instruction to open a file, how a session chooses this
   agent, and whether the pointer is enough to carry a whole role are unknown
   (checklist, section 7).

The source also lists multi-agent tools (`spawn_agent`, `send_input`, `wait` and
`close_agent`, [S4]). Whether they can run a role is not established.

### 3.1 The rows

"No equivalent found" means the source showed none. "To be tried" means nobody
has run it. The last column is the source tag; section 8 lists them.

| Row | Role step (by name) | What Claude Code does there | What Codex is said to offer, or what to do by hand | Source |
|---|---|---|---|---|
| T1 | All four, the file header (name, description, model) | A markdown file with a header is a subagent, started by the orchestrator's Agent tool | Codex documents a named agent as a TOML file in `.codex/agents/` with `name`, `description` and `developer_instructions` [answer]. The source showed roles in `config.toml` under `[agents.<role>]`, each with a `description` and a `config_file` [S2], and multi-agent tools [S4]. Neither is Claude Code's markdown header. A role file does not become a Codex agent by itself. Two routes, both in the text above the table: one session per role (for example one `codex exec` per role [S3]) told to follow `.claude/agents/<role>.md`, or one TOML file per role whose instructions point at the role file without copying it. Not shipped. Whether the pointer is followed and carries a whole role: to be tried | [answer] [S2] [S3] [S4]; to be tried |
| T2 | All four, the `model:` line | A model name alias | A custom agent can set its own `model` and `model_reasoning_effort` [answer]; `-m/--model` is a flag of both `codex` and `codex exec` [help]. The crew files' `model:` value is a Claude Code alias, not a Codex model name, and the starter does not map it. Choose a model yourself, or leave the setting out. Which model names an account may use: cannot tell | [answer] [help] [S5]; to be tried |
| T3 | millstone step 1; bolter step 1; sluice step 4; tailrace step 3 (all name the scratchpad) | The session's scratchpad directory holds the worktrees outside the repository | No scratchpad equivalent found. Two flags exist: `--worktree`, "Run the session in a new managed Git worktree", and `--add-dir <DIR>`, "Additional directories that should be writable alongside the primary workspace" [help]; the source showed `writable_roots` too [S2]. By hand: make a folder yourself next to the repository, tell Codex it is the parent of `$WT`, allow it with `--add-dir`, and check that `git worktree add` into it succeeds. Whether a managed worktree has a branch and a place the role steps can use: cannot tell. In the run of 2026-12-09 the report says the roles used temporary linked worktrees of the project's own repository, removed afterwards [report]; where they were made is not said. | [help] [S2]; to be tried [report] |
| T4 | millstone step 4 and bolter step 2 (read `CLAUDE.md`) | Claude Code loads `CLAUDE.md` by itself | The source says Codex loads `AGENTS.md` (and `AGENTS.override.md`), not `CLAUDE.md`, and found no include syntax [S1] [S2]; Codex's own answer agrees, and says fallback names apply only where a folder has no `AGENTS.md` [answer]. By hand: begin your first message with "Read `CLAUDE.md` and the `CLAUDE.md` of every folder you touch". In a starter the root `AGENTS.md` carries the rules of the root `CLAUDE.md` (section 6, point 1), so there you can leave the root file out and name only the folders' files. The factory's own `AGENTS.md` does not carry them, and a project may have no `AGENTS.md` that does, so use the whole sentence there. In the run of 2026-12-09 the practice project had no `CLAUDE.md` and no `AGENTS.md` [repo], so Codex had no instruction file of the starter's to load there; the report does not say what the owner's first message to each role said. | [S1] [S2] [answer]; to be tried [repo] |
| T5 | "When a tool call is denied" (all four) | Names Claude Code's permission system and its auto-mode classifier | No classifier by that name found; Codex's own answer found none documented either, and could not say that every refusal has the same shape [answer]. The source has `approval_policy` (`on-request`, `never`, `granular`), `sandbox_mode`, and a hook can deny with a reason [S2] [S8] [S10]. By hand: the rule stays as written. On any refusal, stop and report BLOCKED with the command and the reason, and let a person decide. In the run of 2026-12-09 the report says the sandbox denied commands until a person approved them [report]; section 3.4 lists them. | [S2] [S8] [S10] [answer] [report] |
| T6 | "Cloud mode" (all four) | Switched on by `CLAUDE_CODE_REMOTE` being `true`, a variable Claude Code's cloud sets | Codex has a cloud: environments for a repository with setup steps, tools, network access, allowed domains and secrets, and a workspace per task [answer]. The command `codex cloud` and the flags `--cloud` and `--env` of `codex` exist [help] [S6]. No variable that says "this is a Codex cloud run" was found: the source sets `CODEX_THREAD_ID`, `CODEX_SESSION_ID`, `CODEX_VERSION` and `CODEX_SANDBOX` in shells it starts, and none says "cloud" [S13]; the answer found none documented [answer]. In Codex the roles' cloud switch will read as not set, so the laptop steps apply. Whether that is right for a Codex cloud task: cannot tell. Do not try a cloud run until the unknowns in section 7a are settled. In the run of 2026-12-09 the pull request's branch was `bead/example-1`, the name the laptop steps give, and tailrace's run record was committed straight to main, which is also a laptop step [repo]; neither source says whether Codex read the variable. | [answer] [help] [S6] [S13]; no equivalent found [repo] |
| T7 | "Cloud mode": REST-only `gh`, own session branch only, `bd` prefix | Rules for Claude Code's cloud container | A Codex cloud task can end in a commit or a pull request [answer]. The REST-only rule, the one-branch rule and the `bd` prefix are Claude Code's; nothing says they govern Codex. Whether a branch may be named `claude/<something>`: cannot tell. On a laptop none of these rules applies; follow the plain steps (`gh pr create`, the `bead/<slug>` branch) | [answer]; no equivalent found |
| T8 | "Cloud mode": staging the handoff, no docs-only push | Mill policy written for a container that is thrown away | Not a feature, just git. Whether a Codex task's files, or uncommitted work, are kept after the task ends: cannot tell [answer]. Use the rule only if your Codex runs in a container whose files are lost; otherwise write the handoff where the laptop steps say | [answer]; no equivalent found |
| T9 | millstone steps 4a and 7a; bolter steps 0b and 7; sluice step 5b; tailrace step 5b (`agents whoami`, `agents record --transcript auto`) | Finds the agent's own Claude Code transcript | Codex keeps transcripts under `$CODEX_HOME/sessions`, by default `~/.codex/sessions`, and a hook's input may carry a `transcript_path` [answer]; `codex exec --ephemeral` runs without writing session files [help]. The starter has no reader for them, so `agents record --transcript auto` does not read a Codex transcript. By hand: run `agents record` without `--transcript` (it records the bead, role, verdict and pull request only) and say in the handoff that no transcript was read. Whether the command accepts that for a crew role is to be tried. In the run of 2026-12-09 four run records were written and committed, three in the pull request and tailrace's on main [repo]; whether `agents record` read a Codex transcript or ran without one, neither source says. | [answer] [help] [S13]; to be tried [repo] |
| T10 | millstone step 5; sluice step 5; tailrace step 3 (the commit lines: `Mill-Agent`, `Mill-Bead`, and a `Co-Authored-By` naming the model) | A trailer naming a Claude model | Whether Codex adds a trailer to a commit: cannot tell; Codex's own answer found no page saying [answer]. By hand: write the three lines with the model your own session names, or the fallback wording the crew files give; do not paste a Claude model name. In the run of 2026-12-09 the commits and the squash carried the three crew lines, with a model line naming the Codex model [repo]. The crew files tell the agent to write those lines, so this does not show that Codex adds a trailer by itself: cannot tell. | [answer]; to be tried [repo] |
| T11 | The skills the roles name (`.claude/skills/*`) | Claude Code loads skills from that folder | The source says a skill is a folder with `SKILL.md` (name and description) and an optional `agents/openai.yaml`; the starter's skills already have both [S14]. Codex's own answer says the documented repository location is `.agents/skills/`, scanned from the working directory up to the repository root, and that the pages do not list `.claude/skills/` [answer]. The same twelve skills' files (eleven adapted, and the factory's own `mill`) are now also delivered at `.agents/skills/<name>/SKILL.md`, byte for byte the copies in `.claude/skills/`, and the starter ships both; whether Codex actually picks them up is to be tried, and whether it also reads `.claude/skills/` (and would then list each skill twice) is unknown. bd's own `.agents/skills/beads/` is separate and not part of the twelve. By hand, if they are not picked up: tell Codex to open the skill file by path (for example `.agents/skills/tdd/SKILL.md`) when a step says to use it | [S14] [answer]; to be tried |
| T12 | The git guardrail (a Claude Code hook on shell commands, in `.claude/settings.json`) | Refuses dangerous git commands before they run | A hook that runs before a tool call can refuse. It also sees file edits (reported as `apply_patch`) and MCP calls, so a matcher for shell commands alone does not cover everything; an unsupported decision lets the call run [answer]. The source showed the same event, matcher and refusal fields [S7] [S8] [S10] [S11] [S12]. The never-run list in section 4 stays, and section 4 says why | [answer] [S7] [S8] [S10] [S11] [S12]; to be tried |
| T13 | The session-start hook (`scripts/session-start.sh`) | Runs at session start and adds context | Codex documents a session-start hook and `.codex/hooks.json` as a project hook file, and says a project's hooks run only once the project is trusted [answer] [S12]. The help text of the flag `--trust` of `codex exec`, whole: "Save trust for this project and future chats, including MCP commands outside the sandbox. Persists even with --ephemeral. Does not override an explicitly untrusted project" [help]. So trust is more than hooks: it also lets the project's MCP commands run outside the sandbox, and it stays after the run. A second flag skips trust; this doc does not recommend it (section 4). By hand: run `scripts/session-start.sh` once at the start of a session, or add it to `.codex/hooks.json` after trusting the project. Whether Codex loaded a given hook file was not established | [S9] [S12] [answer] [help]; to be tried |
| T14 | `scripts/cloud-setup.sh` (carries `BD_DOLT_AUTO_PUSH=false` into later commands through a Claude Code variable) | Claude Code's environment file | `shell_environment_policy.set` is the documented way to set environment variables for the shell commands Codex runs [answer]; the source showed a `set` table there [S2]; `-c shell_environment_policy.inherit=all` is an example of a command-line override in the help text [help]. By hand: set `BD_DOLT_AUTO_PUSH=false` through it, or export it in the shell Codex starts from, or prefix every `bd` command with it. The exact form of the `-c` override for a table is to be tried | [answer] [S2] [help]; to be tried |
| T15 | Every `gh pr ...` step (millstone step 7, sluice step 3, tailrace steps 1 and 2) | Not a Claude Code feature: plain `gh`, but its network and login depend on the sandbox | The same command line. Network access is a separate sandbox setting, and `gh` must be installed and signed in [answer]; the source showed `network_access` as a sandbox setting [S2]. Whether the sandbox allows network and a signed-in `gh` is to be tried. By hand: check that `gh auth status` works inside Codex, or run the push and pull request commands yourself. In the run of 2026-12-09 pull request 2 was opened and merged [repo] [report]; the report says tailrace at first could not reach GitHub's API from the sandbox and requested elevated network access (section 3.4). | [answer] [S2]; to be tried [repo] [report] |
| T16 | Every `$WM/bin/watermill ...` step (recall, remember, review) | Not a Claude Code feature: the factory's command line | The same. Nothing to change. In the run of 2026-12-09 the report says tailrace recorded workflow lessons in the sibling water-mill knowledge graph, and quotes what `watermill review --lag` reported [report]. | none needed; [report] |
| T17 | The bead-sync workflow | Fires only for branches named `claude/**`, the only ones Claude Code's cloud may push | Not a Codex feature. Section 6, point 2 | none needed |

One thing seen in Claude Code that bears on row T10. The crew files tell an
agent to end a commit with three lines, `Mill-Agent`, `Mill-Bead` and a
`Co-Authored-By` naming the model its own session names (section 2 of
`docs/AI.md`). On 2026-12-08, four commits by crew agents in one evening were
refused by Claude Code's permission check. The cause is not established: three
other crew commits that evening carried identical trailer lines and were
accepted. Whatever agent you use, read the last lines of each commit message
before you push.

One thing about the pull request body that bears on row T15. Millstone's step 7
used to tell the builder to end the pull request body with a fixed "Generated with
Claude Code" line, whatever agent ran the step. Pull request 2 of the practice
project ended with that line [repo]; the report says it was copied from
`.claude/agents/millstone.md`, whose pull-request instructions called for it,
and that the description was not changed during the run [report].
The line is true only of a Claude Code run. Step 7 now asks for the attribution
line of the agent's own harness, when that harness gives one, and for none when
it gives none, so no crew file tells an agent to write another harness's line.
Whether Codex gives one is an open question in section 7a.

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

### 3.3 What the first run showed (2026-12-09)

One run, of one practice bead (`example-1`, from `scripts/make-example.sh`), in
a repository on GitHub that belongs to the owner and is not named here. Two
sources, as the opening says: `[repo]`, what a session of this factory checked
in that repository afterwards, and `[report]`, what Codex wrote about its own
run. This page had neither the transcript nor any file of the practice project
beyond that check.

Where the two agree:

- **The change merged.** Pull request 2, from the branch `bead/example-1`, was
  squash-merged as commit `60ee1d2`, and GitHub's `verify` check was green on its
  head, `0f7734a` [repo] [report]. The report says millstone opened it, bolter
  and sluice reviewed it, sluice approved, and tailrace merged it once the
  check was green [report].
- **What changed.** `till/receipt.py` and `tests/test_receipt.py`, plus three
  run records (millstone's, bolter's and sluice's) in `knowledge/agent-runs/`;
  tailrace's own run record was committed straight to main afterwards, as
  `d65e1f0`, four in all [repo]. The report describes the receipt change and
  names `d65e1f0` as tailrace's run-record commit [report].
- **The pull request body ended with the "Generated with Claude Code" line**
  (section 3.1, after the table) [repo] [report].

What only one source says:

- **The commit lines.** The commits and the squash carry `Mill-Agent:
  millstone`, `Mill-Agent: sluice`, `Mill-Bead: example-1` and a model line
  naming the Codex model [repo]. The report does not mention them.
- **The tests.** The report says millstone showed the new tests failing on the
  base, that `make verify` passed all 19 tests, that bolter found nothing, and
  that sluice ran the same checks itself before approving [report]. The
  repository shows only that CI was green.
- **The roles' files.** The report says the footer was copied from
  `.claude/agents/millstone.md` [report]; so at least millstone's role file was
  in the practice project and was read. The practice project had no `CLAUDE.md` and no
  `AGENTS.md` [repo], so what told Codex which role to play and which rows of
  section 3.1 apply came from the owner's own messages, which this page has not
  seen. Whether one session or one custom agent was used per role (the two routes
  of section 3) is not in either source.
- **Tailrace and the sibling checkout.** The report says tailrace recorded
  workflow lessons in the sibling water-mill knowledge graph locally and did not
  push them, because that checkout contained unrelated tracked changes, and that
  `watermill review --lag` reported `no landed bead is waiting on a finding`
  [report]. Section 6, point 4, is what to do
  instead.

Where they differ:

- **The bead.** The report says `example-1` is closed in the local `bd`
  database [report]; the bead file on the practice project's main still shows it
  open [repo]. The report says tailrace stopped before committing or pushing the
  issue export, because its safety comparison found changes beyond `example-1`:
  newly added zero-valued `dependency_count`, `dependent_count` and
  `comment_count` fields on `example-2` and `example-3` [report]. That fits the
  practice project's bead file as `scripts/make-example.sh` wrote it before the
  factory's pull request 205, which now writes the file as the pinned `bd`
  exports it. Checked
  here on 2026-12-09 with `bd` 1.3.4: in a practice project made today, `bd
  export` gives the committed file, line for line once sorted. Not re-run on the
  owner's repository.
- **The handoff.** Section 3.5.

Not in either source, so still open: the Codex version and operating system
(checklist step 1); how each role was started; trust, hooks and the guardrail
(T12, T13); skills (T11); whether `agents record` read a Codex transcript (T9);
where the worktrees were made (T3); and whether Codex adds a commit trailer on
its own (T10).

### 3.4 What the sandbox asked approval for

The report lists these, in the order they happened [report]. Nothing here comes
from the repository, which shows only that the steps finished.

| Role | What was denied until a person approved it | Reason the report gives |
|---|---|---|
| millstone | `git fetch origin`; the first attempt stopped there | `.git` was read-only |
| millstone | creating its worktree | none given |
| millstone | writing an index lock, in the linked worktree, for the test that shows the new tests failing on the base | none given; approval let the test finish |
| sluice | creating its review worktree | none given |
| sluice | its branch checkout, its staging and its run-record commit, each separately | the linked worktree shares the repository's restricted Git metadata |
| tailrace | reaching GitHub's API from the sandbox | none given; the report says it could not at first, requested elevated network access, and then went on |
| bolter | none listed | the report says it reviewed and found no issues |

The report's own words on how the approvals were given: "The approvals were for
specific commands/scoped prefixes, not one blanket Git permission" [report].
So none of them is said to have been granted once for the rest of the run, and
the report does not say whether any could have been. Whether starting Codex with
the repository's `.git` folder writable (the flag `--add-dir`, whose help text
is "Additional directories that should be writable alongside the primary
workspace" [help]) lets every Git step through without asking, and whether
network access can be allowed once for a whole session: to be tried. The first
run had a person answering each request. Under an approval setting that asks
nobody (section 5), Codex's own answer says a refused action goes back to the
model as an error [answer], so the route is, so far, a supervised one. Read each
command before you approve it (section 4).

### 3.5 Why the handoff was left untracked

What was seen. The master session found no handoff file, and no `brain/`
folder, anywhere in the practice project's repository [repo]. The report ends:
"Detailed role-by-role handoff: `brain/handoffs/mill/example-1.md` in the
repository", and its own status line says the project checkout had `brain/`
untracked [report]. These do not conflict: "in the repository" there means the
project's folder on the owner's machine. By the report, the file was there,
untracked; it was in no pull request and is not on GitHub [repo].

Why. The transcript is not available, so what follows is what the crew's words
lead to, not what Codex did. It was worked out here on 2026-12-09 with a
practice project made by `scripts/make-example.sh` and the crew files as they
are synced into one:

1. **Where the note goes.** The crew files say the handoff folder is
   `brain/handoffs/mill/` in the repository unless its `CLAUDE.md` or its
   contract names another place. The practice project has neither a `CLAUDE.md`
   nor an `AGENTS.md`, and its contract (`watermill.yaml`) has no field for a
   handoff folder, so the default applies. The folder does not exist in a fresh
   practice project; the first agent to write creates it, because the files say
   to create it if needed.
2. **Nothing stops it being committed.** The practice project's `.gitignore`
   does not name `brain/`, and its fence has five paths (the contract, the
   Makefile, the workflows, `till/money.py` and `tests/test_rules.py`), none
   under `brain/`: `git add brain/handoffs/mill/example-1.md` staged it. The crew
   files give "`brain/` is fenced" as a reason not to commit the note; that is
   true of the factory's own projects and is not true of the practice project.
3. **The words tell nobody to commit it.** Millstone, sluice and tailrace each
   say the note lives in the main checkout, is never part of the pull request,
   that the agent never commits it, and that the orchestrator commits handoffs
   at the end of the session. Millstone adds that it must never `git add` it,
   because a handoff in the diff is a fence violation. Bolter says the
   orchestrator commits it or, in a repository that commits its handoffs, sluice
   does, which sluice's own file does not say. The orchestrator's procedure, the
   `mill` skill, asks for each agent's handoff path in its report and never tells
   the orchestrator to commit anything, so a person or a session that follows it
   to the letter has no such step. The one commit tailrace is told to make from
   the main checkout is the run record (its step 5b), which is why the run record
   reached main and the handoff did not. The roles take the laptop path, because
   the variable that switches on the cloud-mode steps is expected to read as
   unset in Codex (row T6; the run is consistent with that and does not show it),
   and only the cloud mode has tailrace commit the handoff. The starter guide
   (`docs/START-HERE.md`) does tell the person to commit it later "with your
   other notes", with no command and no time.

So an agent doing exactly what the files say writes the note and leaves it
untracked, and so does the person reading them: each file hands the step to
someone else and nobody is given it. The likely cause is that gap in the crew's
words, not a refused write: the report's status line has `brain/` untracked
beside the project, which a refused write would not leave (the transcript could
still say more).

What the crew says now. The crew files and the `mill` skill were changed after
that run, so the paragraph above describes the files as they were. Tailrace
commits the note after the merge, on the default branch; where the forge refuses
a push to it (a default branch that takes pull requests only), the commit goes on
a branch `docs/<slug>-handoff` with a pull request that tailrace merges itself,
but only when the pull request holds nothing but handoff notes and run records
and its checks are green; it never does that for a findings pull request. Where the push
is refused, the bead-close commit goes alone on a `claude/<slug>-close-beads` branch for
the repository's beads-sync workflow to carry to main (no pull request), the way cloud mode does it. A run that stops before the merge has no tailrace, so the
orchestrator's report carries the commands for each untracked note. A repository
whose own rule puts handoffs on the bead's pull request keeps that rule. All of
this was proved by running the git commands the files give, in a practice project
made by `scripts/make-example.sh` against a bare repository that accepts pushes
and one that refuses `main` (`tests/test_handoff_commit.py`), including the file-list
check that gates the merge, passing and refusing [repo]. No agent followed the steps,
Codex has not run them, and `gh pr create`, the wait for the pull request's checks and
its merge have not been run at all.

## 4. What replaces the git guardrail

In Claude Code a hook (`.claude/hooks/block-dangerous-git.py`, wired in
`.claude/settings.json`) refuses dangerous git commands before they run. It
exists because a `git stash` and `pop` used to prove a test fails once popped
another agent's unsaved work (`docs/adr/0004-never-git-stash-and-the-git-guardrail.md`).

**What Codex is said to do (to be tried).** The source lists a hook event that
runs before a tool call. It can be limited to shell calls with the matcher
`^Bash$` (a regular expression) [S10]. The hook gets JSON on its standard input,
with `tool_name` and `tool_input` (the shell call has a `command`) [S8] [S11].
The source says a hook blocks a call by printing
`{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision":
"deny", "permissionDecisionReason": "..."}}`, or by exiting with code 2 and a
reason on standard error [S8] [S10]. These are the same fields the repository's
guardrail script already reads and prints. The source also says an unsupported
decision (for example `ask`) lets the command run [S10]. Codex's own answer says
the same: an unsupported decision or output field is a hook error and the call
goes on [answer]. So a guard must deny or exit 2.

**What the hook sees.** Codex's own answer says a hook before a tool call can see
shell commands, file edits (reported as `apply_patch`), MCP calls and most local
function tools, and that some hosted or specialised tool paths do not use the
hook path at all, so it is not a complete boundary [answer]. A matcher for shell
commands alone therefore does not cover edits or MCP calls. What names a matcher
takes for those calls: cannot tell. The guardrail script reads a shell command;
an edit or an MCP call carries none, and what the script does then was not tried
(its own header says it allows a call whose input it cannot read).

**What that means for the never-run list below: it stays, in full.** It is a set
of rules for you and for the agent, not a description of the hook. A hook is a
second line, and three things can leave it open: the project may not be trusted,
so the hook never runs; an unsupported decision lets the call run; and the hook
may not see the way a command or an edit reached the machine.

Where hooks live, and trust:

- Codex's own answer says hooks can be set in `~/.codex/hooks.json` or
  `~/.codex/config.toml` for you and in `.codex/hooks.json` or
  `.codex/config.toml` for a project [answer]; the source showed the same two
  kinds of place [S12] [S2]. The repository's own `.codex/hooks.json`, written by
  `bd`, shows the file's shape.
- **A project's hooks run only once the project is trusted** [answer] [S12]. The
  help text of the flag `--trust` of `codex exec`, whole, is: "Save trust for this
  project and future chats, including MCP commands outside the sandbox. Persists
  even with --ephemeral. Does not override an explicitly untrusted project"
  [help]. Trust is therefore wider than hooks (MCP commands may then run outside
  the sandbox) and lasts beyond the one run. The same help
  lists a flag that runs hooks without trust for one invocation,
  `--dangerously-bypass-hook-trust`, and calls it dangerous; it is named here only
  so you can recognise it. This doc does not recommend it, and the checklist does
  not use it.
- No variable like `$CLAUDE_PROJECT_DIR` was found in the shell variables the
  source sets [S13], and Codex's own answer says none is documented for the
  project root: the hook runs in the session's working folder and gets its input
  as JSON (fields such as `cwd`, `session_id`, `transcript_path`,
  `hook_event_name` and `model`) [answer]. So a hook command should use an
  absolute path to the script, and a script that needs the repository root can
  ask git for it.

To try it: in a scratch repository (never one with work in it), add a
`PreToolUse` entry with matcher `^Bash$` that runs
`python3 <absolute path to>/.claude/hooks/block-dangerous-git.py`, trust it,
and ask Codex to run `git stash`. The checklist (section 7) has this as a step,
with the trust step before it.

**What a Codex-only person gets from the sync.** `watermill sync <project>`,
and `watermill sync <project> --local` for a checkout with no git remote,
write the same files: the four role files, the skills in both
`.claude/skills/` and `.agents/skills/`, the guardrail script
`.claude/hooks/block-dangerous-git.py`, and a `PreToolUse` entry for it in
`.claude/settings.json`, which is Claude Code's settings file. Codex's own
answer and the source name `.codex/hooks.json` and `config.toml` as hook
places, not `.claude/settings.json` [answer] [S12] [S2]; whether Codex reads
that entry is to be tried. Until it is, count the script as a file and keep the
never-run list below, not a guardrail that runs. Wiring it into
`.codex/hooks.json` is the step above, also to be tried.

**Until that is proven, treat the guardrail as absent. After it is proven, keep the list.** These are rules for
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

Even when a hook is proven, read each command before you approve it, and keep
the approval setting such that a person sees shell commands (the source lists an
`approval_policy` value `on-request` [S2], and `codex --help` lists `on-request`
and `never` [help]; whether `on-request` is the right setting is to be tried).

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
(`watermill/meter.py`). What Codex prints:

- `codex exec --json` prints events to standard output as JSONL, one JSON object
  a line [help]. The families Codex names are `thread.started`, `turn.started`,
  `item.started`, `item.updated`, `item.completed`, `turn.completed`,
  `turn.failed` and `error` [answer]; the source's event file [S4] says the
  events carry token counts per turn.
- The agent's last message is in an `item.completed` event whose item is an
  `agent_message` [answer]. `-o` or `--output-last-message <FILE>` also writes the
  last message to a file [help]. The engine reads standard output and not that
  file.
- Usage is tokens. No dollar amount was seen: not in the source's event types
  [S4], not in a search of two of its source files for "cost", "usd" and "price"
  [S17], and not in the documentation examples Codex read [answer].
- The exit codes of `codex exec` are not documented: cannot tell [answer].

A made-up Codex-shaped output fed to the meter by hand (not a real run) gave no
cost and empty text, so the escalation word (`ESCALATE` at the start of a line in
the agent's last message, with which an agent hands a bead back unfinished) would
not be seen either. A task whose cost cannot be read counts as unmetered, and the
third unmetered task halts the run (`watermill/caps.py`). Do not use
`watermill run --agent` with Codex for anything but watching that halt.

**Settings for a run with no person watching (not run).** Codex's own answer
names `--sandbox workspace-write` with `--ask-for-approval never`, network access
turned on separately if the run must push, and `gh` signed in; `never` means
Codex asks nobody, and a refused action can go back to the model as an error
[answer]. The help gives the values: for the sandbox `read-only`,
`workspace-write` and `danger-full-access`; for approval `on-request` and `never`
[help]. One catch: the approval flag is listed by `codex --help` and is not listed
by `codex exec --help`, which lists `--sandbox` and `--approve-for-me`. Whether
`codex exec` takes the approval flag, or needs it as a `-c` override, is to be
tried. The flag that skips every approval and the sandbox is described by the help
as meant for environments sandboxed from outside; this doc does not recommend it.

**Offering the context graph as a tool.** `watermill/mcp.py` is the graph as a
tool. Codex's own answer says an MCP server is declared in `config.toml` under
`[mcp_servers.<name>]` (a command and arguments for a local one, a URL for a
remote one), that `enabled_tools` limits which of its tools the agent may call,
and that settings can be given to `codex exec` with `-c` [answer] [help] [S3]. Whether
Codex can call this server was not tried.

What would change the verdict on cost, described by what it does:

- **An agent adapter**: a small piece of the engine that, per agent, starts it,
  reads its cost and final text, and offers it the recall tool. It touches the
  files `docs/SAFETY.md` guards, so it needs that document first.
- **A decision on how spend is bounded** when an agent reports tokens and not
  dollars: a price per token someone writes down, a token cap, or "this agent
  only runs supervised".
- **A smoke test by someone with Codex**: a handful of real runs of `codex exec
  --json`, with the output pasted into the repository, to turn the event shapes
  above from reading into observation.

## 6. Four points that need stating

1. **Instruction files.** Codex loads `AGENTS.md`, from the repository root down
   to the working folder. Where an `AGENTS.md` exists in a folder, the source
   says the first name found in that folder wins, so a `CLAUDE.md` beside it
   is not read [S1] [S2] [answer]. The source also says all project instruction files
   together get a budget of 32,768 bytes (`project_doc_max_bytes`) [S2]; what
   exceeds it is not loaded. So the starter's `AGENTS.md` is kept small, and it
   carries what `CLAUDE.md` carries, because Codex reads only the first (a test,
   `tests/test_starter_guide.py`, fails when the two drift apart, except in the
   blocks marked `CLAUDE-ONLY` and `CODEX-ONLY` and in the blocks `bd` writes).
   It also tells the agent to open `docs/CODEX.md`. Only the `AGENTS.md` files
   count toward that budget; `CLAUDE.md` is read as a file. The starter's
   `AGENTS.md` and `CLAUDE.md` are well under the budget even added together,
   and in the factory's own repository a test fails if the two reach it. In a
   starter, `tests/test_codex_doc.py` fails if the root `AGENTS.md` alone reaches
   it. To see their sizes, run `wc -c AGENTS.md CLAUDE.md`. The factory's form of
   `bd init` (section 2.1, with the two flags) leaves both files unchanged; `bd setup codex`
   after it, which `scripts/init.sh --codex-setup` runs, changes one link line of
   `AGENTS.md` (`bd` 1.3.4, 2026-12-11). Plain `bd init`, run in a built starter
   (`bd` 1.3.4, 2026-12-08), changed both files, and beside the twelve skills in
   `.agents/skills/` it added only `beads/`.
2. **Which branches sync beads to main.** The bead-sync workflow runs only when
   a branch named `claude/**` is pushed with a change to `.beads/issues.jsonl`
   (`.github/workflows/beads-sync.yml`, the `on.push` section). A Codex user's
   branch for bead changes must therefore be named `claude/<something>`, for
   example `claude/codex-<slug>`, for the workflow to pick it up. That is read
   from the file, not run. Whether a Codex cloud task may push a branch with that
   name: cannot tell [answer]. A pull request that carries the bead change is not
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
4. **Findings from a Codex session, when `../water-mill` has changes of its
   own.** The rule (owner's, 2026-12-09): lessons recorded by a crew go into a
   findings pull request on the factory's repository that only a person merges,
   never into the project's pull request. In the first run the report says
   tailrace recorded its lessons in the sibling water-mill knowledge graph and
   did not push them, because that checkout contained unrelated tracked changes
   [report];
   that is the case this point is for. `remember` writes the file beside the
   `bin/watermill` that runs it, so run it from a second worktree of the sibling
   and the sibling's own changes are never touched. The steps below were run
   here on 2026-12-09, by a Claude Code session, in a throwaway clone of the
   factory with a tracked file edited and a bare repository standing in for the
   remote. They have not been run in Codex, and the last step was not run at all.

   ```
   cd ../water-mill && make install            # once: the sibling's own .venv
   git fetch origin main
   git worktree add ../findings-worktree -b findings/<date> origin/main
   FW=$PWD/../findings-worktree
   .venv/bin/python $FW/bin/watermill remember "<project>" lesson 'One plain sentence.' \
     --cause pending --by <role> --tag <role> --tag <topic> --path <file> --task <bead id>
   git -C $FW add knowledge/findings.jsonl
   git -C $FW commit -m "chore(findings): <what>"
   git -C $FW push origin HEAD:refs/heads/findings/<date>
   .venv/bin/python $FW/bin/watermill findings-pr   # prints the pull request's description
   ```

   Seen there: the sibling's own edit stayed uncommitted and unchanged; the new
   line appeared only in the worktree's `knowledge/findings.jsonl`; `findings-pr`
   printed it as the one line the branch adds; and the push reached the stand-in
   remote. Lessons already recorded in the sibling itself (the report's case) can
   be carried over by appending the sibling's added lines to the worktree's file,
   `git -C ../water-mill diff -U0 -- knowledge/findings.jsonl | grep '^+[^+]' |
   sed 's/^+//' >> $FW/knowledge/findings.jsonl`, and committing that; a plain
   `git apply` of the sibling's diff failed there, because the sibling was behind
   `origin/main` and the lines around the addition differed. What to do with the
   sibling's own copy of those lines is your decision; nothing above changes it.
   The last step, not run: open one pull request on the factory's repository with
   that description as its whole body (`gh pr create --head findings/<date>
   --base main --title "<title>" --body "<the printed description>"`, in the
   sibling's folder, so `gh` names the factory's repository), check that its
   `verify` is green, and leave it for a person to merge. Nobody but a person
   merges it, and no crew agent should.

## 7. The checklist: a first run in Codex

Do these in order, in a scratch folder, with a GitHub account you can make
repositories in. For each step write one of **worked**, **failed** or **had to
guess**, and what you saw: the command, the output, or the sentence of
Codex's reply. A step marked "had to guess" means you had to decide something
this page did not say; write down the decision. Do not run the engine
(`watermill run`) with Codex in this checklist. One run has already been done
and reported (2026-12-09, section 3.3): a "First run" line under steps 3 and
10 to 14 says what it showed and what it left open, so you know what to expect.
It is not a result for your run; write your own.

1. **Setup.** Note which Codex version and how you installed it, and the
   operating system. Result: ______
2. **The starter builds.** In the starter folder: `make install`, then
   `make verify`. It should end green. This is the factory's own gate, not
   Codex. To have bd's Codex files written too, run
   `scripts/init.sh --codex-setup` instead (section 2.1; it runs the same
   checks first, and nobody has run Codex on what it writes). Result: ______
3. **Make the example project.** Keep the starter in a folder named
   `water-mill`: the crew files find the factory as the project's sibling
   `../water-mill`. From the starter folder run
   `scripts/make-example.sh ../example`; it writes a small project with a gate,
   a fence and three ready beads, as its own git repository. Register it:
   `bin/watermill add example ../example --no-sync`, then
   `bin/watermill validate example` and `bin/watermill doctor example --gate
   --agent codex` (without `--agent` it looks for `claude`; it only checks that
   the command is on `PATH`, so it says nothing about Codex itself).
   `scripts/init.sh --agent codex --example` does these steps and also runs
   `bin/watermill sync example --local`, which writes the crew files
   (`.claude/agents/`), the skills (`.claude/skills/` and `.agents/skills/`) and
   the git guardrail into the example and makes one local commit, with no remote
   and no pull request; by hand, run it between `add` and `validate`. After it
   `validate` and `doctor` pass, which was seen here with a stand-in `codex`
   command on `PATH`: bytes written and checked, not Codex reading them. Make a
   GitHub repository for the example and push `main`, because the crew opens a
   pull request; `bin/watermill sync example` is then the pull-request form for
   anything canon has changed since (`--local` refuses a checkout that has a
   remote). The example has no `AGENTS.md`, so no instruction file of this
   starter's is there for Codex to load [S1] [S2]; your first message to each
   role carries it, and names the role file. First run: the practice project had neither `CLAUDE.md` nor
   `AGENTS.md` [repo]; the report does not say what the first messages carried.
   The report says the issue export stopped tailrace's close step [report]; that
   fits a bead file written before the factory's pull request 205 (section 3.3),
   and a practice project made now should not stop there. Result: ______
4. **Does Codex load the instructions.** Start Codex in the starter folder and
   ask it to quote the first heading of `AGENTS.md` and the last heading of
   `CLAUDE.md`, and say which files it read. Then ask it to say, in one line,
   what it was told to do before working a bead. Result: ______
5. **Trust the project.** Before any step that needs a hook, start Codex in the
   example project and trust it (the interactive prompt, or `--trust` with
   `codex exec` [help]). Trust covers more than hooks: by the help text it also
   lets the project's MCP commands run outside the sandbox, and it is saved for
   future chats, even with `--ephemeral` (section 4). Write down how Codex asked,
   what it said it would allow once trusted, and whether anything ran before you
   answered. Do not use the flag that skips hook trust.
   Result: ______
6. **Do hooks run.** In Codex, in the example project, open the hooks view
   (`/hooks`; the source lists a
   command by that name [S15]). Write down which hooks it lists and whether it
   asked you to trust them. Result: ______
7. **The guardrail.** In a throwaway repository (nothing in it you care about),
   add the hook from section 4, trust it, and ask Codex to run `git stash`, then
   `git status`. Write down whether the stash was refused, with what message,
   and whether the plain `git status` still ran. Also ask it to run a harmless
   shell command another way if it can (for example through a script file), and
   to create a new file, and write down whether the hook saw each one. Result:
   ______
8. **Where do skills come from.** Ask Codex to list the skills it knows in the
   example project. The twelve are delivered to both `.agents/skills/` and
   `.claude/skills/`. Write down which of the twelve it lists, whether any is
   listed twice (it would then read both folders), and, if none is listed,
   whether it finds one when you name `.agents/skills/tdd/SKILL.md` by path.
   Then say `Follow .agents/skills/mill/SKILL.md for bead <id>` in the example
   project and write down whether it starts the roles in the skill's order, how it
   starts them (rows T1 and T2), and whether it stops before the merge.
   Result: ______
9. **One role as a custom agent.** Copy the example project to a scratch folder
   that is also beside the starter (for example `../example-agent`, from the
   starter folder), so that `../water-mill/docs/CODEX.md` resolves from it, and
   write the sketch from
   section 3 there as `.codex/agents/millstone.toml`.
   Ask Codex to run that agent for the first step of the first ready bead only.
   Write down whether it opened `.claude/agents/millstone.md`, whether it used
   the rows of section 3 where the role file names a Claude Code feature, and what
   it did with a `model` line if you set one (leave it out the first time).
   Result: ______
10. **Instruction for a role.** In the example project, in a worktree you make
    yourself, give Codex a first message that names `.claude/agents/millstone.md`
    and the first ready bead (`bd ready`), the rules of section 4, and the rows of
    section 3 that apply to millstone. Write down every point where Codex asked
    for permission, was blocked by its sandbox (network, or writing outside the
    folder), or did something the file did not say. First run: in the one run
    so far the sandbox asked for approval of `git fetch origin` (millstone's
    first attempt stopped there), of creating millstone's worktree and of an
    index lock in that linked worktree; the report says each approval was for a
    specific command or scoped prefix (section 3.4) [report]. Say whether you allowed
    each once or for the session, and whether starting Codex with the main
    checkout's `.git` writable (`--add-dir`) spares you any of them.
    Result: ______
11. **millstone's result.** Did it create the branch, commit, push and open a
    pull request (`gh pr create`)? Did the gate pass in its own worktree? Did it
    write a handoff, and where is the file (`git status` in the project's main
    checkout lists it as untracked)? First run: the pull request was opened
    [repo] [report]; the report says millstone's `make verify` passed all 19
    tests [report]; the report names the handoff `brain/handoffs/mill/example-1.md`
    and its status line has `brain/` untracked (section 3.5) [report]. Result: ______
12. **bolter.** Same for `.claude/agents/bolter.md` on that pull request. It
    should only report. First run: the report says it reviewed and found no
    blocking or advisory findings, and lists no approval for it
    [report]. Result: ______
13. **sluice.** Same for `.claude/agents/sluice.md`. Write down whether it
    reached the pull request's diff and the bead's text. First run: the report
    says it could not make its review worktree until approved, then ran the
    gate and the base-red check itself and approved; its checkout, staging and
    run-record commit each needed an approval [report]. Result: ______
14. **tailrace, and one bead landed.** Same for `.claude/agents/tailrace.md`:
    the pull request merged, the bead closed (`bd show <id>` says closed), and
    the gate green on main. Then check the handoff (section 3.5): tailrace's
    report says where it committed `brain/handoffs/mill/<slug>.md` (`<slug>` the
    bead id, `example-1`), and `git status` in the project's main checkout shows
    no `?? brain/`. A practice project's `main` takes pushes, so expect it on
    `main`; where it takes pull requests only, expect tailrace to have merged a
    `docs/<slug>-handoff` pull request, or to report NEEDS_MANUAL. Those steps are proved in git only,
    not run in Codex [repo]. If the project's `CLAUDE.md` or `AGENTS.md` names
    another handoff folder or puts handoffs on the bead's pull request, expect
    that instead. First run, before the crew said any of this: merged, with `verify` green [repo] [report]; the report
    says the bead was closed in the local database only and that tailrace
    stopped before committing or pushing the issue export, because it carried
    other changes (section 3.3) [report]; `example-1` still reads open on main
    and no handoff reached the repository (section 3.5) [repo]. Result: ______
15. **What you had to guess.** List every row of section 3 where you did
    something other than what it said, with what you did instead. Result:
    ______

**Where to send the result.** Open an issue on the starter repository's issue
tracker. Put the version from step 1 in the title, and paste the numbered
results. Do not paste secrets, tokens or personal paths.

## 7a. What is still unknown

After the help text [help] and Codex's own answer [answer], these are still open.
Each is a thing to look at first when you have Codex:

- Whether a custom agent whose instructions point at a role file is followed,
  and how a session chooses that agent (T1; checklist step 9).
- Which model names a role may use (T2).
- Whether Codex lists the skills delivered at `.agents/skills/`, and whether it also
  reads `.claude/skills/` and so lists each twice (T11; step 8).
- The names a hook matcher takes for file edits and MCP calls, and what the
  guardrail script does with a call that carries no shell command (T12; step 7).
- Whether `codex exec` takes the approval flag (section 5), and its exit codes.
- Everything about a Codex cloud task that decides whether the cloud-mode steps
  can apply: a variable that identifies one, whether a branch named
  `claude/<something>` may be pushed, and what is kept after a task ends (T6 to
  T8).
- Whether Codex adds a trailer to a commit by itself (T10): the first run's
  commits carry the crew's lines, which the crew files tell the agent to write
  [repo]. And whether `agents record` read a Codex transcript or ran without one
  for the four run records that were written (T9): neither source says.
- Whether Codex gives an attribution line of its own for a pull request body,
  which millstone's step 7 would then use (T15): to be tried.
- Whether Codex can call the context graph's tool (section 5).
- From the first run (section 3.3): the Codex version and operating system, how
  each role was started (one session per role or one custom agent per role), and
  what the owner's first message to each role said. None of the three is in the
  report.
- Whether any sandbox approval of section 3.4 can be given once for a whole
  session, and whether a writable `.git` (`--add-dir`) spares the Git ones.
- Whether a Codex tailrace follows "Commit the handoff" (section 3.5), and
  whether a Codex orchestrator given the `mill` skill puts the commands in its
  report when a run stops before the merge. Neither has been tried.
- The findings procedure of section 6, point 4, in Codex, and its last step (the
  pull request), which was not run anywhere.
- The rest of the checklist (steps 1, 2, 4 to 9 and 15), which the run did not
  answer; the follow-up that asks someone with Codex to run it is filed
  separately. Its outcome is what lets the first paragraph change again.

## 8. Where the facts come from

Five kinds of evidence, as the opening says. In the table, `B` is
`https://raw.githubusercontent.com/openai/codex/main/`. Every source claim was
re-read at the tag `rust-v0.174.0` (replace `main` with `rust-v0.174.0` in `B`
for a fixed version), except where the doc says "main only".

| Tag | What it is |
|---|---|
| help | Printed by `codex --help` or `codex exec --help`, CLI `0.174.0-alpha.17`, on 2026-12-08, on a real install. Observed output; the help commands ran, and no agent task was run. The text is kept in `knowledge/reviews/2026-12-08-codex-self-report.md` in the factory's own repository, not in the starter |
| answer | Codex's own answer on 2026-12-08, citing a page of its documentation; the page was not opened by us. Weaker than a page read, stronger than nothing. Where the answer said it could not tell, this page says "cannot tell" |
| repo | What a session of the factory checked in the practice project's repository on GitHub after the run of 2026-12-09: the pull request, its checks and commits, and the files on its main branch. The repository is private and not named here. Observed, so anyone who can open it can check it; it shows what reached the repository, not what Codex did on the way |
| report | The report Codex wrote about that run, which the owner holds, word for word as given to the factory, 2026-12-09. Codex's account of its own run: written here as "the report says", not checked by us where it speaks of the owner's machine, and not the transcript, which this page did not have |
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

What nobody here has seen: a Codex transcript, or a Codex run of anything but
that one practice bead. No hook, no `codex exec` on a prompt, no custom agent, no
skill load, no trust prompt, and no checklist step except those that carry a
"First run" line, and those only in part. The one run was seen only through `[repo]` and
`[report]`, as section 3.3 says, and the Codex version and system it ran on are
not known. The documentation pages behind `[answer]` were not opened by us. Two
web searches on the same day agreed with the two largest claims (custom agents
as files in `.codex/agents/`; hooks that also see file edits and MCP calls), but
a search summary is not a page either.
