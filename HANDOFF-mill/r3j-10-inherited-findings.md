# What the starter's graph ships

70 findings from this factory's own graph ship in the starter, each tagged `inherited`, each keeping the date it was observed, each the finding's text exactly as stored. By topic: Crew 16, Git and landing 16, Cloud sessions 9, Beads 6, Testing 16, Knowledge 2, Measurement 5. Regenerate this file with `.venv/bin/python -m watermill.inherited` after any change to `starter/inherited-findings.txt`.

## Crew

1. A bash watchdog that kills only a background subshell orphans its git/ssh children, which keep a hook's stderr pipe open; run the worker in its own process group (set -m, kill -- -PID) with stderr off the pipe. [f-20261005-de41da, 2026-10-05]
2. After an external-write denial by the auto-mode classifier, plain read-only git commands in the same mill session can also be denied; the agent must stop and report BLOCKED rather than probe. [f-20261013-4a7225, 2026-10-13]
3. watermill validate --crew-path takes a repo directory, not .claude/agents; the latter reports every crew file missing. [f-20261013-ca8df4, 2026-10-13]
4. watermill validate takes canon agent and skill names from canon/common/.claude/agents/*.md and the skill directories; a new agent or skill must be named in docs/AI.md or validate warns. [f-20261014-125a9e, 2026-10-14]
5. A doc that describes the crew must be checked claim by claim against each agent file: statements true of one agent (worktree use, role tags, subfolder CLAUDE.md reading) were written as true of all four. [f-20261014-20deed, 2026-10-14]
6. A command guard that lexes a Bash tool command must skip here-document bodies, because commit messages and handoffs written with <<'EOF' routinely name the banned commands on their own lines and a deny tells the agent to stop and report BLOCKED. [f-20261014-c4e66a, 2026-10-14]
7. A bolter cannot push, so its handoff section and run record reach the branch only if sluice commits them; that is why the crew files make sluice the sole pusher of the reviewers. [f-20261014-d8fad1, 2026-10-14]
8. A settings hook command that runs a missing script via python3 exits 2, which Claude Code reads as a block on every tool call; make managed hook commands fail open when the script is absent. [f-20261014-fdf067, 2026-10-14]
9. A contract comment that says a fenced path 'does not exist yet' goes stale silently once the path is created; when adding fence entries that depend on that path (e.g. scripts run by .github/workflows/), re-read and correct the neighbouring comments in the same edit. [f-20261029-59bf72, 2026-10-29]
10. An owner question asked through the blocking question tool was closed by a worker restart twice while the owner was away, and nothing else moved while it waited; put a decision the owner may take hours over in the chat text and keep working on what does not depend on it. [f-20261129-b6a235c8, 2026-11-29]
11. With several crew sessions landing in one repository, a crew that re-gates every time main moves never reports; tell crews to report on a green head with a slightly stale base, because the master checks out the exact head, merges current main and runs the full gate before every merge anyway. [f-20261130-3e4cd78a, 2026-11-30]
12. Parallel crew sessions conflicted exactly once in seventeen merges, and it was a comment: one session's comment-only tidy in a shared file collided with another session's rewrite of the same docstring. Keep comment fixes out of files another running session owns. [f-20261130-7bb63c52, 2026-11-30]
13. A crew wrote 'owner's ruling' in a pull request and a handoff for decisions the master session made while the owner was away. A handoff must say whose decision it records: 'the master session's ruling' is not the owner's word, and the next reader will treat the two very differently. [f-20261130-e1c53235, 2026-11-30]
14. A command given to the owner with a trailing '# comment' failed in their terminal ('unknown sort specifier'): interactive zsh does not treat # as a comment, and parentheses in the comment were read as glob qualifiers. Commands for a person to paste carry no inline comments. [f-20261130-f3a2f4cf, 2026-11-30]
15. A SessionStart wrapper that merges into bd prime's JSON must fall back to bd prime's raw stdout when there is nothing to add, so a non-cloud session is byte-identical to before; timeout is absent on macOS, so the wrapper's bounds apply only where it exists. [f-20261201-19c5c739, 2026-12-01]
16. A session-start report wrapped as 'x=$(cmd) || return 0' turns a failing, missing or hung command into silence that reads as 'nothing to report'; print one 'NOT RUN' line on a nonzero exit, a missing binary, and when the watchdog's log holds no report line. [f-20261201-21f2247e, 2026-12-01]

## Git and landing

17. Two crew agents pushing to one PR branch at once (millstone-4t3 and sluice) race: fetch the branch immediately before pushing and, on a non-fast-forward, read the other commits before building on them rather than force-pushing. [f-20261005-21dbc7, 2026-10-05]
18. In an agent's shell, 'make verify | tail -N && git push' pushes even when verify fails, because without pipefail the pipe reports tail's exit status; run make verify unpiped (or set -o pipefail) and push only on its own exit code. [f-20261005-b7137d, 2026-10-05]
19. Two branches that each append to the end of knowledge/findings.jsonl conflict on rebase unless .gitattributes marks it merge=union; O_APPEND atomicity says nothing about git merges. [f-20261005-c0b715, 2026-10-05]
20. git pull --rebase refuses a tree with unstaged changes, so a procedure that appends to knowledge/findings.jsonl must commit it before pulling, never after. [f-20261005-df2aac, 2026-10-05]
21. A tracked per-run file (knowledge/agent-runs/<role>-<bead>-<agentid>.jsonl) avoids the append conflict a shared JSONL tail gets under concurrent PRs. [f-20261013-d5e70a, 2026-10-13]
22. git add -A in a sync worktree silently skips gitignored paths, so a PR can ship part of a plan; compare the planned file set with the ignore rules (git check-ignore) before committing. [f-20261014-01f238, 2026-10-14]
23. In a bash script under set -e, '( f ) || log' runs f with errexit ignored (bash disables it for anything under || or if), so a failed step carries on and the failure branch never fires; run 'set +e; ( set -e; f ); rc=$?; set -e' instead. [f-20261014-0226ae, 2026-10-14]
24. A cleanup on a refusal path must remove only state the call itself created: check whether a branch existed before 'worktree add -B' and delete it on refusal only if it did not. [f-20261014-3af902, 2026-10-14]
25. make verify takes about 2 minutes, longer than the default 120s tool timeout, so chaining it with push and pr create backgrounds the chain; run verify on its own with a raised timeout. [f-20261014-5c6b0e, 2026-10-14]
26. A git worktree add -b with a content-digest branch name fails on rerun when an earlier run's push was refused and left the local branch; use -B, since the same digest means the same content. [f-20261014-6b4d73, 2026-10-14]
27. git check-ignore skips tracked files unless given --no-index, so a test asserting a committed file is not gitignored must pass --no-index or it can never fail. [f-20261014-78ab40, 2026-10-14]
28. git check-ignore -v also prints paths matched by a negation (!) pattern with exit 0, so a caller must drop those lines itself, and a test of that filter must assert the re-included path is absent from the result, not just that the ignored ones are present. [f-20261014-a2e85f, 2026-10-14]
29. A sub-agent's commit can carry a different attribution trailer than the session's own; when a branch mixes them the master writes the squash message itself instead of taking the default, which concatenates every commit's trailers. [f-20261129-0222444a, 2026-11-29]
30. The master's local gate ran on the previous pull request's commit: two fetches ran in parallel, one lost the ref lock, and the checkout after it was chained with && while the gate followed a semicolon. The test counts matching the earlier run, not the crew's, gave it away. Fetch once, check out the exact SHA under set -e, and compare counts with the crew's before trusting a green gate. [f-20261129-861d3a10, 2026-11-29]
31. Beads that edit one file can be built ahead as a stack while the master reviews: each next branch conflicts with main after the previous squash, and the resolution is to keep the branch side and confirm the file is byte-identical to the reviewed head; six parser fixes landed in about ninety minutes this way. [f-20261130-b91da67c, 2026-11-30]
32. A shell script that runs bin/watermill must put $WATERMILL/.venv/bin first on PATH: its #!/usr/bin/env python3 otherwise takes the first python3, which on CI's runner and on clean machines has no PyYAML, so the report fails there while staying green on a machine whose system python happens to carry the packages. [f-20261201-53b8134c, 2026-12-01]

## Cloud sessions

33. CLAUDE_CODE_SESSION_ID names the top-level session even inside a subagent and no env var carries the agent id, so a subagent must find its own transcript via a whoami marker tag. [f-20261013-1eedf2, 2026-10-13]
34. In a throwaway cloud container an agents record taken after the agent's last push is lost; record at sign-off but before the commit that carries the file. [f-20261013-2f7a03, 2026-10-13]
35. A cloud-mode check-runs poll is a snapshot, not gh pr checks --watch: poll until every run is completed for several minutes, because a fixed 9 x 10 s loop gives up at the ~90 s a verify suite takes. [f-20261013-5f4df8, 2026-10-13]
36. After a squash-merge from a branch that is never deleted (a cloud session branch), merge origin/main into it before appending to any file its old commits touched, or the next PR from it conflicts on GitHub (add/add for a handoff, end-of-file appends for findings.jsonl, which GitHub does not union). [f-20261013-d34af6, 2026-10-13]
37. A child crew session cannot edit a fenced path on an approval relayed from the parent: the auto-mode classifier treats it as an unrequested commit, so fenced lines go in a separate owner PR opened from the parent session. [f-20261028-d4689b, 2026-10-28]
38. Cloud container timings vary 1.5-1.9x between sessions and runs, so a test-time target in seconds is only checkable as base vs branch measured back to back in one container; state targets as a ratio to the base. [f-20261028-da250e, 2026-10-28]
39. In a cloud session a make install that hangs for minutes is a stalled pip download, not a broken requirements file: kill it and run the venv's pip install -r requirements.txt directly under a timeout. [f-20261109-a9cbce88, 2026-11-09]
40. After a squash merge the session branch cannot be restarted from main without a force-push, which the cloud session refuses: merge main into the branch instead (its tree then equals main's) and carry on; the next PR shows only the new commits. [f-20261110-364c9a72, 2026-11-10]
41. A background server started in a cloud session dies when the container restarts and after two hours at most, so offer it as a convenience only and give the owner the command to run it on their own machine. [f-20261110-38d55dc0, 2026-11-10]

## Beads

42. bd ready --json and bd show --json carry no labels; use bd list --label X --json to get label sets. [f-20261013-cf43be, 2026-10-13]
43. A bd jsonl containing a dotted child id (x-abc.1) needs its parent issue present or bd import fails with a foreign-key error. [f-20261014-45ccb7, 2026-10-14]
44. bd create --parent inherits the parent's labels unless --no-inherit-labels, so a wayfinder child ticket without it also carries wayfinder:map. [f-20261014-e74b76, 2026-10-14]
45. beads-sync and a PR that also carries .beads/issues.jsonl from the same branch collide on main (the sync rewrites the file first); once beads-sync can push, keep bead changes out of code and docs PRs and let the sync carry them. [f-20261028-3e9d6a, 2026-10-28]
46. For an epic the owner will steer over days, make its first bead the owner's choices (deferred, labelled human, each question with a recommendation) and make every build bead depend on it: nothing is ready for the mill until the owner closes it, and 'as recommended' is a complete answer. [f-20261201-6b16eb14, 2026-12-01]
47. tailrace checks and commits a bead close by merging the one closed line onto main's bead file with scripts/beads_merge.py, which must report exactly that bead as changed and a one-line diff; comparing sorted lines of a bd export with the committed file, the earlier advice, fails when the bead database is behind main or the file holds lines another serialiser wrote, because lines equal as data differ as text. [f-20261210-2335cbfe, 2026-12-10]

## Testing

48. A one-line marker regex built with \s can match across a newline: brx's '**Findings:** none -- why' pattern accepted a bare 'none' followed by a bullet line, and its test only passed because the fixture's next line was a heading; anchor such markers to one line ([ \t] not \s) and test with a bullet as the next line. [f-20261005-06e13b, 2026-10-05]
49. When a CLI flag becomes required, grep every printed hint that suggests that command (review.py prints 'watermill remember ...' in three places) and update them, or the sweep tells the owner to run a command that is refused. [f-20261005-48e2fc, 2026-10-05]
50. Run any new handoff parser against the real notes and cross-check inferred fields; synthetic fixtures passed while real data was wrong. [f-20261013-7ad5ce, 2026-10-13]
51. A test that claims a counter is deduplicated must feed the same id twice and assert the count; distinct ids pass whether or not the code dedups (sessionlog tool_call_count stayed green with dedup removed). [f-20261013-867a5a, 2026-10-13]
52. A seeded-bootstrap determinism test on integer data passes with an unseeded RNG because the percentiles land on the same few values; pin the exact output for a seed on continuous data instead. [f-20261013-8f77db, 2026-10-13]
53. A test touching CLAUDE_CODE_SESSION_ID must delenv it, otherwise it reads the live orchestrator session instead of the fixture. [f-20261013-a60669, 2026-10-13]
54. A class-valued Python default argument (tracker_for=Tracker) binds at definition so a monkeypatch does nothing; default to None and resolve inside the function. [f-20261013-ff40b4, 2026-10-13]
55. A test that git read stdin must make the stdin content change git's output (ignore one of the fed paths and assert it comes back), because with nothing to match check-ignore gives exit 1 and empty stdout whether or not stdin was fed. [f-20261014-0dc9bf, 2026-10-14]
56. Test SKILL.md front matter with yaml.safe_load, not a line split on ':', because an unquoted ': ' in a description is invalid YAML that stops the skill loading yet passes a hand-rolled parser. [f-20261014-3cd250, 2026-10-14]
57. A whole-word regex check needs a test with the name preceded by a joined word (pre-beta) as well as followed by one, or dropping the lookbehind goes unnoticed. [f-20261014-e239c5, 2026-10-14]
58. When a caller widens accepted git exit codes (ok=(0, 1) for check-ignore), pin the excluded code with a test (exit 128 on a non-repo must still raise), or a mutation that accepts every code stays green. [f-20261014-f820b6, 2026-10-14]
59. pkill -f on a command-line fragment inside a compound Bash call can kill the calling shell (exit 144) before the rest of the call runs; kill a server by pid instead. [f-20261015-46122c, 2026-10-15]
60. When mutation-testing Python, run with -B or clear __pycache__: a same-size edit within the same second can reuse a stale .pyc and report a mutant as killed or surviving falsely. [f-20261029-a162a3d1, 2026-10-29]
61. A gate without a browser cannot test a page's pointer behaviour: pin the wiring with source-level tests, check the behaviour by hand in headless Chromium, and say in the PR which claims are which. [f-20261110-151c92dc, 2026-11-10]
62. A mutant can survive because of the order of the rows in a test's data: with the two affected rows first, indexing by position and indexing by mask gave the same answer; put an unaffected row first, or mix them. [f-20261110-2aadb043, 2026-11-10]
63. A test that drives a script launching Python must put a python3 lacking the dependencies first on PATH (the test interpreter under -S), or it passes on any machine whose system python has them and fails only in CI; PR #150's sync-factory tests went red in CI for exactly this. [f-20261201-8a3a47f9, 2026-12-01]

## Knowledge

64. Only the mid-task MCP propose tool quarantines an agent's finding; watermill remember on the CLI, which the crew agents run, writes an ordinary finding that recall returns at once, so a doc must not say agents may only propose. [f-20261014-fae317, 2026-10-14]
65. review --lag run from a worktree needs the registered sibling checkouts next to it, or it reports them all missing. [f-20261029-f34c0994, 2026-10-29]

## Measurement

66. In LogQL an unwrapped range aggregation (avg_over_time, max_over_time, quantile_over_time) after a bare | json keeps every extracted label, so without a by (...) clause it returns one series per record, not a mean. [f-20261013-05c472, 2026-10-13]
67. Mill-crew transcript records (one per role run) share agent_kind mill-crew with the per-bead handoff records, so any Grafana panel counting crew works must filter to handoff records or a bead counts once per millstone/sluice/tailrace run. [f-20261013-91dd08, 2026-10-13]
68. After | json in LogQL a record field named like a stream label is renamed <name>_extracted, so filtering agent records by their own source must use source_extracted="handoff"; | json | source="handoff" tests the stream label (always agent) and matches nothing. [f-20261013-a44fc6, 2026-10-13]
69. In Claude Code subagent transcripts output_tokens per message is often the first streamed chunk only (max 29 over a whole millstone run), so token-derived output cost is a floor, not a figure. [f-20261013-fbe420, 2026-10-13]
70. A Claude Code subagent's description is a model-written summary of the task, as private as a session's ai-title; records shipped from ~/.claude/projects keep it only for mill-crew runs, whose labels are bead/PR references by convention. [f-20261013-fcdad1, 2026-10-13]
