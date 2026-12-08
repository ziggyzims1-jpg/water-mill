# Handoff — water-mill-6zn (second half)

**This work is uncommitted in the worktree `/home/user/wm-6zn` (branch `claude/skills-for-codex-6zn`). No commit, no push, no PR by this session: the orchestrator stages, commits, pushes and opens the PR.** (`git add -N .agents` was run only so `starter build`, which reads `git ls-files`, sees the new files; the orchestrator should `git add -A`.)

## Millstone (2026-12-08)

**Where things stand.** Option (A) built: `sync.canon_files` emits every `.claude/skills/<rest>` as `.agents/skills/<rest>` with the identical rendered bytes (same header source `canon/common/.claude/skills/...`). Water-mill's own 32 `.agents/skills/` files were written by `sync.apply_plan` (not by hand). Starter manifest lists the eleven skills plus the licence one line each (no glob over `.agents/skills/`, so bd's `beads/` stays out). `make verify` result and starter build result are in the final report.

**Chosen / rejected.** (A) chosen: each skill is found under its own name and description at the location Codex documents; drift is caught by the existing `validate`/`drift`; no new mechanism. Rejected (B) symlink: starter build refuses symlinks, Windows/OneDrive checkouts break. Rejected (C) index skill: Codex would see one skill not eleven and it rests on an untried guess about following a pointer. No blocking reason against (A) found.

**Attribution (item 6).** Each SKILL.md still says licence text is at `.claude/skills/MATTPOCOCK-SKILLS-LICENSE`. Accepted for the `.agents/` copy: the same licence file is delivered to `.agents/skills/` too, and the named `.claude/` path is tracked in every target holding the skills; both stated in docs/AI.md and canon/README.md. A Codex reader following the words lands on an identical file. Pinned by `test_the_attribution_pointer_names_a_licence_that_exists_in_both_folders`.

**What was tried and did not work.** Nothing abandoned. Two of my own new tests were wrong first (no manifest written when canon has no settings; ai-doc list includes the crew agent): test bugs, not code bugs.

**Lessons for the graph.**
- `watermill starter build` reads `git ls-files`: new untracked files are not shipped (and not counted) until staged, so test a starter build only after `git add`/`add -N`.
- A test that reads `starter/manifest.txt` belongs in `tests/instance/`; in `tests/` it ships to the starter, which has no `starter/` folder.
- The manifest has no negation, so shipping eleven of twelve folders under `.agents/skills/` takes one line per folder, and a test must pin the list against canon.
- `.claude/watermill-managed.json` (tracked, shipped) now lists both skill folders; any change to canon skills means regenerating it via `make_plan`/`apply_plan` or `watermill sync water-mill`.

Findings: NEEDS_MANUAL

**Seams.** `sync.canon_files` (public; what a target receives, both folders equal), `sync.check`/`make_plan` + `watermill validate` CLI (drift on `.agents/` copy, bd's beads folder untouched, exemption, removal from both), `sync.gitignored` (refusal names `.agents/`), `sync.unmentioned_in_ai_doc` (not double counted), starter manifest (instance test), leak scan path list. Red before green: tests in `tests/test_skills.py` (new ones) and `tests/test_sync.py` fail on origin/main code because `canon_files` emitted no `.agents/` paths (not separately captured: new tests reference `.agents/skills/...` keys that do not exist there).

**Look here first.** `watermill/sync.py` `canon_files`.

**Open questions.** None blocking. Whether Codex lists each skill twice if it reads both folders is unknown (docs say so).

**Follow-ups worth a bead.** (1) Trial in Codex, checklist step 8. (2) If Codex does read both folders, decide which copy to keep. (3) Refreshing the skills to upstream 1.3.2 is a separate question (bead notes).

## Bolter (2026-12-08)

Report-only; its findings as relayed by the orchestrator, one line each, with what sluice did.

1. `CODING_STANDARDS.md:41` named only `.claude/skills/` as must-not-gitignore: fixed (now both folders). `CONTEXT.md` Skill entry says "delivered through canon", names no folder, so still true: left.
2. `tests/instance/test_codex_starter_files.py` weakened "no `.agents`" to "no `.agents/skills/beads`" with nothing asserting on the built starter's `.agents/skills/`: fixed, new `test_a_built_starter_ships_the_eleven_canon_skills_in_agents_identical_to_claude` (folder set == canon's eleven names, licence present, file set and every file's bytes equal to `.claude/skills/`). Mutation-tested: dropping the `wizard` manifest line fails it; a line appended to `.agents/skills/tdd/tests.md` fails it.
3. `docs/CODEX.md` 2.1: the bracketed sentence made "They are generated" read as the skills: fixed, the sentence moved to the end of the paragraph, unbracketed.
4. Untagged Codex claims: fixed in `starter/files/AGENTS.md`, `docs/AI.md` section 4, `canon/README.md`, `docs/STATUS.md`, `watermill/sync.py` module and `canon_files` docstrings; each now says it is Codex's own answer and untried, pointing at `docs/CODEX.md` row T11. AI.md's "cannot let them diverge" overstated (validate reports drift, it does not prevent it): reworded.
5. Handoff's red-before-green overstated: corrected in the Sluice section below.
6. `docs/STATUS.md` "1042 tests": re-measured (see Sluice section) and corrected.
Notes: exemption sentence added to `canon/README.md` (a `.claude/skills/` glob does not cover the `.agents/` copy). `"beads" in rel` tightened to `startswith(".agents/skills/beads/")` in `tests/test_skills.py` and `tests/test_sync.py`. Duplicate paragraph: `canon/README.md` now points at `docs/AI.md` section 4; left otherwise.
No bolter run-record line was relayed; none written (and none may be, by this session's rules).

## Sluice (2026-12-08)

**Verdict: approve after fixes** (fixes left uncommitted in this worktree for the orchestrator). Way (A) does what the bead's second half asks: one master per skill, two rendered destinations, and any drift in the `.agents/` copy is caught by `validate`/`drift`.

**Verified by hand (not via the tests).** In a scratch copy of the worktree: appending to `.agents/skills/tdd/SKILL.md` and deleting `.agents/skills/grilling/SKILL.md` made `bin/watermill validate` exit 1 naming both and `bin/watermill drift` print `water-mill DIFFERS from canon: .agents/skills/grilling/SKILL.md (missing), .agents/skills/tdd/SKILL.md`; with those restored, an edit to `.agents/skills/beads/SKILL.md` left drift at "all match canon". `diff -rq .claude/skills .agents/skills` differs only by `beads`; `.agents/skills/beads/` is byte-unchanged against origin/main. Off-limits paths, `knowledge/`, `.beads/`, the three starter word lists and the canon skill text are unchanged.

**Red before green, corrected.** With the `watermill/sync.py` change reverted (a reverse patch from a file, re-applied after), 8 of the new tests fail: in `tests/test_skills.py` the four `.agents` tests (`both_destinations...`, `agents_skills_hold_exactly...`, `own_agents_copies_are_the_rendered_master...`, `own_agents_copies_are_committed_not_ignored`; the last originally failed only because `git check-ignore` got no paths, so sluice added `assert paths` and it now fails on that assertion), and in `tests/test_sync.py` four (`each_skill_file_is_delivered_to_both_folders`, `an_edited_or_missing_agents_copy_is_drift`, `the_agents_copies_are_recorded...`, `an_exemption_covers_the_agents_copy...`, the last failing in its setup). These pass on the old code and are **regression guards, not red-before-green**: `test_beads_own_skill_folder_is_not_managed...` and `test_the_attribution_pointer...` (test_skills), `test_beads_own_agents_skill_is_never_written...` and `test_the_ai_doc_check_counts_a_skill_once...` (test_sync). The instance tests (`test_agents_skills_manifest.py`, the leak-check and starter link rows, and sluice's built-starter test) are about data, red on origin/main's manifest and files, not on `sync.py`.

**Starters, measured.** origin/main 15e6825: 229 files, its gate 1030 passed (bd present, so no skips). This change: 261 files, its gate 1042 passed in 1m42s. So STATUS.md's 261 and 1042 hold; "1027" was origin/main's older figure (main had grown to 1030). The "22 skip without bd" was not re-measured; no new shipped test uses bd. Plain `bd init` (1.3.4) in a copy of the new starter: AGENTS.md 6,201 and CLAUDE.md 4,740 bytes, and it added only `.agents/skills/beads/` beside the eleven (nothing ignored): `docs/CODEX.md` updated. `bd setup codex` was not re-run against a starter that now has `.agents/skills/`.

**Fixed by sluice** (all uncommitted): the bolter items above; `assert paths` in `test_water_mills_own_agents_copies_are_committed_not_ignored`; `docs/CODEX.md` AGENTS.md size 6,128 -> 6,189 (my AGENTS.md wording change), total 8,163.

**Not fixed / concerns.** Once this lands, `watermill drift` will report every checked-out sibling project as DIFFERS (missing `.agents/skills/*`) until the owner runs `watermill sync <name>`; a sibling whose `.gitignore` drops `.agents/` will be refused by sync (exit 3), which is the intended behaviour. Whether Codex reads either folder: untried (CODEX.md step 8). A git guardrail refusal hit one of my scratch commands (`git checkout -- .` in a scratch copy); the step went ahead without it.

**Lessons for the graph.**
- A test that shells out with a list of paths (`git check-ignore --no-index *paths`) fails on an empty list for the wrong reason; assert the list is non-empty first, or its red-before-green is incidental.
- Bracketed asides inserted between two sentences of an existing paragraph re-bind the next sentence's pronoun; read the paragraph after the insert, not just the insert.
- A size or count quoted in a doc (`docs/CODEX.md` AGENTS.md bytes, STATUS starter counts) must be re-measured after the last edit to the file it measures; `test_the_doc_states_the_measured_sizes` catches only the first.

Findings: NEEDS_MANUAL

## Tailrace (2026-12-08)

**LANDED** PR #180 squash-merged by the master session as b77e974284b0ca4f6a14d03aeadc300d0590bb9e (verified head 0f7be2e, check runs `verify` and `sync` success on that head). Tailrace did not merge: it read the check runs and reported. The master gated that head merged with main (1252 passed) and compared the 32 `.agents/skills/` copies with the `.claude/skills/` ones. Bead closed by bead line on `claude/6zn-close-beads`; follow-up filed, labelled `starter`: water-mill-v4s (the Codex trial of checklist step 8). The sync pull request in each project is the master's.
