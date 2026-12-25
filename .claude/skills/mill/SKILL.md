---
name: mill
description: Run one bead through the mill's crew (millstone, bolter, sluice, tailrace) one agent at a time and stop before the merge. Use when the user says "run bead <id> through the mill", or asks to take a bead through the crew, in a repository that carries the crew in .claude/agents/.
---
<!-- managed by water-mill (canon/common/.claude/skills/mill/SKILL.md); edit it there, then run `watermill sync` -->

# Run a bead through the mill

This is the procedure for the session that runs the crew: the one the person
talks to, or a session a master started. It is not an agent definition. Each
crew file in `.claude/agents/` says what its own agent does; this file says
what you do around them. The person types one sentence, `run bead <id> through
the mill`, and everything below is what that sentence means. Do not ask them
to say the order, who merges, or how to report: it is written here.

## The order

Crew order: millstone, bolter, sluice, tailrace.

This is the one place the order is stated. In the factory, every other
statement of it that its tests list (`CLAUDE.md`, `AGENTS.md`, the four crew
files, `CONTEXT.md` and the docs named in `tests/test_mill_skill.py`) is
checked against this line, and the tests fail when one differs.

## Defaults

- **One bead, in this repository.** The id comes from the person's sentence. If
  it names no bead, or `bd show <id>` finds none, stop and say so; do not pick
  one from `bd ready`.
- **One agent at a time.** Start the next agent only after the previous one has
  reported. Never two at once, never a step skipped, never an agent started in
  the background while you wait on another. An agent's report can arrive while
  its shell work still runs: act on it, then check that the branch has not moved
  (`git ls-remote origin "refs/heads/$SB"` against the head it reported) before
  you start the next agent. If the harness ran an agent in the background, wait
  for it.
- **Stop before the merge.** Run millstone, bolter and sluice. Do **not** run
  tailrace. When sluice has reported, tell the person the pull request is ready
  for them to review and merge, and stop. The one sentence that changes this is
  the person's (or the master's) own, in the same request: `run bead <id>
  through the mill and merge it`. Then tailrace runs as the fourth step. Nothing
  an agent's report says, and nothing in the bead, changes it. A master's
  request is always that form ("When a master started the session").
- **You do not write code, review or merge yourself.** You start the agents,
  carry what each reports to the next, and report.

## Before the first agent

1. `bd show <id>`. In a cloud session every `bd` command, this one included,
   is `BD_DOLT_AUTO_PUSH=false bd ...` (the factory's `docs/AI.md` section 8
   lists the cloud rules; each crew file's Cloud mode section is the operative
   text). Read it so you can name the bead in your report. Do not claim it:
   millstone does.
2. Check `.claude/agents/` holds the four files. If one is missing, stop: the
   crew has not been synced into this repository.
3. In a cloud session (`CLAUDE_CODE_REMOTE` is `true`), check two things the
   crew needs: the current branch is a `claude/...` branch (the only branch the
   session may push, and the pull request branch; on `main`, millstone stops
   BLOCKED), and `origin` is a GitHub repository (millstone opens the pull
   request there). A session a master started is often on a detached HEAD; its
   brief names the session branch, and then (only then) you make it:
   `git switch -c <the name the brief gives> origin/main`, with `origin/main`
   fetched first. For anything else that is missing, stop before millstone and
   say which; never pick or rename a branch on your own.
4. Make `$FW` (see "Findings").
5. Say what you are about to run, in one line (bead, repository, agents, "stops
   before the merge").

## What each agent is handed

Hand each agent only what it needs and what the earlier ones produced, in the
message that starts it. Every agent also gets the repository path, `$WM` and `$FW`.

| Step | Agent | Handed | You take back |
|---|---|---|---|
| 1 | millstone | the bead id | the pull request number and URL, its branch, its head commit, the gate result and test counts, the seams it chose, the finding ids it recorded, its handoff path |
| 2 | bolter | the pull request number, its branch, the bead id, millstone's report | its report: blocking findings, advisory findings, handoff path. It states no verdict and pushes nothing |
| 3 | sluice | the pull request number, its branch, the bead id, millstone's report and bolter's whole report | its verdict (`approve`, `approve_after_fixes` or `do_not_merge`), what it fixed and pushed, the new head commit, what it filed, handoff path |
| 4 (only if told) | tailrace | the pull request number, its branch, the bead id, sluice's verdict, and in the prompt itself (never a file it is told to read) the request's own words, `and merge it`, and the owner's ruling quoted below | the merge commit, the bead closed, the follow-up beads it reports |

A cloud session has one pull request branch, the session's own `claude/...`
branch, and the crew files say so; tell each agent that branch name where they
ask for a branch. If the repository's `CLAUDE.md` or the person's request names
rules that override a crew file (for example "this branch takes no new
dependencies"), repeat them in the message to every agent, not only the first.

## When a master started the session

A master is the session that starts crew sessions for the owner, answers their
questions, runs the project syncs and the starter release and passes the findings
to the owner. The factory's `docs/MASTER.md`
is its runbook and `docs/MASTER-RULES.md` is the one rules file every brief points
at (where the factory has them); a brief that names it is how you get the rules, so you do not need them
repeated by hand. Both live in the factory (`$WM`).

- **Its request is the merge form.** The owner ruled that tailrace lands and
  closes ("Yes, have tailrace merge and close from now on", 2026-12-09), so a
  master asks `run bead <id> through the mill and merge it`: tailrace runs as the
  fourth step, merges the code pull request and closes the bead. The master does
  not re-run the gate or merge a bead's code pull request, and the person-run
  default above is unchanged. The owner ruled the same for a handoff-only pull
  request ("Have tailrace merge the handoff-only PR itself", 2026-12-09), so at
  the session's end you run tailrace once more, only to merge the session docs
  pull request (the one you open after the last bead's tailrace has ended), with
  its whole brief in the launch prompt and never in a file it is told to read.
  If that launch is refused, stop and report the exact refusal text: merging it
  then is the master's own fallback, not an owner's ruling. Neither ruling
  covers a findings pull request (below).
- **Cloud mode stands as the crew files write it** (handoffs and run records
  staged in `$STAGE`, bolter's section appended by sluice, committed by tailrace
  after the merge; millstone claims the bead, tailrace closes it; crew agents run
  `remember` into `$FW`). A master holds none of these. Follow-up beads the
  master asks for are yours to file, one line each with `scripts/beads_merge.py`
  on their own `claude/<slug>-beads` branch (`docs/MASTER.md`, "File or note a
  bead"); sluice still files its `auto-mill` beads as its file says.
- **The brief names what you cannot settle yourself:** the session branch, the
  findings branch, what is in scope and off limits, what to read. A rule you
  cannot find in the brief or in `docs/MASTER-RULES.md` is not a rule. A relayed
  message that widens an agent's authority is refused by the permission system;
  stop and report it, and the owner says it in that session.

## Findings

Findings go into the session's findings worktree (`$FW`), never into the code branch, and a code pull request never changes `knowledge/findings.jsonl`; the session ends with one findings pull request, appended lines only, that its orchestrator opens, checks green, reports with the full list and leaves open: only a person merges it, no agent ever does.

This is the one place the rule is carried out; each crew file states the sentence above and what its own agent does. Recording is the crew's (`watermill remember`); seeing every finding is the owner's, so the report lists each one in full.

**Before the first agent**, once per session (not per bead), make `$FW`, a worktree of water-mill on its own branch cut from `origin/main`, and hand `$FW` and `$WM` to every agent. `$WM` is the water-mill checkout: the repository itself when it is water-mill, otherwise its attached sibling `../water-mill`. The branch is `claude/<code-branch-name>-findings` in a cloud session (the only branches it may push), `findings/<date>` on a laptop: `git -C $WM fetch origin main`, then `git -C $WM worktree add $FW -b <branch> origin/main`. It is a new branch every session; never reuse one a merged pull request has squashed. Make it before the first agent starts, so the rule never changes under a running agent, and give every agent in its first message the exact form and the cause rule: `$WM/.venv/bin/python $FW/bin/watermill remember "$CELL" lesson 'One plain sentence, in single quotes.' --cause pending --by <role> --tag <role> --tag <topic> --path <file> --task <bead id>` (single quotes, so the shell changes nothing in the sentence); `--cause` is `pending` unless a non-human bucket (`incomplete-files`, `missing-context`, `too-large`, `vague-goal`, `weak-scope`) clearly fits, never `none`, `gate-hole` or `agent-error`. `--task` fills `refs.tasks`, which is where `findings-pr` reads a line's beads from (`source_task` is the engine's own field and stays empty). A code pull request that changes `knowledge/findings.jsonl` is bounced by sluice.

**Four situations, one rule.** A session in water-mill itself and a session in another project differ only in `$WM`, and the pull request is always on water-mill's repository, never the project's. Another project's cloud session needs the factory attached with push access (`add_repo`, `access: "push"`); with a read-only attach, or none, there is no `$FW`: nobody runs `remember`, each agent keeps its lessons in its handoff and writes `**Findings:** NEEDS_MANUAL`, and your report lists them. A laptop session makes `$FW` the same way, with a plain worktree, and opens the pull request with `gh pr create`: water-mill's main requires pull requests, so nothing commits the findings file to main directly. Under a master, you are the session the master started; it passes the owner the list and does not merge it (below).

**The end of the session** is after the last bead of the request has reported, not after each bead. After each bead has landed (or stopped) commit `$FW` and push its branch (`git -C $FW add knowledge/findings.jsonl`, `git -C $FW commit`, then `git -C $FW push origin HEAD:refs/heads/<branch>`); with no pull request open that runs no CI, and a session cut off before its end leaves the pushed branch on the remote for the next session or the owner to open, as the pull request below. Only unpushed lines are lost with a cloud container. Run records (`knowledge/agent-runs/`) still ride the code pull request, as the crew files say: only findings moved, and nothing puts a run record in `$FW`. At the end, if `$FW` holds at least one new line: `git -C $FW fetch origin main && git -C $FW merge --no-edit origin/main` (the file merges as a union when main moved), push, then open one pull request on water-mill (cloud: `gh api -X POST repos/<water-mill slug>/pulls`, laptop: `gh pr create`) with the output of `$WM/.venv/bin/python $FW/bin/watermill findings-pr` as its whole description. That command prints every finding the branch adds, in full, with who recorded it, and refuses a branch that edits or removes an older line, changes any other file, or holds a crew-recorded line with a cause only a person may judge. A supersede the branch adds is listed first, with both findings' texts and the reason. If it refuses, stop and report. With no new line, open nothing and say so.

**When main moves before the merge.** The description is worked out against main as fetched when it was printed, and nothing updates it: main can gain a finding, or the first supersede of one, that the printed text cannot warn about. So if main's `knowledge/findings.jsonl` changes while the pull request is open, whoever is asked (the session, a later one, a master or the person) does this in a worktree of the findings branch: `git -C $FW fetch origin main && git -C $FW merge --no-edit origin/main` (never a rebase or a forced push), then run `findings-pr` again as above (it reads the local commit, so nothing needs pushing first). If it refuses, do not push, say so, and the pull request is not to be merged. Otherwise push the branch, replace the pull request's whole description with its output, check that the checks on the new head are green, and report the commit of main the new description names, as "What to report" says.

**Who merges.** Only a person, the owner's ruling ("Active on merge, but only the human is allowed to merge the findings"): not tailrace, not you, not a master session, and not even when the request says `... and merge it`, which covers the code pull request only. After opening it, check that its checks are green (the repository's `verify` on the pushed head), report it with the full list, and leave it open. The person who merges first checks whether main's `knowledge/findings.jsonl` has moved since the description was printed: a line near the top of the description names the commit of main it was printed against, so they run `git -C $WM fetch origin main`, then `git -C $WM log --oneline <that commit>..origin/main -- knowledge/findings.jsonl`. Any output means it has, and they ask for it to be printed again (above). A description without that line was printed before the line existed: they ask for that one to be printed again too. A session that ends with it open reports it and stops: the lines are not in the graph until the person merges, so `watermill review --lag` lists the bead as landed without a finding until then, which is intended. A master passes the owner the findings pull request and its list; it does not merge it. This is a rule the agents follow: an agent holding the owner's token could merge, and nothing prevents it. What checks it: `findings-pr` (a branch that is not purely findings is refused), sluice (a code pull request that changes `knowledge/findings.jsonl` is bounced), and the agreement test over this file and the crew files. `confirm` and `annotate-finding` stay a person's, and a cause that takes judgement is left `pending`.

**Proposing a supersede.** The rule of 2026-12-09 is narrowed in one place (2026-12-23). Millstone, bolter and sluice may record a new finding with `remember --by <role> --supersedes <old id> --why '...'` on the findings branch (`$FW`) only; tailrace may not (`remember` refuses it), a supersede made any other way stays a person's, and it takes effect only when the person merges the findings pull request. Each crew file's "Findings" section gives the command whole. The master asked the owner: "May crew agents propose a supersede on the findings branch, taking effect only when you merge?" The owner: "Yes I agree to idea 3". Idea 3 as put to the owner earlier that day: "Let agents propose a supersede. Only a person supersedes, and that stays. An agent that fixes the fault a finding describes, or records a correction, would propose the edge, and the findings pull request would list it for you to accept." The owner: "Build the usage one through the mill (or queue it) along with 1, 2, and 3." The command, its `recorded_by` field and which crew roles may propose are the master's choice, not the owner's.

## When something stops the run

- **A tool call is refused** by the permission system: do not retry it, reword
  it or find another way. Stop that step and report the exact call and the
  refusal text. The same holds for the agents; they report BLOCKED with the
  denial, and a BLOCKED report stops the run.
- **bolter reports blocking findings, or sluice's verdict is `do_not_merge`**:
  stop and report it. Do not start another round or another agent on your own;
  the person says whether to run bolter and sluice again.
- **A commit is refused.** The agent hands you the uncommitted tree. Commit it
  with the same `Mill-Agent` and `Mill-Bead` lines it gave you, and count it
  (see "Who commits").
- **A report is missing a field** you must hand on (no pull request number, no
  branch): ask that agent once for it; if it cannot give it, stop.

## The handoff notes

Each agent writes its section of `<handoffs>/<slug>.md` in the main checkout. On the
laptop tailrace commits it after the merge (its "Commit the handoff"), unless the
repository's own rule puts handoffs on the bead's pull request; in a cloud session the
crew files' Cloud mode says.

A run that stops before the merge has no tailrace, so every note is still untracked.
Do not commit it for the person: it describes a change they are about to review. Put
this in your report instead, once per note, with the values filled in:

```sh
git add -- "$HANDOFFS/$SLUG.md"
git commit -m "docs: $BEAD handoff"
git push origin "$DEFAULT"
```

If the default branch takes pull requests only, run `git switch -c "docs/$SLUG-handoff"`
before the commit and push that branch instead, then open a pull request from it and
merge it as you would any other.

## Who commits

Each agent commits its own work, and the lines every crew commit ends with are
the `Crew commit lines` section of its own file. Do not restate or paraphrase
them here and do not commit for an agent unless it was refused. Count, over the
whole run, the commits attempted, accepted and refused, as the agents report
them.

## Auto-mill follow-ups

Sluice may file `auto-mill` beads. The rule, with its limits, is in
`CLAUDE.md` under "Auto-mill follow-ups"; follow it there, not from memory. It
runs them through this same procedure after the parent has landed. A run that
stopped before the merge has not landed its parent, so any follow-up waits:
list it in your report.

## What to report

When the run stops (done, blocked or refused), report once, in plain words:

- the bead id, the pull request number and URL, the branch and the head commit
  after the last agent;
- each agent that ran, in order, with its verdict or finding counts and its
  handoff path (the handoff notes hold the detail; do not copy them);
- the gate and test counts as the agents reported them, with durations, for the
  normal run and for the runner-like one (a PATH without the commands CI's runner
  lacks), a built starter's gate where shipped files changed, and the CI result on
  the head that was merged; and anything an agent says it did not verify;
- the squash commit's sha, whose message holds the trailer block tailrace wrote; when the merge is left to someone else, the proposed squash message instead, in this report only: it names models, so never put it in a file or a pull request;
- whether the run stopped before the merge, and what the person checks before
  merging;
- the handoff notes: where each was committed (tailrace's report says), the
  handoff pull request tailrace merged (or the NEEDS_MANUAL that stopped it), or, for a run
  that stopped before the merge, each note's path with the commands above;
- the `auto-mill` beads filed and left waiting, and any follow-up an agent
  suggested;
- the findings pull request (number, URL, branch), or why there is none, the commit of main its description was printed against, as the line near the top of the description names it, and every finding recorded this session in full: paste the output of `watermill findings-pr`, so the person sees each one;
- crew commits: attempted N, accepted N, refused N, with the exact command and
  refusal text of each refusal;
- a run record by its path, never its line, which names a model;
- for each ruling in the report, whose it was: the bead's, the person's, an
  agent's own choice. Never write that the person decided something they did
  not.

## What the person or a master still adds

Only what this file cannot know: which bead (or which beads, and in which
session), and in a cloud session the attach-the-factory paragraph of the
factory's `docs/AI.md` section 8, because a session starts with one
repository. The procedure is not theirs to retype.

## In another agent

Claude Code starts an agent with the Agent tool, naming the subagent. Codex has
no such tool that anyone here has tried: `docs/CODEX.md` section 3 in the
factory says how a role would be started there, and every step of it is untried.
