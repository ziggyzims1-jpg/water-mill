<!-- Method of bead water-mill-r3j.11. Answer: 2026-12-08-other-agents-codex.md. Written 2026-12-08. -->

# METHOD: what assumes Claude Code, and what Codex offers (water-mill-r3j.11)

The mill words used here (bead, crew, canon, handoff, gate, fence, context graph, orchestrator, workshop, seam) are defined in the answer's section "Words used here".

A reviewer can redo the repository part with the commands below (they only read) and the Codex part by fetching the same URLs. Run the repository greps from the root of a checkout of commit `ac580f3e06e8ed16408d7c6eb195f78cc9a4e566` (`git checkout ac580f3`), or from a later main and expect some line numbers to move.

## 1. Fixed facts

| | |
|---|---|
| Repository commit read | `ac580f3e06e8ed16408d7c6eb195f78cc9a4e566` (main, 2026-12-08) |
| Date every Codex page was read | 2026-12-08 |
| Codex version evidence | npm registry: latest stable `0.174.0` published 2026-12-04; `0.129.0` published 2026-05-07 (`curl -s https://registry.npmjs.org/@openai/codex`) |
| Codex source branch read | `main` of `openai/codex` through `raw.githubusercontent.com`, not a tagged release; it can be ahead of `0.174.0` |
| Pinned version (added in review) | The npm record for `0.174.0` has no `gitHead` (`curl -s https://registry.npmjs.org/@openai/codex/latest`), so no commit sha could be read from npm. The tag `rust-v0.174.0` resolves on `raw.githubusercontent.com` (`v0.174.0` does not). Section 8 re-checks the sources at that tag, 2026-12-08 |
| What was not run | Codex itself was never installed or started. No OpenAI account. Nothing in the answer says that something works in Codex |

## 2. The reachability finding (it shapes everything)

Fetch results from this session, same day:

| Host | Result |
|---|---|
| `developers.openai.com` (every page, with `WebFetch` and `curl`) | refused by the egress proxy (HTTP 403 from the proxy, "outside the session's allowed network domains") |
| `chatgpt.com`, `platform.openai.com`, `help.openai.com`, `openai.com` | refused |
| `github.com`, `api.github.com` | 403 |
| `learn.chatgpt.com`, `docs.rs`, `www.mintlify.com`, blogs, `docs.nvidia.com` | refused |
| `raw.githubusercontent.com` | reachable |
| `registry.npmjs.org`, `pypi.org` | reachable |

Consequence: the "Codex's own current documentation" the bead asked for was not readable. The answer uses Codex's own **source code and generated schemas** on `main` and labels each claim `[src]`, `[stub]` (a one-line pointer file under `docs/`), `[search]` (read through a search result on 2026-12-08, page not opened directly) or "to be tried". The repair is follow-up bead 1 (deferred, for the owner): allow `developers.openai.com` for a session and redo section 2 of the answer.

The two `WebSearch` queries used, both returning summaries and links, not page text:

1. `Codex hooks PreToolUse developers.openai.com codex hooks`
2. `codex exec --json events output-schema non-interactive mode`

3. (review) `Codex skills repository folder .agents/skills codex exec exit codes cloud environment setup script pull request`, limited to `developers.openai.com`.

Searches 1 and 2 are used only to name what could not be checked. Search 3 returned a summary of https://developers.openai.com/codex/skills: repo skills in `.agents/skills`, scanned from the working directory up to the repository root, personal skills in `$HOME/.agents/skills`. The answer states this once, tagged "read through a search result on 2026-12-08, page not opened directly", which is weaker than a page read. Search 3 returned nothing on exit codes, cost display, markdown agent files or Codex cloud.

## 3. The files of the Codex repository that were fetched

All with `curl -s -m 25 -o <file> https://raw.githubusercontent.com/openai/codex/main/<path>`; a `404` returns the 14-byte text `404: Not Found`. A reviewer can check each path:

```
README.md
docs/agents_md.md  docs/config.md  docs/exec.md  docs/sandbox.md  docs/skills.md
docs/getting-started.md  docs/slash_commands.md  docs/execpolicy.md  docs/example-config.md  docs/authentication.md
codex-rs/README.md  codex-rs/config.md
codex-rs/core/config.schema.json
codex-rs/core/src/agents_md.rs
codex-rs/core/src/spawn.rs  codex-rs/core/src/exec_env.rs  codex-rs/core/src/skills.rs
codex-rs/protocol/src/shell_environment.rs
codex-rs/exec/src/cli.rs  codex-rs/exec/src/exec_events.rs  codex-rs/exec/src/lib.rs
codex-rs/exec/src/event_processor_with_jsonl_output.rs
codex-rs/utils/cli/src/shared_options.rs  .../cloud_options.rs  .../approval_mode_cli_arg.rs  .../sandbox_mode_cli_arg.rs
codex-rs/hooks/src/lib.rs
codex-rs/hooks/src/events/pre_tool_use.rs  codex-rs/hooks/src/schema.rs  codex-rs/hooks/src/engine/discovery.rs
codex-rs/hooks/schema/generated/pre-tool-use.command.input.schema.json
codex-rs/hooks/schema/generated/pre-tool-use.command.output.schema.json
codex-rs/hooks/schema/generated/session-start.command.input.schema.json
codex-rs/hooks/schema/generated/session-start.command.output.schema.json
codex-rs/skills/src/lib.rs  codex-rs/skills/src/interface.rs  codex-rs/skills/src/parser.rs
codex-rs/cli/src/main.rs  codex-rs/tui/src/slash_command.rs
sdk/typescript/README.md  sdk/python/README.md
```

Paths that returned 404 and so were not read (so these were guesses, not a finding): `docs/hooks.md`, `docs/mcp.md`, `docs/subagents.md`, `docs/cloud.md`, `docs/advanced.md`, `docs/prompts.md`, `docs/tui.md`, `AGENTS.md`, `.codex/hooks.json` at the repository root, `codex-rs/hooks/README.md`, `codex-rs/exec/README.md`, `codex-rs/core-skills/...`.

Re-runnable checks used to read the schema (Python, standard library):

```
# every top-level setting name and its description
python3 -I -c "import json;s=json.load(open('config.schema.json'));[print(k,'|',v.get('description','')[:170]) for k,v in sorted(s['properties'].items())]"
# a definition by name, for example the MCP server shape and the agent roles
python3 -I -c "import json;d=json.load(open('config.schema.json'))['definitions'];print(json.dumps(d['RawMcpServerConfig'])[:2000]);print(json.dumps(d['AgentRoleToml']))"
```

Cost search (the claim "no dollar cost in the JSONL stream"):

```
grep -niE 'cost|usd|price' codex-rs/exec/src/lib.rs codex-rs/exec/src/event_processor_with_jsonl_output.rs
grep -c cost sdk/typescript/README.md
```

Both returned no hit at the time. This is absence in two files, not proof about the whole product.

The other agent (Gemini CLI) was read from `https://raw.githubusercontent.com/google-gemini/gemini-cli/main/docs/{hooks/index.md,hooks/reference.md,cli/headless.md,cli/gemini-md.md,cli/skills.md,core/subagents.md}`, read 2026-12-08. Its source was not read.

## 4. The greps for "every place that assumes Claude Code" (repository, commit `ac580f3`)

Run from the repository root. They only read. Every row id in the answer comes from one of them.

```
# C1, C2, C3, C5, C6, C7, C8: the four crew definitions
for f in .claude/agents/*.md; do echo "== $f"; sed -n 1,6p "$f"; done
grep -nE 'scratchpad|classifier|CLAUDE_CODE_REMOTE|CLAUDE\.md|agents whoami|agents record|Co-Authored-By|gh pr|gh api|worktree add' .claude/agents/*.md

# C6, C13, E9, E10, E12, C14: environment variable names that are Claude Code's
grep -nE 'CLAUDE_CODE_REMOTE|CLAUDE_CODE_SESSION_ID|CLAUDE_PROJECT_DIR|CLAUDE_ENV_FILE|claude-code-remote|mcp__' -r . \
  --exclude-dir=.git --exclude-dir=.venv --exclude-dir=tests --exclude-dir=knowledge \
  --exclude-dir=HANDOFF-mill --exclude-dir=docs --exclude='HANDOFF*.md' --exclude=issues.jsonl

# C9: skills and their upstream interface files
ls .claude/skills; find .claude/skills -name openai.yaml
sed -n 1,8p .claude/skills/tdd/SKILL.md

# C10, C11, C12: hooks, settings and the shape of their input and output
cat .claude/settings.json canon/settings.managed.json
grep -nE 'tool_input|permissionDecision|json\.load\(sys\.stdin' .claude/hooks/block-dangerous-git.py
grep -nE 'additionalContext|systemMessage|hookSpecificOutput|hook-json' scripts/session-start.sh scripts/session_start_merge.py

# C17, 2.11: what bd wrote for Codex
cat .codex/hooks.json
sed -n 106,128p AGENTS.md

# E1, E2: the default command and how the prompt reaches the agent
grep -nE 'DEFAULT_AGENT_COMMAND|stdin_text' watermill/agent.py
grep -nE 'default="claude"|args\.agent|DEFAULT_AGENT_COMMAND' watermill/cli.py

# E3, E4, E5: what the meter reads, and what happens when it reads nothing
grep -nE '_COST_KEYS|_TEXT_KEYS|_ERROR_KEYS|output-format|stream-json' watermill/meter.py
grep -nE 'outcome\.escalated|under_counted' watermill/engine.py
grep -nE 'max_unmetered_tasks|unmetered' watermill/caps.py

# E6: how the recall tool is offered
sed -n 379,420p watermill/engine.py
grep -nE 'SERVER_NAME|def config_document|mcpServers' watermill/mcp.py

# E7: preflight
sed -n 243,246p watermill/preflight.py

# E8, E9: transcripts and recording
grep -nE 'claude|\.claude|CLAUDE_CODE_SESSION_ID' watermill/sessionlog.py watermill/recorded.py watermill/cli.py
sed -n 1105,1112p watermill/cli.py

# E10, E11, E12: trial and sync
grep -nE 'claude|CLAUDE' watermill/trial.py watermill/sync.py

# C15, C16: the mod and the docs
grep -rn 'mcp__mill-board' mods/mill-board
grep -rnE 'Claude Code' docs README.md CONTEXT.md CLAUDE.md mods canon | cut -c1-140
```

## 5. The test I ran (E3, E4, E5)

The aim: see what the meter does with a non-Claude output, without running another agent. I built three small texts by hand, from the Codex event schema (`exec_events.rs`) and from Gemini CLI's documented JSON shape. Then I called `meter.read` on each from a scratch interpreter, with this repository on the path and nothing changed:

```
python3 -I - <<'EOF'
import sys; sys.path.insert(0, '.')
from watermill import meter
ok = "\n".join([
 '{"type":"thread.started","thread_id":"t1"}',
 '{"type":"turn.started"}',
 '{"type":"item.completed","item":{"id":"i1","type":"agent_message","text":"Done.\\nESCALATE\\nneed a decision"}}',
 '{"type":"turn.completed","usage":{"input_tokens":10,"cached_input_tokens":0,"output_tokens":5,"reasoning_output_tokens":0}}'])
fail = "\n".join(['{"type":"thread.started","thread_id":"t1"}','{"type":"turn.failed","error":{"message":"boom"}}'])
gem = '{"response":"ESCALATE\\nneed","stats":{"models":{}}}'
for name, raw in (("codex-ok", ok), ("codex-failed", fail), ("gemini-like", gem)):
    print(name, meter.read(raw))
EOF
```

Output (2026-12-08):

```
codex-ok     Reading(cost_cents=None, text='', reported_error=False, parsed=True)
codex-failed Reading(cost_cents=None, text='', reported_error=True,  parsed=True)
gemini-like  Reading(cost_cents=None, text='', reported_error=False, parsed=True)
```

These are made-up inputs shaped by the schemas, not captured output of either program. They show what the current reader does with that shape, nothing about what the programs print. Bead 2 of the answer (a person with Codex pastes a real stream) replaces them.

## 6. Rules I held to

- A claim about Codex has a URL and the date 2026-12-08, or it is marked "to be tried" or "not established".
- A claim from source code is called "the source says". A claim that behaviour works was never made.
- bd's statement (`AGENTS.md`: "Codex 0.129.0+ can load Beads context automatically through native hooks") was checked only against what the source shows (`/hooks` command, the hook event names, the SessionStart sources). The first-version claim was not checked.
- Line numbers are from the checkout at `ac580f3`. The crew masters in `canon/common/.claude/agents/` are one line shorter than the rendered copies in `.claude/agents/`.
- No model names, no personal paths and no emails are written in either file. The repository line that holds a personal path (an allow entry in `.claude/settings.json`) is referred to without quoting it.
- Nothing outside `knowledge/reviews/` and the handoff was changed. Beads were not filed; the proposed list is in section 4 of the answer.

## 8. Review re-check (sluice, 2026-12-08)

Sources re-opened by the reviewer, each at `main` and at the tag `rust-v0.174.0`, with `curl -s -m 25 https://raw.githubusercontent.com/openai/codex/<ref>/<path>`. All returned 200 at both refs.

| Path | Same file at both refs | The answer's claims |
|---|---|---|
| `codex-rs/core/src/agents_md.rs` (S1) | yes | match; one item added (first name found per folder wins, lines 258-272) |
| `codex-rs/core/config.schema.json` (S2) | no | match at both (32768 budget, fallback text, roles, `mcp_servers` with `enabled_tools`/`disabled_tools`, approval and sandbox values) |
| `codex-rs/exec/src/cli.rs` (S3) | no | match at both (stdin text, `--json`, `-o`, `--output-schema`, `--ephemeral`) |
| `codex-rs/exec/src/exec_events.rs` (S4) | no | match at both (event names, `Usage` fields, collab tools) |
| `codex-rs/utils/cli/src/shared_options.rs` (S5) | no | match at both (flags listed) |
| `codex-rs/utils/cli/src/cloud_options.rs` (S6) | yes | match |
| `codex-rs/hooks/src/lib.rs` (S7) | yes | match (14 event names) |
| `codex-rs/hooks/schema/generated/pre-tool-use.command.{input,output}.schema.json` (S8) | input no, output yes | match; input on `main` has three more fields (marked "main only") |
| `codex-rs/hooks/schema/generated/session-start.command.input.schema.json` (S9) | yes | match (`source` values) |
| `codex-rs/hooks/src/events/pre_tool_use.rs` (S10) | no | match at both; one item added (an unsupported decision fails open) |
| `codex-rs/hooks/src/engine/discovery.rs` (S12) | no | match (`hooks.json` in a config folder, hook trust) |
| `codex-rs/core/src/spawn.rs`, `exec_env.rs`, `protocol/src/shell_environment.rs` (S13) | spawn no, others yes | match (`CODEX_*` names) |
| `codex-rs/core/src/skills.rs`, `codex-rs/skills/src/lib.rs` (S14) | no | corrected: four scopes, `system` was missing |
| `codex-rs/cli/src/main.rs`, `codex-rs/tui/src/slash_command.rs` (S15) | no | match (`agents`, `mcp`, `/hooks`) |
| `codex-rs/exec/src/lib.rs`, `event_processor_with_jsonl_output.rs`, `sdk/typescript/README.md` (S17) | no | match: no `cost`, `usd` or `price` at either ref |
| `codex-rs/utils/cli/src/config_override.rs` (S19, tag only) | not compared | new: the `-c key=value` flag |

Paths tried by the reviewer that returned 404 at the tag: `codex-rs/skills/src/loader.rs`, `codex-rs/skills/src/discovery.rs`, `codex-rs/core/src/skills/loader.rs`, `codex-rs/core-skills/src/{lib,loader}.rs`. `codex-rs/skills/src/loading.rs` was read; it names only the system skills folder under the Codex home. So the repo skills folder is still not established from the source.

Greps for missed places, at `ac580f3`:

```
rg -n "claude|CLAUDE_|\.claude/|--mcp-config|--allowedTools|--output-format|permission-mode|total_cost_usd|subagent|PreToolUse|SessionStart" watermill scripts bin Makefile -g '!*.md'
rg -n "CLAUDE_|mcp__|--mcp-config|PreToolUse|SessionStart" canon docs/*.md README.md
grep -rn claude .github/workflows/
ls .codex
```

They added C18 (bead sync on `claude/**` branches), E13 (`pricing.py`), `docs/KNOWLEDGE.md:346, 355` to C16, and `.codex/config.toml` to C17. The reviewer re-checked rows C3, C5, C6, C7, C8, C10, C13, C14, E1, E2, E3, E4, E5, E6, E8, E9, E10, E11, E12 against file and line; all held.

The meter test of section 5 was re-run by the reviewer on the same synthetic inputs, with the same three results. `Reading.escalated` is `False` for all three.

## 7. What a second reader should compare

- Section 2 of the answer against the official pages, once `developers.openai.com` is reachable (bead 1): hook coverage, skill folders, exit codes, any cost line, everything under Codex cloud.
- Section 1 against a fresh grep (above) at the then-current main, to find rows that moved or appeared.
- Table 6 against `docs/CODEX.md` when `water-mill-r3j.12` writes it: every row id T1-T16 should appear there or be said to be out of scope.
