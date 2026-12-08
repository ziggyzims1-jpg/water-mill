# Other agents (Codex): what assumes Claude Code, and the smallest seam

Bead `water-mill-r3j.11`. Written 2026-12-08. Method and exact commands: `2026-12-08-other-agents-codex-method.md`.
This is a written answer. Nothing in `watermill/`, `canon/`, `.claude/` or the docs was changed.

## Words used here

- **Bead**: one unit of work in the `bd` issue tracker.
- **Crew**: four agent roles that take a bead from code to merge. Millstone writes the change and opens the pull request. Bolter reviews it against the repo's coding standards and only reports. Sluice reviews it against the bead and may push fixes. Tailrace verifies in CI, merges and closes the bead.
- **Orchestrator**: the top-level session that starts the four crew members one after another and reads their reports.
- **Engine**: the unattended runner, `watermill run`. It claims a bead, starts an agent command, then checks the result itself.
- **Gate**: the command named `commands.gate` in each project's contract. In this repository it is `make verify`. **Fence**: a list of paths an agent must not change, checked against the diff.
- **Handoff**: a short note an agent writes at sign-off. **Canon**: the one master copy of files shared by every project; `watermill sync` copies it out.
- **Workshop**: the parent folder that holds every project checkout on the owner's laptop. `watermill sync workshop` writes canon into it directly, on a laptop only.
- **Context graph**: the findings (`knowledge/findings.jsonl`) plus the run and task logs. Agents query it with `recall`; it is never loaded whole.
- **Meter**: `watermill/meter.py`, which reads cost and text out of the agent's output.
- **Seam**: the one place where a part can be swapped without changing the code around it. Here: the place where a second agent could plug in.

## What was read, and what was not (read this first)

Commit read in this repository: `ac580f3e06e8ed16408d7c6eb195f78cc9a4e566` (main, 2026-12-08).

Codex version read: the `main` branch of `openai/codex`, 2026-12-08. The npm registry gives no commit for a release (`gitHead` is absent from `https://registry.npmjs.org/@openai/codex/latest`, which reports version `0.174.0`, published 2026-12-04). The git tag `rust-v0.174.0` does resolve on `raw.githubusercontent.com`. The review re-opened the sources below at that tag on 2026-12-08: every claim here holds there too, except where a line says "(main only)". A reader who wants a fixed version should use `https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/` in place of `B`.

**The Codex documentation site could not be reached.** Every page of `developers.openai.com` failed from this session: the network proxy refused the host (HTTP 403 from the proxy; the tool said the host is outside the session's allowed domains). The same was true of `chatgpt.com`, `platform.openai.com`, `help.openai.com`, `openai.com`, `github.com` and `api.github.com` (403), and of every third-party mirror or blog I tried.

What I could reach was `raw.githubusercontent.com` (files in the `openai/codex` repository on its `main` branch) and the npm registry. So every Codex claim below is one of:

- **[src]**: read in Codex's own source code or generated schema on `main`, 2026-12-08. This is Codex's own current code, not its documentation. Code can be ahead of, behind, or different from what the docs promise.
- **[stub]**: read in a file under `docs/` in that repository. These are one-line pointers to `developers.openai.com`. They carry no facts except the page names.
- **[search]**: read through a search result on 2026-12-08, page not opened directly. This is weaker than a page read: it is a search engine's summary of a documentation page, and the page itself was not seen. Each such line names the page.
- **to be tried**: nobody has run it. **Nothing here says that something works in Codex.** "The source says" means a file says so. It does not mean the behaviour has been seen.

I also had no OpenAI account and did not install or run Codex. Everything that needs a running Codex is marked "to be tried".

Sources (all read 2026-12-08). Base URL `B` = `https://raw.githubusercontent.com/openai/codex/main/`:

| Tag | URL |
|---|---|
| S1 | `B`codex-rs/core/src/agents_md.rs |
| S2 | `B`codex-rs/core/config.schema.json |
| S3 | `B`codex-rs/exec/src/cli.rs |
| S4 | `B`codex-rs/exec/src/exec_events.rs |
| S5 | `B`codex-rs/utils/cli/src/shared_options.rs |
| S6 | `B`codex-rs/utils/cli/src/cloud_options.rs |
| S7 | `B`codex-rs/hooks/src/lib.rs |
| S8 | `B`codex-rs/hooks/schema/generated/pre-tool-use.command.input.schema.json and `...pre-tool-use.command.output.schema.json` |
| S9 | `B`codex-rs/hooks/schema/generated/session-start.command.input.schema.json and `...session-start.command.output.schema.json` |
| S10 | `B`codex-rs/hooks/src/events/pre_tool_use.rs |
| S11 | `B`codex-rs/hooks/src/schema.rs (a Bash example at lines 1252-1274) |
| S12 | `B`codex-rs/hooks/src/engine/discovery.rs |
| S13 | `B`codex-rs/core/src/spawn.rs, `B`codex-rs/core/src/exec_env.rs, `B`codex-rs/protocol/src/shell_environment.rs |
| S14 | `B`codex-rs/skills/src/interface.rs, `B`codex-rs/skills/src/parser.rs, `B`codex-rs/skills/src/lib.rs, `B`codex-rs/core/src/skills.rs (the `user`, `repo`, `admin` scopes) |
| S15 | `B`codex-rs/cli/src/main.rs and `B`codex-rs/tui/src/slash_command.rs |
| S16 | `B`docs/agents_md.md, docs/config.md, docs/exec.md, docs/sandbox.md, docs/skills.md (stubs) and `B`README.md |
| S17 | `B`sdk/typescript/README.md |
| S18 | https://registry.npmjs.org/@openai/codex (latest stable 0.174.0, published 2026-12-04) |
| S19 | `https://raw.githubusercontent.com/openai/codex/rust-v0.174.0/codex-rs/utils/cli/src/config_override.rs` (added in review, read 2026-12-08) |
| G1 | `https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/` hooks/index.md, hooks/reference.md, cli/headless.md, cli/gemini-md.md, cli/skills.md, core/subagents.md (the other agent, section 5) |

### Pages not reached

- All of `developers.openai.com/codex/...`: the AGENTS.md guide (`/codex/guides/agents-md`), hooks (`/codex/hooks`), skills (`/codex/skills`), non-interactive mode (`/codex/noninteractive`), security (`/codex/security`, the approvals and sandbox page), config pages (`/codex/config-basic`, `config-advanced`, `config-reference`, `config-sample`), exec policy, CLI features, and everything about Codex cloud / Codex web. The page names come from the stubs [stub] S16.
- `chatgpt.com/codex` (the cloud agent's own page), `github.com/openai/codex/releases` (changelog), `learn.chatgpt.com`, third-party mirrors, docs.rs, and blog posts.

What could therefore **not** be established at all:

1. Anything about **Codex cloud / Codex web**: how its environment is set up, what network it has, whether it can push a branch or open a pull request, and how a script could detect it. Only the CLI's `--cloud` and `--env ENV_ID` flags are in the source (S6).
2. The **official wording** on what a hook can intercept. [search] Read through a search result on 2026-12-08, page not opened directly: https://developers.openai.com/codex/hooks and a GitHub issue, https://github.com/openai/codex/issues/14882. The summary disagreed with itself. One source said PreToolUse covers Bash, patch edits and MCP calls; another said only Bash. A third said some shell paths (`unified_exec`) are not intercepted. **Unverified.**
3. **Whether Codex reads `.claude/skills/`.** [search] https://developers.openai.com/codex/skills, read through a search result on 2026-12-08, page not opened directly: the summary says Codex reads repo skills from `.agents/skills` in every folder from the working directory up to the repository root, and personal skills from `$HOME/.agents/skills`. It says nothing about `.claude/skills/`. The source read did not show the folder name either (S14).
4. Whether Codex has **markdown subagent definition files** like Claude Code's. The source shows roles in `config.toml` (below), not markdown files.
5. How **cost** is shown to a user in the interface or on a plan page. The JSONL output carries token counts, no dollars (below).
7. The **exit codes** of `codex exec`, beyond `exit(1)` on failure paths in the source.

One web search was tried for items 1, 3, 4, 5 and 7 on 2026-12-08. It settled part of item 3 only (above). It returned nothing on exit codes, cost display, markdown agent files or Codex cloud.
6. Rate limits, plan quotas and login (an account is needed to run anything).

## 1. Every place that assumes Claude Code

Line numbers are in this repository at `ac580f3`. The four crew definitions in `.claude/agents/` are rendered copies of `canon/common/.claude/agents/`, with one extra header line, so each master's line number is one less.

### 1A. The crew route (the four roles, their skills, hooks and scripts)

| Id | What | Where | The Claude Code assumption |
|---|---|---|---|
| C1 | Subagent definition format | `.claude/agents/{millstone,bolter,sluice,tailrace}.md` lines 1-5; masters `canon/common/.claude/agents/*.md` | Markdown file with YAML frontmatter `name`, `description`, `model` (a Claude Code model alias; two values are used). No `tools:` line, so every tool is inherited. The file is Claude Code's subagent format. |
| C2 | Dispatch by an orchestrator session | `docs/AI.md:145` ("the top-level Claude Code session"); `docs/AI.md:27-28`; `watermill/sessionlog.py` docstring (dispatch names like `millstone-ng1`) | The orchestrator starts crew members as subagents with Claude Code's Agent tool and reads their run files. There is no engine code that dispatches the crew. |
| C3 | `<scratchpad>` directory | millstone:12, bolter:19, sluice:19, tailrace:17 | "the session scratchpad directory" is a Claude Code system-prompt concept. Worktrees are created there, outside the repo. |
| C4 | `CLAUDE.md` as the instruction file | millstone:17 (`Read $WT/CLAUDE.md and the CLAUDE.md of every subfolder`); root `CLAUDE.md`; `canon/workshop/CLAUDE.md` | Claude Code loads `CLAUDE.md` by itself. Codex's file is `AGENTS.md`. In this repo `AGENTS.md` holds only the `bd` blocks. |
| C5 | Permission-denial rule | millstone:43, bolter:59, sluice:49, tailrace:57 ("the permission system or the auto-mode classifier denies a command") | Names Claude Code's permission system and its auto-mode classifier. |
| C6 | Cloud-mode block | millstone:45-57, bolter:47-55, sluice:33-45, tailrace:30-52 | Gated on `CLAUDE_CODE_REMOTE` being `true`. Inside it: C6a GitHub REST only, no `gh pr`, no GraphQL (Claude Code cloud's proxy returns 403); C6b only the session's own `claude/...` branch may be pushed; C6c every `bd` call prefixed `BD_DOLT_AUTO_PUSH=false`; C6d handoffs staged in `$STAGE` outside the worktree; C6e no docs-only push while a PR is open (CI minutes); C6f `$WM` may be absent. C6a to C6c are facts about Claude Code's cloud container. C6d and C6e are mill policy that happens to be written for it. |
| C7 | Run recording | millstone:61 and :66; bolter:18 and :27; sluice:30; tailrace:27 (`agents whoami`, `agents record --transcript auto --run-tag`) | Finds the agent's own Claude Code transcript (see E8, E9). |
| C8 | Commit trailers | millstone:63; sluice:24; tailrace:19 | A trailer naming a Claude model, as Claude Code adds. Not wrong in Codex, just misleading. |
| C9 | Skills | `.claude/skills/<name>/SKILL.md` plus `agents/openai.yaml` (11 skills and a licence file); copied by `watermill/sync.py:587-589` | The folder is `.claude/skills/`. The `agents/openai.yaml` files are upstream's and already name OpenAI's interface file (see 2.7). |
| C10 | The git guardrail hook | `canon/settings.managed.json:3-12`; `.claude/settings.json:15-24`; `.claude/hooks/block-dangerous-git.py` (input read at line 180-181, deny output at 188-191) | A Claude Code `PreToolUse` hook on `Bash`. The command string uses `$CLAUDE_PROJECT_DIR`. It reads `payload["tool_input"]["command"]` and prints `hookSpecificOutput.permissionDecision: "deny"`. |
| C11 | The SessionStart hook | `.claude/settings.json:3-12`; `scripts/session-start.sh:6-24, 66, 89`; `scripts/session_start_merge.py:43-60` | Claude Code `SessionStart` event, command uses `$CLAUDE_PROJECT_DIR`. Output is one JSON object with `hookSpecificOutput.additionalContext` and `systemMessage`. Calls `bd prime --hook-json`, which is bd's output for Claude's hook shape. |
| C12 | Settings merge | `watermill/sync.py:15, 25, 60-61`; `canon/settings.managed.json`; `.claude/watermill-managed.json` | Canon merges only `hooks` and `permissions` into each repo's `.claude/settings.json`. One allow entry (for `bin/watermill remember`) is in `.claude/settings.json`. |
| C13 | Cloud setup script | `scripts/cloud-setup.sh:19, 35` (`CLAUDE_CODE_REMOTE`), `:71-80` (`CLAUDE_ENV_FILE` carries `BD_DOLT_AUTO_PUSH=false` into later commands) | Both variables are Claude Code's. |
| C14 | Workshop sync | `watermill/sync.py:508-520`, `canon/workshop/CLAUDE.md` | Targets a `.claude` folder; skipped when `CLAUDE_CODE_REMOTE` is `true`. |
| C15 | The mill-board mod | `mods/mill-board/` (`README.md:1`, `hooks/register.tsx:309` names `mcp__mill-board__*`) | A Claude Code mod (panes, usage line). Draws only in a local Claude Code session. |
| C16 | Docs that tell a person to use Claude Code | `docs/AI.md` (10 mentions: lines 27, 37, 47, 112, 145, 266, 324, 584, 822), `docs/TRIAL.md:266, 286, 300`, `docs/OBSERVABILITY.md:108, 148, 307`, `docs/KNOWLEDGE.md:346, 355` (the `--mcp-config` / `--allowedTools` wiring, added in review), `CONTEXT.md:232, 236`, root `CLAUDE.md` (cloud setup paragraph) | Describe the mill as run from Claude Code sessions. |
| C17 | What `bd` itself wrote for Codex | `.codex/hooks.json` (4 hooks), `.codex/config.toml` (`[features] hooks = true`), `AGENTS.md` lines 106-128 ("BEGIN BEADS CODEX SETUP") | Not an assumption about Claude Code. This is the one place the repo is already shaped for Codex (see 2.3 and 2.11). |
| C18 | The bead-sync workflow (added in review) | `.github/workflows/beads-sync.yml:2, 12` (runs on pushes to `claude/**`), `scripts/beads_merge.py:6, 14`; masters `canon/project/.github/workflows/beads-sync.yml`, `canon/project/scripts/beads_merge.py` | Bead changes reach main only from a branch named `claude/...`, because that is the only branch a Claude Code cloud session may push. A branch with another name is not synced. |

### 1B. The engine route (`watermill run`, run records, trial)

| Id | What | Where | The Claude Code assumption |
|---|---|---|---|
| E1 | Default agent command | `watermill/agent.py:33` `claude -p --output-format json --permission-mode acceptEdits`; `watermill/cli.py:1360` (`doctor --agent` default `claude`), `:1378` (`run --agent`), `:1625-1627` (substituted default), `:410` (passed to Engine) | `claude`, its print flag, its JSON flag and its permission-mode name. `--agent` accepts any command string, so this is a default, not a lock. |
| E2 | Prompt on stdin | `watermill/agent.py:238-244` (`stdin_text=prompt`) | Generic: any agent that reads a prompt from stdin. The source (S3) says Codex's exec reads stdin when no prompt is given as an argument; to be tried. |
| E3 | The meter | `watermill/meter.py:31` (`total_cost_usd`, `cost_usd`, `total_cost`, `usd_cost`), `:33` (text keys `result`, `text`, `output`, `content`, `message`), `:35` (`is_error`, `error`), `:82-` (`--output-format json` is one object, `stream-json` is lines), `:130` | Cost and the final text come from the keys Claude Code prints. With no cost key the reading is `cost_cents=None`. |
| E4 | Escalation and the verdict text | `watermill/engine.py:339` (`outcome.escalated`), `meter.py` `Reading.escalated` (the word `ESCALATE` at a line start in the final text) | Depends on E3 finding the agent's final message. If the text is empty the escalation is never seen. |
| E5 | The spend and unmetered caps | `watermill/caps.py:37` (`max_unmetered_tasks` 3), `:146-150` (halt when `tally.unmetered >= 3`), `engine.py:122-125` (`under_counted`) | A run with no readable cost stops after 3 tasks: "meter stopped". By design. |
| E6 | Offering the recall tool | `watermill/engine.py:379-420` (`_recall_args`; the return value is `--mcp-config <file> --allowedTools mcp__watermill__recall,...detail,...propose`), `watermill/mcp.py:51` (`SERVER_NAME`), `:307-316` (`config_document`: `{"mcpServers": {"watermill": {"command", "args"}}}`) | The flags, the JSON file shape and the `mcp__<server>__<tool>` tool names are Claude Code's. The server itself (`mcp.py`) is plain MCP over stdio and is agent-neutral. |
| E7 | Preflight | `watermill/preflight.py:243-246` (`_required_tools`: first word of `--agent` must be on `PATH`) | Generic. Works for any command. |
| E8 | Reading transcripts | `watermill/sessionlog.py:1-40` (shape of Claude Code transcript lines), `:95` (`~/.claude/projects`), `:241-242` (`.claude/worktrees` path), `:451-` (finding one's own transcript from `CLAUDE_CODE_SESSION_ID`), `cli.py:1571, 1598` (`--sessions-dir` help) | Reads Claude Code's transcript files for tokens, models and timing, with a metadata-only whitelist. |
| E9 | Recording a run | `watermill/recorded.py`; `cli.py:1047` (`agents whoami`), `:1105-1111` (`--transcript auto` uses `os.environ["CLAUDE_CODE_SESSION_ID"]`), `:1551-1553, 1596` | `agents record` writes the flags (bead, role, verdict, PR) with or without a transcript. Only the transcript part is Claude Code's. |
| E10 | The trial harness | `watermill/trial.py:199, 588, 1261` (`CLAUDE_CODE_SESSION_ID`), `:777` (brief text: the session branch starts with `claude/`), `:913` (`co-authored-by: claude`); `cli.py:1109, 1211` | Reads Claude Code sessions and PRs for the crew-versus-default trial. A reader, never part of a run. |
| E11 | Hook-file check in sync | `watermill/sync.py:36, 545-550` (`HOOK_FILE_RE` finds `$CLAUDE_PROJECT_DIR/...` paths in the merged hooks) | Checks hook commands only if they use that variable. |
| E12 | Where cloud behaviour is switched | `watermill/sync.py:510`, `cli.py:1211` | `CLAUDE_CODE_REMOTE == "true"`. |
| E13 | Token prices (added in review) | `watermill/pricing.py:53-70` (a table of Claude model ids and their prices), used by `agentlog.py:85, 140`, `agentcompare.py`, `trial.py:879` | Prices only Claude models. A Codex run would get no estimate. It also sets a precedent for 3A: the estimate is a separate field (`detail.cost_usd_est`, listed in `fields_inferred`), never written into the stated cost. |

Not an assumption (checked): `watermill/agentlog.py`, `ledger.py`, `tasklog.py`, `knowledge.py`, `recall.py`, `queue.py`, `gitwork.py`. They do not name Claude Code. The `agents.jsonl` record has `agent_kind` and a free `model` field (E8 fills it from Claude transcripts). `agentcompare.py` and `shipper.py` sort records by kinds such as `subagent:<type>` that come from Claude Code transcripts (E8); they are readers and change nothing in a run.

One thing I **ran**, not only read: I fed `meter.read` three made-up outputs, built by hand from the Codex JSONL event schema (S4) and Gemini's documented JSON shape (G1). They are not real agent output. Results:

- A Codex-shaped successful run (`thread.started`, `item.completed` with an `agent_message` containing the word `ESCALATE`, `turn.completed` with `usage`): `cost_cents=None`, `text=''`, `reported_error=False`. **The escalation is not seen** (E4), and the run counts as unmetered (E5).
- A Codex-shaped failed run (`turn.failed` with an `error` object): `reported_error=True`, no cost, no text.
- A Gemini-shaped object `{"response": "...", "stats": {...}}`: `cost_cents=None`, `text=''` (`response` is not one of the text keys).

So with another agent the meter reads less, it does not crash. That is what the code's own comment promises.

## 2. Does Codex have an equivalent? (Codex's source read 2026-12-08, not its documentation)

Each item says what the source says, with its tag. "Equivalent" means a feature with the same job, not the same format.

### 2.1 Instruction files (C4, C17)

- [src] S1 header: Codex loads `AGENTS.md`. It finds the project root by walking up from the working directory until a root marker is found (default marker `.git`), then concatenates every `AGENTS.md` from the root down to the working directory, "in that order", and does "**not** walk past the project root".
- [src] S1: the names tried in a directory are, in order, `AGENTS.override.md` ("Preferred local override"), `AGENTS.md`, then any `project_doc_fallback_filenames`. A user-level file and a project file are joined with a `--- project-doc ---` separator.
- [src] S2: `project_doc_max_bytes` default **32768** ("Maximum total bytes of project instruction content across all selected environments"). `project_doc_fallback_filenames`: "Ordered list of fallback filenames to look for when AGENTS.md is missing." `project_root_markers`: "Defaults to [".git"] when unset."
- [src] S1 line 67: if the project is untrusted, or the max is 0, no project instructions are loaded at all.
- [stub] https://raw.githubusercontent.com/openai/codex/main/docs/agents_md.md points to https://developers.openai.com/codex/guides/agents-md (not reached).
- [src] S1 lines 258-272 and 287-366 (`candidate_filenames`, `batched_instruction_paths`; added in review): in each folder the names are tried in order and the first file found is taken. The rest are skipped in that folder.
- **What this means here.** Codex does not read `CLAUDE.md` by name. This repo has an `AGENTS.md` (bd's blocks only). So by the source, `CLAUDE.md` set as a fallback name would be skipped in the root folder. The real instructions are in `CLAUDE.md`. To be tried: an `AGENTS.md` line that tells the agent to read `CLAUDE.md`. No include syntax was found.
- The 32 KiB budget: root `CLAUDE.md` is 21,196 bytes and `AGENTS.md` is 5,926 bytes. Together that is 27,122 of 32,768, so pointing the agent at `CLAUDE.md` by inclusion is not possible; it must be read as a file by the agent.

### 2.2 Subagents and custom agent definitions (C1, C2)

- [src] S4: the JSONL event type `collab_tool_call` has tools `spawn_agent`, `send_input`, `wait`, `close_agent`. So Codex has a multi-agent feature whose tool calls appear in the event stream.
- [src] S2 `agents` table: `enabled` ("Whether multi-agent tools are enabled. Defaults to true"), `max_concurrent_threads_per_session`, `max_depth`, `default_subagent_model`, `default_subagent_reasoning_effort`, and named **roles**: each has `description`, `config_file` ("Path to a role-specific config layer. Relative paths are resolved relative to the `config.toml` that defines them.") and `nickname_candidates`.
- [src] S15: a `codex agents` command exists ("Open the agent command center to browse and switch sessions").
- **No markdown-with-frontmatter agent file was found in the source I read.** A Codex role is a `config.toml` entry that points to a config layer. Whether a role's config layer can carry a long instruction text (the schema has a top-level `developer_instructions` setting) is **to be tried**.
- Verdict: an equivalent exists (roles plus multi-agent tools), but not the same file format. The four `.claude/agents/*.md` files would not be loaded as they are.

### 2.3 Hooks (C10, C11, C17)

- [src] S7: hook event names in Codex's own list: `PreModelRequest`, `PostModelRequest`, `PreToolUse`, `PermissionRequest`, `PostToolUse`, `PreCompact`, `PostCompact`, `SessionStart`, `SessionEnd`, `UserPromptSubmit`, `SubagentStart`, `SubagentStop`, `Stop`, `Interrupt` (14). Nine take a `matcher`.
- [src] S8, S11: the PreToolUse input is JSON on stdin with `session_id`, `cwd`, `hook_event_name`, `model`, `permission_mode`, `tool_name`, `tool_input`, `tool_use_id`, `transcript_path`. S11's own test uses `"tool_name": "Bash"` and `"tool_input": {"command": "echo hello"}`; S10 uses the matcher `^Bash$` (a regular expression).
- [src] S8, S10: **the source says a PreToolUse hook can block.** Output `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "..."}}` is turned into a block (S10 test `permission_decision_deny_blocks_processing`). An older `{"decision": "block", "reason": "..."}` also blocks. Exit code 2 with a reason on stderr blocks; exit 2 without a reason is a hook failure. `permissionDecision` values are `allow`, `deny`, `ask`; S10 shows `allow` without `updatedInput` and `ask` being reported as unsupported. S10's test `unsupported_permission_decision_fails_open` says an unsupported decision lets the command run. So a guard must use `deny` or exit 2, never `ask`.
- [src] S8 (main only): the input schema on `main` has fields for an intercepted `apply_patch` and for MCP calls (`parent_tool_use_id`, `tool_target_is_remote`, `workspace_cwd`). They are absent at `rust-v0.174.0`. This hints that hook coverage is still changing; it does not settle it.
- [src] S2: `features.hooks` and `features.codex_hooks` are settings. This repo's `.codex/config.toml` sets `[features] hooks = true`. Whether hooks run without it is to be tried.
- [src] S9: SessionStart input has `source` (`startup`, `resume`, `clear`, `compact`, `fork`); output may carry `hookSpecificOutput.additionalContext`, `systemMessage`, `continue`, `stopReason`, `suppressOutput`.
- [src] S12: hooks load from `hooks.json` in a config folder (`config_folder.join("hooks.json")`), and from `[hooks]` in `config.toml` (S2 `HooksToml`). A hook has a trust state: an untrusted handler does not run unless `--dangerously-bypass-hook-trust` is given (S5: "Run enabled hooks without requiring persisted hook trust for this invocation. DANGEROUS."). `docs/config.md` [stub] adds that admins can set `allow_managed_hooks_only` in `requirements.toml`.
- **Reading the repo's own guard against that.** Our hook reads `payload["tool_input"]["command"]` and prints the `permissionDecision: "deny"` shape. The source (S8, S10) names the same fields; to be tried. Differences:
  - (a) its command line uses `$CLAUDE_PROJECT_DIR`, and no equivalent variable was found in the Codex source read;
  - (b) hook trust must be given by a person once;
  - (c) whether PreToolUse sees every shell path is **unverified** (search summary only, section "Pages not reached" 2).
- **bd's claim, checked.** `AGENTS.md` says "Codex 0.129.0+ can load Beads context automatically through native hooks; use `/hooks` to inspect or toggle them." In the source, `/hooks` exists (S15, `SlashCommand::Hooks`, "view and manage lifecycle hooks"). The four events in `.codex/hooks.json` (`SessionStart`, `UserPromptSubmit`, `PreCompact`, `PostCompact`) all exist in S7. The matchers `startup|resume|clear` and `manual|auto` match the SessionStart sources and compaction triggers in S9. npm shows 0.129.0 published 2026-05-07 and 0.174.0 stable on 2026-12-04 (S18). I did not verify that 0.129.0 was the first version with hooks.
- Verdict: **the source shows an equivalent, and its JSON is very close to Claude Code's.** Not run.

### 2.4 Skills (C9)

- [src] S14: a skill is a directory with `SKILL.md`; the frontmatter is parsed for `name`, `description` and `metadata.short-description`; `name` is capped at 64 characters, `description` at 1024. A skill's interface file is `agents/openai.yaml` with `display_name`, `short_description`, `icon_small`, `icon_large`, `brand_color`, `default_prompt`. Skills have a scope: user, repo, system, admin (`SkillScope` in `core/src/skills.rs`; "system" added in review). Config can turn a skill on or off by name or path (S2 `skills.config`). `skills.max_context_tokens` limits the catalogue (default 2% of the context window, capped at 10,000).
- **Not established from the source:** which repo directory holds repo skills. bd's `AGENTS.md` says `.agents/skills/beads/SKILL.md`; Gemini's docs name `.agents/skills/` as a shared alias (G1). The path was not seen in the Codex source read.
- [search] https://developers.openai.com/codex/skills, read through a search result on 2026-12-08, page not opened directly: repo skills live in `.agents/skills`, scanned in every folder from the working directory up to the repository root. Nothing was said about `.claude/skills/`.
- The repo's 11 skills already have both `SKILL.md` and `agents/openai.yaml`, so the file formats look compatible by reading. Where Codex looks for them is **to be tried**.
- [stub] https://developers.openai.com/codex/skills not reached.

### 2.5 MCP servers and tool allow-lists (E6)

- [src] S2 `mcp_servers`: a table of servers with `command`, `args`, `env`, `cwd`, `url`, `enabled`, `required`, `startup_timeout_sec`, `tool_timeout_sec`, and **`enabled_tools`** and **`disabled_tools`** ("Explicit deny-list of tools. These tools are removed after applying `enabled_tools`."), plus per-tool `approval_mode` (`auto`, `prompt`, `writes`, `approve`).
- [src] S3, S5: the exec command takes config overrides (the source builds strings like `approval_policy="on-request"` as overrides).
- [src] S19 (added in review): the flag is `-c key=value`. The key is a dotted path into `config.toml`, and the value is parsed as TOML.
- [src] S15: `codex mcp` manages servers.
- **So the source suggests the equivalent of `--mcp-config` plus `--allowedTools`** is a `[mcp_servers.watermill]` entry plus `enabled_tools = ["recall", "detail", "propose"]`, placed in `config.toml` or passed with `-c`. Tool names would be Codex's own, not `mcp__watermill__recall`. Our server (`watermill/mcp.py`) speaks standard MCP over stdio and needs no change. **To be tried.**

### 2.6 Non-interactive mode (E1, E2)

- [src] S3: `codex exec [OPTIONS] [PROMPT]`. "If not provided as an argument (or if `-` is used), instructions are read from stdin. If stdin is piped and a prompt is also provided, stdin is appended as a `<stdin>` block."
- [src] S3: `--json` ("Print events to stdout as JSONL"), `-o`/`--output-last-message FILE`, `--output-schema FILE` ("Path to a JSON Schema file describing the model's final response shape"), `--skip-git-repo-check`, `--ephemeral` ("Run without persisting session files to disk"), `--ignore-user-config`, `--ignore-rules`, `--strict-config`, subcommands `resume`, `fork`, `review`.
- [src] S5: `-m/--model`, `-p/--profile`, `-s/--sandbox`, `-C/--cd`, `--add-dir`, `--worktree` ("Run the session in a new managed Git worktree"), `--dangerously-bypass-approvals-and-sandbox` (alias `--yolo`, "EXTREMELY DANGEROUS. Intended solely for running in environments that are externally sandboxed"), `--approve-for-me`.
- [src] S4: the JSONL events are `thread.started` (with `thread_id`), `turn.started`, `item.started`, `item.updated`, `item.completed`, `turn.completed` (with `usage`), `turn.failed` (with `error.message`), and `error`. Item types: `agent_message` (`text`, which "is a JSON string when structured output is requested"), `reasoning`, `command_execution` (`command`, `aggregated_output`, `exit_code`, `status`), `file_change`, `mcp_tool_call`, `collab_tool_call`, `web_search`, `todo_list`, `error`.
- [stub] https://developers.openai.com/codex/noninteractive not reached. [search] Read through a search result on 2026-12-08, page not opened directly: the summary gave the same flags and warned that third-party pages disagree on the event shape, so the **event shape here is from the source, not from the docs**.
- Exit codes: the source shows `exit(1)` on failure paths; I did not find a table of codes. Not established.
- Verdict: the source shows a close equivalent. The source (S3) says exec reads the prompt from stdin; to be tried with `agent.py:238-244`. The source also says the final message can be written to a file with `-o`; to be tried.

### 2.7 Cost and token use (E3, E5)

- [src] S4 `Usage`: `input_tokens`, `cached_input_tokens`, `cache_write_input_tokens`, `output_tokens`, `reasoning_output_tokens`, sent in each `turn.completed`. These are per turn.
- I searched the exec crate sources and the JSONL event processor for "cost", "usd" and "price": **no hit**. The SDK README (S17) shows `usage` in `turn.completed` and nothing about dollars.
- Verdict: **no dollar cost is reported in the JSONL stream.** Tokens are. The meter's candidate keys (`total_cost_usd` and three others) match nothing, so the cost is unknown, and the unmetered cap halts a run after 3 tasks (E5). A dollar figure would have to be computed from tokens and a price someone writes down. Prices were not read. The mill's own price table (`watermill/pricing.py`, E13) holds Claude prices only.

### 2.8 Approvals and sandbox (E1 `acceptEdits`; C5)

- [src] S2: `approval_policy` is `on-request` ("The model decides when to ask the user for approval"), `never` ("Never ask the user to approve commands. Failures are immediately returned to the model, and never escalated to the user for approval."), or a `granular` object. `sandbox_mode` is `read-only`, `workspace-write` or `danger-full-access`. `sandbox_workspace_write` has `network_access`, `writable_roots`, `exclude_tmpdir_env_var`, `exclude_slash_tmp`. There is also `approvals_reviewer` and an `auto_review` policy ("guardian auto-reviewer").
- [src] S13: a process started by a shell tool gets `CODEX_SANDBOX` set (the comment says "seatbelt" on macOS) and `CODEX_SANDBOX_NETWORK_DISABLED` when network is restricted.
- **Meaning for the mill.** The crew works in a git worktree outside the repo (C3), runs `git push` and `gh`, and so needs both write access outside the project folder and network. The default workspace-write sandbox may not allow either (the comment in S13 says network is restricted for a tool call under a restricted policy). To be tried: `--add-dir` / `writable_roots` for the worktree folder, `network_access`, or `--worktree`. The engine's current command (`--permission-mode acceptEdits`) maps to nothing exact: the closest reading is `--sandbox workspace-write` with `approval_policy="never"`, **to be tried**. The fence, gate and discard are what make an unattended run safe, not the agent's permission model (the comment at `agent.py:29-32` says so already).
- [stub] https://developers.openai.com/codex/security not reached.

### 2.9 Cloud tasks (C6, C13)

- [src] S6: `--cloud` ("Open the session on Codex Cloud") and `--env ENV_ID` ("Use this saved Cloud environment") exist on the CLI. With `--cloud`, "local provider, profile, permission, or worktree options" and most config overrides are refused. [src] S16 README: "Codex Web, go to chatgpt.com/codex".
- **Everything else is not established**: environment setup script, network allow-list, whether it can push a branch or open a PR, the PR it makes, how to detect it. The cloud-mode block of the crew files (C6) would need a Codex-cloud equivalent that I cannot write from what I read.

### 2.10 Environment variables a script can use to detect Codex (C6, C13, E9)

- [src] S13: in a shell that Codex starts for a tool call: `CODEX_SESSION_ID`, `CODEX_THREAD_ID`, `CODEX_TOOL_CALL_ID`, `CODEX_VERSION`, `CODEX_SANDBOX` (when sandboxed), `CODEX_SANDBOX_NETWORK_DISABLED` (when network is restricted), and `CODEX_PERMISSION_PROFILE`. `CODEX_HOME` is the home directory for config (S2).
- No `CODEX_PROJECT_DIR` and no `CODEX_REMOTE`-style variable was found. For hooks, the variables passed to the hook process were not read.
- To be tried: `CODEX_THREAD_ID` set means "inside a Codex tool shell". It does not say cloud versus laptop.

### 2.11 The statements in this repo's own Codex files

- `.codex/hooks.json` (bd 1.3.4's output): four hooks calling `bd codex-hook <Event>`. The event names and matchers are valid per S7 and S9 (2.3). I did not read what `bd codex-hook` does; that is bd's code, not Codex's.
- `AGENTS.md` mentions `.agents/skills/beads/SKILL.md` (project install) or `~/.agents/skills/beads/SKILL.md` (global). Not confirmed against Codex's source (2.4).

## 3. The smallest seam (a design; no code changes now)

Rules for both parts: env var names (`ZIMMY_URL`, `ZIMMY_API_KEY`, `CLAUDE_CODE_REMOTE`, `CLAUDE_CODE_SESSION_ID`), command names, the crew file names and the findings and ledger line formats stay exactly as they are. Everything Claude Code does today keeps doing it, pinned by the tests that already exist.

### 3A. Engine: one adapter per agent

Today four things are fixed to Claude Code: how to start it (E1), how to read cost and text (E3), how to offer the recall tool (E6) and how to find its transcript (E8, E9). An adapter is a small object with exactly those four jobs.

```
AgentAdapter
  name: str                       # "claude", "codex"
  default_command() -> str        # E1: today's DEFAULT_AGENT_COMMAND for "claude"
  tool_args(mcp_server_cmd, tool_names) -> str   # E6: the flags that offer recall
  read(raw_output) -> Reading     # E3: cost_cents, text, reported_error, parsed
  transcript_finder() -> optional # E8/E9 (separate, later)
```

Selection: the adapter is picked from the first word of the `--agent` string (`claude` or `codex`). Anything else gets a **generic adapter** that is today's behaviour exactly (the meter's candidate keys, no tool offered). Choosing the adapter needs no new contract key and no new env var. The price question in the `caps.py` row below may need one; that is an open choice for the owner (bead 3).

Functions that would change (all read-only for me now):

| File | Function | Change |
|---|---|---|
| `watermill/agent.py` | `DEFAULT_AGENT_COMMAND`, `invoke` (line 213-248) | `invoke` calls `adapter.read(result.tail)` instead of `read(...)`; the constant stays as the `claude` adapter's default. |
| `watermill/meter.py` | `read` (line ~100) | Stays as the Claude and generic reader. A second reader `read_codex_jsonl` is added next to it: take the last `item.completed` whose item type is `agent_message` as `text` (or read the `-o` file), set `reported_error` on `turn.failed` or `error`, sum `turn.completed` usage. |
| `watermill/engine.py` | `_recall_args` (lines 379-420) | The last line (`--mcp-config ... --allowedTools ...`) comes from `adapter.tool_args(...)`. For Codex it would be config overrides that define `mcp_servers.watermill` with `command`, `args` and `enabled_tools` (2.5). The config file written in the run's log directory (never in the project) stays. |
| `watermill/engine.py` | `Engine.__init__` (line 153-165), `run` (line 185-200) | Choose the adapter once from `agent_command`. |
| `watermill/cli.py` | `cmd_run` (1625-1627), `doctor --agent` (1360) | Default per adapter; `doctor` can say which adapter was chosen. |
| `watermill/preflight.py` | `_required_tools` | No change (already generic). |
| `watermill/caps.py` | `evaluate` (line 146) | **A decision first, then maybe a change.** Codex reports tokens, not dollars (2.7). Options for the owner: (1) a price per million tokens, given on the command line or in a new contract key, turned into an estimate by the adapter. A new contract key touches `watermill/contract.py`, because unknown keys are refused. (2) A token cap next to the spend cap. (3) Codex runs are supervised only. None is chosen here. Either way the unmetered cap still halts a run whose agent reports nothing, which is the right default. |

This touches `engine.py`, `preflight.py` (no), `caps.py` (maybe) and `gitwork.py` (no). `docs/SAFETY.md` must be read before any of it. Nothing here proposes a change to `engine.py` now. The rule to hold: **the adapter may make the reading more complete. It may never make a run look cheaper, safer or more finished than the checks after it say.** The verdict still comes from the fence, the commit check and the gate (`engine.py` `_verify`), never from the agent.

An estimate must never look like a reported cost (a design note, nothing decided). The mill already has a precedent: `pricing.py` keeps its estimate in a separate field (`detail.cost_usd_est`, listed in `fields_inferred`) and leaves the stated cost empty. The same rule would apply to the ledger: a Codex run's reported cost stays empty, and an estimate, if the owner wants one, is carried apart from it and named as an estimate. How to carry it without changing the ledger line format is for bead 6 to propose and the owner to approve.

Run records (E8-E10) are a later step and not needed to run: `agents record` already works without a transcript, so the adapter above does not depend on it.

### 3B. Crew: one definition that serves both

What each of the four `.claude/agents/<role>.md` files is today: mostly steps that are plain git, `gh`, `bd` and `watermill` commands, the same in any agent. The rest is harness material (the shares were not measured): frontmatter (C1), the scratchpad (C3), the denial rule (C5), the cloud-mode block (C6), run recording (C7), trailers (C8).

The smallest design, in three levels. Only level 0 is needed for r3j.12.

- **Level 0, no change to the files (r3j.12).** `docs/CODEX.md` points to the same `.claude/agents/<role>.md` and lists, step by step, what to do instead of each harness feature (the table in section 6). The person tells Codex to follow that file. Nothing is copied, so nothing can drift.
- **Level 1, mark the harness parts.** In each master (`canon/common/.claude/agents/<role>.md`), wrap each harness block in a pair of comment markers, for example `<!-- harness:claude-code --> ... <!-- /harness -->`, and add a one-line "Codex: do this instead" next to each. The file still works as is in Claude Code (comments are ignored). This is a canon change and ordinary `watermill sync`.
- **Level 2, render per harness.** `sync.py` renders two files from the same master. One is `.claude/agents/<role>.md`, its output unchanged. The other is a Codex form: `.codex/agents/<role>.md`, or a `config.toml` role entry plus `config_file` (2.2; **to be tried**). Both carry the same "managed by water-mill" header, and `watermill validate` checks both for drift. Only then does a crew change reach both harnesses with one edit.

The neutral parts to keep in every definition: the role steps, the handoff headings, the sign-off rules. The parts that must stay per harness: frontmatter, tool names, hook configuration, the cloud block.

Two small repairs make the hooks and scripts neutral without Codex. First, the hook command should not need `$CLAUDE_PROJECT_DIR`: a command that finds the repo root itself (for example with `git rev-parse --show-toplevel`) does not depend on either harness's variables; to be tried in Codex. Second, `scripts/session-start.sh` can be called from `.codex/hooks.json` as it is called from `.claude/settings.json`. Both are canon and sync changes (E11 needs the `HOOK_FILE_RE` check to understand the new form).

## 4. Follow-up beads to file

The orchestrator files these. Sizes: S = under half a day, M = a day, L = several days. "Person with Codex" means a person with an OpenAI account who runs Codex. "SAFETY" means it touches `engine.py`, `preflight.py`, `gitwork.py` or `caps.py` and needs `docs/SAFETY.md` first.

1. **Allow `developers.openai.com` and re-read the Codex docs, then amend this answer** (S; **deferred, label `owner`**; a person: the owner allows the host in the session network settings; no Codex needed). Redo section 2 from the official pages; replace each [src] tag with a page URL and date, and settle the unverified items (hook coverage, skills directories, exit codes, cloud). The method file lists what to compare.
2. **Someone with Codex runs a ten-line smoke test and pastes the output** (S; person with Codex). `codex exec --json "say hello"`, one with `-o`, one with `--output-schema`, one that fails on purpose, one reading the prompt from stdin. Output pasted into `knowledge/reviews/`. This turns the event shapes in 2.6 and 2.7 from source reading into observation, and gives the meter a real sample.
3. **Decide how a run's spend is bounded when the agent reports tokens, not dollars** (S; the owner). A price per token (on the command line, or in a new contract key, which touches `watermill/contract.py`), a token cap, or "Codex runs are supervised only". Blocks bead 6.
4. **Neutral hook command and a Codex hook entry** (M; person with Codex to prove). Make the guardrail's command independent of `$CLAUDE_PROJECT_DIR`; add the same script as a `PreToolUse` `^Bash$` hook in a merged `.codex/hooks.json` (sync merges it as it merges `.claude/settings.json`); keep bd's four hooks. Prove: a denied `git stash` in a real Codex session, and the trust prompt flow. Touches `canon/`, `sync.py` (not engine).
5. **Refactor to an agent adapter with the Claude adapter first, no behaviour change** (M; SAFETY). The table in 3A, with the Claude path pinned by the existing tests and by a test that the generic adapter equals today's behaviour. No Codex code yet.
6. **Codex adapter: command, JSONL reader, recall wiring, and the spend rule bead 3 chose** (L; SAFETY; person with Codex to prove). Needs bead 2 (real sample) and bead 3 (decision). If bead 3 chose an estimate, the reported cost stays empty and the estimate is carried apart and named as one (3A, after the `pricing.py` precedent); any change to a line format is proposed to the owner first. A supervised run of one bead on a scratch repo is the proof.
7. **Instruction file bridge: make `CLAUDE.md` reachable from `AGENTS.md`** (S; person with Codex to prove). A managed line in each synced repo's `AGENTS.md` telling the agent to read `CLAUDE.md`; check the 32 KiB budget (2.1: the two files already total 27,122 bytes). Canon change.
8. **Mark the harness blocks in the four crew masters (level 1)** (M; no Codex needed to write, a person with Codex to prove). Comment markers and a "Codex: instead" line beside each; `watermill validate` unchanged. Needs r3j.12 merged so the two agree.
9. **Render a Codex form of each crew role from the same master (level 2)** (L; person with Codex to prove; touches `sync.py`, not engine). Needs bead 8 and the answer to "can a Codex role carry long instructions" (2.2).
10. **Codex run records: find and read a Codex session's own transcript** (L; person with Codex, who supplies a sample session file). `sessionlog.py` and `agents record --transcript auto` for Codex using `CODEX_THREAD_ID`. Needs the transcript location, which I did not read. Not needed to run a bead (`agents record` works without a transcript).
11. **Codex cloud procedure** (M to read, L to prove; person with a Codex cloud account). What `CLAUDE_CODE_REMOTE`'s block would be there: environment setup, network, branch and PR rules. Nothing about it was readable.
12. **Where Codex finds repo skills, and does it read `.claude/skills/`** (S; person with Codex, or bead 1). Settles C9.

Not proposed: the trial harness (E10) and the mill-board mod (C15). Neither is on the path to running a bead.

## 5. One other agent, briefly: Gemini CLI

Cheap to check because its documentation is in its repository under `docs/` and was reachable (G1, read 2026-12-08, from the project's `main`). I did not read its source. All "to be tried".

- **Instruction file** (cli/gemini-md.md): `GEMINI.md`, loaded hierarchically (home, then the project and its parents, then subfolders).
- **Subagents** (core/subagents.md lines 318-345): "Custom agents are defined as Markdown files (`.md`) with YAML frontmatter", in `.gemini/agents/*.md` (project) or `~/.gemini/agents/*.md`. Frontmatter has `name`, `description`, `kind: local`, `tools:` (a list), `model`, `temperature`, `max_turns`; the body "becomes the agent's **System Prompt**". This is the closest match to `.claude/agents/*.md` found in either agent.
- **Hooks** (hooks/index.md, hooks/reference.md): events include `BeforeTool`, `AfterTool`, `SessionStart` and more. Input JSON has `session_id`, `transcript_path`, `cwd`, `hook_event_name`, and for `BeforeTool` `tool_name` and `tool_input`. A `decision` of `"deny"` (alias `"block"`) with a `reason` blocks the tool; exit code 2 is a "System Block" with stderr as the reason. Shell tool name is `run_shell_command` (a matcher can be a regular expression), which differs from `Bash`, so a matcher and the script's tool-name check would need care. Environment variables passed to hooks: `GEMINI_PROJECT_DIR`, `GEMINI_SESSION_ID`, `GEMINI_CWD`, and "`CLAUDE_PROJECT_DIR`: (Alias) Provided for compatibility." So the hook command in `canon/settings.managed.json` would resolve there as is.
- **Skills** (cli/skills.md): `SKILL.md`; workspace skills in `.gemini/skills/` or `.agents/skills/` (the second wins within a tier).
- **Headless** (cli/headless.md): `-p` or a non-terminal input; `--output-format json` gives `{response, stats, error?}`; a streaming form gives JSON lines (`init`, `message`, `tool_use`, `tool_result`, `error`, `result`). The `stats` carry "token usage and API latency", not dollars. Exit codes are documented: 0, 1, 42 (input error), 53 (turn limit exceeded).
- What this means: the crew files would need the least change for Gemini CLI, which has the same markdown-with-frontmatter shape and a Claude-compatible hook variable. The engine needs the same adapter and spend decision as for Codex. The meter reads nothing from `response`: it is not one of the text keys, as the made-up test in section 1 shows.
- Not checked: cloud, MCP flags, approval modes, `GEMINI.md` size limits.

## 6. Table for r3j.12 (crew role steps that name a Claude Code feature)

Row ids T1... are for citing from `docs/CODEX.md`. The column "What Codex's source offers" cites a tag from the source list. Every entry is [src] (source code, not documentation) unless marked, and **not run by anyone**. Where the source did not settle something a step depends on, the row says what to look for in Codex's documentation. "By hand" is what a person does when no equivalent was found.

| Row | Role and step (file:line) | Claude Code feature | What Codex's source offers in its place | If none: what a person does by hand |
|---|---|---|---|---|
| T1 | All four, frontmatter (lines 1-5); C1, C2 | Markdown subagent file with `name`/`description`/`model`; the orchestrator dispatches with the Agent tool | Roles in `config.toml` under `[agents.<role>]` with `description` and `config_file` (S2); multi-agent tools `spawn_agent`, `send_input`, `wait`, `close_agent` (S4); `codex exec` per role (S3). No markdown agent file found. | Start one Codex session per role. Give it: "Follow `.claude/agents/<role>.md`, skipping the Claude Code parts listed in docs/CODEX.md." Run roles in sequence yourself. Look for in Codex's docs: whether a role file can carry the whole role text (the schema says a role's description can come from "the referenced agent role file", S2). |
| T2 | All four, `model:` line | Model alias | `-m/--model` and `model` in config (S5, S2); per-role model via the role's config layer (to be tried) | Choose a model yourself; the mill does not map aliases. Look for in Codex's docs: how a role sets its own model. |
| T3 | millstone:12; bolter:19; sluice:19; tailrace:17 | `<scratchpad>` session directory for worktrees | No named equivalent found. Writes outside the repo are limited by the sandbox: `--add-dir`, `writable_roots` (S5, S2); `--worktree` makes a managed worktree (S5); `CODEX_HOME` is Codex's own home (S2). | Make a folder yourself (for example next to the repo), tell Codex to treat it as `$WT`'s parent, and allow it with `--add-dir`. Check that `git worktree add` into it works. |
| T4 | millstone:17 and the "read CLAUDE.md" steps | `CLAUDE.md` loaded automatically | `AGENTS.md`, `AGENTS.override.md`, `project_doc_fallback_filenames`, 32768-byte budget (S1, S2). No include syntax found. | The first line of your prompt: "Read `CLAUDE.md` and the `CLAUDE.md` of every folder you touch." |
| T5 | millstone:43; bolter:59; sluice:49; tailrace:57 | "permission system or auto-mode classifier" and its denial | `approval_policy` (`on-request`, `never`, `granular`), `sandbox_mode` (S2); `approvals_reviewer` / `auto_review` (S2, S5 `--approve-for-me`); a PreToolUse hook can deny (S10). No classifier by that name. A denial text for the model exists as `permissionDecisionReason` (S8). | The rule is plain text and stays as written: on any refusal the agent stops and reports BLOCKED with the command and reason. A person reads the approval prompt or the hook's reason. |
| T6 | millstone:45-57 and the same block in the other three | `CLAUDE_CODE_REMOTE` switches the cloud procedure | Nothing equivalent found. Codex sets `CODEX_THREAD_ID`, `CODEX_SESSION_ID`, `CODEX_VERSION`, `CODEX_SANDBOX` inside tool shells (S13). Codex cloud was not readable. | State the mode in the prompt: "laptop mode" (default) or write down what you know about Codex cloud. Do not run cloud mode in Codex until bead 11. Look for in Codex's docs: the Codex cloud environment page (setup, network, how it pushes and opens a pull request). |
| T7 | C6a-C6c (REST-only `gh`, `claude/...` branch only, `bd` prefix) | Claude Code cloud's proxy rules | Not readable for Codex cloud. On a laptop none of these rules applies; `gh pr` there depends on the sandbox (T15). | In laptop mode follow the unqualified steps (`gh pr create`, `bead/<slug>` branch). |
| T8 | C6d, C6e (staging, no docs-only push) | Mill policy written for Claude Code's cloud container | Not a feature. Plain git. | Apply only if you run a cloud container where files are lost; else write the handoff into `$HANDOFFS` as the laptop steps say. |
| T9 | millstone:61, :66; bolter:18, :27; sluice:30; tailrace:27 | `agents whoami` tag; `agents record --transcript auto` finds the Claude transcript | No Codex transcript reader exists in the mill. Codex has `CODEX_THREAD_ID` (S13) and session files (storage location not read). | Run `agents record` **without** `--transcript` (flags only: bead, role, verdict, PR). Say in the handoff that no transcript was read. To be tried: whether the command accepts that for a crew role. Look for in Codex's docs: where session files are stored. |
| T10 | millstone:63; sluice:24; tailrace:19 | Trailer naming a Claude model | Not read what Codex adds to commits. | Write your own trailer or none; do not paste a Claude one. Look for in Codex's docs: whether Codex adds a commit trailer. |
| T11 | `.claude/skills/*` | Skills folder | `SKILL.md` with `name` and `description`, `agents/openai.yaml` (S14); scopes user, repo, system, admin. Repo folder not established from the source; [search] says `.agents/skills` (2.4, read through a search result on 2026-12-08, page not opened directly). | Tell Codex to open the skill file by path (for example `.claude/skills/tdd/SKILL.md`) when a step says to use it. |
| T12 | `.claude/settings.json:15-24`, `canon/settings.managed.json:3-12` (git guardrail) | `PreToolUse` hook on `Bash`, `$CLAUDE_PROJECT_DIR` | `PreToolUse` with matcher `^Bash$`; stdin `tool_name`, `tool_input.command`; stdout `hookSpecificOutput.permissionDecision: "deny"` or exit 2 with stderr; configured in `.codex/hooks.json` or `[hooks]` in config.toml; needs trust (S7, S8, S10, S11, S12). Coverage of every shell path **unverified**. | Until bead 4 is proven, state the never-run commands as rules (git stash in any form, `reset --hard`, `clean -f`, `branch -D`, whole-tree `checkout .`/`restore .`, any force push except a pinned lease) and check the agent's commands by eye or with `--sandbox` limits. Look for in Codex's docs: the hooks page, on which tool calls PreToolUse sees. |
| T13 | `.claude/settings.json:3-12`; `scripts/session-start.sh` | `SessionStart` hook, JSON `additionalContext`/`systemMessage` | `SessionStart` with `source` and the same output fields (S9); `.codex/hooks.json` already has bd's SessionStart hook (S12, repo file). | Run `scripts/session-start.sh` once by hand at the start, or add it to `.codex/hooks.json` (to be tried). |
| T14 | `scripts/cloud-setup.sh:71-80` | `CLAUDE_ENV_FILE` carries env into later commands | `shell_environment_policy` with a `set` table (S2, shown in the config defaults) is the closest. Not read in detail. | Export `BD_DOLT_AUTO_PUSH=false` in the shell Codex starts from, or prefix every `bd` command, as the cloud-mode text already says. Look for in Codex's docs: `shell_environment_policy`. |
| T15 | millstone:65, sluice:18 and others (`gh pr create`, `gh pr diff`, `gh pr checks`, `gh pr merge`) | Not Claude Code: plain `gh`, but blocked in Claude Code cloud | Same CLI. Network and credentials depend on the sandbox (`network_access`, S2). | Make sure `gh auth status` works inside Codex's sandbox, or run the push and PR commands yourself. |
| T16 | millstone:4a/7a and others (`$WM/bin/watermill ...`) | Not Claude Code: factory command line | Same. | Nothing. |
| T17 | C18: `.github/workflows/beads-sync.yml` (added in review) | Bead sync runs only for `claude/**` branches, the branches Claude Code cloud may push | Not a Codex feature. | On a laptop, bead changes travel the laptop way. In a Codex cloud session, nothing syncs bead changes from a branch with another name; send them to main by hand or skip cloud until bead 11. |
