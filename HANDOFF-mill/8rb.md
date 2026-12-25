# Handoff — water-mill-8rb

## Millstone (2026-12-24)

**Where things stand.** Branch `claude/mill-batch-c`, commit ad9b6c6, PR #353
(https://github.com/ziggyzims1-jpg/water-mill/pull/353). `make verify` green: 2512 passed.
Targeted files (leak check, canon names, newcomer docs): 139 passed. Not blocked.
The PR also carries dqk's handoff note and run records.

**What was tried and did not work.** Nothing was abandoned. `git worktree remove` of the
red-run worktree was refused because it holds the copied test file; it was not forced and
is left at /tmp/claude-0/s/063418984840/scratchpad/red-8rb.

**Lessons for the graph.** Planted leak-check tests compare rule, path and line only, so
wording needs its own assertion.
**Findings:** f-20261224-6030d685 (in the session's findings pull request)

**Seams.** `leakcheck.check` on a built starter with planted lines (the public face of the
rule; `Plant.said` reads one line's messages).

**Look here first.** `_rule2a_graph` in `watermill/leakcheck.py`: only three strings
changed; the "the shipped graph holds" lead-in moved from the shared f-string into the
others (`holds`), so their text is byte for byte as before. Scanner comparison (17 cases,
30 hits, identical by rule, path, line, text) is in the PR body; script in the scratchpad's
cmp8rb/.

**Open questions for the human.** The "not on the list" message names
`starter/inherited-findings.txt`, which a built starter does not have (`starter/` never
ships). The old message named it too; "remove the line" works without it.

**Follow-ups worth a bead.** None.

crew commits: attempted 1 / accepted 1 / refused 0

## Bolter (2026-12-24)

PR #353, head ad9b6c6, reviewed for standards only (report-only, nothing pushed).

**Sources used:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (0001 to 0018), `CLAUDE.md`,
`docs/MASTER-RULES.md`, the smell baseline. **Missing:** `CONTRIBUTING.md`.

**Blocking:** none.

**Advisory** (judgements; none blocks):

1. Misleading advice in the "not tagged" message, `watermill/leakcheck.py`, `_rule2a_graph`.
   "so add 'inherited' to its tags" does not say where. The build adds the tag itself
   (`watermill/inherited.py`, `shipped_line`), and `inherited.ship` refuses a source finding
   that already carries it ("is already tagged 'inherited'"). Someone who adds the tag in
   the source graph gets a refused build. An untagged line that is also off the list gets
   "remove the line" and "add the tag" together. Possible fix: end the message with "so
   build the starter again, which adds the tag" (and change the test's expected text).
   It bears on the bead's "what to do", so whether to change it is sluice's call.
2. Possible Mysterious Name: `holds = "the shipped graph holds"`, same function. It is a
   constant assigned on every pass of the loop, and the name reads like a yes/no value.
   Fix: name it `lead_in` and set it once above the loop.
3. Possible Duplicated Code: `Plant.said` in `tests/instance/test_leakcheck.py` repeats the
   `leakcheck.check(...)` call of `Plant.new`. Fix: one private method that returns the
   leaks, used by both.

None is marked for auto-mill: 1 is a wording decision inside this bead, 2 and 3 are too
small for a bead of their own.

**Checked:** ruff clean on the two changed files; the 14 tests matching `2a_a` pass; no
file under `starter/` changed. The full gate was not run here (not this role's step).

**What failed:** nothing.

**Findings:** none -- no blocking finding, so no repeatable trap to record.

**Run record:** in `/home/user/.mill-stage/water-mill/8rb/agent-runs/`, the file whose name starts `bolter-`.

crew commits: none (report-only)

## Sluice (2026-12-24)

**Verdict:** approve_after_fixes. PR #353, final head 057e76c (one fix commit on ad9b6c6).
The three messages are one plain sentence each, the planted tests assert the words, and
nothing the scanner catches changed.

**Red before green, reproduced:** the final test file on the base's code (374e21d, second
worktree, import path checked): 7 failed, 114 passed. On the final tree: 121 passed.

**Bolter's findings.** Blocking: none. All three advisories fixed in 057e76c:
1. The "not tagged" message told the reader to add the tag. Checked in
   `watermill/inherited.py`: `shipped_line` adds it, and `ship` refuses a source finding
   that has it (tried: "is already tagged 'inherited'"). It now ends "so build the starter
   again, which adds the tag".
2. The constant is `lead_in`, set once above the loop.
3. `Plant._check` serves both `new` and `said`.

**The other two messages, read as the person who has that line:** right. "Remove the line"
fits a line that is off the list or not a finding; adding an id to the list and building
again is how a finding gets shipped.

**Verified on 057e76c.** `make verify`: 2512 passed, 940 s. A starter built from it, its own
`make verify`: 2145 passed, 252 s with install. Base code against final code on one
built starter, 17 cases: 30 hits, identical by rule, path, line and text; 17 messages differ,
all of the three. No file under `starter/` changed.

**CI:** check run `verify` on 057e76c: success (14 min 39 s).

**Mutations** (second worktree): a changed word in each of the three messages turns its test
red. Changing `lead_in` leaves the tests green: no test asserts the words of the other
rule 2a messages. Not fixed: they are outside this bead, and the comparison shows them
unchanged.

**What failed:** nothing in the gate.

**Auto-mill beads:** none. **Follow-ups:** none.

**For the lander:** main moved (#351, #352) without touching this PR's two files. The PR
body quotes the final wording. Scratch worktrees left, not forced, under the session scratchpad:
red-8rb (millstone's), base-8rb2 and red-8rb2 (each holds a changed file).

**Findings:** f-20261224-dae1e570 (in the session's findings pull request)

crew commits: attempted 1 / accepted 1 / refused 0

## Tailrace (2026-12-24)

**LANDED** — MERGED. PR #353 was squash-merged into main by the master session as `e853d03181944ffdd2cd7f64fe4c6d31155a7727`, from head `057e76c6c1325801161ed2424acf8e7db13b70ee`, the head sluice approved; both confirmed through the API before anything else. Tailrace merged no pull request and opened none; it did only the steps after the merge.

**Step 0b** (main in the head) was set aside by the master's rule for this batch, main having changed only files the pull request does not touch.

**Conflicts** — none. `origin/main` merged cleanly into `claude/mill-batch-c` with a plain `git merge`.

**bd close** — `✓ Closed water-mill-8rb — Leak check: rule 2a's messages on a tampered graph read awkwardly: Merged in PR #353`. The import before it, from main's bead file, said `Imported 227 issues ... (1 stale skipped; use --allow-stale to restore older rows)` and `Updated 2 existing issue(s)` (water-mill-sym open to closed, water-mill-aks notes). No auto-export warning. `scripts/beads_merge.py` reported `changed ids: water-mill-8rb` only, one line in the bead file.

**auto-mill: none.**

**Carried to main by** — the bead close by the beads-sync workflow; this note and the run records wait on `claude/mill-batch-c` for the session docs pull request. The findings are on `claude/mill-batch-c-findings` and are not in the graph until a person merges the findings pull request. Nothing new was learned in landing.

**Findings:** f-20261224-6030d685, f-20261224-dae1e570 (millstone's and sluice's lessons, in the session's findings pull request; none added by tailrace)

**review --lag** — run through the findings worktree's code with `--root` at the checkout holding this note (main's graph): exit 0, and it lists `water-mill-8rb [water-mill] landed 2026-12-24` (with water-mill-dqk and water-mill-sst). That is expected while the findings pull request is unmerged. Run from the findings worktree itself (exit 0), 8rb is not listed; that tree does not hold this note.

crew commits: attempted 3 / accepted 3 / refused 0
