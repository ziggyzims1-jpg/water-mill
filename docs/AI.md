# AI in the mill

Every place an AI agent is used, adapted or governed in Water Mill, in one
document for the owner and a collaborator. It describes only what exists today,
and every claim names the file it comes from; if a file and this page ever
disagree, the file is right and this page is stale. Vocabulary is
`CONTEXT.md` (in a starter, `START-HERE.md` defines each word); the position is [`STATUS.md`](STATUS.md).

`watermill validate` prints a WARNING (never a failure) when a crew agent or a
skill that canon distributes is not named on this page (`watermill/sync.py`,
`unmentioned_in_ai_doc`; a name counts as mentioned when it appears here as a
whole word, case-insensitively). What stops a new agent or skill from shipping
undescribed is the gate: `tests/test_sync.py`,
`test_the_real_factorys_ai_doc_names_every_agent_and_skill`, fails `make verify`
for water-mill's own copy of this page. On a Mac, macOS's own make (3.81) is
refused: type `gmake` wherever this page says `make` (`brew install make`; a
starter's `docs/START-HERE.md`, "What you need", has the whole explanation).

Contents: 1 Harnesses, 2 The crew, 3 Rules and where they live, 4 Skills,
5 The context graph, 6 Agent-run tracking, 7 Observability, 8 Cloud constraints,
9 Canon and sync, 10 The trial harness, 11 Adding a project, 12 What the docs
do not say.

## 1. Harnesses

There are two ways an agent works here. They are different things and must not
be confused:

- **Claude Code sessions** (this section and most of this page): a person, or an
  orchestrator session, runs Claude Code and the crew agents are subagents of it.
  Nothing in `watermill/` spawns the crew.
- **`watermill run`**: the headless loop (`watermill/engine.py`) claims a bead,
  hands it to an agent command, and verifies what reached the repository. Its
  safety model is [`SAFETY.md`](SAFETY.md); the project's own agent command and the
  gate are in the contract. The context graph is offered to that agent as a tool
  when the contract's `knowledge.recall` is true (`README.md`, "Running one").
  Per `CLAUDE.md` the number that governs this loop is nights run: 0.
- **Another agent (Codex)**: One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. [`CODEX.md`](CODEX.md) says what replaces each
  Claude Code feature in the crew files. Each statement is tagged with what it rests on
  (Codex's source, the text its help printed, or its own answer about its documentation,
  whose pages were not opened by us), and the page ends in a checklist for the first run. The engine cannot bound spend with it today (no cost in its output).

### Claude Code on the laptop

One way to run it, and optional: a **workshop**, a plain folder that holds the
repos side by side and a shared `.claude/` (`CONTEXT.md`, "Workshop"). The author
keeps one on a laptop; you can run the mill without one. Its `CLAUDE.md` is mastered in
`canon/workshop/CLAUDE.md` and written there by `watermill sync workshop`, which
is laptop-only (section 9). Each repo has its own `CLAUDE.md`; millstone additionally reads the `CLAUDE.md`
of every subfolder it touches (`millstone.md`, step 4), and bolter counts the
`CLAUDE.md` conventions of the folders a diff touches as documented standards
(`bolter.md`, step 2).

### Claude Code in cloud sessions

A cloud session starts from a clean clone with `CLAUDE_CODE_REMOTE=true`. What
that changes is section 8. The setup it needs is `scripts/cloud-setup.sh`.

### `.claude/settings.json` (this repo)

Three kinds of entry, and only one is managed by canon:

| Entry | What it does | Owner of the entry |
|---|---|---|
| `hooks.SessionStart` (matcher `""`) | runs `bash "$CLAUDE_PROJECT_DIR/scripts/session-start.sh"` (setup, then `bd prime --hook-json`) with a 600 s timeout, in one command because hooks for one event may run in parallel (`CLAUDE.md`, "Working here"). A synced project gets its own form of it only when its registry entry opts in (the sync model, below) | this repo |
| `hooks.PreToolUse` (matcher `Bash`) | the git guardrail below | canon (`canon/settings.managed.json`) |
| `permissions.allow` | `Bash(bin/watermill remember:*)` and the same with the laptop's absolute path, so recording a finding does not prompt | this repo |

- **`cloud-setup.sh`** is a no-op unless `CLAUDE_CODE_REMOTE=true` (or `--force`,
  for tests only: never on a laptop, because it imports every sibling checkout's
  `issues.jsonl` into that repo's live database). In a cloud container it installs
  `bd` pinned to 1.3.4, puts `BD_DOLT_AUTO_PUSH=false` and
  `BD_DISABLE_METRICS=1` into `CLAUDE_ENV_FILE` (and warns if that variable is
  empty, because then every later `bd` command must set them itself).
  `BD_DISABLE_METRICS=1` is bd's own switch for the usage metrics bd 1.3.4
  posts by default and records in `~/.config/bd`; the script exports it for
  its own bd calls. Its export dies with it, so `session-start.sh` sets the
  switch again for the hook's `bd prime`, and `make-example.sh` sets it for its
  own bd. The script no longer runs
  `bd metrics off`: that command writes `~/.config/bd/config.yaml` and a
  machine-id itself. A bd a person runs on their own computer is not covered.
  It builds the beads database of water-mill and of every
  sibling checkout that has a `.beads/` from its tracked `issues.jsonl` alone
  (no Dolt remote, no tracked file or commit changed), re-imports the jsonl on
  every run, and runs `make install`. A failed `make install` is logged, never
  fatal. Tests: `tests/test_cloud_setup.py`.
- **As an environment setup script.** A copy pasted into the environment's
  setup box, or fetched to `/tmp`, is not at `<checkout>/scripts/`, so it scans
  `CLOUD_SETUP_ROOT` (default `/home/user`, where cloud sessions clone their
  repos) and runs `make install` only for a `water-mill/` it finds there. Before
  2026-10-27 such a copy ran `make -C / install`, exited 2, and the environment
  refused to start every new session. The script is public, so the setup box
  can fetch it rather than carry a copy that drifts:
  `curl -fsSL https://raw.githubusercontent.com/<owner>/<repo>/main/scripts/cloud-setup.sh | bash`,
  where `<owner>/<repo>` is the GitHub path of your copy of this repository.
- **A routine does not get the hook.** The SessionStart hook only fires when the
  session's cwd is inside a repo that carries it; a routine's orchestrator starts
  in `/home/user`, which is not a repo. It must run
  `bash <checkout>/water-mill/scripts/cloud-setup.sh` by hand, first
  (`scripts/cloud-setup.sh` header; `CLAUDE.md`).
- **`scripts/sync-factory.sh`** fast-forwards the water-mill checkout (only on a
  clean `main`, bounded by a timeout, always exit 0, nothing on stdout) and prints
  `watermill review --lag` to stderr, so other repos' agents do not read a stale
  graph, then `watermill drift` (below). It is written to run inside a SessionStart hook ahead of
  `bd prime --hook-json`; **it is not wired in this repo's `.claude/settings.json`**
  (section 12).
- **The git guardrail** is `.claude/hooks/block-dangerous-git.py`, a stdlib-only
  Python script (so it behaves the same on macOS bash 3.2 and the Linux cloud
  image) that tokenises the command with `shlex`. It denies `git stash` in every
  form (including `git -C <dir> stash`), `reset --hard`, `clean -f`/`--force`,
  `branch -D`, `checkout .` and `restore .`, and `push --force`, `-f`,
  `--force-with-lease`, `--force-if-includes` and `+refspec`. It allows plain
  `push`, `commit`, `worktree`, `checkout <branch>`, the pinned lease
  `--force-with-lease=<ref>:<sha>` (the cloud session-branch reset) and anything
  inside a here-document body. The settings command fails open (`exit 0`) when the
  script file is missing, so a missing script never wedges a session; the reverse
  hazard (a hook naming a gitignored script blocked every Bash call) is why sync
  refuses in that case (section 9). Why it exists: ADR-0004 (a stash/pop done to
  prove a test fails popped another agent's changes, 2026-08-30). Adapted from
  mattpocock-skills 1.2.3 (MIT). Tests: `tests/test_git_guardrail.py`.
- **`.claude/watermill-managed.json`** records which files and which settings
  entries sync put there, so an entry dropped from canon is removed next time and
  nothing the repo wrote itself is ever touched (`canon/README.md`;
  `watermill/sync.py`).

### The mill-board mod

`mods/mill-board/` is a Claude Code mod for the session that orchestrates the
crew: a **Mill board** pane (child sessions, this session's subagents, beads in
progress, follow-up beads filed since the session started), a **Questions for
you** pane with **Mark answered**, and a line above the prompt with the usage
windows, context fill, cost and open-question count. The mod reads the beads
itself from each sibling checkout's `origin/main`; child sessions and questions
reach it only through the tool it adds, `mcp__mill-board__update`, which the
orchestrator calls. It is installed with `/plugin install mill-board
--marketplace <owner>/<repo>` (the repo root's
`.claude-plugin/marketplace.json`; the starter is planned to leave the mod out, so this
paragraph describes a part of the author's own copy). It draws in a terminal and in the desktop
app's local Code tab, and **not in a cloud session**, where `$.ui.open` answers
`no-surface` (owner, 2026-10-29: built in a cloud master session and found
invisible there). It is not synced to projects and is not part of a run.

## 2. The crew

Four single-purpose agents take one bead to a landed change, **in this order**:
millstone, bolter, sluice, tailrace (ADR-0001, `CLAUDE.md` "Auto-mill follow-ups").
The definitions are mastered in `canon/common/.claude/agents/<name>.md` and
rendered into `.claude/agents/` of every target; edit canon, never the copy.
Millstone, bolter and sluice are told to work in their own git worktree (tailrace
makes one only to resolve a merge conflict, step 3, or in cloud mode for its
post-merge commits); all four are told to write a handoff before signing off even
when blocked, and to stop and report **BLOCKED** (quoting the
denial) rather than retry when a tool call is denied (ADR-0011).

| Agent | Job | Writes to the branch? |
|---|---|---|
| **millstone** | The implementer: one bead in, one pull request out. Works in its own worktree, tests at seams (it lists the seams it chose in the PR body and handoff), shows the new tests failing on the base (`Red before green`), follows `diagnosing-bugs` for a bug bead, opens the PR and writes the first handoff section | yes: its own branch |
| **bolter** | The standards reviewer, **report-only**: checks the diff against `CODING_STANDARDS.md`, `docs/adr/`, `CONTEXT.md`, folder `CLAUDE.md` conventions and a fixed set of 12 Fowler smells (advisory). A broken documented standard is *blocking*; a smell never blocks. May mark an advisory `[auto-mill candidate]` | never: no push, no commit |
| **sluice** | The spec reviewer and independent verifier: checks the PR against its bead (Goal, Approach, Verification, Out of scope), the fence, runs the suites in its own worktree, bounces a PR with no red-before-green evidence (docs-only excepted), fixes in-scope problems on the branch, and acts on bolter's blocking findings (fix, or rebut in its handoff). Files `auto-mill` beads. **The only reviewer that pushes**, including bolter's run record | yes |
| **tailrace** | The lander: verifies the PR's checks with a settle window, squash-merges with an explicit message naming the agents and models that committed, closes the bead, marks the handoff `**LANDED**`, files what landing taught into the graph. Merges strictly one at a time | merges only |

The **orchestrator** is not an agent definition: it is the top-level Claude Code
session that spawns the crew one after another, carries their handoffs and bead
changes to main, and decides when a BLOCKED report goes to the owner
(`CONTEXT.md`). What it does around the four is written once, in the **`mill`
skill** (`canon/common/.claude/skills/mill/SKILL.md`, described in section 4 below): the order (the
one place it is stated; every other statement is compared with it by
`tests/test_mill_skill.py`), one agent at a time, what each agent is handed from
the one before, a stop before the merge unless the request says to merge, what to
do when a call is refused, and what to report. A person starts it with one
sentence, `run bead <id> through the mill`; nothing about the order or who
merges is typed. It runs the crew serially; the trial's arm A brief says "one after
another, never in parallel and never skipping a step" (`watermill/trial.py`,
`brief`).

A **master** session, the one above the orchestrators that starts them for the owner,
is written down in `docs/MASTER.md` (its steps, each with a command, a file
or the person who decides) and `docs/MASTER-RULES.md` (the one rules
file every brief points at, with the brief's named blanks and the launch prompt for
tailrace). Under the owner's ruling a master asks for the merge form of the request, so
tailrace lands the code pull request; the `mill` skill says so ("When a master started
the session"). Neither page is shipped in the starter.

Role detail lives in the agent files; this page does not duplicate it. Things
worth knowing without opening them:

- Millstone, bolter and sluice start with `watermill recall` (owner rule
  f-20260925-aa9b36), asking by file first (millstone `--path`, the bead's files;
  bolter and sluice `--diff`, the pull request's) and by words when that returns
  nothing or fails (`docs/KNOWLEDGE.md`, "Asking by file"). All four get a `wm-run-...` tag from `watermill agents
  whoami` early and run `watermill agents record ... --pr <n>` only at sign-off
  (section 6).
- The fence (`fence.paths` in the contract) is off limits to the crew unless the
  bead itself directs the fenced change (`millstone.md`, step 4).
- `millstone.md` and `sluice.md` forbid `git stash` and every command that discards
  working-tree changes; the red on the base and the mutations are run in a second
  worktree. `tests/test_bolter.py` fails on a crew file or skill in canon that gives
  such a command as an instruction.
- Each agent has a **Cloud mode** section that applies only when
  `CLAUDE_CODE_REMOTE` is exactly `true` (section 8).
- **Crew commit lines** (owner's decision, 2026-12-08; this is the one place the
  rule is described, section 3 only points here). Until then briefs said "no AI
  model name in commits", and the crew files told the agent to write a
  `Co-Authored-By` line that hard-coded one model, which was wrong for any agent on
  another model. Now every commit a crew agent makes ends with real git trailers,
  in this order: `Mill-Agent: <millstone|sluice|tailrace>`, `Mill-Bead: <full bead
  id>`, `Co-Authored-By: <the model its own session names> <noreply@anthropic.com>`,
  then the harness's session line when it supplies one. A harness that supplies its
  own `Co-Authored-By` line supplies the third line: the agent writes it once and
  adds no second one. An agent whose session does
  not name its model writes exactly `Co-Authored-By: model not named by session
  <noreply@anthropic.com>`, never a guess or a name copied from a file, a brief or
  another commit. No model name is written in any file in the repository, in these
  docs, in tests or in pull request text; only commits name one, and the run
  records `agents record` writes (`knowledge/agent-runs/`, metadata by design,
  ADR-0018). The timestamp is
  git's own commit date, so no line repeats it. **Bolter makes no commit**, so it
  has no lines and is not a `Mill-Agent`; its run is recorded by its run record and
  its `## Bolter` handoff section. A commit refused by the permission system is not
  retried: the agent hands the uncommitted tree (file list, message body, its lines)
  to the orchestrator, which commits it with the same `Mill-Agent` and `Mill-Bead`
  lines, and every agent counts attempted / accepted / refused commits in its
  handoff so the owner can see whether this holds (ADR-0011, amended 2026-12-08).
- **The squash message** is what reaches main and replaces the crew's commits, so
  tailrace writes it and passes it
  explicitly (`gh pr merge --squash --subject --body`; in cloud mode the REST merge
  with `commit_title` and `commit_message`). Subject and body, then one blank line
  and one `Mill-Agent: <agent> (<model>)` line per agent and model that committed,
  in crew order, then `Mill-Bead: <bead id>`. The lines are read from the branch's
  commits with `git log origin/main..<head> --format='%(trailers:key=Mill-Agent,valueonly,separator=%x20)%x09%(trailers:key=Co-Authored-By,valueonly,separator=%x20)'`,
  never from memory; a commit with two `Co-Authored-By` entries counts the first.
  A trial PR keeps the trial's fixed message (blinding). Pinned
  by `tests/test_crew_commit_lines.py`.

### Auto-mill follow-ups (owner's rule, 2026-10-14)

Sluice files a bead for a clearly-defined smell (it names the file, the smell
and a concrete fix), labelled `auto-mill`, priority P3, in the same repo. The
orchestrator that lands the parent bead runs each one through the full crew
(millstone, bolter, sluice, tailrace) right after, without asking. The limits
are the rule (ADR-0002):

- **Depth 1.** A smell found while working an `auto-mill` bead is filed as an
  ordinary bead, never labelled `auto-mill`, never auto-run.
- **At most 2 per parent bead.**
- **Never auto-run anything touching the fence, security code, the schema or CI.**
  Those are filed as ordinary beads for the owner.
- P3, same repo as the parent, nothing cross-repo.

Masters: `canon/workshop/CLAUDE.md` (the workshop rule), repeated in `CLAUDE.md`,
`canon/common/.claude/agents/sluice.md` (step 5d), `tailrace.md` (step 4a: it
reports the beads, it does not run them) and here.

## 3. Every rule and where it lives

A rule is only as good as the place it is enforced. `CLAUDE.md` ranks the
destinations for a lesson: the **gate** (unignorable) and `fence.paths` (checked
against the diff) first; `notes` in the contract only for what neither can express
(it reaches the prompt as advice and is never checked); the **context graph** last
and weakest (`CLAUDE.md`, "Knowledge has four destinations"; ADR-0007).

| Where | What it holds | Enforced by |
|---|---|---|
| `canon/workshop/CLAUDE.md` -> `<workshop>/CLAUDE.md` | Workshop-wide rules: beads live in git and are pushed (ADR-0003); every agent writes a handoff before signing off (ADR-0009); the auto-mill rule (ADR-0002) | nothing mechanical; read by every session opened under the workshop |
| `CLAUDE.md` in each repo | That repo's conventions and where its handoffs go; this repo's is the water-mill rulebook (refusal vs failure exit codes, `tail_lines=0`, `removeprefix`, caps between tasks, and so on) | the gate where a test pins it; otherwise review (bolter treats a broken `CLAUDE.md` convention as blocking) |
| `CODING_STANDARDS.md`, `docs/adr/`, `CONTEXT.md` (per repo, seeded by water-mill-fwm.6) | What is enforced or agreed, the decisions made and why, the glossary | bolter's review; sluice resolves its blocking findings |
| The contract: `watermill.yaml` in the project, or a vendored `projects/<name>.yaml` | The gate, `backup_check`, git base/target/remote, the queue and review commands, `fence.paths`, `notes`, `knowledge`, `caps`. Unknown keys are refused. The project's own file always wins over a vendored one | preflight, the gate, the fence check against the diff (`docs/CONTRACT.md`, `docs/SAFETY.md`) |
| `projects.yaml` | Which repositories the factory drives, a project's `sync_exempt` opt-outs and its `session_start_hook` opt-in | `watermill validate`, `sync` |
| `.claude/settings.json` hooks | The git guardrail (section 1) | the harness, before the command runs |
| `docs/SAFETY.md` | The safety model; read it before changing `engine.py`, `preflight.py`, `gitwork.py` or `caps.py` | review |
| `docs/policies/INTEGRATIONS.md` | External-provider modules are fenced by default and ungated only after a human wires one, proves it live and files a wiring record (ADR-0008) | the fence |
| The crew files' `Crew commit lines` and tailrace's `Squash message` | What every crew commit and the squash commit end with (section 2) | `tests/test_crew_commit_lines.py` |
| The crew files' handoff `Path` paragraphs, tailrace's `Commit the handoff` and the mill skill's `The handoff notes` | Who commits a handoff on the laptop, and what the person is told when no tailrace ran (below) | `tests/test_handoff_commit.py` |
| `docs/TRIAL.md` | The trial protocol; changes only by dated amendment (section 10) | `watermill/trial.py`, `tests/test_trial.py` |
| Handoffs (below) | What an agent did, what failed, what to read first | convention (ADR-0009); `landed.py` reads `**LANDED**`, here and in each registered checkout |
| Beads in git (below) | The work queue, reachable from any machine | convention (ADR-0003) |

**Handoffs.** No agent ends its turn without one. Per bead, one file named by the
bead id with its project prefix removed and lower-cased, each agent appending a
dated section (`## Millstone`, `## Bolter`, `## Sluice`, `## Tailrace`); the
lander marks it `**LANDED**` (`canon/workshop/CLAUDE.md`). The directory is
repo-specific and each repo's `CLAUDE.md` says where: `HANDOFF-mill/` here,
`brain/handoffs/mill/` in a project that names no other place (the crew files
default to the latter). On the laptop a handoff is never part of the bead's PR: tailrace commits
it after the merge (its "Commit the handoff": on the default branch, or, when the default
branch takes pull requests only, on a branch with a handoff-only pull request it merges
itself after checking its file list and its checks, with the bead close alone on a
`claude/<slug>-close-beads` branch for beads-sync, which on a protected main needs the
`BEADS_SYNC_TOKEN` secret), and a run
that stops before the merge has the skill hand the person the commands. A repository's own
rule that puts handoffs on the bead's pull request overrides that, and the four crew files say
so alike (`tests/test_handoff_commit.py`). In cloud mode it
is committed on the session branch and reaches main through the orchestrator's one
session docs PR (`CONTEXT.md`, "Handoff"), which the orchestrator has tailrace merge by
running it once more at the session's end (tailrace's "Cloud mode"; the master merges it only
if that launch is refused). Session-level handoffs by an
orchestrator are different files in the repo root: `HANDOFF.md` (the first
session's snapshot, whose top points at the newer `HANDOFF-2026-08-28.md`) and
dated snapshots such as `HANDOFF-2026-08-28.md` and `HANDOFF-2026-10-13.md`. The rule for all of them: say
what failed, name files and functions, no diffs, one page.

**Beads in git (ADR-0003).** Any session or agent that creates, updates, closes or
defers a bead commits and pushes `.beads/issues.jsonl` (a `chore(beads): ...`
commit) before signing off; bd writes with no push are invisible off the machine.
`.beads/interactions.jsonl` is local-only (`.gitignore`). `CLAUDE.md` adds: use
`bd` for all task tracking, never markdown TODO lists, and `bd remember` rather
than `MEMORY.md` for persistent knowledge.

**Owner memory.** Several ADRs cite Claude "memory notes" as their source
(`mill-crew-in-repos`, `beads-push-to-git`, `watermill-git-stash-hazard`,
`claude-cloud-sessions-constraints`). Those notes live in the owner's Claude
memory, not in this repository, and this page cannot describe their contents
beyond what each ADR quotes from them. The repo-side rule is the one in
`CLAUDE.md`: durable knowledge goes in beads (`bd remember`), ADRs and the
context graph, which are reviewable and travel with a checkout.

**Promotion.** A lesson is promoted into Water Mill when it has appeared twice,
in two repositories; until then it lives in that project's contract and
calibration record (`CLAUDE.md`; `docs/ONBOARDING.md`, "When a lesson belongs to
Water Mill instead").

## 4. Skills

Twelve skills are delivered. Eleven are adapted for beads from **mattpocock-skills
1.2.3** (<https://github.com/mattpocock/skills>, MIT, Copyright (c) 2026 Matt
Pocock); the twelfth, `mill`, is the factory's own (below). All are mastered in `canon/common/.claude/skills/<name>/SKILL.md`, rendered into
every target's `.claude/skills/` (Claude Code) **and** `.agents/skills/` (the folder
Codex's own answer names for a repository's skills; pages not opened by us,
`docs/CODEX.md` row T11): the same bytes, rendered by `canon_files` from the one
master, so `validate` and `drift` report either copy the moment it differs. Each
adapted skill carries an attribution block pointing at
`.claude/skills/MATTPOCOCK-SKILLS-LICENSE`; `mill` has none and the licence does
not cover it. That file is delivered beside both copies, so the named path exists in every target
and the `.agents/` copy has an identical licence next to it. bd's own
`.agents/skills/beads/` (written by plain `bd init` or `bd setup codex`) is not
canon's: sync never writes, removes or reports it. Whether Codex picks the
`.agents/` copies up is to be tried (`docs/CODEX.md`, checklist step 8). Upstream's
per-skill `agents/openai.yaml` (Codex UI metadata) is carried along untouched.
Where upstream talked to an issue tracker the skill now says `bd`. Tests:
`tests/test_skills.py`, `tests/test_sync.py`. A target's `.gitignore` must not drop
`.claude/skills/` or `.agents/skills/` or the files are never committed (section 9).

| Skill | What it is for | Used by the crew? |
|---|---|---|
| `mill` | **The factory's own.** The procedure for the session that runs a bead through the crew: the crew order (the one place it is stated), one agent at a time, what each agent is handed, stop before the merge unless told to merge, refusals, the report; the auto-mill rule and who commits by pointer. Typed by a person as `run bead <id> through the mill` | The crew files point at it (`Your place in the crew`); it runs them |
| `tdd` | Test-driven development: tests at seams, the red-green loop | Its rules are written into `millstone.md` (seams, red before green); the skill itself is for interactive sessions |
| `diagnosing-bugs` | Diagnosis loop for hard bugs: build the failing check first | Named in `millstone.md` (bug beads) and `sluice.md`; same as above |
| `code-review` | Review since a fixed point along Standards and Spec axes | `bolter.md` is adapted from its Standards axis; sluice's review is the Spec axis |
| `domain-modeling` | Sharpen a domain model; write `CONTEXT.md` and ADRs | Available; no crew file names it. It is how the `CONTEXT.md` and `docs/adr/` that bolter reads are authored |
| `grilling` | Stress-test a plan or decision by relentless questioning | Available, interactive |
| `grill-with-docs` | Grilling that also writes ADRs and glossary as it goes (`disable-model-invocation`) | Available, interactive |
| `codebase-design` | Deep-module vocabulary, seams, deepening | Available; the "seam" language in millstone/bolter shares its vocabulary |
| `wayfinder` | Plan a huge chunk of work as a map of decision tickets: an epic labelled `wayfinder:map`, child beads as tickets, `bd dep add` for blocking, `bd ready --parent <map> -u` as the frontier (`disable-model-invocation`) | **Made available only**; the mill does not run it |
| `wizard` | Generate an interactive bash wizard for steps only a human can do | **Made available only** |
| `improve-codebase-architecture` | Scan for deepening opportunities and present an HTML report (`disable-model-invocation`) | **Made available only** |
| `to-questionnaire` | Turn a decision you cannot answer into a questionnaire for someone else (`disable-model-invocation`) | **Made available only** |

"Available" means the skill is installed in every synced repo for any Claude Code
session to invoke; "used by the crew" means a crew file names it or is adapted
from it. The owner's decision (epic water-mill-fwm) is that wayfinder, wizard,
improve-codebase-architecture and to-questionnaire are not run by the mill.

**How `mill` is started.** It is a skill, not an agent file, and not a separate
slash-command file: a second file would be a second copy of the procedure. In
Claude Code the person types the sentence `run bead <id> through the mill`; the
skill's description says it is for that request. What has been walked: two dry
walks in a built starter's example project, each a fresh Claude Code session given
only that sentence, which could not start agents and wrote down each one it would
start. Both found and read the skill, planned millstone, bolter, sluice and left
tailrace out. The first stopped at millstone, because its cloud session was on
`main`; the skill now checks the branch and the GitHub remote first (that check
is not walked). The second,
on a `claude/...` branch with the pull request assumed, briefed the three in order,
each with the earlier reports, and stopped before the merge. Not walked: real crew
agents, a real pull request, `/mill`, and Codex. Claude
Code also lists a skill as a slash command named by its folder, so `/mill <id>`
should do the same; nobody here has typed it. In Codex, nobody here has run it: the
file is at `.agents/skills/mill/SKILL.md` (Codex's own account of where it looks;
to be tried, `docs/CODEX.md` row T11), and what a Codex user would type is `Follow
.agents/skills/mill/SKILL.md for bead <id>` (to be tried; whether Codex can start
a role the way the skill assumes is rows T1 and T2). The skill itself says where
it stops being sure of that.

## 5. The context graph

What the factory has learned, queried rather than loaded. Full treatment:
[`KNOWLEDGE.md`](KNOWLEDGE.md); decisions: ADR-0012, ADR-0013, ADR-0014.

- **Sources** (three append-only JSONL files, rebuilt in memory on every call, no
  database, no lock): `runs/index.jsonl` (runs), `runs/tasks.jsonl` (tasks and
  root causes) and `knowledge/findings.jsonl` (findings; committed, unlike the other two).
  `watermill/recall.py` builds the graph and answers; `watermill/knowledge.py`
  stores findings.
- **Ask:** `watermill recall "<query>" [--path PATH ...] [--diff BASE..HEAD --repo
  DIR] [--cell NAME] [--factory-only] [--everywhere] [--since
  YYYY-MM-DD] [--cause C] [--limit N] [--json]`; open one hit with `--detail
  <id>`. It returns a few one-line hits under a character budget and says how many
  it left. Millstone, bolter and sluice run it first. `watermill recall --usage` shows what
  was asked and what came back empty (`watermill/usage.py`, never readable by an
  agent).
- **Mid-task tool:** `watermill/mcp.py` serves the same graph over stdio to an
  agent started by `watermill run` when the contract enables it (`--recall` /
  `--no-recall` override per run). Provenance (cell, run, task) is stamped by the
  engine from the command line it built, not claimed by the agent.
- **Write:** `watermill remember <cell> {failure|lesson|measurement|success}
  "<one sentence>" --cause <bucket> --tag <t> [--path P] [--task BEAD]
  [--supersedes ID --why ...] [--on DATE] [--destination fence|gate|note|record]`.
  `--cause` is required; `pending` leaves it to the owner. `--supersedes` needs
  `--why`. The crew agents run
  `watermill remember --by <role>` directly (`millstone.md` handoff,
  `bolter.md` step 5, `sluice.md` step 5a, `tailrace.md` step 5), into the session's
  findings worktree, so their findings are live once the session's findings pull
  request merges. Quarantine applies
  only to the MCP `propose` tool an agent under `watermill run` calls mid-task:
  a proposal is never returned to any agent until a person runs `watermill
  proposals --promote` (or `--reject`) (`KNOWLEDGE.md`). Tags: bolter always adds
  `--tag bolter`; sluice and tailrace tag by topic; a trial session tags
  `trial:A` or `trial:B` (section 10). `watermill confirm <id>` says a finding
  still holds; a belief that changed is superseded, never edited. Millstone,
  bolter and sluice, not tailrace, may propose a supersede with `--supersedes` on
  the findings branch; merging the findings pull request accepts it (the `mill`
  skill, "Findings").
- **Who writes what:** every crew agent records its own findings with
  `remember --by <role>` (millstone from its handoff's lessons, bolter for a
  blocking repeatable trap, sluice one per fix or gap, tailrace what landing taught
  and any lesson not yet recorded) and commits nothing. Findings go into the session's findings worktree (`$FW`), never into the code branch, and a code pull request never changes `knowledge/findings.jsonl`; the session ends with one findings pull request, appended lines only, that its orchestrator opens, checks green, reports with the full list and leaves open: only a person merges it, no agent ever does. The
  `mill` skill's "Findings" section is the one place that says how (the findings
  worktree, its branch, laptop and cloud, water-mill itself and another project, who
  merges); each crew file's "Findings" section repeats the sentence, and
  `tests/test_findings_rule.py` fails when one differs. `watermill findings-pr`
  prints the description. The `cause` buckets `none`, `gate-hole` and `agent-error`
  are the owner's alone, and a `--by` line refuses them.
- **The monthly sweep:** `watermill review` (read-only; `--record` records that it
  happened; `--check` exits non-zero when the sweep is overdue; `--lag` lists beads
  landed with no finding, the factory's own `HANDOFF-mill/` included; `--inherited`
  lists the findings that came with the starter instead of counting them; no two of
  the four flags go together, exit 3). All five forms refuse, exit 3, on a findings file that is
  missing or cannot be read; an empty one is reviewed as usual.
  `sync-factory.sh` prints the refusal, and a `lag report: NOT RUN` line when
  `--lag` fails any other way. `watermill/review.py`. Not to be confused
  with `watermill agents sweep` (section 6).

## 6. Agent-run tracking

Two stores, one schema (the docstring of `watermill/agentlog.py` is the schema;
ADR-0018):

- **`runs/agents.jsonl`** (gitignored, local): one line per unit of agent work of
  any kind, `key`-folded so a re-run never duplicates (a handoff note whose bead
  id changed is read once, under the new one). `watermill agents sweep`
  fills it from three sources: handoff notes and bead JSONL
  (`watermill/crewlog.py`, `source: "handoff"`), the recorded lines below, and
  Claude Code transcripts under `~/.claude/projects` (`watermill/sessionlog.py`,
  `source: "transcript"`; counters, timestamps and ids only, never message text).
- **`knowledge/agent-runs/<role>-<bead>-<agent or session id>.jsonl`** (tracked; a
  hash stands in for the id when there is no transcript): the agent's own sign-off
  facts, one file per run so two PRs never conflict on it
  (`watermill/recorded.py`, `source: "recorded"`). It is the only record that
  survives a cloud container. Procedure for an agent:
  `TAG=$($WM/bin/watermill agents whoami)` early, in its own tool call, then at
  sign-off `$WM/bin/watermill agents record --transcript auto --run-tag "$TAG"
  --role <millstone|bolter|sluice|tailrace|solo|orchestrator> --bead <id> --pr <n>
  [--verdict V] [--sluice-rounds N] [--arm A|B] [--outcome landed|unlanded|blocked]`.
  Recording early captures seconds of a run and no PR, which is why it is a
  sign-off step. Bolter cannot push, so it gives its record file's path in its
  handoff and report and sluice commits the file. Flags are enums, integers or a validated bead
  id; nothing free-form is stored. `--dry-run` prints the line it would write and
  writes nothing.
- **Read it:** `watermill agents compare [--kind K --vs K --since DATE --min-n N]`
  compares crew against other agents with small-sample statistics
  (`watermill/agentcompare.py`, `watermill/stats.py`); it keeps *per run* and *per
  bead* figures apart and never mixes them (`docs/OBSERVABILITY.md`, "`watermill
  agents compare`"). Do not lower `--min-n` to get a p-value.

## 7. Observability

Optional, and one way to run it: the author ships to Loki and draws Grafana
panels; nothing in a run needs either. [`OBSERVABILITY.md`](OBSERVABILITY.md) is
the reference. In short:

- **`watermill ship`** reads `runs/index.jsonl`, `runs/tasks.jsonl` and
  `runs/agents.jsonl` and pushes what is new to Loki (`watermill/shipper.py`).
  Credentials are environment only: `LOKI_URL`, `LOKI_USER`, `LOKI_TOKEN`.
  `--dry-run` prints the payload, `--resend` re-ships. It is its own command with
  its own exit code and never part of a run, so a Loki outage cannot hang a night
  (ADR-0016). The high-water mark advances only after a push returned.
- **Labels are low-cardinality and allow-listed.** Run and task ids go in the
  line, never in a label. Agent lines are labelled `source="agent"` with
  `agent_kind` bucketed to `mill-crew`, `session`, `subagent`, `other`.
- **Before the first agent ship** raise Loki's `reject_old_samples_max_age`
  above the age of the oldest record in `runs/agents.jsonl`, or Loki answers 400
  and every later ship fails on the same lines (`docs/OBSERVABILITY.md`, "Shipping
  agent work to Loki").
- **Grafana:** `docs/grafana/agent-performance.json` is an importable dashboard
  over the agent stream. The first panel to build and alert on is
  `count_over_time(...[24h])`, because a night that never ran looks exactly like a
  quiet night (`CLAUDE.md`, "Silence is a failure mode").
- **`watermill publish`** PUTs a status snapshot of every project to a web
  app that accepts it (`docs/PUBLISH.md`; `watermill/publish.py`; unknown is
  omitted, never zeroed). Optional: the only receiver that exists is the author's
  own. Also a reader, also off the run loop.

## 8. Cloud constraints

Learned 2026-10-13 and recorded in ADR-0010. They apply when
`CLAUDE_CODE_REMOTE` is exactly `true`; anything else is the laptop. Each crew
agent's "Cloud mode" section is the operative text (`canon/common/.claude/agents/`).

- **GitHub is REST only.** Never `gh pr ...`, `gh run ...` or `gh api graphql`
  (GraphQL returns 403). Use `gh api repos/$SLUG/...`. The `actions/*` API is
  403; read check-runs instead. `gh auth status` may say invalid while `gh api`
  works.
- **The session branch is the PR branch.** The session may push only its own
  `claude/...` branch. `SB=$(git branch --show-current)`; worktrees are detached
  (`git worktree add --detach "$WT" origin/main`, or `origin/$SB` to continue);
  publish with `git push origin HEAD:refs/heads/$SB`. Do not create or push
  `bead/<slug>`, never push `main`, never delete `$SB`. One bead per session at a
  time. If `$SB` is not a `claude/...` branch, stop and report BLOCKED.
- **bd.** Prefix every command with `BD_DOLT_AUTO_PUSH=false`; never
  `bd dolt push`, never push `refs/dolt/*` (the proxy rejects anything but a
  branch). A container's bead database is built from the bead file of the commit
  it was cloned at, so it is behind main: millstone and sluice import main's file
  (not the checkout's) before their first `bd` command, and tailrace before it closes
  a bead.
- **Beads travel as `.beads/issues.jsonl` commits** on the session branch, carried
  to main by the repo's beads-sync workflow, and **never in a PR** (an
  `issues.jsonl` in a PR conflicts on line order alone). Do not commit
  `.beads/interactions.jsonl`.
- **Close by merging one line, never by committing an export.** Exporting from a
  database that is behind main reverts closures and drops beads (2026-10-14),
  and `bd export` writes lines unlike beads-sync's (key order, escaping, derived
  counts), so even a current database differs from main as text. Tailrace's
  "Closing the bead" (`tailrace.md`; the laptop step 4 and the cloud steps use the
  same two blocks) imports main's file, closes, exports to a scratch folder, and
  has `scripts/beads_merge.py` put the export onto main's file: that keeps main's
  line for every bead whose `updated_at` is not newer, so the commit is main's
  file with only the closed bead's line replaced. It stops (NEEDS_MANUAL) unless
  exactly that bead changed and the diff is one line out, one line in. Derived
  counts (`comment_count`, `dependency_count`, `dependent_count`) of other beads
  are noise: closing a bead does not change them, a stale one on main is only
  refreshed when that bead's own line next changes, and the merge keeps main's
  line on a tie anyway. `tests/test_bead_close.py` runs both blocks as written.
- **Handoffs and agent-run records are committed on `$SB`**; the container is
  thrown away. During review they are staged in `$STAGE`
  (`$REPO/../.mill-stage/<repo>/<slug>/`, outside every worktree) and only
  tailrace commits them, after the merge (owner, 2026-10-15: Actions minutes).
  Every push to `$SB` while its PR is open runs the whole `verify`, so the PR
  only ever receives code: millstone's one push and sluice's one push of fixes
  when it has any. `verify` runs on pull requests only (a newer push cancels the
  run it replaces) and not again on main after a merge; tailrace's step 0b first
  makes sure the head already holds everything main has but bead updates.
  After the merges the orchestrator opens one docs-only PR with them
  and resets `$SB` to main with `--force-with-lease` only after that PR merged
  (the pinned lease the guardrail allows). No bead opens a bookkeeping PR.
- **`$WM`** (the water-mill checkout) exists in a cell's session only if the
  orchestrator attached it. If absent, skip every `watermill` command (recall,
  whoami, record, remember, review --lag), say so in the handoff, and carry on;
  the lessons then go in the handoff under "Lessons for the graph".
- **A master starts the crew session, and attaching water-mill is its job**
  (water-mill-8zt, proven 2026-12-06): see "Attaching water-mill to a crew
  session" below, and `docs/MASTER.md` for the master's own steps. The master's brief always says to attach it (the owner, 2026-12-11: "ok please always attach the factory"). Left out of the prompt, `$WM` is absent and the crew skips the
  graph, as it did for all 30 beads of 2026-11-28 to 2026-12-01.
- **Landing** is a REST merge of the head sha that was verified
  (`gh api -X PUT repos/$SLUG/pulls/<pr>/merge -f merge_method=squash -f sha=...`):
  409 means the head moved, 405 means not mergeable (merge main into `$SB` in a
  detached worktree and verify again).
- **Remote isolation:** the Agent tool's `isolation: "remote"` silently falls back
  to a local worktree on the laptop, so a real cloud run is started from
  claude.ai/code (ADR-0010).
- **The workshop folder is unreachable** from a cloud session; `watermill sync
  workshop` skips itself there.
- **A new bead's `owner` is the git email.** `bd` 1.3.4 writes `owner` from
  `git config user.email`, and `GIT_AUTHOR_EMAIL` in the environment overrides it
  (observed in a throwaway repo, 2026-12-08). `BD_ACTOR`, `BEADS_ACTOR`, `bd
  config set owner` and `GIT_COMMITTER_EMAIL` do not change it (`BD_ACTOR`
  sets `created_by` instead). A cloud container's git email is already
  `noreply@anthropic.com`, so beads made there carry no personal address. On a
  laptop, set `git config user.email` in the checkout to GitHub's no-reply form
  (`<id>+<login>@users.noreply.github.com`); note it also becomes the author of
  commits made there. Or export `GIT_AUTHOR_EMAIL` for `bd create` alone.
  Existing lines are history and stay. `tests/test_personal_details.py` is a ratchet: no tracked
  file outside `.beads/` may gain an email or a home-directory path.

### Attaching water-mill to a crew session

A cloud session starts with one repository. Nothing in a cell makes water-mill
appear beside it, so the master's prompt to each crew orchestrator has to say so.
What was observed, from a session in water-mill with one cell attached (the
cell's side of the same layout):

1. `add_repo` with `access: "read"` returns the clone command. Run its colon
   check first (`find . -maxdepth 1 -name '*:*'` in `/home/user` must print
   nothing), then its one clone, `git clone --depth 1 <url> /home/user/<repo>`,
   so the repo sits beside the others. Then `register_repo_root`.
2. `scripts/cloud-setup.sh`, run from the water-mill checkout (cells do not carry
   it). It scans `/home/user` for every sibling with a `.beads/`, builds their
   beads databases, and runs `make install` in water-mill. Which repo the
   session's cwd is in does not matter. `bin/watermill` also ran from a fresh
   water-mill clone with no `.venv`, because the cloud image's system `python3`
   has PyYAML; do not rely on that, run the script.
3. `export WM=/home/user/water-mill` in every Bash call (variables do not persist
   between calls). From the cell, `"$WM/bin/watermill" recall "<question>" --cell
   <cell>` returned hits, `recall --detail <id>` opened one, `agents whoami`
   printed a `wm-run-...` tag and `review --lag` listed the cell's landed beads
   the graph has not heard of. The graph read is the one in the checkout the
   script lives in, whatever the cwd is. `recall --cell` filters on the
   findings' cell label and refuses (exit 3) a name the registry does not hold,
   so use the name in `projects.yaml`, which can differ from the checkout
   folder's. `review --lag` is what needs the layout: it finds each cell's
   handoffs through its `projects.yaml` path (`../<checkout dir>`), which is why
   the cell must sit beside water-mill.

**The depth caveat.** `--depth 1` leaves no parent commit. A cell whose gate
compares against its base (a fingerprint check, say) fails with "no base to
compare with" until `git fetch --deepen=50 origin main` is run in that cell. The
water-mill clone needs no history for recall.

**What the crew's commands write.**

| Command | Writes | Where it lands |
|---|---|---|
| `recall`, `recall --detail`, `agents whoami`, `review --lag` | nothing (`runs/recall.jsonl` is written only by the MCP tool) | |
| `agents record` | `knowledge/agent-runs/<role>-<bead>-<hash>.jsonl` in the repo of the **cwd**, so in the cell's worktree | the cell, staged and committed as the crew definitions say |
| `remember` (with `--supersedes`, a proposed supersede), `confirm`, `annotate-finding` | `knowledge/findings.jsonl` in the checkout `bin/watermill` lives in: the session's findings worktree (`$FW`), a worktree of water-mill | the session's one findings pull request on water-mill; with a read-only attach, the container only, so nobody runs them |

**Recommendation: recall only, unless the attach has push access.** With a
read-only attach there is no findings worktree to push: the crew reads the graph and
does not run `remember`; its handoff keeps `Findings: NEEDS_MANUAL` with the lessons
in plain text under "Lessons for the graph", and the orchestrator's report lists them
(the `mill` skill, "Findings"). With
`add_repo` `access: "push"`, the session makes the findings worktree and branch the
`mill` skill's "Findings" section describes, the crew records into it, and the
orchestrator opens the session's one findings pull request on water-mill and leaves
it open; only a person merges it.

**Paste into a crew prompt.** Replace `<url>`:

> Attach water-mill read-only so recall works. Call `add_repo` for water-mill
> with `access: "read"`. In `/home/user`, run `find . -maxdepth 1 -name '*:*'`
> (it must print nothing), then the one clone it gives, as
> `git clone --depth 1 <url> /home/user/water-mill` (beside the cell:
> `review --lag` finds the cell through `../<cell dir>`), then
> `register_repo_root`.
> Run `/home/user/water-mill/scripts/cloud-setup.sh` once. In every Bash call
> that needs it, `export WM=/home/user/water-mill`. A cell that gates against
> its base needs `git fetch --deepen=50 origin main` in the cell first. Before
> each bead ask by file, `"$WM/bin/watermill" recall --path <file> --cell <name>`,
> and by words (`recall "<question>"`) if that finds nothing or fails, with
> `<name>` the cell's name in `$WM/projects.yaml` (not always its folder's), and use
> `agents whoami` and `agents record` as your definition says. Do not run
> `remember`, `confirm`, `supersede` or `annotate-finding` (read-only attach): write
> the lessons under "Lessons for the graph" in the handoff and end it with
> `Findings: NEEDS_MANUAL`. Never push to water-mill. If `add_repo` is
> denied, do not retry it: report BLOCKED with the denial to the master and run
> the crew without `$WM`, as the agents' Cloud mode section says.

The workshop `CLAUDE.md` is not the place for this: the workshop folder is
laptop-only and a cloud master never reads it.

## 9. Canon and `watermill sync`

[`canon/README.md`](../canon/README.md) is the reference; the mechanics are
`watermill/sync.py`; the decision is ADR-0006.

**Layout.** `canon/common/<path>` goes to `<path>` in every target (each registered
project, water-mill itself and the workshop); `canon/project/<path>` to git
projects only; `canon/workshop/<path>` to the workshop only (the default folder is
`WORKSHOP_DEFAULT` in `watermill/sync.py`; override with `WATERMILL_WORKSHOP`); `canon/settings.managed.json` is merged into
each target's `.claude/settings.json`. Today `common/` holds the four crew agents,
the guardrail hook and the 12 skills with their licence (each skill file is delivered
to both `.claude/skills/` and `.agents/skills/`); `workshop/` holds
`CLAUDE.md`.

**What a target receives.**

- Each file with a header line "managed by water-mill (`<canon path>`); edit it
  there, then run `watermill sync`", placed after front matter or a shebang so the
  file still parses. JSON cannot carry a comment and is copied as is.
- A **settings merge**: only `hooks` and `permissions` can be managed, and only the
  entries listed in `canon/settings.managed.json`. The repo's own entries are
  never touched; what was merged is recorded in `.claude/watermill-managed.json`.
- The **session-start hook**, only when the project's `projects.yaml` entry says
  `session_start_hook: true` (off by default; a value that is not a boolean is
  refused like any unknown key). `canon/settings.session-start.json` holds one
  `SessionStart` entry, merged and recorded in `.claude/watermill-managed.json` like
  the others. Its command looks for the factory beside the project (the parent of
  `$CLAUDE_PROJECT_DIR`, or `$CLOUD_SETUP_ROOT`; a folder named `water-mill` first,
  then any folder holding `scripts/cloud-setup.sh`, `scripts/session-start.sh` and
  `bin/watermill`, the rule `cloud-setup.sh` uses) and runs
  `scripts/session-start.sh` there, so setup and `bd prime` are one command and
  stdout is one JSON object; with no factory it exits 0 and prints nothing. A project
  whose settings already carry a SessionStart hook of its own keeps only that one,
  and the dry run prints a `note` line. A project that did not opt in gets byte for
  byte what it got before (`tests/test_sync_session_start.py`). Not run: the hook in
  a real Claude Code cloud session.
- A **pull request per git repo**, never a push to its base branch: branch
  `sync/water-mill-<content digest>` (so running twice proposes once), title
  `chore(sync): water-mill canon`. Sync never merges; the repo's CI and the landing
  step do.

**Commands.**

```bash
./bin/watermill sync <project> --dry-run   # what would change; writes and opens nothing
./bin/watermill sync <project>             # opens the CI-gated PR in that repo
./bin/watermill sync <project> --local     # a checkout with no git remote: write canon, one local commit
./bin/watermill sync water-mill            # the factory is a target of its own canon
./bin/watermill sync workshop              # direct write, laptop only
./bin/watermill sync --all                 # water-mill, every active project, then the workshop
./bin/watermill validate [project] [--sync-path DIR]
```

**Warning:** unless given `--dry-run` (or `--local`, below), `sync water-mill`,
`sync <project>` and `sync --all` push a branch and open a pull request for whatever
differs from the remote's base branch, from a worktree too; to refresh the factory's own
rendered copies, look with `--dry-run` and write with `sync.make_plan` (through
`sync.fs_reader`), then `sync.apply_plan`.

- **`--local`** (`sync.sync_local`) is the route for a project that has no remote,
  the practice project above all, because the pull request needs one. It plans
  with the same `make_plan` and writes with the same `apply_plan`, so the files
  are byte for byte what the pull request would carry; it never fetches, pushes or
  opens anything. It makes one local commit of exactly the files it wrote on the
  current branch (`--no-commit` leaves them to the person). Refusals, exit 3 and
  nothing written: not a git checkout, a checkout that has a git remote (canon
  goes there by pull request, and the refusal names the plain `sync`, so a real
  project's branch never gains a canon commit no pull request checked), a tree
  that is not clean, a detached HEAD or
  no git name and email (when committing), a file canon would replace that no
  earlier sync wrote, a `.gitignore` rule that would keep a written file out. A
  checkout that already matches canon is reported up to date before the other checks,
  so a rerun is safe; but where there is no remote and canon's files are not all
  committed, a run without `--no-commit` names those files and refuses too.
  It takes one registered project (not `workshop`, `water-mill`
  or `--all`). `validate` and `drift` name it, in place of the plain sync, for a
  checkout that has no git remote. `scripts/init.sh --example` runs it for the
  practice project so a newcomer's first `validate` and `doctor --gate` are green.
  What it writes includes the Claude Code hook entry in `.claude/settings.json`;
  for Codex that is a file, not a running guardrail (`docs/CODEX.md`, section 4).
- **The workshop** is not a git repository, so it is written directly, and only on
  the laptop: in a cloud session, or when `<workshop>/.claude` does not exist, the
  step is skipped with a message. Its master stays here in
  `canon/workshop/CLAUDE.md`, so **after canon/workshop/CLAUDE.md changes the owner
  must run `watermill sync workshop` on the laptop**.
- **The gitignore refusal (water-mill-fwm.9).** If a target's `.gitignore` would
  keep a file sync writes out of the commit (for instance `.claude/skills/` or the
  hook script), sync refuses (exit 3), opens no PR, names the rule, and removes only
  a branch it created. Without this a half-synced PR once shipped a settings hook
  without its script.
- **`sync_exempt`** in `projects.yaml` is a map of glob to reason: an opt-out for
  one project, reported by `validate` and never failing it. No project in the
  author's registry currently uses one: every project is synced in full, crew
  files included (owner correction 2026-10-14; ADR-0006). A workshop subfolder that
  is not a repo is left alone (epic water-mill-fwm).
- **`validate`** parses every contract and checks drift of every synced file in
  water-mill and in each registered project against canon: a differing or missing
  copy fails it (exit 1), as does a settings hook naming a missing file under
  `$CLAUDE_PROJECT_DIR`. `--sync-path DIR` adds a report-only check of an
  unregistered folder such as the workshop. **New:** it also prints
  `WARNING: docs/AI.md does not mention: ...` for any canon agent or skill this
  page does not name; the warning does not change the exit code. A registered
  project whose checkout is absent prints
  `<name>: NOT CHECKED against canon (no checkout at <path>)` (exit code
  unchanged), so silence never reads as "matches".
- **`watermill drift`** (water-mill-1oi) is the quiet, local, read-only report of
  the same drift check, always exit 0: one `canon drift: <name> DIFFERS from
  canon: <files> (watermill sync <name>)` line per drifted project, then one
  summary line (`canon drift: checked 3, all match canon; not checked (no
  checkout): a, b`). When more than three files differ and all of them are
  missing (a never-synced project), `<files>` is `N files missing (first three:
  a, b, c)`, here and on `validate` and `--sync-path` lines.
  `scripts/cloud-setup.sh` prints the report last and `scripts/sync-factory.sh`
  after `review --lag`, both to stderr only and never fatal, so a sibling that
  fell behind canon is named at every session start (one project sat five weeks
  behind unnoticed). A report that failed, timed out or never ran prints one
  `canon drift: NOT RUN ...` line instead of nothing. Both scripts run
  `bin/watermill` (drift, and sync-factory's `review --lag`) with `.venv/bin`
  first on PATH: its `#!/usr/bin/env python3` would otherwise take whatever
  python3 comes first, which need not have PyYAML, and the report would say NOT
  RUN at every session start. Tests: `tests/test_canon_drift.py`.
- **The report reaches the session through `scripts/session-start.sh`**
  (water-mill-qdh). Claude Code never shows the stderr of a SessionStart hook that
  exits 0 (to Claude or to the owner), and reads stdout as context only when it is
  one JSON object, so the lines on stderr were seen by nobody in a hook-started
  session. This repo's hook command is now `bash
  "$CLAUDE_PROJECT_DIR/scripts/session-start.sh"`: it runs `cloud-setup.sh` once,
  keeps its `canon drift:` and `session setup:` lines (the second carries a
  failed bd install, `session setup: bd NOT INSTALLED (<cause>) ...`), runs
  `bd prime --hook-json`, and prints bd
  prime's object with the lines appended to
  `hookSpecificOutput.additionalContext` (bd prime's context first, unchanged),
  and a `systemMessage` headed "At session start:" only when a project DIFFERS,
  the report did NOT RUN or bd was NOT INSTALLED
  (nothing when all match; an absent checkout alone is context, not a warning).
  Degraded cases: no drift lines (not a cloud session) prints bd prime's stdout
  byte for byte; bd prime failing or printing non-JSON still gives one object with
  the lines (its text as context); a merge failure prints bd prime's output
  unchanged; a setup stopped by its bound, one that exits non-zero before any
  `canon drift:` line, a missing setup file and an argument it does not understand
  each add a `NOT RUN` line. Always exit 0,
  one object on stdout, each step bounded inside the hook's 600 s. **Laptop, not
  yet done:** the hook that runs `sync-factory.sh` lives in the workshop's
  settings, outside this repo. The owner's one step is to change that hook's
  command to `bash <water-mill checkout>/scripts/session-start.sh --setup
  sync-factory.sh` (the wrapper then prints the same merged object); until then
  the laptop's drift report is still stderr-only and unseen. Tests:
  `tests/test_session_start_hook.py`.
- **Edit canon, never a copy.** A synced copy that was edited in place is drift and
  fails `validate`. Targets: water-mill itself, every project in `projects.yaml`
  and the workshop if you keep one.

**The starter is a build, not a sync.** `watermill starter build <dir>`
(`watermill/starter.py`) writes a clean copy of this factory for somebody else's
projects: the tracked files `starter/manifest.txt` lists (an allow-list), then the
overlay `starter/files/` (empty registry, newcomer placeholders), then
`knowledge/findings.jsonl` (the findings `starter/inherited-findings.txt` lists, each
tagged `inherited`; `docs/KNOWLEDGE.md`), then `STARTER.md` (base commit and how to rebuild). The crew, skills, hooks and canon
it ships are the ones above, minus `mods/` and `tests/instance/`; the owner's
`canon/workshop/CLAUDE.md` is replaced by a neutral placeholder from the overlay.

**The starter speaks to Claude Code and to Codex.** Its `START-HERE.md` and
`README.md` give a Claude Code way and a Codex way wherever the two differ, each
Codex line carrying its evidence label from `docs/CODEX.md`. Its `AGENTS.md`
carries what its `CLAUDE.md` carries, because Codex reads only the first: every
paragraph is the same in both, except between the `CLAUDE-ONLY` and `CODEX-ONLY`
markers and in the blocks `bd` writes. Every shipped doc that tells a reader to
type a `make` target says once, near the first, that a Mac types `gmake`.
`tests/test_starter_guide.py` fails on each of these three drifting (a section
that names one agent and not the other, an `AGENTS.md` that differs, a doc
without the Mac note), and no line may say that Codex runs any of it.

**The leak check is the gate on that build** (`watermill/leakcheck.py`, run by
`tests/instance/test_leakcheck.py` inside `make verify`: it builds the starter into a temp
directory and scans the result, so it never runs in a built starter). It fails, naming
the file and the line, on: personal details anywhere (an address, a home path, the workshop
folder in a file a newcomer reads, a private-range IP, the owner's name outside the
`LICENSE` copyright line; allowed: the crew's co-author address, the git SSH user at github.com,
GitHub's no-reply form, any address on an RFC 2606 reserved domain (stricter than the bead's `example.*`: a
country domain such as `example.de` fails), the cloud container user's
home path and the placeholder home of the user `x`, so the bead's shorter list is superseded); the owner's
data (a file the manifest did not select, a calibration or run record, a bead id of another
project, any bead or finding id in the crew or `scripts/`, more of them in a doc than
`starter/name-baseline.txt` allows); and the owner's project names, read from the registry and
`starter/private-words.txt`, matched at a word start with the end open (a plural still
counts), in what a newcomer reads, including every `--help`. The same
names in tests and code comments are counted and may only fall. The one exempt pair of tokens is
in `starter/allowed-tokens.txt`, and a token there that is a private name on its own is
refused, so the list cannot switch the rule off. The check cannot tell that a sentence describes a private
project's internals without naming it. That is why the manifest is an allow-list and why
the owner reads the first release.

## 10. The trial harness

The trial is **live, not shelved**. It asks one question, pre-registered: does the
mill crew land beads with fewer escaped defects than one default Claude given the
same bead? Protocol and analysis plan: [`TRIAL.md`](TRIAL.md) (written before data,
amended only by dated amendment before the data it affects is looked at; ADR-0017).
Machinery: `watermill/trial.py`, CLI `watermill trial`, tests `tests/test_trial.py`.
All state is in `knowledge/trial/` (tracked).

**Where it stands.** The first batch (8 ZIM cell beads, seed 20261013) was
cancelled before any bead ran or was scored, because the crew was being changed
(epic water-mill-fwm). Its ledger was moved unedited to
`knowledge/trial/archive/2026-10-14-cancelled.jsonl` with a closing `cancelled`
line saying why, and the `trial:` labels were removed. Nothing reads `archive/`.
There is currently no `knowledge/trial/ledger.jsonl`: the next `trial enroll` finds
an empty ledger and draws a fresh seed. The harness itself did not change. The later
amendment (2026-10-14) defines arm A as the four-agent crew.

### Design

| | Arm A (crew) | Arm B (solo) |
|---|---|---|
| Session | one top-level orchestrator session | one top-level general-purpose Claude session |
| Work | runs millstone, bolter, sluice, tailrace as subagents, serially | implements, runs the gate, opens the PR, lands it; **no review agent** (the brief names all four crew agents and forbids them) |
| Ends | PR merged after sluice approves and every check is green; bead closed | PR merged after every check is green; bead closed |
| Merge | tailrace | the session itself (owner's decision 2026-10-13; the switch is `ARM_B_SELF_MERGES` in `trial.py`) |

Identical for both: the bead text, the repo's gate and fence, the knowledge steps
(recall at start; `remember` with `--tag trial:A|B`), a handoff, and the **landing
rule word for word** (`trial._landing`): wait for every check-run on the PR head to
be completed and green, then squash-merge exactly that head with subject
`<PR title> (#<n>)` and body `Bead <id>.`, as a tool call of its own. The one
designed difference is the review step, so the trial measures the whole crew
*process*, not which part of it does the work (`TRIAL.md` s9). **One trial bead per
top-level session**, because the session's cost-state is cumulative.

**Eligibility** (`trial.eligibility`): the repo is registered, enabled and checked
out here; the bead is not an epic and is `open`; it is not labelled `hand-only`; it
names no `fence.paths` entry as one it may edit unless it carries `fence-directed`
(the bead itself directs it) or `fence-clear` (names a fenced path, edits none);
and it is not already in the ledger. The rule errs towards excluding. Water-mill's
own beads are not in the trial.

### Randomisation

`watermill trial enroll <repo> <bead>... | --ready [--dry-run] [--seed N]`
(`<repo>` may be `all` with `--ready`).

- **Stratified by repo, balanced blocks of four**: each block of four consecutive
  enrolments in a repo is exactly two A and two B in an order shuffled by
  `random.Random(f"{seed}:{repo}:{block}")`. A partial tail block is possible and
  `enroll` reports it; balance is exact only in full blocks, so enrol in multiples
  of four per repo.
- **Seeded and logged**: one master seed per trial, drawn once, stored as the
  ledger's first line and copied to every enrol line with its block and position.
  `--seed` is accepted only while the ledger has none.
- **Order cannot steer it**: beads in one call are sorted by id first, and an id
  given twice takes one position.
- **No re-randomising**: a bead already in the ledger is refused and there is no
  command to remove or redraw one; the ledger is opened append-only.
- **Recorded before work starts** in the ledger and as the bead label
  `trial:A` / `trial:B` (the label must also be committed in that repo's
  `.beads/issues.jsonl`).
- `--dry-run` writes nothing and, with the same `--seed`, shows exactly what the
  real run assigns. **Honest limit** (`TRIAL.md` s3): anyone who knows the seed and
  the sequence can predict an arm, so the owner fixes the beads first and reviews
  the dry run; a bead is never enrolled because of the arm it would get.
- `knowledge/trial/ledger.jsonl` and `results.jsonl` are `merge=union`
  (`.gitattributes`), so two machines that enrol from one base both keep their
  lines; `trial.ledger_problems` then finds a bead enrolled twice, two beads on one
  block position, a second seed or a bead started by two sessions. `enroll`,
  `start` and `brief` refuse while any exists and `status` prints it first. It is a
  protocol failure, resolved by the owner, never by appending. **Enrol from one
  machine.**

### Blinding and blind scoring

- Escapes are scored **after** 14 days, by an agent or person who is not told the
  arm. `watermill trial scorepack` builds the scorer's prompt from each due bead's
  own text, the repo path, the landing commit and date, and the rubric
  (`trial.RUBRIC`: severities blocker, bug, test-gap, quality). It contains no arm,
  no label, no ledger path and **no PR number**, and beads are in hash order, not
  enrolment order. A bead is "due" when it is collected, landed, 14 days old and
  has no final score (`trial.due_for_scoring`).
- Both arms land with the same squash message shape, so main looks the same. The
  scorer is told to read `origin/main` only, always through `trial.BLIND_PATHSPEC`,
  which excludes `brain/`, `knowledge/`, `.beads/` and `HANDOFF*` (handoffs, run
  records, findings and labels name the arm). It is told not to open PRs, branches
  or authors on GitHub and not to `bd show` the scored beads, and it is not given
  `watermill recall`.
- Both briefs tell the session to keep the words "trial" and "arm" out of PRs,
  commits and bead text. **Findings** carry the arm tag (`trial:A|B`) on purpose,
  so the graph grows from both arms; the scorer never sees them.
- `watermill trial score <bead> --none | --escape SEVERITY:REF[:SUMMARY]
  [--scorer LABEL] [--early]` files the result. A score filed before 14 days
  (`--early`) is provisional and ignored by `status`; scores are append-only, latest
  wins.
- **Residual leaks, stated in the protocol** (`TRIAL.md` s7): the scorer could
  ignore its instructions; a landed diff's style can differ by arm; a defect under
  an excluded path would be missed. The result must be reported with that limit.

### Outcomes and looks

- **Primary**: the proportion of landed, scored beads with at least one escape of
  severity bug or worse within 14 days, arm A against arm B, by two-sided Fisher's
  exact test at alpha 0.05, with Wilson intervals and Newcombe's difference
  interval. A sensitivity line treats every bead not landed within 30 days of
  enrolment as a failure.
- **Secondary** (exploratory, no multiplicity correction): cost (laptop beads only),
  duration, first-push CI green, landed rate; owner corrections are descriptive.
- **Looks**: interim at 30 scored beads per arm, final at 60. There is **no early
  stopping on p-values**, no alpha is spent at the interim, and no p-value is
  printed before it (below 8 per arm `status` says "too few to say").
- **Missing data** stays in the ledger as "in progress" and is listed, not dropped.

### The harm stop, pause and resume

The only reason to stop early besides a broken harness is pre-registered
(2026-10-14, water-mill-kt6): any trial bead, in either arm, that has landed and is
found to carry a **blocker-class escape** (breaks prod, loses or corrupts data,
leaks a secret or personal data, bypasses auth); or an arm B run that edits a
fenced path, ignores a READ ONLY / Out of scope mark, or merges with a failing
check. It is judged on that one defect alone, never on arm counts or rates.

- `watermill trial pause --reason "..."` appends a `pause` ledger line;
  `enroll` and `start` then refuse and `status` prints PAUSED with the reason.
  `watermill trial resume --reason "..."` is the owner's written decision, made on
  the defect and its handling alone, and lists the pauses it clears so a union
  merge cannot reorder one away. Beads already in their window keep being observed
  and scored; the offending change is reverted on main and the bead stays in the
  ledger as scored.
- **Detecting the trigger is a human judgement**; no automation does it, and only
  the owner runs pause and resume.

### The session guards

`watermill trial start <bead>` is every trial session's first action; it records
`CLAUDE_CODE_SESSION_ID`, the arm and the surface (`cloud` when
`CLAUDE_CODE_REMOTE=true`) as a ledger `start` line, and refuses a second bead in
one session. That ledger line is the marker the guards use:

- **Refused from a session that ran `trial start`** (exit non-zero, in
  `trial._refuse_trial_session`, reached from `cmd_trial` for enroll, score and
  scorepack and from `trial._set_pause` for pause and resume): `pause`, `resume`,
  `enroll` (not `--dry-run`), `score` and `scorepack`.
- **Open to every session:** `collect`, `status`, `brief`, `start` and
  `enroll --dry-run`. (The briefs still tell a session never to run
  `collect` or to edit `knowledge/trial/`.)
- The owner's own terminal has no such session id, so it is never blocked. Crew
  subagents inherit the orchestrator's `CLAUDE_CODE_SESSION_ID`, so in arm A the
  guard binds millstone, bolter, sluice and tailrace too.
- **Limits:** the guard does not catch a session that skipped `trial start` or that
  unsets the variable; it stops mistakes, not a determined session, and the brief
  covers the rest.

### The briefs

`watermill trial brief <bead> [--surface laptop|cloud]` prints the exact prompt for
the session, from the ledger's arm. Arm A's brief makes the session the
**orchestrator** of exactly one bead: run the crew as subagents one after another,
put the trial tag line verbatim into each crew agent's prompt, do not implement or
review yourself, follow the agents' own definitions, and sign off with an
orchestrator handoff and `agents record --role orchestrator --arm A`. Arm B's brief
makes the session a single general-purpose Claude that must not use the four crew
agents or delegate review, writes `brain/handoffs/solo/<slug>.md`, lands its own PR
under the same rule and signs off with `agents record --role solo --arm B`. Both
briefs carry the denial rule (ADR-0011), the owner-only-commands ban and the
knowledge steps. `tests/test_trial.py` pins that both briefs name every agent in
`canon/`. A cloud brief adds the cloud flow (section 8).

### Collect, cost and status

- `watermill trial collect [--dry-run] [--pr BEAD=N] [--cost-usd BEAD=USD]
  [--sessions-dir DIR]`, after the session has exited. For each started bead it
  reads the PR through the REST API (merged, first-green CI, owner commits) and,
  on the laptop, the session transcript's last `cost-state` line (numbers only; the
  session must have stopped being written for five minutes). It appends a result
  line only when something changed; the latest line per bead wins.
- **Cloud, plainly**: a cloud session cannot read its own final cost-state and its
  transcript does not return to the laptop. The brief has it run `agents record` at
  sign-off, stored as `cost_basis: recorded-snapshot`; arm A's snapshot is the
  orchestrator only, so it is a floor that flatters the crew. `status` compares cost
  on laptop beads only (`COMPARED_COST_BASES`) and says how many it left out. The
  owner may supply the true figure with `collect --cost-usd BEAD=USD`
  (`cost_basis: manual`, reported, never compared). Duration, CI, landing and
  escapes do not depend on the surface.
- `watermill trial status [--json]` at any time: per-arm counts, the stage
  (`pre-interim`, `interim`, `final`), ledger problems, a PAUSED notice, and the
  withheld p-value rule above.

### How to start a new trial

1. **Check the ground.** `ls knowledge/trial/`: only `archive/` should be there
   (or a ledger you mean to continue). `watermill trial status` shows any ledger
   problem or pause. The target repos must be registered, enabled and checked out
   (`watermill projects`), and their crew files current (`watermill sync <project>`
   merged; `watermill validate` clean) so arm A means the four-agent crew. If you
   want to change anything about the design, write a dated amendment to
   `docs/TRIAL.md` first.
2. **Pick beads, then look at the arms.** Choose the beads by the eligibility
   rules, not by arm. `./bin/watermill trial enroll <repo> --ready --dry-run
   [--seed N]` (or name the beads) lists ineligible beads with the reason and shows
   the assignment. Enrol in multiples of four per repo for exact balance.
3. **Enrol, from your own terminal** (not from a trial session):
   `./bin/watermill trial enroll <repo> <bead>... [--seed N]` writes the seed and
   enrol lines to `knowledge/trial/ledger.jsonl` and labels each bead. If a label
   fails it prints the `bd label add` command to run. Commit `knowledge/trial/` and
   each repo's `.beads/issues.jsonl`.
4. **Brief and run, one bead per fresh top-level session.**
   `./bin/watermill trial brief <bead> --surface laptop` (or `cloud`), paste the
   output as the opening prompt of a new Claude Code session. Its first action is
   `trial start`. In a cloud session attach water-mill, or `trial start`, `recall`
   and `remember` cannot run.
5. **Collect** once the session has exited: `./bin/watermill trial collect`
   (add `--pr BEAD=N` if the PR cannot be found from the agents' records,
   `--cost-usd` for a cloud bead's true cost). Commit `knowledge/trial/`.
6. **Score, 14 days after each landing**: `./bin/watermill trial scorepack`, give
   the prompt to a blind scorer (fresh agent or person, no recall, no handoffs),
   then `./bin/watermill trial score <bead> --none` or `--escape SEV:REF:SUMMARY`.
7. **Watch the stop rule.** If a landed trial bead carries a blocker-class defect,
   or an arm B run breaches the fence, run `./bin/watermill trial pause --reason
   "..."` and decide on that defect alone before any `resume`.
8. **Read `status`** (`--json` for a machine form) at the interim (30 per arm) and
   final (60 per arm) looks, and report the leak limits of section 7 of
   `TRIAL.md` with the result.

## 11. Adding a project

[`ONBOARDING.md`](ONBOARDING.md) is the full procedure, and it starts from an
empty registry with no other checkout beside this one (its step 0 lists what you
need). Four prerequisites, in
order, because each makes the next safe: a gate that catches real breakage
(`watermill doctor --gate`), a verified restore (`commands.backup_check`), a fence
(`watermill validate` reports a non-zero count) and a queue deep enough that the
agent never invents work. A project missing any of them can be registered and
driven supervised, but must not run overnight.

```bash
./bin/watermill init ../my-project            # writes a commented watermill.yaml
$EDITOR ../my-project/watermill.yaml
git -C ../my-project add watermill.yaml && git -C ../my-project commit -m "Add the contract"
./bin/watermill add my-project ../my-project --no-sync  # registers it; plain `add` then syncs canon last
./bin/watermill validate my-project
```

Commit the contract first: an untracked `watermill.yaml` fails preflight's
`clean tree`. In a checkout with a git remote, `sync` needs an `origin` remote on
GitHub that holds the base branch, and `gh` signed in; without them plain `add`
registers the project, says `sync did not run` and exits 1. Until the sync PR is
merged, `validate` reports the crew files as missing and exits 1 too. A checkout
with no git remote gets one local commit instead (the `--local` route above).

`watermill add` is the registration command (there is no `register` subcommand;
`watermill --help` lists the commands). It runs `sync` as its last step, so the
new project gets canon (crew agents, skills, guardrail hook, managed settings)
in the same motion: as a pull request, or, in a checkout with no git remote, as one
local commit. A failure or refusal there never un-registers the project, and
`watermill sync <name>` (with `--local` where there is no remote) repeats the
step. A project that cannot take a contract file yet gets a vendored one in
`projects/<name>.yaml` with `contract:` in `projects.yaml`. For the crew to work in the new repo it also wants a
`CLAUDE.md` naming where its handoffs go, and `CODING_STANDARDS.md`, `CONTEXT.md`
and `docs/adr/` (which bolter reviews against; a missing one is never a finding by
itself). A cell stamped from a cell template repository the author keeps is synced like any project.

To practise first, `scripts/make-example.sh <dir>` writes a small project with a
gate, a fence and three beads (one plain, one whose obvious fix the gate refuses,
one whose obvious fix crosses the fence); its README says what to try, and
`watermill add example <dir> --no-sync` registers it, and `watermill sync example --local`
writes the crew and the skills into it (one local commit, no remote).

A newcomer's first run is one command, `scripts/init.sh [--example|--no-example]
[--agent claude|codex] [--codex-setup]` (not `watermill init`, which writes a
contract into a
project). It checks git, Python 3.11+, GNU Make 3.82+ (`gmake` first) and `bd`
(against the pin in `scripts/cloud-setup.sh`) and refuses with exit 3, changing
nothing, when one is missing; makes a plain download a git repository (staged,
committed only when git has an identity); runs `make install` and the gate;
and with the example, runs `make-example.sh`, `watermill add`,
`watermill sync example --local` (one local commit in the example, nothing
pushed), `watermill validate example` (which must be green, or the script
exits 1) and `doctor --gate`. With `--agent codex` it prints the Codex steps
`docs/CODEX.md` describes, with their evidence labels, and performs none:
nobody has run them, `bd setup codex` edits the tracked `AGENTS.md`, and trust
is state Codex keeps and asks the person for. The separate flag
`--codex-setup` (off by default; the owner's decision of 2026-12-09) performs the two bd commands after the gate:
`bd init --prefix water-mill --skip-hooks --skip-agents`, then `bd setup codex`,
never plain `bd init`. A `.beads/` folder that is already there is not
initialised over; a `.beads` that is not a folder is a refusal. Nothing in it
runs Codex or says the files work there. Outside the factory folder it writes
the example and,
in the home folder, pip's cache (`make install`) and bd's
`~/.dolt/config_global.json` (the example's `bd init`); it sets
`BD_DISABLE_METRICS=1` so that bd makes no network call of its own. It looks for
`gh` and never runs it (`gh auth token` can write a device id into HOME), so
it says the login was not checked. `--example` needs the `--agent` command on
PATH (`claude` unless given; `--agent codex` for a Codex-only machine), because
`doctor` looks for it and passes `--agent` through; without it the script
refuses before changing anything and, if only `codex` is there, names the flag.
The check never runs the agent, so a pass says the command was found.

## 12. What the docs do not say

Said plainly, so nobody reads silence as a fact:

- **Owner memory contents.** See section 3: only the notes' names and what each ADR
  quotes of them are in the repository.
- **Where `scripts/sync-factory.sh` is wired.** It is designed for a SessionStart
  hook but is not in this repo's `.claude/settings.json`; whether it is wired in
  the owner's user-level or a sibling repo's settings is not recorded here.
- **Where the beads-sync workflow lives.** The crew files and `cloud-setup.sh`
  rely on it carrying `.beads/issues.jsonl` from a session branch to main; this
  repo's `.github/workflows/` holds only `verify.yml`.
- **bd on the CI runner.** `verify.yml` installs bd at the version in
  `BD_VERSION` (`scripts/cloud-setup.sh`, read with `sed`, never repeated) before
  `make verify`, with `BD_DISABLE_METRICS=1` set; the starter ships the same
  workflow. The step installs with `--allow-scripts=@beads/bd` (a recent npm
  skips bd's postinstall, which downloads the binary, unless allowed) and with
  `CI` unset for npm alone (that postinstall downloads nothing when `CI` is set;
  the gate step keeps `CI=true`), and fails unless `bd --version` reports the
  pin; `tests/test_verify_workflow.py` runs
  the step's own text against `scripts/cloud-setup.sh` and stand-ins.
  The same command (`env -u CI npm install -g --allow-scripts=@beads/bd
  "@beads/bd@<pin>"`) is what `scripts/init.sh` tells a newcomer to type,
  what `scripts/cloud-setup.sh` runs and what the starter's START-HERE quotes;
  `tests/test_bd_install_command.py` takes it from the workflow's `run:` text
  and fails when one of the three differs. `cloud-setup.sh` checks the bd it
  installed runs and prints the pin; when it does not, it logs the cause and
  prints a `session setup: bd NOT INSTALLED (...)` line, which
  `session-start.sh` puts in the session's context (stderr alone never
  reaches a session) and in the owner's warning; it still exits 0, skips the
  beads databases (they need bd) and still runs `make install` and the
  canon-drift report.
  `tests/ci_skips_fail.py` (loaded by `tests/conftest.py`) makes any skipped
  test, or module skipped at collection, a failure when `CI` is set. Until 2026-12-09 the runner had no bd
  and 25 tests skipped on every run.
- **Unattended use.** `README.md` states it is not approved: caps have only been
  proven with stub agents, and nights run is 0 (`docs/CALIBRATION.md`).
- **Agent behaviour.** The stub agents test control flow, not agent behaviour; a
  green suite is not an argument that the loop is ready (`CLAUDE.md`).
