# Handoff — water-mill-nqn

## Millstone (2026-12-08)

**Where things stand.** Work is in the worktree `/tmp/claude-0/s/739561838335/scratchpad/wt-nqn`, uncommitted on purpose: the session's rules made the orchestrator the committer, so no branch, no push, no PR. Crew commits: attempted 0 / accepted 0 / refused 0 (none attempted by this agent). No tool call was refused. `make verify` result and starter gate are in the report to the orchestrator.

**What was built.** A `## Crew commit lines` section, byte-identical in the four canon crew files (millstone, bolter, sluice, tailrace), placed before "When a tool call is denied"; a sentence in each denial section pointing a refused commit to it. Millstone step 5, sluice step 5 and tailrace step 3 no longer hard-code any model; tailrace gained a `## Squash message` section and passes the message explicitly (laptop `--subject/--body`, cloud REST `commit_title`/`commit_message`). Rendered copies in `.claude/agents/` were regenerated with `watermill.sync.canon_files(root, "project")` (the same render `sync` uses; `bin/watermill drift` says water-mill matches canon). Docs: `docs/AI.md` section 2 (one place, the rule, with the old rule named) plus a section 3 row; `docs/CODEX.md` row T10 and the paragraph below the table.

**What was tried and did not work.** Nothing abandoned. `watermill sync` on water-mill itself opens a pull request (`_sync_self`), so I rendered in-process instead.

**Lessons for the graph.**
- A crew commit now names its model: `Mill-Agent`, `Mill-Bead`, `Co-Authored-By: <model its own session names>`; no file, doc, test or PR text may carry a model name (owner's decision 2026-12-08).
- The squash commit replaces the crew's commits, so its `Mill-Agent: <agent> (<model>)` lines are read from the branch's commit trailers with `git log --format='%(trailers:key=...,valueonly,separator=%x20)'` and passed to the merge explicitly (`--subject/--body`, REST `commit_title/commit_message`).
- `trial.py` `by_agent` matches `co-authored-by: claude`, so a crew commit that used the fallback wording (`model not named by session`) would count as an owner correction in the trial.
Findings: NEEDS_MANUAL

**Seams.** The text of the four canon crew files and their rendered copies (what an agent is told); real `git` in a temp repo (how a commit with those lines reads back via `%(trailers:...)` and `interpret-trailers --parse`). `tests/test_crew_commit_lines.py`. Red before green: mutating `sluice.md` alone (the timestamp sentence) failed `test_the_four_canon_files_carry_one_identical_section` and the rendered-copy test; putting a literal placeholder model into `tailrace.md` alone failed the identical-section test and the no-hard-coded-model test. Both mutations were reverted.

**Look here first.** The `Crew commit lines` section of `canon/common/.claude/agents/millstone.md`, then `tailrace.md` `## Squash message`.

**Open questions for the human.** (1) The fallback wording is `Co-Authored-By: model not named by session <noreply@anthropic.com>`; a harness whose own session line is a `Co-Authored-By` would give a commit two such lines (tailrace is told to use the one under `Mill-Bead` and not told to report the other). (2) `trial.py:913`, see lessons. (3) docs/TRIAL.md line 159 ("without a `Co-Authored-By: Claude` trailer") stays true for models whose name starts with Claude and false for the fallback wording; not amended.

**Follow-ups worth a bead.** Make `trial.by_agent` detect `Mill-Agent:` as well as `co-authored-by: claude`. Whether the bolter's `## Bolter` handoff should state `crew commits: 0`; the shared section asks every agent for the count and the bolter makes none.

## Bolter (2026-12-08)

Reviewed PR #182 at 1f4ba00 against CODING_STANDARDS.md, CONTEXT.md, docs/adr/0001-0018 and the root CLAUDE.md conventions. Missing: CONTRIBUTING.md. No tool call was refused. Crew commits: none (bolter is report-only).

Checks: no hard-coded model name in any added line of the diff. The four `## Crew commit lines` sections are byte-identical; the rendered copies differ from canon only by the managed header. A one-file change to sluice.md's section fails test_the_four_canon_files_carry_one_identical_section and the rendered-copy test (checked on a scratch copy; 20/20 pass unchanged).

Blocking: none.

Advisory:
- tests/test_crew_commit_lines.py test_no_crew_file_hard_codes_a_model_name checks only trailer values; a model name written in the prose of millstone step 5 passed all 20 tests. Fix: also scan for a case-insensitive denylist of model-family words. [auto-mill candidate]
- Same file: the rendered-copy test skips, and crew_files() quietly drops, a missing rendered copy, yet all four are tracked and shipped (starter/manifest.txt:39); a deletion would stay green. Fix: assert they exist, no skip. [auto-mill candidate]
- Same file: test_a_crew_commit_reads_back_as_three_trailers, test_the_fallback_wording_is_a_trailer_too and test_the_squash_form_reads_back_one_line_per_agent_and_model use literal messages, not the canon block, so they pass on main. Fix: build each message from block()'s fenced lines.
- The refused-commit handover changes how ADR-0011's BLOCKED is handled; owner-decided (bead item 4), but no ADR records it. Fix: a dated note on ADR-0011 or a new ADR.
- For sluice (spec): "No file you write ... names a model" vs. the `model`/`models` fields every `agents record` writes to knowledge/agent-runs/; trial.py:913 counts the fallback wording as an owner correction.

**Findings:** none -- no repeatable blocking trap; session rules forbid remember. One lesson is offered to the orchestrator under "Lessons for the graph".

Lessons for the graph:
- A test that says no file hard-codes a model name has to scan prose for model-family words as well as trailer values; checking only the Co-Authored-By value lets the name back in through any other sentence. (cause: pending; tags: bolter, canon, tests; path: tests/test_crew_commit_lines.py; task: water-mill-nqn)

Findings: NEEDS_MANUAL

Run record: knowledge/agent-runs/bolter-water-mill-nqn-aa37f2385850.jsonl.

## Sluice (2026-12-08)

**Verdict: approve_after_fixes.** The PR does what the bead's notes ask (items 1-5; item 6, the sync PRs, is the orchestrator's after the merge). Fixes are in the worktree `wt-sluice-nqn`, uncommitted by the session's rule; the orchestrator commits them. Crew commits: attempted 0 / accepted 0 / refused 0 (none attempted: the session makes the orchestrator the committer). No tool call was refused by the permission system.

**Red before green.** Believable: every test in `tests/test_crew_commit_lines.py` reads a canon section that does not exist on `origin/main`. My own mutations, each reverted: a vendor+family+version name in millstone prose, and a family+dotted version, fail `test_no_crew_file_names_a_model_in_prose`; deleting rendered `bolter.md` fails the new existence test and the rendered-copy test (no skip any more); swapping `Mill-Agent`/`Mill-Bead` in millstone's fence fails the three-trailer round trip and the tailrace-format test; renaming the squash fence's `Mill-Bead` fails the squash round trip; dropping "add no second one", "take the first" or "except your run record" each fails.

**Bolter's findings.** No blocking ones. Advisory, all fixed at the orchestrator's request:
- A1: new `test_no_crew_file_names_a_model_in_prose` (canon and rendered, front matter dropped first) scans by shape, not by a word list, so the test file names no model: two capitalised words and a version, a capitalised word and a dotted version, a capitalised word and a one- or two-digit number (except `Step`, `Section`), a hyphenated lower-case id ending in numbers. A planted-text test pins what it finds and skips. It does not catch a family word with no version, a lower-case name in prose, a name split over a line break. Model words are not on the private-word list, so the leak check is unaffected either way (starter gate below).
- A2: `crew_files()` returns all eight paths; a new test asserts each exists; the rendered-copy test no longer skips. Both folders ship in the starter (`starter/manifest.txt`), so this holds there too.
- A3: the three round-trip tests now build their messages from the fenced blocks of canon (`crew_lines`, `squash_block`, `fill`).
- A4: dated amendment paragraph appended to `docs/adr/0011-*.md` (no amendment convention exists; status front matter only; a paragraph is the smallest honest record). `docs/AI.md` points at it.
- Spec note 1: the shared section now says "No file you write, except your run record (the `model` fields `agents record` puts in `knowledge/agent-runs/`, metadata by design), and no pull request text, names a model"; `docs/AI.md` says the same, citing ADR-0018.
- Spec note 2: confirmed. `watermill/trial.py` `by_agent` (line ~913) tests `"co-authored-by: claude" in message.lower()`, and `docs/TRIAL.md` line 159 defines owner corrections by a `Co-Authored-By: Claude` trailer. A crew commit with the fallback wording, or on a model whose name does not start with that word, counts as an owner correction. Trial is off limits; not changed.

**Decided and written (orchestrator's question): two `Co-Authored-By` lines.** This session's harness itself appends a `Co-Authored-By` naming the model plus a session line. Rule, identical in the four canon files: a harness that supplies its own `Co-Authored-By` supplies the third line; the agent writes it once, in that place, and adds no second one. Tailrace: the `git log --format` line (checked in a temp repo, git 2.43) joins two such values with a space on one line, so `Squash message` now says take the first `<noreply@anthropic.com>` entry, the one under `Mill-Bead`. Tested in `test_tailrace_command_reads_agent_and_model_per_commit_from_the_branch`.

**Verified independently.** `make verify` on the PR head: 1280 passed. After fixes: 1290 passed. Built starter (263 tracked files, 262 on main plus the test file): `make install && make verify` passed, 1080 tests. `bin/watermill drift`: water-mill matches canon. `bin/watermill validate`: `water-mill: synced files match canon`, no WARNING; exit 1 comes from sibling projects with no checkout here, the same in the main checkout. `gh pr merge --help` lists `-t, --subject` and `-b, --body`. The REST field names `commit_title`, `commit_message`, `sha`, `merge_method` on `pulls/merge` were checked against GitHub's own OpenAPI description (github/rest-api-description, raw file); docs.github.com does not resolve from this container. Grep for the old rule (no model in commits, crew make no commit, the hard-coded trailer) over docs, starter/files, canon, CLAUDE.md, AGENTS.md, README, tests: nothing live left outside `docs/AI.md`'s own history sentence.

**Not fixed, and why.** `trial.py`/`docs/TRIAL.md` (off limits, above). The bolter's own handoff does not state `crew commits: 0` in that exact form (it says "Crew commits: none"); the shared section asks every agent for the count. Wording is close enough; flagged, not changed.

**Follow-ups worth a bead.** (1) Make `trial.by_agent` also count a commit with a `Mill-Agent:` trailer as the agent's, and amend `docs/TRIAL.md` section 5 by dated amendment (owner's, trial protocol). Not auto-mill: it touches the trial protocol. (2) Item 6: a sync PR per synced project after this lands.

**For the lander.** `docs/AI.md` and `docs/CODEX.md` are also being edited by another session; conflicts would be in section 2 of AI.md and row T10 / the paragraph below it in CODEX.md.

**Lessons for the graph.**
- A check that no file names a model must scan prose by shape as well as trailer values, and must not carry a list of model names itself; drop the agents' front matter first, whose `model:` line is an alias. (cause: pending; tags: tests, canon; path: tests/test_crew_commit_lines.py; task: water-mill-nqn)
- `git log --format='%(trailers:key=Co-Authored-By,valueonly,separator=%x20)'` joins every `Co-Authored-By` on a commit into one line, so a harness that appends its own makes two; the squash reader takes the first. (cause: pending; tags: git, tailrace; path: canon/common/.claude/agents/tailrace.md; task: water-mill-nqn)
Findings: NEEDS_MANUAL

## Tailrace and orchestrator (2026-12-08)

**LANDED** PR #182 squash-merged by the master session at head f4f762f, squash commit 4026674 on main. `verify` was green on f4f762f (the only check run). No conflicts; main had gained only `.beads/issues.jsonl` since the branch was cut.

- Tailrace ran its verify step only (check runs on the head, polled until completed); it did not merge, close the bead, commit or record a run, by the master's instruction. `mergeable_state` read `blocked` before and after verify; cause not looked into.
- The bead was closed by the orchestrator: `bd close water-mill-nqn --reason "Merged in PR #182 (squash 4026674)"`, one line through `scripts/beads_merge.py` on `claude/nqn-close-beads`.
- Who committed: during this bead crew agents made no commit and no push (the master's rule for this run, because the crew files on main still carried the lines this bead replaces). Each agent stopped with an uncommitted tree; the orchestrator staged by name, committed with its harness's attribution only, and pushed. Two commits on the branch, both the orchestrator's. Crew commits: attempted 0 / accepted 0 / refused 0. No tool call was refused in any agent or in the orchestrator.
- The new rule is therefore untried: no crew agent has yet made a commit ending with the three lines. The first bead run after this one is the first trial; count attempted, accepted and refused there.
- Follow-up filed: water-mill-lz4 (P3, label `starter`, no parent): the trial tells an agent's commit from an owner correction by the start of its `Co-Authored-By` value, which a crew commit with the fallback wording would not match. Not `auto-mill`: it amends the trial protocol, the owner's call.
- Owed by the master: a sync pull request to each synced project for `.claude/agents/millstone.md`, `bolter.md`, `sluice.md` and `tailrace.md`.
- Not verified: nothing was run in Codex; the REST squash fields were checked against GitHub's OpenAPI description only, and no merge was made by tailrace with an explicit message.
- No run record for millstone (no pull request existed when it stopped) or tailrace (verify only). Bolter's and sluice's are in `knowledge/agent-runs/`.

Lessons for the graph:
- A bead that rewrites the crew's own definitions cannot be built by a crew following the new text: the agents load the old files from main. Brief each agent that its loaded definition is the old one and that the diff is to be reviewed, not obeyed; the rule is first exercised on the next bead. (cause: pending; tags: crew, canon, orchestrator; path: canon/common/.claude/agents/millstone.md; task: water-mill-nqn)
- A report-only reviewer's run record is written in a worktree it then removes; have it leave a copy outside the worktree and quote the line, or the record never reaches the branch. (cause: pending; tags: bolter, agent-runs; path: canon/common/.claude/agents/bolter.md; task: water-mill-nqn)

Findings: NEEDS_MANUAL
