# Handoff — water-mill-qv5q

## Millstone (2026-12-23)

**Where things stand.** Branch `claude/mill-fixes-z`, head cdab99a, pull request 306 (https://github.com/ziggyzims1-jpg/water-mill/pull/306). `make verify` and the runner-like `make verify` (`tests/runner_path.py`) both passed, 2139 tests, about 814 s each. Not blocked. `main` moved during the run (pull request 305); it touches none of the four files. The bead is in progress, not closed.

crew commits: attempted 1 / accepted 1 / refused 0.

**What was tried and did not work.** Nothing was abandoned. Catching `ValueError` alone, as the bead says, would have left explicit tags raising `IndexError`, `KeyError` and `AttributeError`; `contract.NOT_YAML_ERRORS` lists all four.

**Lessons for the graph.**
- PyYAML's `safe_load` raises more than `YAMLError` for a scalar that does not fit its type.

**Findings:** f-20261223-26f2c8d1 (in the session's findings pull request)

**Seams.** `watermill validate` (registry refusal, exit 2, nothing written), `watermill doctor <name>` (contract refusal, exit 2), `Project.load_contract` (a real date still loads). Failing check for the bug: the new tests in `tests/test_registry.py` on the base code, 14 failed, 31 passed, first failure `ValueError: month must be in 1..12`. The hypothesis that proved true: the `except yaml.YAMLError` clauses do not see what a scalar constructor raises.

**Look here first.** `NOT_YAML_ERRORS` in `watermill/contract.py` and its two `except` clauses. It wraps only the read and `safe_load`, so it cannot hide an error from the parsing that follows. `validate` still exits 1 and `projects` 0 for a bad contract, as for any refused contract.

**Open questions for the human.** None.

**Follow-ups worth a bead.**
- `cmd_add` in `watermill/cli.py` appends to `projects.yaml` without loading it, so with an unloadable registry it still writes an entry (older than this; `--no-sync` then exits 0).
- `Registry.load` and `Contract.load` still raise on an unreadable file (`OSError`) and on very deep nesting (`RecursionError`).

`water-mill-zfp2` (unknown keys mixing numbers and text) was left alone.

## Bolter (2026-12-23)

Reviewed pull request 306 at cdab99a. Report-only: nothing pushed, no commit.

**Sources.** Used: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/` (list only; none bears on the four files), `CLAUDE.md`, `docs/CONTRACT.md`, `docs/MASTER-RULES.md`. Missing: `CONTRIBUTING.md`. No off-limits file is in the diff.

**Blocking**

1. `tests/test_registry.py:242-243` (`UNREADABLE`) pins the wording of CPython's own date errors, and that wording changed in Python 3.14. On 3.14.6 the file gives 4 failed, 41 passed: both dates, in the registry test and the contract test. 3.14 says `month must be in 1..12, not 13` and `day 30 must be in range 1..29 for month 2 in year 2024`. Rules: `CODING_STANDARDS.md`, "Tests sit at seams, state their expected values from an independent source"; and the starter's `docs/START-HERE.md`, "Python 3.11 or newer" (`scripts/init.sh` accepts it too, and `tests/*.py` ships). CI runs 3.11 only, so it stays green while a newcomer's first `make verify` goes red. The product code is right on 3.14. Fix: take the reason out of the expected values, and keep the assertions on the file, `cannot be read as YAML: `, a non-empty reason and one line.

**Advisory** (judgements)

- Possible Duplicated Code: `watermill/contract.py:650-655` and `watermill/registry.py:119-124` are the same read, `safe_load` and two `except` clauses, differing in the error class. Fix: one `read_yaml(path, error)` in `contract.py`, called by both, with `NOT_YAML_ERRORS` private to it. Not marked for auto-mill: it changes the loader the fence is read through.
- Opaque reason: `!!bool maybe` is refused as `cannot be read as YAML: 'maybe'` and `!!timestamp soon` as `'NoneType' object has no attribute 'groupdict'` (`watermill/contract.py:655`, `watermill/registry.py:124`). Fix, if wanted: add the exception's class name to the sentence. The file is named, which is all the bead asks.

**Checked and sound.** 25 odd scalars and tags through `yaml.safe_load`: each loaded, raised `YAMLError` or raised one of the four in `NOT_YAML_ERRORS`; none escaped. Focused tests on 3.13: 45 passed; ruff clean.

**What failed.** `uv`'s first download host was refused by the network; it fell back by itself and the 3.14 run is real. On 3.14, 13 seconds of other test files (contract, cli, knowledge, recall, exit codes, sync) passed, so in that subset only these four fail. The whole suite was not run on 3.14.

**Findings:** f-20261223-9c3740bb (in the session's findings worktree, not committed by me)

crew commits: attempted 0 / accepted 0 / refused 0.

**Run record.** `/home/user/.mill-stage/water-mill/qv5q/agent-runs/bolter-water-mill-qv5q-a35d6100e93c.jsonl`, for sluice to stage with its own.

## Sluice (2026-12-23)

**Verdict: approve_after_fixes.** Pull request 306, head da9f1b1 (one push: a merge of `main` at dc7f9e0 as 243fae6, no conflict, `.beads/issues.jsonl` identical to main's, then the fix da9f1b1).

**Scope.** Four files, all the bead's: `docs/CONTRACT.md`, `tests/test_registry.py`, `watermill/contract.py`, `watermill/registry.py`. Nothing off limits, no fence crossed, `knowledge/findings.jsonl` untouched. The bead asks for `ValueError`; the other three exceptions are the same fault and each is tested.

**Red before green.** Reproduced: the final tests on main's loaders give 14 failed, 31 passed.

**Bolter's blocking finding.** Fixed in da9f1b1. Reproduced first on Python 3.14.6 (4 failed, 41 passed). `UNREADABLE` now holds values only; the tests assert the file, the prefix, a reason that is not empty, one line and exit 2. 45 passed on 3.11.18, 3.13.18 and 3.14.6.

**Bolter's advisories, not done.** The shared `read_yaml` would touch the loader the fence is read through for six lines of repetition. The opaque reason needs an explicit tag nobody types by accident, and the file is named. No auto-mill bead, as the session's rule says.

**Verified.**
- `make verify` on da9f1b1: 2144 passed in 809 s. Runner-like: 2144 passed in 807 s. No skips in the latter (`CI=true`). Both ran at once, each with its own `TMPDIR`.
- Eight mutations, all caught: each of the four exceptions dropped (8, 2, 2, 2 failures), the file name dropped from either sentence (7 each), the reason dropped from either sentence (7 each).
- By hand, an impossible date under another key of `projects.yaml` (`added:`): `validate`, `projects` and `doctor` each print one sentence and exit 2.

**What failed / not verified.** `recall --diff` without `--repo` is refused; the second try answered. The whole suite was not run on 3.14, only this file. CI on da9f1b1 had not finished when this was written.

**Not fixed, wants a bead** (not filed here; title and description given to the orchestrator): `cmd_add` in `watermill/cli.py` writes into a registry it cannot load. Reproduced with `added: 2024-13-01` in `projects.yaml` and `add p p --no-sync`: exit 0, "registered", entry appended. Older than this change.

**Findings:** none -- the one lesson behind the fix is bolter's f-20261223-9c3740bb; every mutation was caught.

crew commits: attempted 2 / accepted 2 / refused 0.

**For the lander.** Pin the head to da9f1b1 and wait for its checks.

## Tailrace (2026-12-23)

**LANDED** Outcome MERGED. Pull request 306, verified head da9f1b1, squash commit a54b10d on `main`. No conflict in the pull request.

**Checks on da9f1b1.** `verify` success (22:32:51 to 22:46:19 UTC), `sync` success.

**What failed.** `verify` ran about 13.5 minutes, past the ten-minute polling limit in my step 1. It was still in progress and not red at the limit; I kept polling and merged only after it passed. Filed as a finding.

**Bead close.** `✓ Closed water-mill-qv5q — Refuse an impossible date in projects.yaml or a contract in one sentence: Merged in PR #306`. The import before it said `1 stale skipped; use --allow-stale to restore older rows`. No auto-export warning. Both blocks of "Closing the bead" passed; the close is its own commit on `claude/mill-fixes-z`, for beads-sync.

**Follow-ups.** auto-mill: none for this bead. The ordinary follow-up water-mill-c8jj is filed.

**By hand.** The session docs pull request and the findings pull request are the orchestrator's; `claude/mill-fixes-z` needs `main` merged into it after the docs pull request.

**Findings:** f-20261223-5cc41293 (mine), f-20261223-26f2c8d1, f-20261223-9c3740bb (all in the session's findings worktree, not committed by me)

`review --lag` did not list this bead; it only named checkouts it could not find.

crew commits: attempted 3 / accepted 3 / refused 0 (this section counts the merge of `main` and the two commits that carry it and the bead close).
