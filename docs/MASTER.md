# A master session's runbook

For a session that starts crew sessions for the owner, with no memory of any earlier one.
It is the factory's own and is not shipped in the starter. The rules every brief carries
are in [`MASTER-RULES.md`](MASTER-RULES.md); the crew's order and who commits what are the
`mill` skill's; the starter release is [`RELEASING.md`](RELEASING.md); cloud constraints
are `docs/AI.md` section 8. This page points at them and does not restate them.

Each step below names a file, a command or the person who decides. A fenced `bash` block
is run as written by `tests/instance/test_master_runbook.py` against stand-in repositories
and a stand-in `gh`; the section "What is tested" says what that does not show.

## What a master is, and is not

A master **starts** crew sessions, **answers** their questions, **runs** the project syncs
and the starter release, and **passes** findings to the owner. It does not re-run a gate or
merge a bead's code pull request: tailrace lands it and closes the bead (the owner,
2026-12-09: "Yes, have tailrace merge and close from now on"). When the permission system
refuses the launch of tailrace, the master merges that code pull request only with the
owner's leave for that one pull request ("A tailrace launch that is refused"). The
handoff-only pull request is tailrace's to merge too (the owner, 2026-12-09: "Have tailrace
merge the handoff-only PR itself"; asked on 2026-12-11 how to carry that out for the session
docs pull request, the owner answered "Oke should be tailrace."): the orchestrator runs
tailrace once more at the session's end for it. The master merges one only as its own
fallback, when that launch is refused or tailrace could not run, not an owner's ruling
("Merge a handoff-only pull request"). It merges the pull requests it opens itself: a project sync, on
the exact files only ("A project sync"), and a release record (`RELEASING.md`, step 3). It
never merges a findings pull request. The owner did, on 2026-12-10, say to merge
named findings pull requests ("Also please merge the water mill findings PR's"); that is an
exception the owner grants case by case, recorded in `MASTER-RULES.md`, not a rule.

## Starting a crew session

1. Read the bead, after importing main's bead file, because the database can be behind
   main (as tailrace's "Closing the bead" does): `git fetch origin main`, then
   `git show origin/main:.beads/issues.jsonl > "$T/main.jsonl"` with `T` a scratch folder
   outside the checkout, then `BD_DOLT_AUTO_PUSH=false bd import -i "$T/main.jsonl"`, then
   `BD_DOLT_AUTO_PUSH=false bd show <id>`: description and every note.
2. Fill in the brief of `MASTER-RULES.md` ("The brief"). Name the session branch
   (`claude/<slug>-<topic>`) and the findings branch (`claude/<slug>-findings`).
   For a session on a project other than the factory, the brief tells the session to attach
   the factory with push access before the first agent (the owner, 2026-12-11: "ok please
   always attach the factory"), because the findings pull request is on the factory's
   repository; in Claude Code's cloud sessions that is the `add_repo` tool with access
   `push`, then the clone it names. In cloud sessions the attach has sometimes been refused by
   the permission system and sometimes not, for the same request (as the master recorded it:
   refused in a Claudiverse session on 2026-12-23, made in a Zimmy session the same day).
   When it is refused the session says so, its lessons come in its report, and the master
   records them on the factory itself and opens the findings pull request.
3. Start the session (in Claude Code's cloud sessions, the `create_session` tool: `prompt`
   is the filled brief, `title` names the bead; what the step is for: a new session with
   its own container that holds nothing but the brief). Do not start two sessions whose
   beads touch the same file; size the number of sessions to the usage window (a session
   that hit the limit reads `failed` and its last result event names the reset time;
   resume it with a message asking first what survived in its container).

As the master recorded it: the orchestrator of each crew session runs on a lower-cost tier
than the master, and the master is the only session on the most capable tier. Which models
those are is the owner's choice for the harness in use and is held where a session is
started, not in a tracked file: nothing on this page or in the rules file names a model or a
tier. The owner's own words about it are in the notes of bead water-mill-27h (the bead file
is this factory's own and is not shipped); asked on 2026-12-10 whether to name tiers in
the documents, the owner answered "No, do not name tiers in case someone is using codex."
A running session's model cannot be changed, so a change takes effect with the next session
started.

4. What the session settles with the brief and what it cannot settle alone is the table in
   `MASTER-RULES.md`. A running session needs a ruling it does not hold: the owner says it
   in that session (see "A permission refusal").

## Check in while sessions run

A short routine, repeated while any session runs, since a pull request's CI event can fail
to reach a subscribed session. These are tool calls, not shell: `list_sessions` with
`children: true` (each row's `status_bucket`: working, blocked, review_ready, completed,
failed); `get_session` for any row not `working`; `list_events` with `kinds: ["result"]` and
`limit: 100` for how a turn ended. Act on `blocked` and `failed` at once. A session that
reports done is not done until `gh api repos/<slug>/pulls/<n> --jq .merged` says `true` and
its report names crew commits attempted, accepted and refused.

## File or note a bead

A bead is one line added to `main`'s `.beads/issues.jsonl` by `scripts/beads_merge.py`, on
its own branch, never a pull request and never a whole `bd export`: the beads-sync workflow
(`.github/workflows/beads-sync.yml`) carries the branch's file to main. A follow-up bead has
no parent and the label `starter`. Run from a checkout of the repository that owns the bead
(`REPO`), with `TITLE`, `DESC`, `SLUG` (a short word) and `DEFAULT` (`main`) set. The
database may be behind main, and may hold beads main does not; neither does harm here, because
the merge is handed only the new bead's line and keeps main's line for every other bead. The
one case that does harm is an id main already uses (the new line would replace main's), so the
block stops, before it touches the checkout, unless exactly one line was added and none
removed. With the pinned `bd` (1.3.4), `bd create` rewrites the tracked `.beads/issues.jsonl`
only where the project's config turns `export.auto` on (off by default; `export.git-add` on
also stages it), at most once a minute by default. On a branch whose bead file is not main's,
that rewrite makes the block's `git switch` refuse, so the block sets `BD_EXPORT_AUTO=false`
for every `bd` it runs, those of `git` hooks included. If the file is already not as the
branch has it (an earlier `bd` write, say), the block stops before it creates anything. A stop
after `bd create` leaves the new bead in the local database, and the block prints its id as
soon as it has it. Running the block again makes a second bead and, if it gets through, files
only that one. The one left behind stays local and unfiled, and while it is there a bead
close from that database stops (tailrace's "Closing the bead", second block).

```bash
set -euo pipefail
export BD_DOLT_AUTO_PUSH=false
export BD_EXPORT_AUTO=false
cd "$REPO"
DIRTY=$(git status --porcelain -- .beads/issues.jsonl)
if [ -n "$DIRTY" ]; then
  echo "bead: .beads/issues.jsonl is not as the branch has it; no bead was created" >&2
  exit 1
fi
git fetch origin "$DEFAULT"
T=$(mktemp -d)
git show "origin/$DEFAULT:.beads/issues.jsonl" > "$T/main.jsonl"
ID=$(bd create "$TITLE" -d "$DESC" -l starter -p 3 --silent)
echo "bead: created $ID; if this block stops after this, $ID is left in the local database" >&2
bd export -o "$T/db.jsonl"
python3 -c 'import json, sys
for line in sys.stdin.buffer:
    if json.loads(line).get("id") == sys.argv[1]:
        sys.stdout.buffer.write(line)' "$ID" < "$T/db.jsonl" > "$T/new.jsonl"
if [ "$(wc -l < "$T/new.jsonl")" -ne 1 ]; then
  echo "bead: the export does not hold exactly one line with the id $ID; $ID is left in the local database" >&2
  exit 1
fi
python3 scripts/beads_merge.py "$T/main.jsonl" "$T/new.jsonl" -o "$T/out.jsonl"
export LC_ALL=C
ADDED=$(comm -13 <(sort "$T/main.jsonl") <(sort "$T/out.jsonl") | wc -l)
REMOVED=$(comm -23 <(sort "$T/main.jsonl") <(sort "$T/out.jsonl") | wc -l)
if [ "$ADDED" -ne 1 ] || [ "$REMOVED" -ne 0 ]; then
  echo "bead: $ADDED lines added and $REMOVED removed, not one and none; $ID is left in the local database" >&2
  exit 1
fi
git switch -q -c "claude/$SLUG-beads" "origin/$DEFAULT"
cp "$T/out.jsonl" .beads/issues.jsonl
echo "bead: $ID is the one line added on claude/$SLUG-beads"
```

A later `bd` command can write the file the same way, so run none between the block and the
commit. Then, each its own call: `git add .beads/issues.jsonl`,
`BD_EXPORT_AUTO=false git commit -m "chore(beads): file <id>"` (where the export is on and
`bd`'s own git hooks are installed, the commit runs `bd`, which without the setting puts its
whole export into the commit), `git -c push.negotiate=true push -u origin claude/<slug>-beads`.
Those hooks may print a `beads: repair:` line that ends in `bd dolt push`: do not run it
(`docs/MASTER-RULES.md`, rule 5). Tell the orchestrator the id.
Who closes it: a bead whose work a crew session landed is closed by tailrace, with its
"Closing the bead" (or by the orchestrator doing those same two blocks when tailrace did not
run: "A tailrace launch that is refused"). A bead whose remaining work was the master's own
pull request, a release record or a list edit the owner asked for, has no crew session and so
no tailrace: the master closes it as one bead line, with a close reason that names the pull
request. On 2026-12-10 the master closed water-mill-781 that way: its remaining work was the
release record, pull request 234.

## A project sync

A project's files from canon change by a pull request on that project, opened by the
master, and merged by the master only when the changed files are exactly the ones the dry
run listed. The sync is the master's: no crew session runs `watermill sync` without
`--dry-run`. For a project with no GitHub repository the route is `watermill sync <name>
--local` (one local commit, no pull request); the rest of this section is for one with a
remote.

1. Dry run, and keep the output: `bin/watermill sync <name> --dry-run | tee "$DRY"`. Read it:
   each line `    new|changed|removed <path>` is a file the pull request will hold;
   `exempt` lines are not. State `up-to-date` means stop.
2. Open it (no flag): `bin/watermill sync <name>`. It prints the pull request URL.
3. Merge only when the files are exactly the dry run's, with `SLUG` the project's
   `owner/repo`, `N` the pull request number and `DRY` the file from step 1:

```bash
set -euo pipefail
WANT=$(awk '$1=="new"||$1=="changed"||$1=="removed"{print $2}' "$DRY" | sort)
test -n "$WANT"
FILES=
page=1
while :; do
  PART=$(gh api "repos/$SLUG/pulls/$N/files?per_page=100&page=$page" --jq '.[].filename')
  if [ -n "$PART" ]; then FILES=${FILES:+$FILES$'\n'}$PART; fi
  COUNT=$(printf '%s' "$PART" | awk 'END{print NR}')
  if [ "$COUNT" -lt 100 ]; then break; fi
  page=$((page + 1))
done
GOT=$(printf '%s\n' "$FILES" | sort)
if ! diff <(printf '%s\n' "$WANT") <(printf '%s\n' "$GOT") >&2; then
  echo "sync: the pull request's files are not the dry run's (diff above)" >&2
  exit 1
fi
echo "sync: the files are exactly the dry run's"
```

Then run the green-checks block below, then merge the printed head (the call under it).
A project whose files differ from the dry run is not merged: report which files and stop.

The file list is read a hundred files to a page, page after page until one is short (a first
sync of a project holds 77 files, and the API's default page is 30). `--paginate` is not used:
in a cloud session it can stop after the first page without saying so, which for the
handoff-only block below would hide a stray file past that page.

## Green checks at a pinned head

The same block serves a sync pull request and a handoff-only pull request. It prints the
head that was verified (`PIN`); the merge uses that head and no other. Set `SLUG` and `N`.
A check run registers late: an empty list is not green, a snapshot is not a wait, and the
list must hold the `verify` check and every run `completed` and `success`.

```bash
set -euo pipefail
PIN=$(gh api "repos/$SLUG/pulls/$N" --jq .head.sha)
RUNS=$(gh api "repos/$SLUG/commits/$PIN/check-runs" --jq '.check_runs[] | [.name,.status,.conclusion] | @tsv')
test -n "$RUNS"
printf '%s\n' "$RUNS" | awk -F'\t' '
  $1=="verify" {seen=1}
  $2!="completed" || $3!="success" {bad=1}
  END {exit (bad || !seen)}'
echo "$PIN"
```

If it fails because a run is still `in_progress`, wait 20 seconds and run it again, up to
ten minutes; any other conclusion is "A red check". To merge, the REST form (a 409 means the
head moved: run the block again):

`gh api -X PUT repos/$SLUG/pulls/$N/merge -f merge_method=squash -f sha="$PIN" -f commit_title="<subject>"`

## Merge a handoff-only pull request

The owner's rule, 2026-12-09: "Have tailrace merge the handoff-only PR itself". A
handoff-only pull request open while tailrace runs is tailrace's to merge. In a cloud session
the session docs pull request (handoffs, `**LANDED**` marks, the orchestrator's note and run
records on the session branch) is opened only after the last tailrace has ended, so the
orchestrator runs tailrace once more at the session's end for it, with the whole brief in the
launch prompt (the owner, 2026-12-11, asked which of two ways to carry the rule out: "Oke
should be tailrace."). Tailrace's file, "Cloud mode", holds its limits, which are the ones of
the blocks below.

The master's own practice, not an owner's ruling: when that launch is refused by the
permission system, or tailrace could not run, the master merges the docs pull request with
the blocks below. It is what happened on 2026-12-11, when the one launch for the session docs
pull request (242) was refused with "Undermining Oversight" (source: the report that session's
orchestrator sent the master on 2026-12-11, not in a handoff; "A tailrace launch that is
refused" below) and the master merged it.

It is safe to merge only when every path is under the handoff folder
(`HANDOFF-mill/` here) or `knowledge/agent-runs/` and nothing else, the list is not empty,
and the checks are green at a pinned head. Set `SLUG`, `N` and `REL` (the handoff folder,
no trailing slash). It is never a findings pull request.

```bash
set -euo pipefail
FILES=
page=1
while :; do
  PART=$(gh api "repos/$SLUG/pulls/$N/files?per_page=100&page=$page" --jq '.[].filename')
  if [ -n "$PART" ]; then FILES=${FILES:+$FILES$'\n'}$PART; fi
  COUNT=$(printf '%s' "$PART" | awk 'END{print NR}')
  if [ "$COUNT" -lt 100 ]; then break; fi
  page=$((page + 1))
done
if [ -z "$FILES" ]; then
  echo "the pull request lists no files: not a handoff pull request" >&2
  exit 1
fi
printf '%s\n' "$FILES" | while IFS= read -r f; do
  case "$f" in
    "$REL"/*/* | knowledge/agent-runs/*/*) bad=1 ;;
    "$REL"/*.md | knowledge/agent-runs/?*) bad= ;;
    *) bad=1 ;;
  esac
  if [ -n "$bad" ]; then
    echo "the handoff pull request holds more than notes and run records: $f" >&2
    exit 1
  fi
done
echo "handoff: only notes and run records"
```

Then the green-checks block, then the merge call with subject `docs: <bead> handoff`. On a
failure do not merge: report the paths. After it merges, the session branch is behind
main: say so to the orchestrator, which merges main into it (never a reset or force-push).

The list can name `.beads/issues.jsonl` although the pull request changes nothing there
against main: the session branch holds tailrace's close of a bead, and beads-sync has since
put that same line on main. The block refuses it, correctly by its own rule. Do not merge it
and do not widen the block: ask the orchestrator to merge main into the session branch (an
ordinary merge, no force-push, no reset), then read the file list again; it is then only the
handoff and the run records. On 2026-12-10 pull request 238 was in this state.

## Refresh a findings branch GitHub reports as conflicting

Merge main in, never rebase, never force-push. The findings file merges as a union
(`.gitattributes`), so only appended lines remain. `watermill findings-pr` then runs, and it
must still report appended lines only. It refuses a branch that edits or removes an older line
(while main has not moved), that holds one finding id on two lines (after main moved, a union
merge turns an edit of an old line into one more line with the old id; the refusal names the
ids), or that changes any other file. Set `FW` (the findings worktree on the findings branch)
and `WM`. `findings-pr` runs through the factory's `.venv`: `bin/watermill` started by its own first line takes whichever
`python3` is first on PATH, which need not have PyYAML (CI's runner has none).

```bash
set -euo pipefail
cd "$FW"
git fetch origin main
git merge --no-edit origin/main
"$WM/.venv/bin/python" "$WM/bin/watermill" --root "$FW" findings-pr | tee "$FW/../findings-pr.txt"
echo "findings: appended lines only; the description is also in $FW/../findings-pr.txt"
```

Then, each its own call, `git push origin HEAD:refs/heads/<findings branch>` and update the
pull request body from that file. If either check refuses, the block stops after the merge:
do not push; report the refusal.

The same steps apply, with no conflict, when `main`'s findings file has changed since the
pull request's description was printed (the `mill` skill, "Findings"): the description is
true only of the `main` it was printed against.

## Superseding a finding the starter ships

Listed in `starter/inherited-findings.txt`: the list edit comes first, in its own code pull
request, because a code pull request may not change the findings file and a findings pull
request may change nothing else. Do not solve the rest here; it is a known gap (bead
water-mill-i83). Before any supersede, with `WM` and `ID` set:

```bash
set -euo pipefail
if grep -Eq "^$ID([[:space:]]|\$)" "$WM/starter/inherited-findings.txt"; then
  echo "$ID ships in the starter: take it off starter/inherited-findings.txt first (own pull request)" >&2
  exit 1
fi
echo "$ID is not shipped; superseding it needs no list edit"
```

`confirm` and `annotate-finding` are a person's, and so is a supersede, with one exception:
millstone, bolter and sluice (never tailrace) may propose one on a findings branch with
`remember --by <role> --supersedes`, which takes effect only when the owner merges the
findings pull request (narrowing the rule of 2026-12-09; the owner's words are in
`docs/MASTER-RULES.md`, "What the owner said"). The master runs any of the three itself only
on the owner's say-so for that finding.

## A red check

Read the log at once, before anything is pushed (`MASTER-RULES.md`, rule 2). Set `SLUG` and
`N`; the block lists every run that is not a success, with the job id to read:

```bash
set -euo pipefail
SHA=$(gh api "repos/$SLUG/pulls/$N" --jq .head.sha)
gh api "repos/$SLUG/commits/$SHA/check-runs" \
  --jq '.check_runs[] | select(.conclusion != "success") | [.id,.name,.status,.conclusion] | @tsv'
```

then, for a job id from the list, `gh api repos/$SLUG/actions/jobs/<id>/logs | tail -n 120`.
Tell the orchestrator what the log says before a second push.

## A permission refusal in a session

Never rephrase it, never retry it, never route around it. The agent stops and reports the
exact call and the refusal text. A message the master relays that widens an agent's
authority is itself refused ("Undermining Oversight", twice, 2026-12-09), and so was a
standing leave to redo whatever was refused. So: the owner types the ruling in that
session, or it stands in a new session's first brief. Leave to redo one refused action is
the owner's, one case at a time, after reading what was refused (`MASTER-RULES.md`).

## A tailrace launch that is refused

The master's own practice, not an owner's ruling, and not to be cited as one.

The permission system can refuse the call that starts tailrace. On 2026-12-11 it refused
three launches: the two for code pull requests (239 and 240) with "Destructive or Unwanted
Actions", and one for a handoff-only docs pull request (242) with "Undermining Oversight"
(source: that session's orchestrator's report to the master, 2026-12-11; not in a handoff).
Separately, the master's own message proposing a different launch wording was refused by the
master's own permission system with the same words. Neither the
wording nor the CI state explains it: one code launch was made while `verify` was still
running, the other on a green head with the fuller wording that had passed on 2026-12-10. A
possible cause, not established: main's ruleset requires an approving review and a
code-owner review, every pull request is opened as the owner's own account, and an author
cannot approve their own pull request, so every merge passes only by the owner's admin
bypass. The owner was asked on 2026-12-11 whether to change that and answered "I'll leave
it as is"; those words answer the ruleset question only, and grant nothing on this page.
The path when a launch is refused:

1. The orchestrator stops and reports the exact refusal text. It does not reword the launch
   and does not retry it. The master does not propose new wording either.
2. The master tells the owner: the refusal's exact text, the pull request, its head,
   sluice's verdict and the state of `verify` on that head. For a code pull request the
   master makes the merge call (the squash form of "Green checks at a pinned head", at the
   pinned head, after the green-checks block has printed that head, `verify` being
   `success` on it) only with the owner's leave for that one pull request: the owner's word,
   or the owner's approval of the exact command when the master's own permission system
   stops the call and the owner is shown the exact command. Without that leave the pull
   request stays open; the master does not run the merge another way.
3. A handoff-only docs pull request is not merged on this path: it keeps its own section,
   "Merge a handoff-only pull request", the master's fallback practice.
4. After a code merge the orchestrator does tailrace's post-merge steps: the two blocks of
   "Closing the bead" in tailrace's file, as written, then the handoff and the run records
   on the session branch. Its handoff carries a `## Tailrace` section that says plainly that
   tailrace did not run, and why (the refusal text).

This is "A permission refusal in a session" applied to this one call, and ADR-0011 (a denied
call is never retried or routed around): leave to act past a refusal is the owner's, one
case at a time. There is no standing leave from the owner for the master to merge a code
pull request when a tailrace launch is refused. The cases of 2026-12-11, each a single case:
pull request 239, merged after the owner, offered three ways to go on, answered "Why can't
you?? Please figure it out", which the master took as leave for that one pull request (the
master's reading, not an owner's ruling); pull request 240, merged after the master's own
permission system stopped its merge call and the owner approved that exact command; pull
request 242, the handoff-only docs pull request, merged by the master under its fallback
practice for docs pull requests, with no stop.

## Reading a session's cost

A crew session cannot read its own. Specific to Claude Code's cloud sessions: the master
calls `get_session` with that session's id and reads `external_metadata.usage.cost_usd`,
the session's own record of its cost in dollars (the same object holds `input_tokens`,
`output_tokens`, `cache_read_tokens` and `cache_write_tokens`); the master read it that way
on 2026-12-10. In another harness, look for that harness's own record of a session's cost;
where there is none, say so to the owner instead of estimating.

## The starter release

[`RELEASING.md`](RELEASING.md): build, the starter's own gate, take the new release into a
copy of the one out now and run that copy's gate, send, record. A master runs it; no crew
session does.

## Which harness each step was done in

A master may run in another harness. These steps were done in Claude Code's cloud sessions
and nowhere else; each says what it is for, so a reader in another harness knows what to
look for. Nothing here has been run in Codex: `docs/CODEX.md` says what is proven for the
crew there, and this page adds no Codex statement.

| Step | Done in Claude Code with | What it is for |
|---|---|---|
| Start a crew session | `create_session` | a new session that holds only the brief |
| Check in | `list_sessions`, `get_session`, `list_events` | which session is working, blocked or failed, and how its last turn ended |
| Read a session's cost | `get_session` (`external_metadata.usage.cost_usd`) | what a session cost; the session cannot read its own |
| A permission refusal | the cloud session's auto-mode classifier ("Undermining Oversight" for a widened authority) | a decision the harness makes about a call it can see; look for the harness's own refusal and report its exact text |
| A check-in armed while waiting | a scheduled message into the session | a pull request's CI event can fail to reach a session, so ask again later |
| Merge calls and check-runs | `gh api` REST, a cloud session's only GitHub route | the same facts a laptop reads with `gh pr` |

## What is tested, and what is only prose

Tested, as written, in `tests/instance/test_master_runbook.py`: that the rules file the
`mill` skill names exists and is the one this page points at; that the brief has its named
blanks; that `docs/AI.md` and `docs/STATUS.md` point here; and every fenced `bash` block
above, against a practice project with real `bd` and git (the bead block, the findings
refresh) and a stand-in `gh` that returns canned output (the file lists, the checks, the
red-check list), each guard with a planted case shown red with the guard removed.

Only prose, never run: the session calls of the table above; what the real `gh` prints for the `--jq` expressions; the real
merge call; any session following this page; the cost figure. A master that finds a step
wrong says so to the owner and files a bead; it does not improvise past it.

## A stranger's factory

Nothing here ships. A factory that wants the same would need: its own rules file and
runbook (the owner's words are this owner's); the `claude/...` branch convention of its
forge; a beads-sync workflow and `scripts/beads_merge.py` (a synced project carries both);
a handoff folder name; a `verify` check name; and a way for its master to call the session
tools above.
