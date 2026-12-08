<!-- Codex's own answer, kept as evidence for docs/CODEX.md. Saved 2026-12-08. Not shipped in the starter. -->

# Codex's account of its own documentation (2026-12-08)

**Who produced it.** Codex CLI `0.174.0-alpha.17`, running on the owner's laptop,
asked by the owner on 2026-12-08. The prompt asked it to check `docs/CODEX.md` row by
row against its own documentation and to run only help and version commands.

**What it is.** Codex's account of what its documentation says, plus the text that
`codex --help`, `codex exec --help` and three smaller help commands printed on that
install (the appendix). The appendix is observed output. The rest is a summary by
Codex of pages it says it read. It cites pages on `learn.chatgpt.com` and one on
`developers.openai.com`.

**What it is not.** It is not a run of any bead. Nobody ran `codex exec` on a prompt.
We did not open the pages it cites, so every statement in the body is Codex's word
for what a page says. The master session's two web searches on the same day (summaries
of the pages, not the pages) agreed with its two largest corrections (role files in
`.codex/agents/`; hooks that also see file edits and MCP calls). They did not settle what
happens to an unsupported hook decision; for that, this answer and the earlier source
reading (`2026-12-08-other-agents-codex.md`) are the evidence.

**How `docs/CODEX.md` uses it.** Statements from the body carry the tag `[answer]` and
are described there as "not opened by us". Statements from the appendix carry `[help]`.
A line that Codex marked CANNOT TELL is written as unknown in the doc.

**Edits made before saving.** One path on the owner's laptop, named once in the body,
was removed, and in the scope paragraph a link naming the repository's GitHub account
was replaced by the words "this repository's default branch on GitHub". Nothing else
was changed.

---

# Codex compatibility check

Codex CLI version observed: `codex-cli 0.174.0-alpha.17`  
Date: 2026-12-08

## Scope and sources

The requested `docs/CODEX.md` and the two review files were absent from this checkout. I read their copies from this repository's default branch on GitHub, along with the local `.claude/agents/millstone.md`. The review and method files were read in full, including “Pages not reached.” That review records what its author could not reach then. The current official Codex documentation was reachable for this check and is used below.

This is a documentation and local-CLI review. I did not run `codex exec` on a prompt, run a bead, invoke Water Mill task commands, or change repository files. “Observed here” means a command or file state actually observed in this session. A claim based only on docs is labeled “Documentation.” I did not treat absence from docs as proof of behavior.

Official pages cited below: [Hooks](https://learn.chatgpt.com/docs/hooks), [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference), [Advanced Configuration](https://learn.chatgpt.com/docs/config-file/config-advanced), [Build skills](https://learn.chatgpt.com/docs/build-skills), [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [CLI Reference](https://learn.chatgpt.com/docs/cli/reference), [Codex Cloud](https://learn.chatgpt.com/docs/cloud), [Codex Environments](https://learn.chatgpt.com/docs/environments/modes), and [Troubleshooting](https://learn.chatgpt.com/docs/reference/troubleshooting). For JSONL examples I also used OpenAI’s [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills).

## 1. Rows T1–T17

| Row | Verdict | Reason and source |
|---|---|---|
| T1 | WRONG | Codex documents custom agents as TOML files under `.codex/agents/` or `~/.codex/agents/`. They can hold `name`, `description`, and `developer_instructions`. So there is a native role definition that can carry role instructions. It is not Claude’s markdown-frontmatter format. A one-session-per-role workaround is not the only documented option. **Source: Documentation**, [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents). |
| T2 | WRONG | A custom agent can set its own `model` and `model_reasoning_effort`. The draft’s advice to choose a model manually for each role is incomplete. Whether the Claude alias `sonnet` maps to an available Codex model is not established. **Source: Documentation**, [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents). |
| T3 | WRONG | Codex has a managed `--worktree` option and can grant additional writable paths with `--add-dir`. The exact Claude scratchpad variable and its parent folder are not provided by those options. **Source: Documentation**, [CLI Reference](https://learn.chatgpt.com/docs/cli/reference). |
| T4 | CONFIRMED | Codex uses `AGENTS.md` instruction files. `CLAUDE.md` is not a default name. The config reference offers fallback names only when `AGENTS.md` is missing in that folder; it does not make `CLAUDE.md` take precedence when both exist. **Source: Documentation**, [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference). |
| T5 | CANNOT TELL | The docs describe Codex approval policies and sandboxing, but I found no documented “auto-mode classifier” equivalent. The draft’s operational instruction to stop and report after a refusal is a crew policy, not a Codex feature, and can still be followed. The docs do not prove that every refusal will have the same shape or reason. **Source: Documentation**, [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference); no direct statement establishing classifier absence. |
| T6 | WRONG | Codex Cloud is a documented execution mode with configured environments. The draft’s instruction to always use laptop mode because Codex cloud was unreadable is stale. I found no documented environment variable that reliably identifies a cloud run. **Source: Documentation**, [Codex Cloud](https://learn.chatgpt.com/docs/cloud) and [Codex Environments](https://learn.chatgpt.com/docs/environments/modes). |
| T7 | WRONG | Codex Cloud documentation says a task can produce a commit or pull request. It does not establish REST-only GitHub access, a `bd` prefix rule, or whether `claude/<something>` is an allowed branch name. The draft’s assertion that the Claude cloud restrictions govern Codex is not supported. **Source: Documentation**, [Codex Cloud](https://learn.chatgpt.com/docs/cloud). Branch naming and `bd` rules: **CANNOT TELL** from the page. |
| T8 | CANNOT TELL | Cloud tasks get their own workspace, and the docs describe reviewing the changes and creating a commit or PR. They do not say whether files or uncommitted work are retained after a task ends. The claim that staging a handoff is needed because files will be lost is not established. **Source: Documentation**, [Codex Cloud](https://learn.chatgpt.com/docs/cloud); persistence after task completion was not specified. |
| T9 | WRONG | Codex transcript files are documented under `$CODEX_HOME/sessions`, defaulting to `~/.codex/sessions`. The draft’s statement that the location had not been read is no longer true. This does not mean Water Mill’s `agents record --transcript auto` can read Codex transcripts: the local millstone instructions and recorder are Claude-oriented, and I did not test that command. **Source: Documentation**, [Troubleshooting](https://learn.chatgpt.com/docs/reference/troubleshooting). |
| T10 | CANNOT TELL | I found no documentation saying whether Codex adds a commit trailer. I made no commit and observed no trailer. The safe instruction not to copy a Claude attribution into a Codex commit remains sensible, but it is not evidence about Codex’s own behavior. **Source: no supporting page found; not observed here.** |
| T11 | CONFIRMED | The documented repository skill location is `.agents/skills/`, scanned from the working directory up toward the repository root. The draft correctly points readers there. The docs I read do not explicitly say whether `.claude/skills/` is ignored, so that stronger claim is **CANNOT TELL**. **Source: Documentation**, [Build skills](https://learn.chatgpt.com/docs/build-skills). |
| T12 | CONFIRMED | A `PreToolUse` hook can block a call. It can inspect Bash commands, but the hook docs also list file edits such as `apply_patch`, MCP calls, and most local function tools. A Bash-only matcher is therefore not a complete guard over all tool activity. Unsupported hook decisions fail open: the tool call continues. **Source: Documentation**, [Hooks](https://learn.chatgpt.com/docs/hooks). |
| T13 | CONFIRMED | Codex documents `SessionStart` hooks and `.codex/hooks.json` as a project hook location. The project layer must be trusted before its hooks run. This checkout has `.codex/hooks.json` and a config enabling hooks, but I did not establish that Codex loaded this file in a session. **Source: Documentation**, [Hooks](https://learn.chatgpt.com/docs/hooks) and [Advanced Configuration](https://learn.chatgpt.com/docs/config-file/config-advanced); local file presence is **Observed here**. |
| T14 | CONFIRMED | `shell_environment_policy.set` can set environment variables for shell commands. That is the documented mechanism closest to carrying `BD_DOLT_AUTO_PUSH=false` into later commands. I did not run Water Mill or verify its exact inheritance behavior. **Source: Documentation**, [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference). |
| T15 | CONFIRMED | `gh` is an ordinary command-line program, so Codex can invoke it through a shell. Network access is separately controlled by the sandbox, and `gh` still needs to be installed and authenticated. I did not check either in a Codex shell. **Source: Documentation**, [CLI Reference](https://learn.chatgpt.com/docs/cli/reference) and [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference); command behavior was not **Observed here**. |
| T16 | CONFIRMED, in principle | Codex can run shell commands, so Water Mill’s own CLI is not inherently a Claude Code feature. Whether a specific `watermill` command works depends on the checkout, environment, and installed dependencies. I did not run one. **Source: Documentation**, [CLI Reference](https://learn.chatgpt.com/docs/cli/reference); Water Mill command success is **CANNOT TELL**. |
| T17 | CANNOT TELL | The local `.github/workflows/beads-sync.yml` watches pushes to `claude/**` that change `.beads/issues.jsonl`. I read the file; I did not run it. That trigger is a repository workflow rule, not a Codex feature. Codex Cloud documentation does not say whether it may push a `claude/**` branch. **Source: Observed here** for the workflow file; [Codex Cloud](https://learn.chatgpt.com/docs/cloud) for the undocumented Codex branch policy. |

## 2. Open questions

### a. What does `PreToolUse` see? What if its decision is unsupported?

**Documentation:** It can run before Bash, file-edit calls such as `apply_patch`, MCP calls, and most local function tools. Some hosted or specialized tool paths do not use the same local hook path, so it is not a universal enforcement boundary. A hook can deny with a supported `permissionDecision: "deny"` (or exit code 2 with a reason). An unsupported decision such as `ask`, or an unsupported output field, is treated as a hook error and the tool call continues. See [Hooks](https://learn.chatgpt.com/docs/hooks).

**Observed here:** No live Codex tool call was intercepted by this repository’s hook.

### b. Hook location, trust, and environment

**Documentation:** Hooks can be configured in user-level `~/.codex/hooks.json` or `~/.codex/config.toml`, and repository-level `.codex/hooks.json` or `.codex/config.toml`. A project’s `.codex` configuration must be trusted before its hooks run. The hook receives a JSON input on standard input. The documented fields include `cwd`, `session_id`, `transcript_path`, `hook_event_name`, `model`, and permission information. These are hook input fields, not environment variables. The docs do not list a dedicated project-root environment variable. The hook runs with the session working directory; the docs suggest deriving the repository root with `git rev-parse --show-toplevel` when needed. See [Hooks](https://learn.chatgpt.com/docs/hooks) and [Advanced Configuration](https://learn.chatgpt.com/docs/config-file/config-advanced).

**Observed here:** This checkout contains `.codex/hooks.json` and `.codex/config.toml` with hooks enabled. I could not prove Codex picked them up; see command output below.

### c. Repository skills

**Documentation:** Codex scans `.agents/skills/` under the current working directory and its parent directories up to the repository root. User and system skill locations are also documented. The page does not list `.claude/skills/`. That means the documented location is `.agents/skills/`; I did not find an explicit statement that `.claude/skills/` is categorically rejected. See [Build skills](https://learn.chatgpt.com/docs/build-skills).

**Observed here:** I did not test skill discovery in a running Codex session.

### d. Named roles and subagents

**Documentation:** Yes. Define an agent in `.codex/agents/<name>.toml` or `~/.codex/agents/<name>.toml`. It can set a name, description, and `developer_instructions`, plus model settings. This is the nearest native equivalent. The docs do not describe Claude’s `.claude/agents/<name>.md` frontmatter format as a Codex agent definition. See [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).

### e. Instruction files, precedence, and size

**Documentation:** Codex reads `AGENTS.md` instruction files, including applicable ancestor and subfolder instructions. If a folder contains both `AGENTS.md` and `CLAUDE.md`, Codex uses `AGENTS.md` by default; `CLAUDE.md` is not a default instruction filename. `project_doc_fallback_filenames` can add fallback names when `AGENTS.md` is absent. The default instruction-file size limit is 32,768 bytes (`project_doc_max_bytes`). The limit applies to project instruction text selected for the prompt, not every file in the repository. See [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference).

**Observed here:** At the start of this session, the working directory was a scratch folder outside the checkout, not the Water Mill checkout. There was no `AGENTS.md` or `CLAUDE.md` in that starting directory. The checkout has `AGENTS.md` (5,926 bytes) and `CLAUDE.md` (21,196 bytes). They were not the starting directory’s instruction files.

### f. `codex exec` exit codes and JSONL

**Documentation:** `codex exec --json` emits JSONL events. The documented event family includes `thread.started`, `turn.started`, `item.started`, `item.updated`, `item.completed`, `turn.completed`, `turn.failed`, and `error`. The final assistant text appears in an `item.completed` event whose item is an `agent_message`; `-o/--output-last-message` can also write the final message to a file. Usage examples report input and output token counts. The documentation examples I read do not show a money-cost field. I found no official complete table of `codex exec` exit codes, so the exact codes are **CANNOT TELL** from the sources checked. See [CLI Reference](https://learn.chatgpt.com/docs/cli/reference) and [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills).

**Observed here:** I did not run `codex exec`, as requested.

### g. Give `codex exec` an MCP server and restrict its tools

**Documentation:** Configure the server in `config.toml` under `[mcp_servers.<name>]` (stdio servers use a command and arguments; remote servers can use a URL). Restrict tools with `enabled_tools` and, if useful, `disabled_tools`. Pass config settings to `codex exec` with `-c/--config` or use the applicable config file. See [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference) and [CLI Reference](https://learn.chatgpt.com/docs/cli/reference).

### h. Approval and sandbox settings for an unattended branch run

**Documentation:** Use `--sandbox workspace-write` and `--ask-for-approval never` for a noninteractive run that must edit files and run checks within its workspace. Enable sandbox network access separately if it must push or contact GitHub, and provide working Git/GitHub authentication. If a worktree is outside the workspace, add that directory with `--add-dir` or configure it as writable. `never` means Codex will not ask a person for approval; a blocked operation can return an error to the model. Keep the run inside an isolated workspace. The unrestricted danger-full-access mode is not needed for the described case. See [CLI Reference](https://learn.chatgpt.com/docs/cli/reference) and [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference).

### i. Transcript storage

**Documentation:** Transcripts are stored under `$CODEX_HOME/sessions`; if `CODEX_HOME` is unset, the default is `~/.codex/sessions`. Hook input may also provide `transcript_path`. See [Troubleshooting](https://learn.chatgpt.com/docs/reference/troubleshooting) and [Hooks](https://learn.chatgpt.com/docs/hooks).

### j. Codex in the cloud

**Documentation:** Codex Cloud uses a configured environment for a repository, including setup/install steps, tools, network access, allowed domains, and secrets. Each task has its own workspace. The cloud workflow supports inspecting changes and producing a commit or pull request. See [Codex Cloud](https://learn.chatgpt.com/docs/cloud) and [Codex Environments](https://learn.chatgpt.com/docs/environments/modes).

**CANNOT TELL from the pages checked:** I found no documented rule saying whether a branch may be named `claude/<something>`. I also found no documented environment variable a script can use to identify a Codex Cloud run. The docs describe network configuration, but do not guarantee that every repository’s credentials or push permissions are present.

## 3. Local checks and exact command output

These commands ran in the Water Mill checkout. Each printed a warning that Codex could not create PATH aliases because of `Operation not permitted (os error 1)`.

- `codex --version` printed `codex-cli 0.174.0-alpha.17`.
- `codex --help` printed the top-level help. It listed `exec`, `doctor`, and `cloud`; sandbox choices `read-only`, `workspace-write`, and `danger-full-access`; approval choices `on-request` and `never`; plus `--add-dir`, `--worktree`, `--dangerously-bypass-approvals-and-sandbox`, and `--dangerously-bypass-hook-trust`.
- `codex exec --help` printed `Usage: codex exec [OPTIONS] [PROMPT]`. It documented stdin input, `--json` JSONL output, `-o/--output-last-message`, `--output-schema`, `--ephemeral`, and sandbox/approval flags.
- `codex debug --help` printed `Debugging tools`, `Usage: codex debug [OPTIONS] <COMMAND>`, and commands `models`, `app-server`, `prompt-input`, and `help`.
- `codex doctor --help` printed diagnostic flags including `--json`, `--network-only`, and `--summary`.
- `codex debug prompt-input --help` printed help for rendering model-visible prompt input, including optional `[PROMPT]` and `--config`.
- `codex debug prompt-input` printed `Error: Operation not permitted (os error 1)` and exited with code 1. This did not verify hook loading.

I did not run a real `codex exec` prompt. The checkout contains `.codex/hooks.json` (1,088 bytes) and `.codex/config.toml` (24 bytes). I did not obtain a successful runtime check that the hooks file was loaded. The generated starting directory had no instruction files. In the Water Mill checkout, `AGENTS.md` is 5,926 bytes and `CLAUDE.md` is 21,196 bytes. The requested `docs/CODEX.md` and review/method files were read from GitHub because they are absent locally.

## 4. Millstone steps I could not follow as written in Codex

I read `.claude/agents/millstone.md`. I did not carry out any of its bead, edit, test, commit, push, PR, record, or cleanup steps.

- **The markdown role header (`name`, `description`, `model: sonnet`).** Codex does not document Claude’s `.claude/agents/*.md` format as an agent definition. Use a Codex TOML agent with `developer_instructions`, or explicitly ask an ordinary session to read the markdown file. The `sonnet` alias is not shown to be a Codex model name. Source: [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).
- **The scratchpad-derived `$WT` path.** Codex does not document the Claude session scratchpad variable used to create that path. Its managed `--worktree` or a manually chosen worktree plus `--add-dir` is the nearest documented substitute. Source: [CLI Reference](https://learn.chatgpt.com/docs/cli/reference).
- **Automatic reading of `CLAUDE.md`.** Codex does not load that filename by default. It would need an explicit read instruction. Source: [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference).
- **Claude Cloud detection and its cloud-only branch instructions.** The millstone role checks `CLAUDE_CODE_REMOTE`. Codex’s cloud docs do not identify a Codex Cloud environment variable, so that conditional cannot be translated as written. The `claude/**` push rule belongs to this repository’s workflow; whether Codex Cloud permits that branch name is undocumented. Source: [Codex Cloud](https://learn.chatgpt.com/docs/cloud); workflow file observed in checkout.
- **Automatic Water Mill transcript capture.** The role asks `agents record --transcript auto`. Water Mill’s path is Claude-session-oriented. Codex has transcripts, but I found no evidence that this recorder can locate or ingest them. It needs an adapter or a manual record without transcript. Sources: local millstone file and [Troubleshooting](https://learn.chatgpt.com/docs/reference/troubleshooting). Not tested.
- **Claude attribution in commit and PR text.** A Claude-specific coauthor trailer or Claude Code attribution would misidentify a Codex run. I found no documented Codex trailer to substitute. Source: local millstone file; Codex commit-trailer behavior is not documented in the pages checked.

Other millstone actions are ordinary shell, Git, Water Mill, or GitHub CLI steps. Codex can invoke shell commands, but I did not run any of them. Some require network, authentication, and suitable workspace permissions. The user’s instruction also prohibited task execution, so none was attempted.

## 5. Three likely first-run failures

1. **The crew role files and skills are Claude-specific.** Codex will not automatically turn `.claude/agents/*.md` into native roles or find `.claude/skills/` through its documented skill path.
2. **The safety hook may not be trusted or comprehensive.** Project hooks need trust, unsupported hook decisions fail open, and a Bash-only matcher misses other tool types.
3. **The run bookkeeping and cloud branch flow are unadapted.** Transcript auto-capture is Claude-oriented, and the bead-sync workflow only triggers on `claude/**`; Codex Cloud branch naming and detection remain unverified.

## Appendix: captured CLI output

These are the exact command lines and combined stdout/stderr captured on this machine. The final command exited 1. No prompt was supplied to `codex exec`.

### `codex --version` (exit 0)

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
codex-cli 0.174.0-alpha.17
```

### `codex --help` (exit 0)

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
Codex CLI

If no subcommand is specified, options will be forwarded to the interactive CLI.

Usage: codex [OPTIONS] [PROMPT]
       codex [OPTIONS] <COMMAND> [ARGS]

Commands:
  agents            Open the agent command center to browse and switch sessions
  exec              Run Codex non-interactively [aliases: e]
  review            Run a code review non-interactively
  login             Manage login
  logout            Remove stored authentication credentials
  mcp               Manage external MCP servers for Codex
  plugin            Manage Codex plugins
  app-server        [experimental] Run the app server or related tooling
  remote-control    [experimental] Manage the app-server daemon with remote control enabled
  app               Launch the Desktop app (opens the app installer if missing)
  completion        Generate shell completion scripts
  update            Update Codex to the latest version
  doctor            Diagnose local Codex installation, config, auth, and runtime health
  sandbox           Run commands within a Codex-provided sandbox
  debug             Debugging tools
  apply             Apply the latest diff produced by Codex agent as a `git apply` to your local
                    working tree [aliases: a]
  resume            Resume a previous interactive session (picker by default; use --last to continue
                    the most recent)
  queue             Queue a message for an existing session
  archive           Archive a saved session by id or session name
  delete            Permanently delete a saved session by id or session name
  migrate-rollouts  Inspect or migrate legacy local sessions to paginated thread history
  migrate-nfs-db    [experimental] Migrate configured SQLite databases to DELETE mode in place
  unarchive         Unarchive a saved session by id or session name
  fork              Fork a previous interactive session (picker by default; use --last to fork the
                    most recent)
  cloud             [EXPERIMENTAL] Browse tasks from Codex Cloud and apply changes locally
  exec-server       [EXPERIMENTAL] Run the standalone exec-server service
  features          Inspect feature flags
  help              Print this message or the help of the given subcommand(s)

Arguments:
  [PROMPT]
          Optional user prompt to start the session

Options:
  -c, --config <key=value>
          Override a configuration value that would otherwise be loaded from `~/.codex/config.toml`.
          Use a dotted path (`foo.bar.baz`) to override nested values. The `value` portion is parsed
          as TOML. If it fails to parse as TOML, the raw string is used as a literal.
          
          Examples: - `-c model="o3"` - `-c 'sandbox_permissions=["disk-full-read-access"]'` - `-c
          shell_environment_policy.inherit=all`

      --enable <FEATURE>
          Enable a feature (repeatable). Equivalent to `-c features.<name>=true`

      --disable <FEATURE>
          Disable a feature (repeatable). Equivalent to `-c features.<name>=false`

      --remote <ADDR>
          Connect the TUI to a remote app server endpoint.
          
          Accepted forms: `ws://host:port`, `wss://host:port`, `unix://`, or `unix://PATH`.

      --remote-auth-token-env <ENV_VAR>
          Name of the environment variable containing the bearer token to send to a remote app
          server websocket

      --strict-config
          Error out when config.toml contains fields that are not recognized by this version of
          Codex

      --cloud
          Open the session on Codex Cloud

      --env <ENV_ID>
          Use this saved Cloud environment when starting a thread with --cloud

  -i, --image <FILE>...
          Optional image(s) to attach to the initial prompt

  -m, --model <MODEL>
          Model the agent should use

      --oss
          Use open-source provider

      --local-provider <OSS_PROVIDER>
          Specify which local provider to use (lmstudio or ollama). If not specified with --oss,
          will use config default or show selection

  -p, --profile <CONFIG_PROFILE_V2>
          Layer $CODEX_HOME/<name>.config.toml on top of the base user config

  -s, --sandbox <SANDBOX_MODE>
          Select the sandbox policy to use when executing model-generated shell commands
          
          [possible values: read-only, workspace-write, danger-full-access]

      --approve-for-me
          Route approval requests through automatic review using the workspace-write sandbox

      --dangerously-bypass-approvals-and-sandbox
          Skip all confirmation prompts and execute commands without sandboxing. EXTREMELY
          DANGEROUS. Intended solely for running in environments that are externally sandboxed

      --dangerously-bypass-hook-trust
          Run enabled hooks without requiring persisted hook trust for this invocation. DANGEROUS.
          Intended only for automation that already vets hook sources

  -C, --cd <DIR>
          Tell the agent to use the specified directory as its working root

      --worktree
          Run the session in a new managed Git worktree

      --add-dir <DIR>
          Additional directories that should be writable alongside the primary workspace

  -a, --ask-for-approval <APPROVAL_POLICY>
          Configure when the model requires human approval before executing a command

          Possible values:
          - on-request: The model decides when to ask the user for approval
          - never:      Never ask for user approval Execution failures are immediately returned to
            the model

      --search
          Enable live web search. When enabled, the native Responses `web_search` tool is available
          to the model (no per‑call approval)

      --no-alt-screen
          Disable alternate screen mode
          
          Runs the TUI in inline mode, preserving terminal scrollback history.

      --no-daemon
          Run without the shared background server, even if it is already running

  -h, --help
          Print help (see a summary with '-h')

  -V, --version
          Print version
```

### `codex exec --help` (exit 0)

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
Run Codex non-interactively

Usage: codex exec [OPTIONS] [PROMPT]
       codex exec [OPTIONS] <COMMAND> [ARGS]

Commands:
  resume  Resume a previous session by id or pick the most recent with --last
  fork    Fork a previous session by id into a new session
  review  Run a code review against the current repository
  help    Print this message or the help of the given subcommand(s)

Arguments:
  [PROMPT]
          Initial instructions for the agent. If not provided as an argument (or if `-` is used),
          instructions are read from stdin. If stdin is piped and a prompt is also provided, stdin
          is appended as a `<stdin>` block

Options:
  -c, --config <key=value>
          Override a configuration value that would otherwise be loaded from `~/.codex/config.toml`.
          Use a dotted path (`foo.bar.baz`) to override nested values. The `value` portion is parsed
          as TOML. If it fails to parse as TOML, the raw string is used as a literal.
          
          Examples: - `-c model="o3"` - `-c 'sandbox_permissions=["disk-full-read-access"]'` - `-c
          shell_environment_policy.inherit=all`

      --enable <FEATURE>
          Enable a feature (repeatable). Equivalent to `-c features.<name>=true`

      --disable <FEATURE>
          Disable a feature (repeatable). Equivalent to `-c features.<name>=false`

      --remote <ADDR>
          Connect to an existing app server. Explicit --model and -c model_reasoning_effort
          overrides update the remote thread for this turn and subsequent turns; omitted settings
          are inherited from the server

      --remote-auth-token-env <ENV_VAR>
          Environment variable containing the remote WebSocket bearer token

      --strict-config
          Error out when config.toml contains fields that are not recognized by this version of
          Codex

  -i, --image <FILE>...
          Optional image(s) to attach to the initial prompt

  -m, --model <MODEL>
          Model the agent should use

      --oss
          Use open-source provider

      --local-provider <OSS_PROVIDER>
          Specify which local provider to use (lmstudio or ollama). If not specified with --oss,
          will use config default or show selection

  -p, --profile <CONFIG_PROFILE_V2>
          Layer $CODEX_HOME/<name>.config.toml on top of the base user config

  -s, --sandbox <SANDBOX_MODE>
          Select the sandbox policy to use when executing model-generated shell commands
          
          [possible values: read-only, workspace-write, danger-full-access]

      --approve-for-me
          Route approval requests through automatic review using the workspace-write sandbox

      --dangerously-bypass-approvals-and-sandbox
          Skip all confirmation prompts and execute commands without sandboxing. EXTREMELY
          DANGEROUS. Intended solely for running in environments that are externally sandboxed

      --dangerously-bypass-hook-trust
          Run enabled hooks without requiring persisted hook trust for this invocation. DANGEROUS.
          Intended only for automation that already vets hook sources

  -C, --cd <DIR>
          Tell the agent to use the specified directory as its working root

      --worktree
          Run the session in a new managed Git worktree

      --add-dir <DIR>
          Additional directories that should be writable alongside the primary workspace

      --thread-source <SOURCE>
          Source classification for newly created or forked threads

      --cyber-access-program <PROGRAM>
          Request an experimental Cyber access program for this turn (OpenAI provider only). Omit to
          use server defaults. Not supported with review; fork requires a prompt
          
          [possible values: standard, daybreak_blue, daybreak_red]

      --skip-git-repo-check
          Allow running Codex outside a Git repository

      --trust
          Save trust for this project and future chats, including MCP commands outside the sandbox.
          Persists even with --ephemeral. Does not override an explicitly untrusted project

      --ephemeral
          Run without persisting session files to disk

      --ignore-user-config
          Do not load `$CODEX_HOME/config.toml`; auth still uses `CODEX_HOME`

      --ignore-rules
          Do not load user or project execpolicy `.rules` files

      --output-schema <FILE>
          Path to a JSON Schema file describing the model's final response shape

      --color <COLOR>
          Specifies color settings for use in the output
          
          [default: auto]
          [possible values: always, never, auto]

      --json
          Print events to stdout as JSONL

  -o, --output-last-message <FILE>
          Specifies file where the last message from the agent should be written

  -h, --help
          Print help (see a summary with '-h')

  -V, --version
          Print version
```

### `codex debug --help` (exit 0)

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
Debugging tools

Usage: codex debug [OPTIONS] <COMMAND>

Commands:
  models        Render the raw model catalog as JSON
  app-server    Tooling: helps debug the app server
  prompt-input  Render the model-visible prompt input list as JSON
  help          Print this message or the help of the given subcommand(s)

Options:
  -c, --config <key=value>
          Override a configuration value that would otherwise be loaded from `~/.codex/config.toml`.
          Use a dotted path (`foo.bar.baz`) to override nested values. The `value` portion is parsed
          as TOML. If it fails to parse as TOML, the raw string is used as a literal.
          
          Examples: - `-c model="o3"` - `-c 'sandbox_permissions=["disk-full-read-access"]'` - `-c
          shell_environment_policy.inherit=all`

      --enable <FEATURE>
          Enable a feature (repeatable). Equivalent to `-c features.<name>=true`

      --disable <FEATURE>
          Disable a feature (repeatable). Equivalent to `-c features.<name>=false`

  -h, --help
          Print help (see a summary with '-h')
```

### `codex doctor --help` (exit 0)

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
Diagnose local Codex installation, config, auth, and runtime health

Usage: codex doctor [OPTIONS]

Options:
  -c, --config <key=value>
          Override a configuration value that would otherwise be loaded from `~/.codex/config.toml`.
          Use a dotted path (`foo.bar.baz`) to override nested values. The `value` portion is parsed
          as TOML. If it fails to parse as TOML, the raw string is used as a literal.
          
          Examples: - `-c model="o3"` - `-c 'sandbox_permissions=["disk-full-read-access"]'` - `-c
          shell_environment_policy.inherit=all`

      --enable <FEATURE>
          Enable a feature (repeatable). Equivalent to `-c features.<name>=true`

      --json
          Emit a redacted machine-readable report

      --disable <FEATURE>
          Disable a feature (repeatable). Equivalent to `-c features.<name>=false`

      --network-only
          Run config, network environment, provider HTTP, and Responses WebSocket checks

      --summary
          Only show grouped check rows and the final count summary

      --all
          Expand long lists in detailed human output

      --no-color
          Disable ANSI color in human output

      --ascii
          Use ASCII status labels and separators in human output

  -h, --help
          Print help (see a summary with '-h')
```

### `codex debug prompt-input --help` (exit 0)

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
Render the model-visible prompt input list as JSON

Usage: codex debug prompt-input [OPTIONS] [PROMPT]

Arguments:
  [PROMPT]
          Optional user prompt to append after session context

Options:
  -c, --config <key=value>
          Override a configuration value that would otherwise be loaded from `~/.codex/config.toml`.
          Use a dotted path (`foo.bar.baz`) to override nested values. The `value` portion is parsed
          as TOML. If it fails to parse as TOML, the raw string is used as a literal.
          
          Examples: - `-c model="o3"` - `-c 'sandbox_permissions=["disk-full-read-access"]'` - `-c
          shell_environment_policy.inherit=all`

  -i, --image <FILE>...
          Optional image(s) to attach to the user prompt

      --enable <FEATURE>
          Enable a feature (repeatable). Equivalent to `-c features.<name>=true`

      --disable <FEATURE>
          Disable a feature (repeatable). Equivalent to `-c features.<name>=false`

  -h, --help
          Print help (see a summary with '-h')
```

### `codex debug prompt-input` (exit 1)

```text
WARNING: proceeding, even though we could not create PATH aliases: Operation not permitted (os error 1)
Error: Operation not permitted (os error 1)
```
