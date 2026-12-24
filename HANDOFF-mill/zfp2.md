# Handoff — water-mill-zfp2

## Millstone (2026-12-23)

**Where things stand.** Pull request 308 (https://github.com/ziggyzims1-jpg/water-mill/pull/308), head f296d16, branch claude/mill-fixes-z. `make verify` 2153 passed in 935 s; the runner-like run 2153 passed in 935 s; both on f296d16. Not blocked. Check-runs on GitHub were not looked at. Not merged, bead left in progress.

crew commits: attempted 1 / accepted 1 / refused 0

**What was tried and did not work.** Nothing was abandoned. A foreground wait for the gates outlived the tool's limit and was moved to the background; waiting again in a second call worked.

**Lessons for the graph.** See the two findings below.
**Findings:** f-20261223-953f8308, f-20261223-e21ab88b (in the session's findings pull request)

**Seams.** `watermill validate` with a registry, and `watermill doctor app` with a contract: exit code, the refusal line, files unchanged.

**Look here first.** `_reject_unknown` in watermill/contract.py and the two sorts in `Registry.load` in watermill/registry.py. The `aa, zz` cases pass on the base on purpose: they hold the wording for text keys.

**Open questions for the human.** The brief expected a refusal naming the file. A contract's unknown-key refusal names the block (`contract`, `review`) and never named the file; it was left as it was, because adding the file would change the text for ordinary keys.

**Follow-ups worth a bead.**
- Name the contract file in the unknown-key refusal, if that is wanted.
- A hexadecimal integer key of thousands of digits, written in the `? key` form, still raises ValueError when turned into text (Python's limit). Nobody would type it; not handled.

## Bolter (2026-12-23)

Reviewed pull request 308 at f296d16, report-only. Nothing pushed, edited or committed.

**Sources.** Used: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/`, `CLAUDE.md`, `docs/CONTRACT.md`, `docs/MASTER-RULES.md` ("The rules"). Missing: `CONTRIBUTING.md`.

**Blocking: none.** No off-limits file is in the diff.

**Checked.** The new tests on origin/main: 7 failed (all TypeError), 47 passed, as millstone reported. `tests/test_registry.py` and `tests/test_contract.py` on f296d16: 93 passed on each Python tried (3.11, 3.12, 3.13, 3.14). The whole gate was not rerun.

**Naming the file.** The documents support the bead's reading, "the normal unknown key(s) refusal". `CLAUDE.md`, `CODING_STANDARDS.md` and `docs/CONTRACT.md` require unknown keys to be refused; none says the refusal names the file. The registry's does; a contract's names the block, and `validate`, `doctor` and `projects` print the project name with it. Naming the contract file would be a separate change to every contract unknown-key refusal.

**Advisory** (judgements, none blocks)
- Possible Duplicated Code: `sorted(map(str, set(x) - allowed))` in `watermill/contract.py:60`, `watermill/registry.py:128` and `watermill/registry.py:150`. Fix: one `unknown_keys(got, allowed)` beside `whole_number` in `watermill/contract.py`, used by all three. Small enough to leave.
- Possible unclear message: the key is shown as YAML read it, so `on: x` is refused as `unknown key(s) True`, and `1` beside `"1"` shows as `1, 1`. The bead asked for text, so this conforms. Fix, if wanted: say in `docs/CONTRACT.md` that an unquoted `on`, `yes` or `~` key is shown as YAML reads it.
- The extreme millstone named is real: a 6000-digit hexadecimal key (`? 0xff...`) in the registry still ends in a ValueError traceback, from `str`. Such a key already failed before this change. Nobody would type it; no bead suggested.

**What failed.** Nothing in the change. uv reported one host refused by the network while fetching Python 3.14; it still got it another way.

**Findings:** none -- f-20261223-953f8308 and f-20261223-e21ab88b already hold what this review would have recorded.

**Run record:** /home/user/.mill-stage/water-mill/zfp2/agent-runs/bolter-water-mill-zfp2-a514142505f1.jsonl (staged; sluice commits it)

## Sluice (2026-12-23)

**Verdict: approve.** Pull request 308 at f296d16, as it stands. No fix, nothing pushed. `main` had gained nothing when this was written.

**Scope.** The change is `watermill/contract.py`, `watermill/registry.py` and `tests/test_registry.py`; the rest of the diff is the previous bead's handoff and run records, expected here. Nothing off limits, `knowledge/findings.jsonl` untouched. The bead asks for the normal "unknown key(s)" refusal, and a contract's normal refusal names the block, not the file: that reading is kept.

**Red before green.** Reproduced: the new tests with main's `watermill/` give 7 failed, 86 passed over `tests/test_registry.py` and `tests/test_contract.py`; with the change, 93 passed. The failures are the seven cases with keys that are not text, in both files.

**Bolter.** No blocking finding. Advisories left: the repeated line is three short copies, and a shared helper would add an import for one expression; the message showing `True` for `on` is what the bead asked for.

**Verified.**
- `make verify` on f296d16: 2153 passed, 912 s. Runner-like: 2153 passed, 910 s, no skips. Run at once, each with its own `TMPDIR`. The check-run `verify` on f296d16 is success.
- `str` taken out of each of the three places in turn: 3, 2 and 2 tests fail.
- By hand, `1: a` beside `b: c` in the contract's top level and in all eight blocks: refused, exit 2. In the registry, `validate`, `projects` and `doctor` refuse `1` with `b`, and a mix of `on`, a date, `1.5` and `~`, in one sentence, exit 2. A list as a key is refused by YAML itself, exit 2.

**What failed.** Taking the sort out (keeping `str`) is not caught reliably: over 20 hash seeds the contract tests stayed green in 8 and the registry tests in 7, because two items often come out of a set in order by chance. The code is right and the sort is older than this change, so no push for it. Fix, if wanted: one case per file with six text keys.

**Findings:** f-20261223-c4cb6d7f (in the session's findings worktree, not committed by me)

auto-mill: none (the session's rule). Follow-ups worth a bead: none beyond the optional test case above.

crew commits: attempted 0 / accepted 0 / refused 0.

**For the lander.** Pin the head to f296d16.

## Tailrace (2026-12-23)

**LANDED** Outcome: MERGED. Pull request 308 squash-merged into main as be94a6c543da9b5c73f40efb96d5d6d6520d8627, at the head sluice approved (f296d1650141a9013e4f87ae3b82e7a0888ef72a). Check run `verify` on that head: completed, success (https://github.com/ziggyzims1-jpg/water-mill/actions/runs/51459738651/job/159021746958). main had gained nothing since the head was cut.

**Bead close** (verbatim): `✓ Closed water-mill-zfp2 — Refuse unknown keys that mix numbers and text without a traceback: Merged in PR #308`. No auto-export warning. The import said `Imported 207 issues ... (1 stale skipped; use --allow-stale to restore older rows)`. The merge of the bead file changed this bead's line alone.

No conflict (the bead file was taken from main, as usual). auto-mill: none. Nothing to do by hand beyond the session docs pull request and the findings pull request (only a person merges that one).

**Findings:** f-20261223-953f8308, f-20261223-e21ab88b, f-20261223-c4cb6d7f (in the session's findings worktree; this landing taught nothing further)


crew commits: attempted 3 / accepted 3 / refused 0 (the merge of main, the bead close, this note with the run records).
