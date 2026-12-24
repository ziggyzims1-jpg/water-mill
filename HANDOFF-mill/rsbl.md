# Handoff — water-mill-rsbl

## Millstone (2026-12-24)

- **Where things stand:** pull request 344 (head branch claude/mill-followups-b, eb4c6c0). Gate in parallel parts OK, 2511 passed. Not blocked. crew commits: attempted 1 / accepted 1 / refused 0.
- **What was tried and did not work:** expecting a further sweep to append nothing at all. It appends 6 recorded lines, on the base too. A copy of a scratch root cannot show a further sweep, because note paths are absolute.
- **Lessons for the graph:** three tracked run files hold two lines under one key, so every sweep re-appends them; handoff rows carry absolute note paths.
- **Findings:** f-20261224-09ec2e8e, f-20261224-e8fab9ad (in the session's findings pull request)
- **Seams:** `agents sweep` then `agentlog.read`; `append_new` then `read`. Red on 8ae661e: `test_a_note_whose_id_changed_between_sweeps_is_read_once` (old key `crew:water-mill-r3j-6` still read) and `test_a_note_taking_an_id_another_note_holds_is_read_under_it`. Cause confirmed: rows fold by key only, and the key is the title's bead id.
- **Look here first:** `watermill/agentlog.py`, `_latest` and `_note`. The evidence commands are in the scratchpad (`rsbl-mine/read.py`, `cmp.py`).
- **Open questions for the human:** none.
- **Limits:** if a checkout moves to another path and a note's id changes too, the old row is still read. Two notes naming one bead id still share a key (water-mill-qrwz). A recorded line holding a note's new key would keep the handoff row from being appended, leaving the old one read; no code writes a recorded line under a `crew:` key.
- **Follow-ups worth a bead:** `agents sweep` re-appends recorded lines when one run file holds two lines under one key (`watermill/recorded.py`, `read_dir`; keep the last line per key).

## Bolter (2026-12-24)

- **Sources:** `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (18 files, 0012 and 0018 bear on this), `CLAUDE.md`. Missing: `CONTRIBUTING.md`.
- **Checked:** the diff at eb4c6c0; `tests/test_crewlog.py`, `tests/test_agentcompare.py`, `tests/test_shipper.py`, `tests/test_agent.py` (107 passed); ruff on the two changed Python files. The full gate was not run.
- **Blocking:** none. The log stays append-only (only `_latest` changed), and the docstring says what identifies a row.
- **Advisory** (judgements; none is a reason to bounce):
  - Possible Duplicated Code, `watermill/agentlog.py`: the diff adds `HANDOFF = "handoff"`, but the writer (`watermill/crewlog.py:132`) and `watermill/agentcompare.py:142` keep the bare string. The new folding depends on writer and reader agreeing. Fix: use `agentlog.HANDOFF` in both, as `recorded.py` uses `agentlog.RECORDED`. [auto-mill candidate]
  - Possible Duplicated Code, `tests/test_crewlog.py`: the last two new tests each define a near-identical local `row()`. Fix: one module-level helper taking `detail`.
  - Comment now incomplete, `watermill/shipper.py:224-229`: it gives folding by key as the reason work never ships twice; a note whose id changed after shipping is sent again under the new key. `docs/OBSERVABILITY.md` says so. Fix: one clause in the comment.
- **What failed:** recall by file and by words returned nothing on this subject in the hits shown.
- **Findings:** none -- no blocking finding, so no repeatable trap to record.
- **Run record:** in the stage folder's `agent-runs/`, for sluice to commit.

## Sluice (2026-12-24)

- **Verdict:** approve_after_fixes. Pull request 344, head d55ac4d. Gate in parallel parts on that tree: GATE OK, 2511 passed. CI `verify` on it: success.
- **Scope:** `watermill/agentlog.py` and its tests and docs, plus three one-line follow-ons from the bolter's points. No fenced or off-limits file, no `knowledge/findings.jsonl`.
- **Red before green:** reproduced on 8ae661e with the final test file: the two named tests fail, 32 pass.
- **Condition 1 (other sources unchanged):** my own log, built by sweeping with the code before pull request 312 and then 8ae661e, sessions included. Read 556 before, 553 after; handoff 131 to 128, transcript 11 = 11, recorded 414 = 414, every other row identical and in the same order. Later sweeps leave the earlier bytes as they were.
- **Condition 2:** the 131 stored rows read as 128; `r3j.6`, `6zn`, `fwm.6` once each, under the corrected id. `test_a_note_whose_id_changed_between_sweeps_is_read_once` holds it.
- **Condition 3:** the docstring's "Folding" says what identifies a row, and matches the code. No stored key or field changed.
- **Random histories:** 4000 (notes changing, sharing and swapping ids, recorded and transcript lines among them). Every note's current id was read, nothing from another source was lost, and a repeated sweep appended only where two notes shared an id (water-mill-qrwz). A stale id was read only in histories with a recorded line under a `crew:` key: the limit millstone names, which no code writes. The base reads stale ids without that.
- **Mutations:** five in `_latest` and `_note` (no source check, first key wins, no fold, detail-less rows folded, old key dropped at once), each caught by a named test.
- **Bolter:** no blocking finding. All three advisory points fixed in d55ac4d: `agentlog.HANDOFF` in `crewlog.py` and `agentcompare.py`, one `_row` helper in the tests, one sentence in `shipper.py`.
- **Follow-up, real, not fixed (ordinary bead):** 421 recorded lines hold 418 keys, so each sweep appends 6 again. Each pair is one agent run recorded twice, the later line with larger counters: fg5 millstone (two lines, 11 seconds apart), 5p7 sluice (two lines: `do_not_merge`, then `approve_after_fixes` after round 2), r3j.4 millstone (one line in each of **two files**, the second named `round2`). So the fix must keep one line per key across the folder, not per file, and choose by `recorded_at`, not by file name. `docs/OBSERVABILITY.md` ("a second sweep appends 0") is untrue until then.
- **What failed:** my first `recall --diff` lacked `--repo` and was refused; run again, no hit bore on this change.
- **Auto-mill beads:** none.
- **Findings:** none -- the fixes were small tidying and no mutation showed a gap.
- **For the lander:** scratch worktree `wt-rev-344-base` holds a changed test file and is left in the scratchpad.
- crew commits: attempted 1 / accepted 1 / refused 0.

## Tailrace (2026-12-24)

**LANDED**

- **Outcome:** MERGED. The master session merged pull request 344 as 907cbe950be0b53a44053650bc3d874268ed122d; this run confirmed it by a read and merged no pull request.
- **Bead:** `✓ Closed water-mill-rsbl — Check agents sweep for rows left under old handoff title ids: Merged in PR #344`. The import before it said `1 stale skipped`; no auto-export warning. The bead close is its own commit on the session branch, for beads-sync.
- **Conflicts:** none; main merged cleanly into the session branch.
- **auto-mill:** none. Sluice's follow-up water-mill-3472 is an ordinary bead and is not to be run.
- **By hand:** the orchestrator opens the session docs pull request and the findings pull request. Scratch worktrees are left in the scratchpad.
- **Findings:** f-20261224-09ec2e8e, f-20261224-e8fab9ad (millstone's, in the session's findings pull request, not yet merged)
- crew commits: attempted 3 / accepted 3 / refused 0 (this run: the merge of main, the bead close, these notes).
- `review --lag` run from the findings worktree does not see this note and does not list the bead; run from the session branch worktree it lists `water-mill-rsbl` as not heard of, which holds until the findings pull request merges.
