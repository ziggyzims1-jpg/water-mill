# Handoff — water-mill-i9s

## Millstone (2026-12-09)

**Where things stand.** Branch `claude/i9s-bead-file-matches-bd-export`. Not blocked. `make verify` normal: 1430 passed, 295 s. Runner-like (`CI=true`, claude/codex/gmake hidden, bd on PATH, empty home): 1430 passed, 317 s, nothing skipped.

**What was tried and did not work.** First `make verify` failed ruff B905 (`zip` without `strict=`) in the new test; fixed in a second commit. Nothing else abandoned.

**Lessons for the graph.** Findings: f-20261209-94b98385 (in the session's findings pull request).

**Seams.** `scripts/make-example.sh` as a process plus the real `bd import` / `bd export` / `bd close` in a copy of the generated project. Test 1 checks the file written without bd equals the one written with bd, and that import then export gives the same bytes. Test 2 checks that closing one bead changes exactly that bead's line.

**Look here first.** The three bead lines in `scripts/make-example.sh` and `_DRIFT` in `tests/test_make_example.py`, whose failure message says what to do on the day the pinned bd changes its export.

**Open questions for the human.** None.

**Follow-ups worth a bead.** The README and STATUS still say nothing about tailrace's close step on a practice run; a first real practice run after this merge would show whether `example-1` now reads closed on main.
