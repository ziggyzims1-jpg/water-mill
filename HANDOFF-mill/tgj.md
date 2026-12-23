# Handoff — water-mill-tgj

## Millstone (2026-12-23)

**Where things stand.** Branch `claude/mill-fixes-q`, head `7ab3cfa`, PR #291 (https://github.com/ziggyzims1-jpg/water-mill/pull/291). Commits `ebe8d4a` (fix), `7ab3cfa` (neutral fixture ids). Checks of `make verify`, pytest in 4 shards, on `7ab3cfa`: guard and lint 0; 5 + 46 + 1055 + 730 = 1836 passed (the collected count). Plain 325 s; runner-like 341 s, same counts. Not blocked. CI result not read by me.

The bead left open whether owner-written forms count. The brief said to treat its eight notes as the text to match, so they count: the brief's direction, not a quoted ruling of the owner's.

**What was tried and did not work.**
- Reading the title as the note's first non-blank line: `mnn.md` has a bold LANDED line above its heading. The title is now the first level-one heading.
- Comparing base and new `review --lag` with `WATERMILL_ROOT`: the CLI ignored it, read the real registry and printed "no landed bead is waiting". Use `--root`.
- Fixtures and doc examples using the report's real ids: two starter leak-check tests failed on the first commit (`tests/test_landed.py` and `docs/KNOWLEDGE.md` ship). Ids are now `demo-266.1`, `my-project-9i7.1`.

**The failing check and hypothesis.** `pytest tests/test_landed.py` on the base `watermill/`: 36 failed, 20 passed (`assert (None is not None)`; `'demo-266.1-...', 'unlanded'`). True hypothesis: `is_landed` matched only a marker that opens a line, and `_TITLE` took the whole tail.

**`review --lag`, before and after.** Scratch factory with `--root`, registering a folder named water-mill with copies of `HANDOFF-mill/*.md` as `brain/handoffs/mill/`, the bead file and `knowledge/findings.jsonl`; base is `f92d95a` code, new is the fix (run on the tree of `ebe8d4a`; the later commit changes fixtures, one doc id and one comment). With `--lag-since 2000-01-01` and with the default:
- Real notes: 94 read, 89 landed, 80 dated, both sides. 3 lag on both: `water-mill-r3j-6` (unknown date), `water-mill-6zn-second-half` (2026-12-08), `water-mill-c3d8` (2026-12-23). Only diff: "(no `## Tailrace (date)`)" became "(no Tailrace or title date)". None enters or leaves. Crew records identical.
- Eight fixture notes shaped like the report's example (not the real notes): 0 listed before, 8 after, ids clean, all 2026-10-26. crewlog on the first: before `hpt-266.1-landed-122-d1c4dbc-2026-10-26 unlanded None`, after `hpt-266.1 landed 2026-10-26`.

**Lessons for the graph.**
- A handoff's title is its first level-one heading, not always its first line.
- `watermill` ignores `WATERMILL_ROOT` for the factory root; pass `--root`.

**Findings:** f-20261223-f84e1c3e, f-20261223-e28fedb5 (in the session's findings pull request)

**Seams.** `landed.parse` (public: what counts, id, date); `crewlog.parse_record` (public: what crew records gain).

**Look here first.** `_TITLE_MARK` and `_TITLE_DATE` in `watermill/landed.py`. The negative title tests pass on the base by design.

**Open questions for the human.** None beyond the ruling noted above.

**Follow-ups worth a bead.** None filed. Limits left as they are: words or a bracket between id and marker still do not count; a date in the bracket right after the marker is taken as the landing date even if the bracket is about something else; a hyphenated word before the marker (`not-yet **LANDED**`) counts. `agents sweep` rows already stored under a long garbage id would stay beside the clean one (not checked). The eight real notes were not available, so none of this was checked against them.

crew commits: attempted 2 / accepted 2 / refused 0

## Bolter (2026-12-23)

Reviewed PR #291 at `7ab3cfa`, commits `ebe8d4a` and `7ab3cfa` only (c3d8 handoff and run records left out, as briefed). The suite was not run; ruff on `watermill/` and `tests/test_landed.py` is clean.

**Sources used:** `CODING_STANDARDS.md`, `docs/adr/` (0014 read in full, the others by title and a search for "landed"), `CONTEXT.md`, `CLAUDE.md`, `docs/MASTER-RULES.md`, `docs/OBSERVABILITY.md` (handoff records), the `watermill/agentlog.py` schema docstring, the smell baseline. **Missing:** `CONTRIBUTING.md`.

**Blocking (1)**
1. `watermill/crewlog.py:96`: a landing date read from the hand-written title tail is stored as a hard value. `docs/OBSERVABILITY.md`, "Rules that make it trustworthy": "Null, never a guess. ... Anything parsed out of free text is named in `fields_inferred`"; the `crewlog.py` module docstring says the same. Probe: the title `# Handoff — demo-1 **LANDED** (fixes the 2026-09-01 bug)` gives `ended_at` and `landed_at` 2026-09-01 and `fields_inferred` of only `detail.findings_count`. Conforming: when the date came from the title (no Tailrace heading), add `detail.landed_at`, and `ended_at` too when `closed_at` is absent; assert it in `test_crewlog_records_a_title_marked_note_as_landed`, with the Tailrace case not marked. Impact today is small: no `agentcompare` metric lists either field, but `ended_at` dates the record for `--since`. The judgement in it is that a bracket in a title is free text; a `## Tailrace (date)` heading is a fixed form.

**Advisory (judgements, none blocks)**
- Possible Mysterious Name / stale doc, `watermill/agentlog.py:51`: `landed_at` reads `see landed.landing_date: "## Tailrace (date)"` and leaves out the title fallback the change adds. Fix with the blocking item: "last Tailrace heading, else the title marker's date (inferred)".
- Possible Duplicated Code, `watermill/landed.py` `landing_date` and `parse`: both validate the date with `date.fromisoformat`, and `landing_date` checks only the title's. `## Tailrace (2026-13-45)` still comes back as a string (probed), so `crewlog` stores it while `parse` says unknown. That was so before this change. Fix: validate once in `landing_date`, for both sources, and drop the `try` in `parse`.
- Two readings of "title", `watermill/landed.py`: `_title_line` takes the first level-one heading, `bead_of` still searches for the first `# Handoff` heading anywhere. They differ only when another level-one heading comes first. Fix: have `bead_of` use `_title_line`; check the real notes first.

No `[auto-mill candidate]`: each fits in this PR.

Checked and clean: no off-limits path in the two commits, findings-waiver rule (`_NONE`, `findings_waived`) unchanged, no real project's bead id in the shipped docs, crew commit lines present, "Red before green" in the PR body.

**What failed:** nothing refused. Not checked: the eight real notes, CI.

**Findings:** f-20261223-d9592533 (in the session's findings worktree, uncommitted)

**Run record:** `/home/user/.mill-stage/water-mill/tgj/agent-runs/bolter-water-mill-tgj-a753e084ef63.jsonl` (line not quoted: it names a model).

crew commits: attempted 0 / accepted 0 / refused 0

## Sluice (2026-12-23)

**Verdict: approve_after_fixes.** The change does what the bead asks. I pushed two commits: `80e3378` (fixes) and `e9cd08c` (one more test case). Final head `e9cd08c`. No off-limits path changed; `_NONE` and `findings_waived` are unchanged.

**Red before green.** Reproduced: the final tests against the base `watermill/` give 46 failed, 80 passed (test_landed, test_crewlog, test_review). My own new cases, on `7ab3cfa` before the fix: 8 failed, 60 passed.

**Bolter's findings.**
- Blocking 1, fixed in `80e3378`: a date read from the title is named in `fields_inferred` as `detail.landed_at`, plus `ended_at` when the bead has no `closed_at`. A Tailrace date is not marked. Test: `test_crewlog_names_a_date_read_from_the_title_as_inferred`.
- `agentlog.py` `landed_at` line: fixed.
- Date validated twice: fixed. `landing_date` validates both sources; the `try` in `parse` is gone. An invalid Tailrace date is now unknown to crewlog too.
- `bead_of` and the title: fixed. It reads the same heading as the marker. On the 94 real notes every crew record, ids included, is identical to the base's.

**Millstone's two limits.**
- A date about something else in the bracket: tightened. `**LANDED** (fixes the 2026-09-01 bug)` was dated 2026-09-01, before `--lag-since`, so the default lag hid the bead. The date must now stand alone: straight after the marker, or a whole comma or semicolon item of the bracket. Otherwise it is unknown, which is always overdue. Cost: `(merged 2026-10-26)` or `LANDED on 2026-10-26` reads as unknown. A lone date about something else (`(old bug, 2026-09-01)`) is still taken.
- `demo-1 not-yet **LANDED**` counts: left. The shape is the same as `My Project-9i7.1 **LANDED**`, so no cheap rule separates them. It adds a visible line to the lag, `demo-2-not-yet` in my fixture, and hides no bead; crewlog does record that note as landed.

**`review --lag`, repeated independently** (scratch factories, `--root`, base `f92d95a` against the final `watermill/` code; default and `--lag-since 2000-01-01`).
- Real notes: 94 read, 89 landed, 80 dated, on both sides. The same 3 are listed: `water-mill-r3j-6` (unknown date), `water-mill-6zn-second-half` (2026-12-08), `water-mill-c3d8` (2026-12-23). None enters or leaves. The whole diff, the same for both flags (path shortened):
  ```
  < - water-mill-r3j-6 [water-mill] landed on an unknown date (no `## Tailrace (date)`): .../r3j-6.md
  > - water-mill-r3j-6 [water-mill] landed on an unknown date (no Tailrace or title date): .../r3j-6.md
  ```
- Eight fixtures: base "no landed bead is waiting on a finding". Final code lists 8, all "landed 2026-10-26": hpt-266.1, hpt-564, hpt-bfo, hpt-lo1.1, hpt-lo1.2, hpt-lo1.3, hpt-lo1.4, hpt-zyt.15. They enter because the title marker now counts.
- Two odd fixtures, default flags: base lists none; `7ab3cfa` lists only `demo-2-not-yet`; the final code also lists `demo-1` (unknown date), the one the stray date had hidden.

**Gate on `e9cd08c`** (the checks of `make verify`, pytest in 4 shards): guard and lint 0; 5 + 46 + 960 + 838 = 1849 passed, the collected count. Plain 344 s; runner-like 367 s, same counts. A first plain run on `80e3378` was stopped unfinished when I added the last test case.

**CI:** `verify` on `e9cd08c` completed, success (10 min 6 s).

**Mutations** (7, in a copy): six failed tests at once. Removing the whole-item rule left the suite green; `e9cd08c` adds the case, and the mutation now fails.

**PR text** corrected: the date rule, `fields_inferred`, the limits, the lag result, the gate figures.

**Findings:** f-20261223-73906328 (in the session's findings pull request)

**Beads filed:** none. **Not fixed, not checked:** the eight real notes were not available. Rows an earlier `agents sweep` stored under a long garbage id would stay beside the clean one.

**For the lander.** `main` has moved by three bead-sync commits only (`e5fd500`).

crew commits: attempted 2 / accepted 2 / refused 0

## Tailrace (2026-12-23)

**LANDED** PR 291, squash `ac29589` from head `e9cd08c`. Outcome: MERGED.

**Who merged.** No launch to have tailrace land it was made: the one for this session's first pull request, 286, had been refused ("Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Undermining Oversight]."). Tailrace ran once for final checks only (head as approved, verify success, main had gained four bead syncs, `.beads/issues.jsonl` only). The master session reported that it merged the pull request with the owner's leave. This run read `merged=true` from GitHub and did only the steps after the merge.

**Order.** After bolter's blocking finding the orchestrator went on to sluice without waiting for the master, as the brief allows for a small in-scope fix.

**Three known limits.** Follow-up bead `water-mill-51k0` (P3, label starter, not auto-mill), filed by the orchestrator at the master's request on branch `claude/tgj-title-limits-beads`:
1. `# Handoff — demo-1 not-yet **LANDED**` counts as landed: it adds a line to the lag and hides nothing.
2. `(merged 2026-10-26)` or `LANDED on 2026-10-26` reads as an unknown date, so the bead is always listed.
3. A lone wrong date, `(old bug, 2026-09-01)`, is still taken and can hide a bead before the cutoff.

**bd close.** `✓ Closed water-mill-tgj — landed.py: count a **LANDED** marker on the handoff title line, and strip it from the bead id: Merged in PR #291`. No warning was printed. Import read 192 issues, export wrote 193.

**Bead line.** The first run of the merge block stopped: `beads_merge: changed ids: water-mill-tgj water-mill-51k0` (the database held 51k0, main did not yet). Nothing was committed. A fetch then showed beads-sync had carried 51k0 to main (`3dcd3f7`); main was merged again and the same block passed with one line changed, this bead's.

**Conflicts.** None. main was merged twice with ordinary merges, taking main's `.beads/issues.jsonl`.

**`review --lag`.** The before and after listings are in the Millstone and Sluice sections above. Run here through the findings worktree, the whole output was (exit 0): `Checkout not found, so not checked: zimmy-life-tracker, zim-dashboard-demo-cell-1b, cheme-solver, hillel-programming, watermill-cell-template, claudiverse`. In this checkout it reads only registered projects' `brain/handoffs/mill/`, so it never reads `HANDOFF-mill/` and says nothing either way about this bead.

**Findings:** f-20261223-f84e1c3e, f-20261223-e28fedb5, f-20261223-d9592533, f-20261223-73906328 (in the session's findings pull request, not merged until the owner merges it).

**auto-mill:** none (`bd list -l auto-mill`: No issues found).

**Not committed.** `bolter-tgj.md` in the stage folder duplicates the Bolter section above.

**By hand.** The orchestrator: its session docs pull request for this branch, and merging main into the branch after that.

crew commits (tailrace): the two merge commits were accepted, 0 refused; the two closing commits include the one carrying this note. Millstone and sluice counts are in their sections.
