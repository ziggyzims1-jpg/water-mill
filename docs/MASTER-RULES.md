# Rules for a crew session a master starts

The one rules file. A master's brief for a crew session points at this file by path and by
the commit of `main` it was read at, fills in the blanks of "The brief" and adds nothing
else, so that two briefs cannot disagree and a rule is never retyped from memory. The
`mill` skill ("When a master started the session") names it; the runbook, `docs/MASTER.md`,
is the master's own steps. Neither is shipped in the starter.

How to read the rules. A rule the owner stated is quoted with its date, in the owner's
words. A rule the master holds only as its own summary is written "as the master
recorded it", never inside quotation marks and never as the owner's choice. A rule you
cannot find here or in your brief is not a rule: ask, do not guess.

## The brief

Copy this, replace each `<BLANK>`, send it as the first message of the session. A blank
that does not apply is written `none`, never left out.

```text
Run bead <BEAD> through the mill and merge it.
Repository: <REPO_PATH>. The factory is attached at <WM_PATH> (it is $WM). If it is not
attached yet, attach it with push access before the first agent (in Claude Code's cloud
sessions: the add_repo tool with access "push", then the clone it names), because the
findings pull request is on the factory's repository.
Read first, in this order: the repository's CLAUDE.md, then docs/MASTER-RULES.md at
origin/main <RULES_COMMIT> in the factory (every rule below the heading "The rules"
binds this session), then the bead (bd show <BEAD>: description and all notes), then
<READ_FIRST>.
Session branch (the only pull request branch): <SESSION_BRANCH>. If the session is on a
detached HEAD, make it with: git switch -c <SESSION_BRANCH> origin/main
Findings branch: <FINDINGS_BRANCH>, in the findings worktree $FW=<FW_PATH>, cut from
origin/main before the first agent.
In scope: <IN_SCOPE>
Off limits: <OFF_LIMITS>
Follow-up beads: <FOLLOW_UPS>
Report back as the mill skill's "What to report" says, and with the pull request number
and URL, the head commit, and every finding recorded, word for word.
```

Blanks: `<BEAD>` the full bead id as `bd` prints it; `<REPO_PATH>`, `<WM_PATH>`, `<FW_PATH>`
absolute paths; `<RULES_COMMIT>` the commit of `main` the master read this file at;
`<SESSION_BRANCH>` and `<FINDINGS_BRANCH>` branch names that start `claude/` (a cloud
session may push nothing else); `<READ_FIRST>` files, one line each; `<IN_SCOPE>` and
`<OFF_LIMITS>` paths and the reason; `<FOLLOW_UPS>` `allowed` or `none`. For a session on a project other than the factory,
`<WM_PATH>` is the path the session attaches the factory at, and the brief always tells it to
attach (the owner, 2026-12-11: "ok please always attach the factory"). The reason is that the
factory is the one source of truth for findings: the findings graph lives only in the factory
and no project carries a copy of it, so a session without the factory can neither ask the
graph nor feed it. Not attaching it is never a choice the master makes: a session reports
`none` only when the attach was refused or could not be made, says so, and then has no `$FW`, so
its lessons come in the handoff and the report, as the `mill` skill's "Findings" describes. In
cloud sessions the attach has sometimes been refused by the permission system and sometimes
not, for the same request (as the master recorded it: refused in a Claudiverse session on
2026-12-23, made in a Zimmy session the same day). When it is refused the session says so, its
lessons come in its report, and the master records them on the factory itself and opens the
findings pull request.

What a session the master starts cannot settle for itself, and where the brief settles it:

| Cannot settle | The brief settles it with |
|---|---|
| The pull request branch: the clone is on a detached HEAD, and the skill says never to pick a branch | `<SESSION_BRANCH>`, and the `git switch -c` line |
| Where findings go, and on which branch | `<FINDINGS_BRANCH>` and `<FW_PATH>` |
| What the bead's author meant to leave alone | `<IN_SCOPE>` and `<OFF_LIMITS>` |
| Whether the factory is there | `<WM_PATH>`, attached with push access by the session; if the attach was refused or could not be made, the crew skips every `watermill` command and says so |
| Whether it may merge | the first line: the request ends `and merge it` |

### The launch prompt for tailrace

The permission system judges the call it can see. A relayed message that widens an agent's
authority was refused twice (2026-12-09), and a brief held in a file the agent is told to
read gives the system nothing to judge. So the orchestrator starts tailrace with its whole
brief in the prompt of the Agent call, as this block, and nothing it points at:

```text
tailrace: land PR <PR>, branch <SESSION_BRANCH>, bead <BEAD>, repository <REPO_PATH>.
Sluice's verdict: <VERDICT>. The request this session was given ends "and merge it":
tailrace runs as the fourth step and lands the code pull request and closes the bead.
The owner's ruling, 2026-12-09: "Yes, have tailrace merge and close from now on".
Verify the head, merge only that head, close the bead with the two blocks of your file's
"Closing the bead". Do not merge a findings pull request, ever. Make each git add,
git commit and git push its own call. If a call is refused, stop and report the exact
call and the refusal text; do not reword or retry it.
```

Blanks: `<PR>` the bead's code pull request's number; `<VERDICT>` sluice's verdict as it
reported it (`approve` or `approve_after_fixes`); the others as in "The brief".

### The launch prompt for tailrace at a session's end (the session docs pull request)

The same reasoning holds: the whole brief is in the prompt of the Agent call, as this block,
and nothing it points at. It is run once more after the last bead's tailrace, only for the
session docs pull request:

```text
tailrace: merge the session docs PR <PR>, branch <SESSION_BRANCH>, repository <REPO_PATH>,
handoff folder <HANDOFF_DIR>. This is the once-more run your file's "Cloud mode" describes,
not a bead landing: no bead to close. The owner's rule, 2026-12-09: "Have tailrace merge the
handoff-only PR itself". Asked on 2026-12-11 how to carry it out: "Oke should be tailrace."
Merge only when every changed path is a note directly under <HANDOFF_DIR> or a file directly
under knowledge/agent-runs/ and nothing else, the list is not empty (read a hundred files to
a page, no --paginate), and the checks are green with verify; merge only that verified head
(squash). Never a findings pull request, never a code pull request. If a call is refused,
stop and report the exact call and the refusal text; do not reword or retry it.
```

Blanks: `<PR>` the session docs pull request's number; `<HANDOFF_DIR>` the repository's
handoff folder relative to its root, no trailing slash (`HANDOFF-mill` in the factory,
`brain/handoffs/mill` elsewhere unless the repository's `CLAUDE.md` names another); the
others as in "The brief". This run commits nothing, so the prompt says nothing about commits.

If that launch is refused, the orchestrator stops and reports; the master's fallback is in
"The master's own practice" below.

## The rules

1. **Findings.** As the mill skill's "Findings" section says: the findings worktree on
   `<FINDINGS_BRANCH>` before the first agent; every agent records with `--by <its role>`
   and a cause of `pending` (or a non-human bucket that clearly fits); a code pull request
   never changes `knowledge/findings.jsonl`. A line found wrong before it is on main is
   corrected on the branch (removed and re-recorded), not superseded. Millstone, bolter and
   sluice, never tailrace, may propose a supersede of an older finding on the findings branch
   (the mill skill's "Findings"); the owner's merge accepts it (2026-12-23, below, narrowing
   2026-12-09). The session ends with
   one findings pull request, its description printed by `watermill findings-pr` (commit
   first), checks green, reported with every finding word for word, and left open.
2. **A red check is read before anything is pushed.** `gh api repos/<slug>/commits/<sha>/check-runs`,
   then the log of the failing job (`docs/MASTER.md`, "A red check"). Report to the
   orchestrator before a second push.
3. **The CI runner is not your container.** (On a Mac, macOS's own make is 3.81 and is
   refused: type `gmake` where this page says `make`; see "What you need" in
   `docs/START-HERE.md`.) It has `bd` and `CI=true`, and no `claude`, no
   `codex`, no `gmake`, a `python3` without PyYAML, an empty home folder and `gh` logged out. A test that skips fails
   there. A new or changed test that runs a real command passes under `tests/runner_path.py`
   (a fresh shadow folder each time) before it is pushed. Run the normal `make verify` and
   the runner-like one on the final tree. Two pytest runs at once in one container each
   need their own `TMPDIR`.
4. **Never push over, or around, a refusal.** Never force-push, never any `git stash`
   form, never skip or weaken a test, never push to `main`. A new file needs `git add -N`
   before the gate.
5. **Beads.** `BD_DOLT_AUTO_PUSH=false` on every `bd` command, never `bd dolt push`;
   import `main`'s bead file before reading or closing anything; a follow-up bead has no
   parent, the label `starter`, and is one line added with `scripts/beads_merge.py` on its
   own `claude/<slug>-beads` branch (`docs/MASTER.md`, "File or note a bead").
6. **Shell blocks.** A block a person or an agent is told to run stops by itself on
   failure (`set -eu`, `pipefail` where it pipes), is tested as written with plain `bash`,
   and each guard has its own planted case shown red with the guard removed. An exit code
   read after a pipe is the pipe's: run gates unpiped or with `set -o pipefail`.
7. **Never `watermill sync` without `--dry-run`** against a project with a remote. The
   project syncs are the master's.
8. **Numbers in docs** are re-measured after the last edit and the last merge of `main`,
   and name the commit. A change that moves the position updates `docs/STATUS.md` in the
   same pull request; a term `CONTEXT.md` defines is updated there too.
9. **No bead id and no finding id** in `scripts/`, in canon, or in a doc the starter ships.
   **No file and no pull request text names an AI model** (run records under
   `knowledge/agent-runs/` are the stated exception). A rule about models names no model and no
   tier (the owner, 2026-12-10, below); it says what the rule is for and where it is held.
10. **A refused call stops the agent.** It does not reword or retry, and reports the exact
    call and the refusal text. Each agent counts crew commits attempted, accepted and
    refused. Make each `git add`, `git commit` and `git push` its own call.
11. **Cloud.** `gh pr ...` is refused; use `gh api` (REST). Push only `claude/...` branches.
12. **Quote the owner only in the owner's words.** Do not turn a paraphrase into a quote,
    and do not attribute to the owner a choice the crew or the master made.

## What the owner said

Word for word, with the date where it is known. These are every ruling the master holds in
the owner's own words.

- 2026-12-09, on findings, in order: "Crew agents should record Findings."; "I should still
  have eyes on all findings btw. Crew mates are just able to record them"; "Can you have the
  findings as a PR at the end of every session and have that as a rule in Water mill?";
  "Active on merge, but only the human is allowed to merge the findings".
- 2026-12-09, asked "Why are u doing the merging and everything? shouldn't that be
  tailrace?", the owner answered: "Yes, have tailrace merge and close from now on".
- 2026-12-09: "Have tailrace merge the handoff-only PR itself".
- 2026-12-11, asked which of two ways to carry that rule out for a cloud session's docs pull
  request (tailrace run once more at the session's end, or the master's fallback made the
  rule): "Oke should be tailrace."
- 2026-12-11, about a crew session on a project other than the factory, which the master had
  started with no factory attached (its agents could record no findings): "ok please always
  attach the factory".
- 2026-12-23, on a proposal to copy each project's findings into that project so that recall
  works without the factory attached: "I disagree with 4 since it's a direct contradiction to
  water mill being the source of truth, instead ensure the master session doc is updated to
  reflect that water mill should always be attached."
- 2026-12-23, asked by the master "Should I file a bead so graph usage is recorded where it
  survives a cloud session?", the owner answered: "Yes, also the knowledge graph is for you
  and for subagents so think of ways to make the graph more feasible."
- 2026-12-23, narrowing the findings rule of 2026-12-09 above. The master asked: "May crew
  agents propose a supersede on the findings branch, taking effect only when you merge?" The
  owner: "Yes I agree to idea 3". Idea 3 as put to the owner earlier that day: "Let agents
  propose a supersede. Only a person supersedes, and that stays. An agent that fixes the fault
  a finding describes, or records a correction, would propose the edge, and the findings pull
  request would list it for you to accept." The owner: "Build the usage one through the mill
  (or queue it) along with 1, 2, and 3." The mechanism (`remember --supersedes` on the findings
  branch, the `recorded_by` field, and which crew roles may propose, so not tailrace) is the
  master's choice, not the owner's.
- 2026-12-10, exceptions for named pull requests, case by case and not a rule: "Also please
  merge the water mill findings PR's"; "merge 229 too once the others are done"; "all you
  for both" (a findings pull request, and two small list edits around a supersede).
- 2026-12-10, leave for one refused action: "Starter L can do it."
- 2026-12-10, asked whether to name tiers in the documents: "No, do not name tiers in case
  someone is using codex."
- Undated: "Since the file is full of secrets, don't paste its contents into chat"; "Never
  paste the token into chat".

## What the master recorded

As the master recorded it (the master's own summary of the owner's wishes; not the owner's
words, and not to be quoted as theirs):

- Never force-push.
- Never hand-edit `.beads/issues.jsonl`, and never commit a whole `bd export` over it.
- Never run any `git stash` form.
- Leave to redo an action the permission system refused is given one case at a time, by the
  owner, after reading what was refused (see 2026-12-10 above, and the single cases of
  2026-12-11 in the section of `docs/MASTER.md` on a refused tailrace launch).
- The owner's email address is private and is never sent to an outside service.
- Commands given to the owner carry no inline shell comments (their shell is zsh).
- People are referred to as they/them unless their pronouns are stated.
- Crew commits name agent, bead and model in their trailer lines; no file or pull request
  text names a model.
- A ruling is attributed to the owner only when the owner made it.
- The owner's clock is US Eastern.
- Models: the orchestrator of each crew session runs on a lower-cost tier than the master,
  and the master is the only session on the most capable tier. Which models those are is the
  owner's choice for the harness in use and is held where a session is started, not in a
  tracked file. The owner's earlier words on it are in the notes of the bead that holds them
  (`bd show water-mill-27h`; the bead file is not shipped).
- What the master does with the graph (the master's practice, not a wish the owner stated):
  - Before handing a findings pull request to the owner, the master reads its findings against
    each other and against the findings on the same files, and reports any that contradict,
    repeat or are out of date, beside the findings themselves.
  - When the master writes a bead, it asks the graph about the files the bead names and puts
    the ids of the findings that bear on it in the bead, so the agent opens those; it copies
    no finding's text into a brief.
  - The master asks the graph itself before ruling on a question a session sends it.

## The master's own practice

Not an owner's ruling, and not to be cited as one. The owner's rule on handoff-only pull
requests is the 2026-12-09 one above, carried out for the session docs pull request as
2026-12-11 says: the orchestrator runs tailrace once more at the session's end to merge it.
When that launch is refused by the permission system, or tailrace could not run, the master
merges it, only when it changes nothing outside the handoff folder and `knowledge/agent-runs/`,
its checks are green and the head is pinned (`docs/MASTER.md`, "Merge a handoff-only pull
request"). On 2026-12-11 the one launch for a session docs pull request was refused with
"Undermining Oversight" (source: the report that session's orchestrator sent the master on
2026-12-11, not in a handoff) and the master merged it (242) as that fallback. That is a
different call from the master's own message proposing new launch wording, which the master's
own permission system refused with the same words (`docs/MASTER.md`, "A tailrace launch that
is refused").
