# Handoff — water-mill-dx4

## Millstone (2026-12-08)

**Where things stand.** Worktree `/tmp/claude-0/-home-user/b606d26e-00c3-5313-af4d-ec5cd54c38a2/scratchpad/wt-dx4`, detached from `origin/main`, tree staged and uncommitted by order (no commit, no push, no PR). Changed: `docs/CODEX.md`, `tests/test_codex_doc.py`, `docs/AI.md` (one stale sentence), new `knowledge/reviews/2026-12-08-codex-self-report.md` (not shipped), this file. Not blocked. Test counts are in the report to the master.

**Tags.** Exactly three kinds: `[S<n>]` (source code), `[help]` (observed help output, 0.174.0-alpha.17), `[answer]` (Codex's own answer; "not opened by us" is in the opening and in the section 8 definition row). `[search]` is gone: the two web searches are mentioned once, in section 8's closing paragraph and in the review file header. The doc never says anything works in Codex.

**Before and after, per row.**

| Row | Before | After |
|---|---|---|
| T1 | No markdown agent file; one session per role | Custom agent = TOML in `.codex/agents/` (name, description, developer_instructions) [answer]; two routes; a TOML sketch whose instructions point at `.claude/agents/<role>.md` (no copy); nothing shipped |
| T2 | "Choose the model yourself" | A custom agent can set `model` and `model_reasoning_effort`; `-m` is in both helps; `model:` in the crew files is a Claude alias, not a Codex name |
| T3 | No equivalent; `--add-dir` seen in source | `--worktree` and `--add-dir` quoted from help; scratchpad still has no equivalent; managed worktree fit unknown |
| T4 | Source only | Same, plus the answer agrees (fallback names only where no `AGENTS.md`) |
| T5 | Source only | Plus: answer found no classifier either, and cannot say refusals share a shape |
| T6 | "No cloud info readable; run laptop mode" | Cloud is documented (environments, setup, network, workspace per task); `codex cloud`, `--cloud`, `--env` in help; no identifying variable; roles' cloud switch reads unset in Codex; whether laptop steps fit a Codex cloud task: cannot tell |
| T7 | Not readable | A cloud task can end in a commit or PR; REST-only, one-branch, `bd` prefix are Claude rules; `claude/<x>` branch: cannot tell |
| T8 | Not a feature | Same; retention after a task ends: cannot tell |
| T9 | Session file location unread | `$CODEX_HOME/sessions`, default `~/.codex/sessions`; hook input may carry `transcript_path`; `--ephemeral` in help; `agents record --transcript auto` does not read them |
| T10 | Not read | Cannot tell (answer found no page) |
| T11 | Source plus [search] | `.agents/skills/`, working directory up to repo root [answer]; `.claude/skills/` unknown |
| T12 | `^Bash$` matcher shown as the way | Hook also sees `apply_patch` edits and MCP calls and most local function tools; not universal; unsupported decision fails open; never-run list stays, with three reasons |
| T13 | Untrusted hook does not run (source) | Project hooks only once trusted [answer][S12]; `--trust` quoted from help; the bypass flag named once as not recommended |
| T14 | `shell_environment_policy` "not read in detail" | `shell_environment_policy.set` is the documented way; `-c` override form to be tried |
| T15 | Network "to be tried" | Network is a separate sandbox setting, `gh` must be installed and signed in |
| T16, T17 | none needed | Unchanged; section 6 point 2 adds the branch-name unknown |
| Engine | Source says tokens, no money | `--json` JSONL, event families named, final text in `item.completed`/`agent_message`, `-o` file, tokens only, exit codes undocumented. Verdict unchanged: not usable |
| Unattended | absent | `--sandbox workspace-write` + approval `never`, network separate; value lists from help |
| MCP | absent | `[mcp_servers.<name>]`, `enabled_tools`, `-c` |
| Checklist | 13 steps | 15: new step 5 (trust, before hooks), new step 9 (one role as `.codex/agents/` file); step 7 also tests a file edit; each new step has a Result line |
| 7a / "check docs first" | Long list of things unreadable | Short list of what is still unknown (section 7a) |

**What the answer could not tell** (the doc says "cannot tell" at each): Codex model names an account may use; matcher names for edits and MCP calls; `codex exec` exit codes; whether a custom agent obeys a pointer instruction; whether `.claude/skills/` is read; a cloud-run variable; whether `claude/<x>` may be pushed from Codex cloud; what survives after a cloud task; whether Codex adds a commit trailer; whether `agents record` accepts a role without a transcript; whether Codex can call `watermill/mcp.py`.

**What was tried and did not work.** First draft of the answer-citing test was line-based ("own answer" line must say "not opened by us"); the doc wraps at 80 columns so it failed on correct prose. Replaced by a paragraph rule (the paragraph must carry `[answer]` or "not opened by us") plus a pinned definition row in section 8. Also my first tag checker allowed any row with one good tag; the new `unknown_tags` scans the whole doc for any word in square brackets that is not a tag, which is why a stale `[search]` or `[Answer]` anywhere fails.

**Surprise found in the appendix, worth the human's eye.** `codex exec --help` does not list `-a/--ask-for-approval`; only `codex --help` does. The answer's advice to use `codex exec --ask-for-approval never` may therefore be wrong for exec (it may need `-c approval_policy=...`). The doc says so and marks it to be tried. Also `--trust` is on `exec` only, not on the top-level help.

**Seams.** `tests/test_codex_doc.py` helpers read as text, each tested on planted text, then applied to the real doc: `untagged_rows` and `unknown_tags` (the tag tuple: why: a stale or invented tag must fail), `answer_cited_without_caveat` (why: the answer is not a page read), `ANSWER_DEFINITION` row check (why: the bead pins the definition), the opening check (names source code, `codex --help`, "not opened by us"). No test at a seam not listed.

**Red before green.** On the unchanged `docs/CODEX.md` with the new tests: `test_the_first_paragraph_says_unrun_and_the_opening_names_the_three_kinds_of_evidence` failed at `assert "codex --help" in opening`; `test_every_tag_in_the_doc_is_one_of_the_three_kinds_and_the_answer_is_always_caveated` failed at `assert unknown_tags(text) == []` (six `[search]` tags). The two planted-text tests are red by construction before the helpers exist (a `NameError` on `unknown_tags`). After the rewrite 43 pass in the three codex test files plus `test_personal_details.py`.

**Lessons for the graph.**
- A shipped doc that tags evidence needs a test over every bracketed word, not just the table column, or a retired tag lingers in prose.
- `codex exec --help` lists a different set of flags from `codex --help`: `--trust`, `--output-last-message` and `--json` are exec only, `--ask-for-approval` is top-level only. Quote flags against the command they were seen on.
- A test that checks "this line says X" on wrapped markdown must work per paragraph, not per line.
- Codex's own answer cites pages on `learn.chatgpt.com`, not only `developers.openai.com`; neither was opened by us.

**Look here first.** `docs/CODEX.md` section 3.1 rows T1, T12, T13 and section 4; `tests/test_codex_doc.py` `unknown_tags` and `answer_cited_without_caveat`.

**Open questions for the human.** (1) The doc recommends nothing about `--ask-for-approval` on exec until tried; fine? (2) `docs/AI.md` line about Codex was stale ("Codex's source as the only basis"), so I changed it; it is outside the bead's list but small.

**Follow-ups worth a bead.** Section 6 sizes (AGENTS.md 5,926, CLAUDE.md 1,974) were re-measured in a built starter on 2026-12-08 and are unchanged (5,926 + 1,974 = 7,900 of 32,768); the plain-bd-init sizes (5,938 and 4,740) were not re-measured here. The answer's `learn.chatgpt.com` page list is a source for the "someone with Codex" follow-up.

Findings: NEEDS_MANUAL

## Bolter (2026-12-08)

Sources: CLAUDE.md, CODING_STANDARDS.md, CONTEXT.md, docs/adr/0001-0018; none missing (no CONTRIBUTING.md, normal here). Reviewed the staged diff in wt-dx4 (no PR). tests/test_codex_doc.py + test_personal_details.py: 23 passed.

Blocking: none. No bead id or private name in the shipped doc; no email or home path (generic `~/.codex/...` only, which leakcheck says names nobody); no "works in Codex"; crew files pointed at, not copied; exactly three tag kinds, [answer] defined "not opened by us" at line 18 and in the section 8 row.

Approval flag: confirmed from the review file's appendix: `-a/--ask-for-approval` only in `codex --help`; `codex exec --help` lists `--sandbox` and `--approve-for-me`. CODEX.md section 5 (lines 353-356) and 7a mark it to be tried: right.

Advisory:
1. T13 line 196 and section 4 lines 265-267 cut the --trust help sentence before "including MCP commands outside the sandbox ... Persists even with --ephemeral"; checklist step 5 recommends --trust. Quote it whole.
2. answer_cited_without_caveat uses `\bown answer\b`, which misses "own\nanswer" (doc lines 130-131): removing that [answer] stays green. Use `own\s+answer`. [auto-mill candidate]
3. [S3] and [S6] are listed in section 8 but cited nowhere in the doc. [auto-mill candidate]
4. BRACKET_TAG flags `[x]` checkboxes and one-word link texts. [auto-mill candidate]
5. The "mixed row" comment in test_the_three_kinds... does not match its assertion.
6. "nothing was run" (lines 14, 525) contradicts the help commands having run; say "no agent task was run".
7. The TOML sketch (line 163) points at docs/CODEX.md, which is absent in the example project used by checklist step 9 (spec point for sluice).
8. MCP, sandbox and scratchpad are used undefined.
9. The review file names the owner's GitHub account once (line 39); not shipped, already in tracked files; no email or home path.

Findings: none -- no blocking finding; lessons handed to the master to record.
Run record: not written. This session's rule was "change nothing", and `agents record` writes into the worktree under review.

## Sluice (2026-12-08)

**Verdict: approve_after_fixes.** Everything left uncommitted and staged in the same worktree, by this session's rules (no commit, no push, no PR, no run record).

**A. The doc against the evidence.** Every `[help]` statement was found in the appendix and checked against the command it was printed by: `-m` on both; `--worktree`, `--add-dir`, `--dangerously-bypass-hook-trust` on both; `-a/--ask-for-approval`, `--cloud`, `--env` and the `cloud` command on `codex` only; `--trust`, `--ephemeral`, `--json`, `-o` on `codex exec` only; sandbox values on both; the `-c shell_environment_policy.inherit=all` example on both. Every `[answer]` statement was found in the answer's body. Mismatches found and fixed in `docs/CODEX.md`:
- Section 4, hook places: tagged `[S12] [S5]`; the earlier review puts `[hooks]` in `config.toml` under S2 (S5 was the trust-bypass flag). Now `[S12] [S2]`.
- Section 5, unattended run: "a refused action goes back to the model as an error"; the answer says it "can return an error". Now "can go back".
- T9: `--ephemeral` given without its command; it is on `codex exec` only. Now `codex exec --ephemeral`.
- T6: "The commands `codex cloud` and the flags `--cloud` and `--env` exist"; those flags are top-level only. Now "of `codex`", plus `[S6]` (cloud_options.rs, where the earlier review found them).
- T13 and section 4: the `--trust` sentence was cut (bolter 1) and T13 did not say which command; now quoted whole, on `codex exec`.
- Section 4: "the help lists `on-request` and `never`" now says `codex --help` (exec has no approval flag).
- The opening and the section 8 `help` row said "nothing was run"; now "no agent task was run" (bolter 6).
`[S<n>]` sample checked against `2026-12-08-other-agents-codex.md` (fourteen statements): T1 S2 roles and S4 tools, T3 S2 `writable_roots`, T4 S1 `AGENTS.override.md`, T5 S2 approval values, T6 S13 variables, T12 S10 `^Bash$` and fail-open, S8/S11 input fields, S8/S10 deny shape and exit 2, T14 S2 `set` table, T15 S2 `network_access`, section 6 S2 32,768 bytes, step 6 S15 `/hooks`, section 5 S4 tokens per turn and S17 no "cost"/"usd"/"price". All agree except the S5 one above. The original doc cited S3 (T1, `codex exec` per role) and S6 (T6, cloud flags); the rewrite dropped both, which is why they were orphaned (bolter 3): restored where the earlier review used them, plus S3 on `-c` overrides to `codex exec` in section 5.

**B. Done-when.**
- Exactly three tags; an unknown tag fails: met. `SOURCE_TAGS` has `[S\d+]`, `[help]`, `[answer]`; millstone's red runs are in its section; my mutations re-allowing `[search]` in the tuple and planting `[search]` in the doc's prose both went red.
- The answer is never cited as proof; its definition says "not opened by us": met (`ANSWER_DEFINITION` + `NOT_OPENED`, and `answer_cited_without_caveat` per paragraph; the split-line hole bolter found is fixed).
- `make verify` green; starter shipped tests and leak check clean: met (numbers below).
- Handoff with before/after table, what the answer could not tell, Lessons, ending `Findings: NEEDS_MANUAL`: met.
- Also from the bead body: T13 "name the second flag only to say the doc does not recommend it". The rewrite avoided the name entirely, which left step 5's "do not use the flag that skips hook trust" unidentifiable; section 4 now names `--dangerously-bypass-hook-trust` once, saying it is named only to be recognised and is not recommended.
- Sizes re-measured in my built starter: `AGENTS.md` 5,926, `CLAUDE.md` 1,974, as the doc says. The plain-`bd init` sizes (5,938 and 4,740) were not re-measured by anyone in this bead.

**C. Bolter's advisory points: all nine applied.** 1 quoted whole in T13 and section 4, and step 5 says what trust also covers (MCP commands outside the sandbox, saved for future chats, even with `--ephemeral`). 2 `own\s+answer`, with a planted "own\nanswer" case. 3 S3 and S6 cited (above). 4 `BRACKET_TAG` skips a bracket followed by `(`, `unknown_tags` skips `[x]`; cases for both, and a case that a bracketed word not followed by a link is still flagged. 5 the mixed row is now `[S2] [docs]`: `untagged_rows` passes it and `unknown_tags` names `[docs]`; the lone-bad-tag row kept as its own case. 6 done. 7 the sketch now says `../water-mill/docs/CODEX.md` and why; step 9 makes the scratch copy beside the starter (`../example-agent`, from the starter folder) so that path resolves. Re-reading every step for the same mistake: step 5 now says to start Codex in the example project (before, the folder was unsaid; step 4 was in the starter), step 6 now says "in the example project". Every other step names a file or command that exists where the reader stands. 8 Sandbox, MCP and Scratchpad defined in section 1. 9 the review file's scope paragraph now says "this repository's default branch on GitHub", and its header's "Edit made before saving" now records that second edit, so "Nothing else was changed" stays true.

**D. Breaking the tests** (each mutation made, run, file restored from a saved copy): doc gets a stray `[search]` in prose, red; T5's only tag replaced by `[docs]`, red; the `[answer]` after the split "own / answer" in 2.1 removed, red (green before the fix, per bolter); the section 8 row loses "not opened by us", red; the opening loses it, red; the opening loses `codex --help`, red; every `[help]` removed, red; "works in Codex" added, red. Test-side: reverting `\s+`, removing the link look-ahead, removing the checkbox skip, re-allowing `[search]`: each red. None stayed green.

**F. Gates.** `make verify` in the worktree: 1237 passed, exit 0. Starter built from the staged tree (229 files), made a git repository, `make install && make verify`: 1030 passed, exit 0. Explicitly: `tests/instance/test_leakcheck.py`, `tests/test_personal_details.py`, `tests/test_starter_guide.py`, `tests/test_codex_doc.py` in the factory, 154 passed; the last three in the starter, 34 passed. `knowledge/reviews/` is not in the starter.

**Not checked.** Any Codex behaviour (nothing here can be). The cited documentation pages (not opened, as the doc says). The plain-`bd init` byte sizes. That `codex exec` accepts `-c approval_policy=...` (left "to be tried", correctly).

**Lessons for the graph.**
- When a rewrite replaces a doc's tags, check the tag table against the citations both ways: a row left listed and cited nowhere usually means a citation was dropped, not that the row is dead.
- A sketch that names a path must be read from where the reader will put it: a file written into a project cannot use the factory's relative paths.
- Quote a help sentence whole when a step relies on the flag: the cut part ("including MCP commands outside the sandbox") was the part that changes the decision.
- A paragraph-level text check on wrapped markdown must match its phrase with `\s+`, not a space.

## Master session (2026-12-08)

**LANDED** PR #178 squash-merged by the master session at 342f792b0c229de3912701c8b5cb7c9d20ac67e8 (verified head 2891e0c, check run `verify` success; the master gated the branch merged with main, 1237 passed). The crew ran as subagents of the master session and made no commits; the master committed what they built. Bead closed by bead line on `claude/dx4-close-and-codex-notes-beads`, with a note on ten Codex follow-up beads saying what the answer settles. The starter's first-release pull request was rebuilt from this commit.

Findings: recorded by the master session in the same change as this note (eleven lines, seven tied to water-mill-dx4).
