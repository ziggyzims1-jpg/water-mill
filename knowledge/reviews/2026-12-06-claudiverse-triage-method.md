<!-- Reusable method of bead water-mill-fg5 (the claudiverse triage), with Amendment 1 at the end. Paths below name the scratch work directory of that run (fg5/), which is not kept; draw.py and check_schema.py are described in sections 5 and 8. Report: 2026-12-06-claudiverse-triage.md -->

# METHOD: sorting the claudiverse findings (water-mill-fg5, phase A)

Written 2026-12-06, before any finding is classed in bulk. Read it whole, then class each
finding against the real code. Where this file settles something the bead left open it says
**(the crew's choice)**; those choices are listed at the end so the owner can overrule them.

Nothing here builds a check, changes claudiverse, or touches `knowledge/findings.jsonl`.

## 0. Fixed facts

| | |
|---|---|
| Findings file read | `knowledge/findings.jsonl` of water-mill at commit `5d958c3f3fb4586339d7f665714c9603559b13e3` |
| Subject | `/home/user/claudiverse` at `476c87d`, read-only. `make verify` green: 827 tests, 81 s, 38 fingerprint runs |
| Scope | 166 findings in `scope.jsonl`: 140 `own` (cell is claudiverse), 26 `also-in` (`refs.cells` names claudiverse; 25 factory-level, 1 of `watermill-cell-template`). 2 of the 140 are already superseded in the graph. 3 findings that only mention the word "claudiverse" in their text, with no cell and no `also-in`, are out of scope |
| Blind sample | `draw.py blind`, `random.Random(20261206)`, 30 ids from the 166 in file order, written to `blind-30.jsonl` |
| Mutation sample | `draw.py mutation`, `random.Random(20261207)`, rule in section 8 |

The repository was **scrapped and restarted on 2026-11-09** (`docs/adr/0001`). Findings observed
before that date (about the first 45 in file order) describe a universe with chemistry, heat, Claude
inhabitants and a Flask/React viewer that no longer exists. Read section 3 (class S) with that in mind.

## 1. What the gate of claudiverse checks (the list of kinds a finding can be enforced by)

`make verify` = `guard lint test fingerprints`; CI (`.github/workflows/verify.yml`) runs exactly that, with
`fetch-depth: 0` so the fingerprint step has a base. Nothing else in claudiverse is a merge gate.

1. **guard**: the venv exists. Catches nothing about the code.
2. **ruff**, `ruff.toml`: `E4 E7 E9 F B C4 UP TID253`, zero findings repo-wide. `TID253` bans module-level `pygame` import. No type checker (`make typecheck` fails on purpose).
3. **pytest `tests/`**, no `conftest.py`, no `pytest.ini`. Sub-kinds, because a finding is enforced by one of them:
   - 3a **invariants** `tests/invariants/` (fenced physical laws: containment, determinism, energy, finite, momentum);
   - 3b **behaviour tests with hand-worked expected values** (`test_walls`, `test_collisions`, `test_species`, `test_terrain*`, `test_reactions`, ...);
   - 3c **plain-reference equivalence** `tests/test_fast_paths.py`: each fast path against a plain version in the same tree, compared with `==`;
   - 3d **page-source pins** on `view.html`: string asserts over its text (`tests/test_view.py`, `test_view_reactions.py`, `test_erase.py`);
   - 3e **the Node simulation** of the page's pour loop, `tests/test_view.py::_simulate` (asserts `node` exists, never skips);
   - 3f **HTTP tests** of `view.py`'s server (served fixtures, status codes, bodies);
   - 3g **CLI tests** `test_cli.py`, `test_bench.py`;
   - 3h **tests of the gate script itself** `tests/test_fingerprints.py` (includes a mutation applied to a tree copy);
   - 3i a few **wall-clock bounds** (e.g. `test_world_step_with_2000_particles_is_well_under_a_second`, `< 0.5 s`).
4. **fingerprints** `tests/fingerprints.py --compare [BASE]`: builds 38 named runs from the base's tree and from the working tree, on one machine, compares sha256 of `pos vel mass radius kind rng counters (+ reaction read-outs)` per run; an undeclared move fails, a declared move that did not happen fails, a run the base cannot build must be declared in `tests/fingerprint_moves.txt`; no base is a failure. Run a single mutation through it with `python tests/fingerprints.py --compare HEAD` on a mutated copy.

Things that exist in or around the repository but are **not** a claudiverse gate (a finding "enforced" only by one of these is not E for claudiverse, see 3.E):
`watermill.yaml` `fence.paths` (checked by water-mill against a diff, not by CI); `.claude/hooks/block-dangerous-git.py` (a PreToolUse hook on an agent's Bash call; synced from water-mill canon); `.github/workflows/beads-sync.yml` (moves `issues.jsonl`, never fails on content); `CODING_STANDARDS.md` and `CLAUDE.md` (read by people and by bolter; no program reads them); the crew agents in `.claude/agents/` (text).

Checks that live in **water-mill** and run on claudiverse's behalf (`watermill validate`, `doctor`, preflight, `review --check`) may carry an E when the lesson is about registering or running the cell; write `check_repo: "water-mill"`.

## 2. Reading a finding

Use these fields of the record in `scope.jsonl`: `text` (the headline), `detail` (evidence only), `kind`, `observed_at`, `refs.paths`, `refs.tasks`, `tags`, `root_cause` (the merged value, annotations applied), `destination` (merged), `scope`, `superseded`.

- **The headline claim is the first independent clause of `text`.** Class that. `detail` supports it and never changes the class. If `text` makes a second, different claim, put its class in `also`. *(the crew's choice)*
- **`destination: gate` is a claim, not evidence.** 24 findings carry it. Class E only after you found the check yourself. If you did not, the finding is a C and says so ("destination says gate; no check found").
- A path in `refs.paths` that does not exist at `476c87d` is a lead, not a verdict. Check the symbol or behaviour, not only the path.
- `also-in` findings are judged **against claudiverse only** *(the crew's choice)*: would claudiverse's gate, its repo files or the mill's handling of claudiverse change with this? A lesson about the factory (crew, tailrace, the proxy, canon text) is N unless a check *in claudiverse or run for it* could hold it.

## 3. The six classes as decision rules

### 3.0 The order of the tests (apply in this order, stop at the first yes)

1. **D** (duplicate)
2. **S** (stale)
3. **E** (enforced now)
4. **C** (checkable, not enforced)
5. **P** (a fact about behaviour)
6. **N** (not checkable in CI)

D and S go first because a duplicate or stale finding must not be spent on a check, and E goes before C because "already enforced" is the cheapest outcome and must not be re-proposed as new work. P and N come last: a finding is a fact (P) or process (N) only after you ruled out that a check holds it.

### 3.D Duplicate
A finding is D when **another finding in the 166 says the same lesson and a reader who had only the other one would lose nothing they could act on.** Name the survivor in `duplicate_of`: the one that states the lesson most completely (it carries the reason or the fix); on a tie the earlier. A later measurement of a lesson already stated is D only if it adds no number or condition someone would act on. Findings superseded in the graph are **not** D (see S). The survivor is classed on its own. A near-duplicate that adds a distinct action is not D; class it and say so in `evidence` *(the crew's choice)*.

### 3.S Stale
A finding is S when **its headline claim is no longer true of claudiverse at `476c87d`, or the code it is about is gone, or a gap it reports has since been closed.** Evidence is mandatory and must be one of:
1. **Gone**: the named file, symbol, test or config value does not exist now (`ls`, `grep -rn`; give the command's result) **and** the finding's truth depended on it. A lesson about how the crew, the cloud, git or the owner behave is not made stale by the code being rewritten: it is N or D, not S.
2. **Contradicted**: the current code or test says the opposite (quote file:line).
3. **Closed**: the gap the finding reports is now closed by a named later change (quote the test or gate step that closes it).
4. **Already superseded in the graph** (`superseded: true`): class S, `already_superseded: true`, `proposed_superseding_sentence: null`.

Pre-restart findings need **both** the absence at HEAD **and** `docs/adr/0001-restart-as-a-physics-engine.md` (the git history here is only 50 commits deep, to 2026-11-13, so the removal itself cannot be shown from `git log`; do not deepen the clone). "I could not find it" with no command output is not S: report C, N or confidence low instead.
`proposed_superseding_sentence` is one sentence, in the style of a finding, **never written into the graph**; it is for the owner. When the lesson partly survives, the sentence keeps the surviving part.

### 3.E Enforced already
A finding is E when **its headline claim is a rule or lesson whose violation is a defect (a regression, a wrong result, a broken gate), and a check that already exists and runs in the gate (section 1, kinds 2 to 4) fails when it is violated.**

*Names the assertion* means all of: (a) the check as `path::test_function` (or the gate step: `ruff TID253`, `make fingerprints`, `guard`), (b) the assertion line quoted, with the file and line number, and (c) enough that a one-sentence **mutation** can be aimed at it: the smallest edit to a named claudiverse file that breaks the rule. If you cannot write the mutation, you have not found the assertion, and the finding is C or P. "A test covers this area" and "the invariants cover it" are never enough. For text pins, the assertion is the substring or `not in` check. For `make fingerprints`, name the run (`RUNS` key) that would move.

E, not P: apply the **defect test**: *if someone broke this on purpose or by accident, would the maintainers call it a bug or regression?* Yes: it is a rule (E if pinned, C if not). No, it would be a legitimate design change: it is a fact (P). *(the crew's choice)* E is about **requirements**; P is about **descriptions**. A fact that happens to have a test is P with `pinned_by`.

E, not C: the check must exist now. A check that would exist after a pending bead is C.
A test that only exercises "the area" but would stay green under the mutation is **not** E. Phase C measures how many of the E's survive their mutation; write the mutation honestly, do not pick one the test obviously catches because it is easy.
A check that never runs in the gate (skipped, optional, hook-only, a fence path) does not make E *(the crew's choice)*.

### 3.C Checkable, not enforced
A finding is C when **its headline is a rule whose violation is a defect, no existing check fails when it is violated, and a program could be written that would catch the *next* violation.** A check that only re-pins the one instance that was already fixed is not C (that is a P pin). A lesson about how to write tests or how to work ("measure first", "state targets as a ratio") is C only if a concrete, mechanical test can see a violation in the repository; otherwise N.

`proposed_check` fields:
- `what`: one sentence, the check and what it asserts.
- `where`: the file it would live in (`tests/test_x.py` new or existing, `ruff.toml`, `tests/fingerprints.py` RUNS, `watermill validate`). It must not be a fenced file unless you say so (fenced in claudiverse: `Makefile ruff.toml requirements.txt .github/workflows/ scripts/beads_merge.py .beads/ CLAUDE.md .claude/ tests/invariants/` and `watermill.yaml`).
- `kind`: `test | ruff | fingerprint | validate | text-pin | other`.
- `lines`: rough size of the check in lines of code.
- `runtime_s`: rough seconds added to `make verify`; `runtime_basis`: `measured` if you ran an equivalent, else `estimated`. A text pin or AST scan is `0.01` to `0.1`; a check that builds worlds or starts a server is `1` to `10`; anything needing Node or a browser, say so. The whole gate is 81 s now and the suite must stay under 120 s, so the headroom for all proposals together is about 39 s.
- `one_line_pin`: true only if the check is a single assert (or a single added list entry) that needs no helper.
- `risk` and `risk_reason`, by the rubric below.

**Cry-wolf risk rubric** (`risk`): *how likely is the check to fail when the lesson has not been broken?*
- **low**: the check is exact and static (a substring, an AST fact, a set equality, an exit code), has no threshold, no timing, no environment and no randomness, and its only failures are the break it names or a change the author must then declare on purpose.
- **medium**: the check is exact but tied to wording or structure that people legitimately change (a page-source pin, a docstring or doc phrase, a mapping from names to prose), or has one tolerance fixed by measurement, or its premise has a known exception.
- **high**: the lesson is true "usually", or the check depends on wall-clock time, the machine, the container, network, a tool being installed, a seed that can drift, or a judgement about intent. A statistical or timing check is high *(the crew's choice)*.
Say in `risk_reason` which one thing decided it.

### 3.P A fact about how the code behaves
A finding is P when **its headline claim describes how the code, a library or a measured quantity behaves, and changing that behaviour on purpose would be legitimate (the defect test says no).** Measurements are P by default, plus a date and a machine; they are never E.
- `pinned_by`: the test (`path::test`) that fails if the fact changes, or `null`. A comment, an ADR or a docstring is not a pin (name it in `evidence`).
- `worth_pinning` (bool) and `worth_pinning_reason`: when `pinned_by` is set, `worth_pinning` is `true` and the reason says "already pinned". When it is `null`, say whether a new test is worth it. Not worth it by default: timing and throughput numbers (machine-dependent, high cry-wolf), distributions that need a seed and a tolerance, a fact whose change is the point of a later bead, a fact already in an ADR that a person must edit to change it. Worth it: an exact, cheap, deterministic fact whose silent change would make a wrong result look right.
A measurement of **timing or throughput in a cloud container** is P with `worth_pinning: false` (the findings themselves say these swing by half); a measurement of **the environment** (container variance, proxy, tool behaviour) is N.

### 3.N Not checkable in CI
A finding is N when **no program inside the repository's gate (or the mill's registry checks) could see a violation**: process, tooling, environment, judgement, an owner preference, a crew or orchestrator behaviour. `home`, exactly one of:
- `crew-agents`: the text of a crew agent (millstone, bolter, sluice, tailrace) or the orchestrator's prompt: how an agent should behave, what a brief must contain;
- `runbook`: a procedure for a person or an orchestrator (cloud sessions, proxy, install, git recovery);
- `hook`: something a PreToolUse or SessionStart hook could enforce on a tool call;
- `bead-template`: what a bead must say when it is written (baseline, stop clause, owner choices, the four places to update);
- `graph`: the finding is worth keeping exactly as it is, as something queried sometimes;
- `other:<name>`: name it (e.g. `other:CODING_STANDARDS.md`, `other:README`, `other:water-mill-code`, `other:owner-decision`).
If two homes fit, pick where the next agent would meet the problem *first*, and write the other in `evidence`. A lesson about writing a better test ("a small-world proxy is far less sensitive than the full world") goes to `crew-agents` (millstone/sluice) or `other:CODING_STANDARDS.md`, not C, unless a mechanical test can find the weak test.

## 4. Ties (a finding that is two things) *(the crew's choice)*
Pick the class that **decides what to do with the finding**, in the order of 3.0, using the **headline claim**; put the second class in `also`. Examples: a rule that is also a fact and is enforced is E (`also: P`); a lesson that is a duplicate of a stale one is D; a rule enforced by an existing test and also worth a stronger one is E (`also: C`), and the stronger check is described in `evidence`.

## 5. The output line

One JSON object per finding, one line, UTF-8, keys as below. Unknown keys are refused by `check_schema.py` (same standard as the contract parser). Optional keys are omitted, never `null`, unless this table says `null` is valid.

Common:

| key | type | rule |
|---|---|---|
| `id` | string | the finding id, exactly |
| `scope` | `"own"` \| `"also-in"` | copied from the record |
| `class` | one of `E C P N S D` | |
| `also` | one letter, optional | the second class if the finding is two things |
| `evidence` | string | one or two sentences, naming the files, tests, commands and line numbers you looked at |
| `confidence` | `high` \| `medium` \| `low` | `low` whenever you would not bet the class survives a second reader |
| `hard` | bool | true if the finding cost more than about five minutes or you went back and forth between two classes |
| `hard_reason` | string | required when `hard`; start with one tag: `two-claims`, `instance-or-rule`, `claim-vs-code`, `history-missing`, `needs-experiment`, `no-path`, `vague`, `other`, then say what |
| `from_failure` | bool | true if `kind == "failure"` or the merged `root_cause == "gate-hole"`. Fields read: `kind` and `root_cause` of the record (there is no `cause` key on a finding; `raw_root_cause` is the value before annotations, ignore it). Do not judge from the prose |

By class:

| class | keys |
|---|---|
| E | `check` (string: `path::test`, several joined by ` ; `, or a gate step), `check_repo` (`"claudiverse"` default, or `"water-mill"`), `assertion` (the quoted assert with `file:line`), `mutation` (one sentence, the smallest edit to claudiverse that should make `check` fail) |
| C | `proposed_check`: `{what, where, kind, lines, runtime_s, runtime_basis, one_line_pin, risk, risk_reason}` |
| P | `pinned_by` (string or `null`), `worth_pinning` (bool), `worth_pinning_reason` (string) |
| N | `home` (see 3.N) |
| S | `stale_evidence` (string, a command and its result, or file:line), `proposed_superseding_sentence` (string, or `null` when `already_superseded`), `already_superseded` (bool) |
| D | `duplicate_of` (a finding id in the 166) |

`check_schema.py OUT.jsonl SLICE.jsonl` validates a slice output against its slice (every id once, no extra ids, enums, required keys). Run it before writing the `.time` file.

## 6. Worked examples (two of each class, from real findings, checked against the code at `476c87d`)

None of these ids is in `blind-30.jsonl`. Findings are quoted by short id, the first segment after `f-`.

### D, two real ones
1. **f-20261027-d740f2 -> f-20261027-505f87.** d740f2: "the first `make verify` after `make install` can fail in `guard` with only bashrc 'PS1: unbound variable' output; a rerun passed, not reproduced." 505f87 is the same failure, reproduced and explained (`/etc/bash.bashrc` read when stdin is a socket and `SHLVL` unset; `--norc` fixes it) and is the survivor. Checked: `Makefile` line 9 has `.SHELLFLAGS := --norc -eu -o pipefail -c`. Nothing is lost by dropping d740f2.
   ```json
   {"id":"f-20261027-d740f2","scope":"own","class":"D","evidence":"Same symptom as f-20261027-505f87 (PS1 unbound from /etc/bash.bashrc in guard), which reproduced it and names the fix; d740f2 adds no condition a reader could act on.","confidence":"high","hard":false,"from_failure":false,"duplicate_of":"f-20261027-505f87"}
   ```
2. **f-20261029-48082650 -> f-20261028-da250e.** da250e: "Cloud container timings vary 1.5-1.9x between sessions and runs, so a test-time target in seconds is only checkable as base vs branch measured back to back; state targets as a ratio." 48082650 (a measurement): "the same suite ran 65-67 s and 36.5 s in different containers on the same commit; a wall-time target needs the machine named." It is an instance of da250e and adds no action. The same cluster has four more near-members (f-20261110-e727f846, f-20261113-e1fd52e7, f-20261201-abfc86db, f-20261113-1fbac8a4's last sentence); judge each on whether it adds a new condition, as in 3.D.
   ```json
   {"id":"f-20261029-48082650","scope":"own","class":"D","evidence":"An instance (65-67 s against 36.5 s) of f-20261028-da250e, whose rule 'state targets as a ratio to the base' already covers it; the added number changes no action.","confidence":"medium","hard":true,"hard_reason":"instance-or-rule: a measurement that restates a lesson; a reader could keep it as the evidence for da250e.","from_failure":false,"duplicate_of":"f-20261028-da250e"}
   ```

### S, two real ones
1. **f-20261028-6ba213** (Phase 1 tuning "EA=24, DH=10, K0=5000 ... front crossing in 509-605 steps"; paths `claudiverse/config.py`, `tests/test_fronts.py`). Gone: `tests/test_fronts.py` does not exist, `ls claudiverse/` lists only `collisions config forces geometry reactions settling terrain walls world`, and `grep -rn "K0\|EA\b\|COOLING\|HOTSPOT" claudiverse view.py` returns nothing; the universe it tuned was scrapped on 2026-11-09 (`docs/adr/0001`).
   ```json
   {"id":"f-20261028-6ba213","scope":"own","class":"S","evidence":"The chemistry-front tuning it records belongs to the pre-restart universe.","confidence":"high","hard":false,"from_failure":false,"already_superseded":false,"stale_evidence":"`ls tests/test_fronts.py` -> no such file; `grep -rn 'K0\\|EA\\b\\|COOLING\\|HOTSPOT' claudiverse view.py` -> no output; docs/adr/0001-restart-as-a-physics-engine.md (2026-11-09) scrapped the chemistry and heat universe.","proposed_superseding_sentence":"The pre-restart chemistry tuning (Ea 24, dH 10, K0 5000) no longer applies: that universe was scrapped on 2026-11-09 and nothing in claudiverse reads those constants."}
   ```
2. **f-20261113-7545a563** ("a fast path that must be bit-identical needs a plain reference in the tests ... but such a test compares two paths in the same tree: making `gravity_row` float32 failed one test of 770, so a changed constant passes unless fingerprints from an earlier tree are held"). Closed: `make fingerprints` now builds 38 runs from the base's tree and the changed tree (`tests/fingerprints.py`), and `tests/test_fingerprints.py::test_a_tree_whose_gravity_is_one_float_off_is_caught_where_gravity_acts` (line 150) applies exactly that float32 `gravity_row` mutation to a tree copy and asserts the fingerprint step reports the run `box/seed0/steps100`. The first half of the finding (a plain reference per fast path in `tests/test_fast_paths.py`) still holds.
   ```json
   {"id":"f-20261113-7545a563","scope":"own","class":"S","evidence":"The gap it reports (a changed constant slips past a same-tree reference) was closed by the fingerprints gate step, which tests/test_fingerprints.py proves with this very float32 mutation.","confidence":"high","hard":true,"hard_reason":"two-claims: the first half (a plain reference per fast path) is still true; only the 'passes unless fingerprints are held' half is stale.","from_failure":false,"also":"E","already_superseded":false,"stale_evidence":"tests/test_fingerprints.py:150 test_a_tree_whose_gravity_is_one_float_off_is_caught_where_gravity_acts asserts judge() reports the FALLING run; Makefile `fingerprints` target runs it in `make verify`.","proposed_superseding_sentence":"A fast path needs a plain reference in tests/test_fast_paths.py (compared with ==), and a changed constant that reference cannot see is caught by the fingerprints step, which compares the changed tree with its base on one machine (docs/adr/0010)."}
   ```

### E, two real ones
1. **f-20261117-7b3122fb** (`judge()` must not treat a run the base cannot build as passing). Check `tests/test_fingerprints.py::test_a_run_the_base_cannot_build_is_a_problem_unless_the_change_declares_it`, assertion at lines 254-256 (the `assert` begins on 254): `assert notes == [] and problems == [f"run: the base cannot build it (AttributeError: no API_V2), so it is not compared; declare it in {fingerprints.MOVES} if it is new"]`.
   ```json
   {"id":"f-20261117-7b3122fb","scope":"own","class":"E","evidence":"judge() in tests/fingerprints.py (the `elif \"error\" in was:` branch) turns an undeclared unbuildable base run into a problem; the test above pins the exact problem line.","confidence":"high","hard":false,"from_failure":false,"check":"tests/test_fingerprints.py::test_a_run_the_base_cannot_build_is_a_problem_unless_the_change_declares_it","check_repo":"claudiverse","assertion":"tests/test_fingerprints.py:254-256 `assert notes == [] and problems == [f\"run: the base cannot build it (AttributeError: no API_V2), so it is not compared; declare it in {fingerprints.MOVES} if it is new\"]`","mutation":"In tests/fingerprints.py judge(), in the branch `elif \"error\" in was:`, change the undeclared case from `problems.append(...)` to `notes.append(...)` so an unbuildable base run passes."}
   ```
2. **f-20261110-230cd7e6** (buoyancy "must check that gravity is among the world's forces ... a test with a made-up wind force pins this"). Check `tests/test_species.py::test_buoyancy_cancels_gravity_and_nothing_else`, assertion at line 237: `assert blown.vel[i] == pytest.approx([0.2, 0.0, 0.0])` on a world whose forces are `(wind,)` only. Code under test: `claudiverse/world.py:478` `if gravity in self.forces and np.any(buoyancy):`.
   ```json
   {"id":"f-20261110-230cd7e6","scope":"own","class":"E","evidence":"The wind-only world in tests/test_species.py::test_buoyancy_cancels_gravity_and_nothing_else would gain a +10 m/s^2 push on a floater if the guard went; world.py:478 is that guard.","confidence":"high","hard":false,"from_failure":false,"check":"tests/test_species.py::test_buoyancy_cancels_gravity_and_nothing_else","check_repo":"claudiverse","assertion":"tests/test_species.py:237 `assert blown.vel[i] == pytest.approx([0.2, 0.0, 0.0])`","mutation":"In claudiverse/world.py line 478 change `if gravity in self.forces and np.any(buoyancy):` to `if np.any(buoyancy):`."}
   ```
   (A third, worth knowing: f-20261110-2d880ef5, the pour must outlive no press, is E by `tests/test_view.py::test_pouring_cannot_outlive_the_press` line 371 `assert "setPointerCapture" not in page`. It is in the blind sample, so it is named here only as a shape, not classed in an output.)

### C, three real ones
1. **f-20261027-505f87** (the `--norc` fix). The finding says `destination: gate`, but no check in the repository sees `--norc` go: `grep -rn "SHELLFLAGS\|norc" tests/` returns nothing, the old `tests/test_makefile_shell.py` it names does not exist, and CI's runner never reads the bashrc, so `make verify` stays green without it. Smallest check: a text pin on the Makefile.
   ```json
   {"id":"f-20261027-505f87","scope":"also-in","class":"C","evidence":"destination says gate, but `grep -rn 'SHELLFLAGS\\|norc' tests/` is empty and tests/test_makefile_shell.py (named in refs) does not exist; Makefile line 9 holds the flag and nothing fails if it goes.","confidence":"high","hard":false,"from_failure":true,"proposed_check":{"what":"Read Makefile and assert `.SHELLFLAGS` is set with `--norc` before `-eu`.","where":"tests/test_makefile.py (new, not fenced; the pin is outside the fenced Makefile it watches)","kind":"text-pin","lines":6,"runtime_s":0.01,"runtime_basis":"estimated","one_line_pin":true,"risk":"low","risk_reason":"An exact string the Makefile header already explains; it fails only if someone removes the flag, which is the break."}}
   ```
2. **f-20261109-8d87e71b** ("a stage added to `World.step` has to be named in four places: the step docstring, the module docstring, the CONTEXT.md Step entry and PLAN.md section 1"). No check exists; and the rule is **violated today**: `claudiverse/world.py:219` `step` docstring says "forces, integrate, walls, collisions, contain, settle", so `ground` and `reactions` (anchors at lines 233 and 250) are missing, and the CONTEXT.md Step entry also omits `reactions`. A check built from the `# --- anchor: NAME` comments in `World.step` would be red on day one, which is a true positive but means the check ships with two doc fixes.
   ```json
   {"id":"f-20261109-8d87e71b","scope":"own","class":"C","evidence":"No test reads the stage list; world.py:219 step docstring lacks ground and reactions although the `# --- anchor:` comments at world.py:233 and :250 name them, and CONTEXT.md's Step entry lacks reactions.","confidence":"medium","hard":true,"hard_reason":"claim-vs-code: the finding says four places; the check needs a mapping from anchor names to the prose forms (containment/contain, settling/settle).","from_failure":false,"proposed_check":{"what":"Collect the NAME of every `# --- anchor: NAME` comment in World.step and assert each (by a small name-to-word table) appears in the step docstring, the module docstring and the CONTEXT.md Step entry.","where":"tests/test_docs.py (new)","kind":"test","lines":30,"runtime_s":0.05,"runtime_basis":"estimated","one_line_pin":false,"risk":"medium","risk_reason":"Exact, but tied to prose wording and a name-to-word table that people legitimately edit; it would also need two doc fixes before it can be green."}}
   ```
3. **f-20261113-4a217d79** (the page must call `canvas.focus()` itself). `view.html:892` does (`canvas.focus({preventScroll: true})`); `grep -n "focus" tests/test_view.py tests/test_erase.py` finds nothing about it. One added assert in `tests/test_view.py` in the pointerdown pin.
   ```json
   {"id":"f-20261113-4a217d79","scope":"own","class":"C","evidence":"view.html:892 calls canvas.focus({preventScroll: true}) in the pointerdown handler; no test pins it (grep of tests/ for 'focus' hits only a docstring at test_view.py:367).","confidence":"medium","hard":false,"from_failure":false,"proposed_check":{"what":"In the pointerdown slice of view.html assert `canvas.focus(` appears.","where":"tests/test_view.py::test_a_click_is_one_particle_and_pouring_waits_for_a_held_button (one more assert)","kind":"text-pin","lines":1,"runtime_s":0.001,"runtime_basis":"estimated","one_line_pin":true,"risk":"medium","risk_reason":"A page-source pin: it breaks if the call is moved or renamed, as the 40 other source pins in this file can."}}
   ```

### P, two real ones
1. **f-20261110-7b96c296** (two opt-in settings, half-overlap separation and settling, make a pile rest at 2% median overlap and 0.03 median speed, at the price of momentum conservation). A fact about behaviour; changing the settling on purpose is legitimate (it is opt-in, `docs/adr/0002`). Pinned: `tests/test_settling.py::test_a_pile_comes_to_rest_with_settling_and_does_not_without_it` lines 105-108 (`assert speed < 0.05` at 105, `assert overlap < 0.12`, `assert plain_speed > 0.2 and plain_overlap > 0.25`). It pins a bound, not the 2%/0.03 numbers.
   ```json
   {"id":"f-20261110-7b96c296","scope":"own","class":"P","evidence":"Describes what two opt-in settings do to a pile; changing settling is a legitimate design change (docs/adr/0002), so P not E. The test pins the qualitative law with bounds a factor of 2 to 3 wide.","confidence":"high","hard":false,"from_failure":false,"pinned_by":"tests/test_settling.py::test_a_pile_comes_to_rest_with_settling_and_does_not_without_it","worth_pinning":true,"worth_pinning_reason":"already pinned"}
   ```
2. **f-20261113-363e7ea9** (the engine sees a collision at the end of a step, so the share of collisions above Ea is `erfc(sqrt(Ea/kT))`, not `exp(-Ea/kT)`). A fact about the engine's measurement; the reasoning is in a comment (`view.py:191-197`, measured 51% against 0.48 by hand). Not pinned: `grep -rn erfc tests/` is empty, and `tests/test_reactions.py:550` pins the closing speed of one pair, not the distribution. Not worth pinning: a distribution needs a seed and a tolerance, and a different engine would legitimately change it.
   ```json
   {"id":"f-20261113-363e7ea9","scope":"own","class":"P","evidence":"A statistical fact about the engine's collision detection, recorded in a view.py comment (lines 191-196); no test checks the distribution (`grep -rn erfc tests/` is empty).","confidence":"high","hard":false,"from_failure":false,"pinned_by":null,"worth_pinning":false,"worth_pinning_reason":"A distribution needs a seed and a tolerance (high cry-wolf), and a change to when collisions are detected would legitimately move it."}
   ```

### N, two real ones
1. **f-20261201-1c81eccb** (restoring a mutated file from a saved copy of the same size within the same second leaves Python running the stale `__pycache__`; delete `__pycache__` after a mutation check). Nothing in claudiverse's gate can see it; it is how a mutation is run. `grep -rn pycache canon/` in water-mill is empty, so the crew text does not say it yet. Home: `crew-agents` (the sluice and millstone mutation step).
   ```json
   {"id":"f-20261201-1c81eccb","scope":"also-in","class":"N","evidence":"A procedure for running a mutation check; no claudiverse check could see it. `grep -rn __pycache__ canon/` in water-mill finds nothing, so no crew text carries it yet.","confidence":"high","hard":false,"from_failure":false,"home":"crew-agents"}
   ```
2. **f-20261028-da250e** (cloud timings vary 1.5-1.9x; state a test-time target as a ratio to the base). It is the survivor of the cluster in D example 2. A target of a given kind is written into a bead, not into the code. Home: `bead-template`.
   ```json
   {"id":"f-20261028-da250e","scope":"also-in","class":"N","evidence":"A rule for how a performance bead states its target; claudiverse has no check that could see a bead's wording, and the only timing check in the gate (test_world_step_with_2000_particles_is_well_under_a_second) is a different thing.","confidence":"medium","hard":false,"from_failure":false,"home":"bead-template"}
   ```

## 7. Hard, and what to do about doubt
- Flag `hard: true` for any finding that took more than about five minutes, or where you switched class. Give the `hard_reason` tag. The report counts these and quotes three.
- Write `confidence: low` rather than guessing a class; a low-confidence line is not an error, a wrong high-confidence one is.
- If the code cannot answer the question (the history is only 50 commits deep, nothing to grep), say so in `evidence` and use the lowest class that is true (N, or C with low confidence), not S.
- Never run a mutation in `/home/user/claudiverse` (phase C does that, in a throwaway copy). You may read, `grep`, `ls`, `git log`/`git show` and run existing tests read-only if you must (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`), and nothing else.

## 8. The two recorded draws

- **Blind sample** (reviewer, 30 findings, class without seeing the implementer's classes): `random.Random(20261206).sample(ids_in_file_order, 30)`; `blind-30.jsonl` holds the full records in file order, no classes. The run's script `draw.py blind` did this; it stayed in the scratch directory and is not committed, and the call above reproduces it (review checked: byte-identical).
- **Mutation sample** (phase C, from the final E's): sort the final E ids as strings, `order = random.Random(20261207).sample(sorted_E, min(len(E), 25))`. **The official sample is `order[:15]`** (all of the E's if there are fewer than 15). If the first 15 finish cheaply, "more" is `order[15:25]` taken **in that order and no further**, never a different pick, never a replacement. An E that cannot be mutated in a throwaway copy (the mutation does not apply, the file is fenced and absent, the check cannot run) stays in the count and is reported as "could not be mutated", it is never swapped for another. A named check that does not fail under its mutation makes that finding a C (the report's most useful number). The run's script `draw.py mutation E_IDS.txt` did this; it is not committed, and the call above reproduces it (review checked: the same 15 and 10).

## 9. Choices the bead left open (the crew's choices, for the owner to overrule)

1. **Scope** = every `kind_of_line: finding` row whose `cell` is `claudiverse` (140) plus every row whose `refs.cells` contains `claudiverse` (26); findings that only mention the name in prose are out. Superseded findings are kept and marked, not dropped. Annotations are folded in (merged `root_cause`, `destination`, `tags`).
2. **Headline-first**: the class follows the first independent clause of `text`; `detail` is evidence only.
3. **E vs P by the defect test** (rule vs fact), not by whether a test exists.
4. **A check that is not in the gate is not E**, and `destination: gate` is a claim to be verified, not evidence.
5. **Already superseded** findings are class S with a null superseding sentence, not D.
6. **S needs a command or a line**; a pre-restart finding needs absence and ADR 0001; a crew or environment lesson is never S because the code was rewritten.
7. **C is for the next violation**; a check that re-pins one fixed instance is P.
8. **also-in findings are judged against claudiverse only**; a lesson about the factory is N unless a check run for claudiverse could hold it, in which case `check_repo`/`where` may be water-mill.
9. **Statistical and timing checks are high cry-wolf**; timing measurements are P and not worth pinning; environment measurements are N.
10. **Tie-break**: the class that decides the action, tested in the order D, S, E, C, P, N; the other class in `also`.
11. **Mutation sample**: 15, with an ordered extension to 25 and no replacements.

---

## Amendment 1 (2026-12-06, after the five slices were read, before the final table)

The five readers worked in parallel from the text above, ran no test and no mutation, and met the same gaps in
different slices. They applied private rules, so the same kind of finding was classed differently across slices
(see `reader-notes.md`, items A to O). The original text above is **unchanged**. Each gap is settled here once,
and the final table is made by applying these rules to all 166 lines. Every item is **the crew's choice**.

- **A. A lesson whose instance is gone: N or S.** Ask: with the gone nouns replaced by "the thing", is the headline still a usable rule or technique (about how to test, review, write a bead, run a mutation)? Yes: **N** (home as 3.N), with no `also: S`. No, because the headline's subject or its remedy is a gone symbol, constant, number or model (DATA_DIR, K0, `deposit`, Intent): **S**. A reader who cannot say what the lesson would be applied to today uses S; a technique that could be applied again is N.
- **B. "A fact, so a rule" headlines.** Section 2 (first clause) still decides, with one exception: when the first clause is a fact about a **third party** (a browser, numpy, the standard library, the cloud) and the rest is the rule claudiverse follows because of it, class by the **rule** (E, C or N) and put P in `also`. P is for facts about claudiverse's own code and for measurements of it. A fact about the engine followed by a consequence stays P.
- **C. A test-writing lesson whose one instance is now a passing test.** Class by the object of the requirement. If the headline is about what **a product artifact must do** (the code, the page, the gate script: "the gate must hash every field"), it is E when a check pins it. If it is about **how a person should write, review or choose tests** ("use a disc strictly larger than the box", "pin the exact exit code"), it is **N** (`crew-agents` or `other:CODING_STANDARDS.md`) with `also: E` when today's instance happens to be pinned. A named mutation is aimed at the E only for the first kind.
- **D. Narrated successes** ("X was made 2D-or-3D with bit-identical results by ..."): E with `also: P` when the property described is a requirement and a check pins it; otherwise P.
- **E. A dated measurement of a configuration since replaced.** P, not worth pinning, if the current code can still build and reproduce that configuration (the engine is the same). S only if the configuration cannot be built now, or current code, an ADR or a later finding **contradicts the numbers** (then give the contradicting line). Put the other in `also`.
- **F. A recommended practice that became a gate step, and a finding that records its own closure.** A finding that **only states a gap** (a hole, a missing check, "lives in a scratchpad") that a later check has closed is **S**, `also: E` if a rule survives. A finding that states the gap **and the check that closes it** is **E** when that check fails under a mutation aimed at the gap, and a second finding that only restates that gap is **D** of it. A practice ("hash every state before optimising") that the gate now enforces by construction is E.
- **G. A defect in water-mill code named by an `also-in` finding.** C with `where` in water-mill. Such a C is counted, reported separately as "C in water-mill", and its runtime is **not** added to claudiverse's gate.
- **H. An E that rests on a water-mill check.** It stays an E and in the mutation draw. Its mutation is made in a throwaway copy of **both** repositories (water-mill's registry pointed at the claudiverse copy). If that cannot be done it is counted as "not mutable in a claudiverse copy" and reported as such, never swapped.
- **I. Assertion found, kill unknown.** The class stays E until the mutation proof; the proof is the measurement. Readers could not mutate, so every E outside the sample of 15 is **unproven** and is reported so.
- **J. Cross-slice duplicates.** D only when the other finding makes the later one redundant for every action (3.D). A near-duplicate that adds a distinct action or condition is classed on its own: f-20261027-52ba57 and f-20261112-8e955b9d (the second adds "before the next millstone starts"), f-20261109-3d9a8b19 and f-20261117-2804ffde (different remedies: tolerance in an invariant, two trees in the gate), f-20261110-038777f3 and f-20261110-70442d38 (rule against instance), f-20261028-3e9d6a. D chains end in a survivor that is not itself D.
- **K. A valid rule with nothing to apply it to today** (a glossary rule about `_Avoid_` lists when `CONTEXT.md` has none): **N**, not C (a check on nothing is vacuous) and not S (the rule would apply again if the thing returned).
- **L. A finding narrower than the enforced behaviour** ("if one kind is a gas" where the code takes the larger restitution for every pair): class on the claim as worded; E if a check fails when the worded claim is broken. Note the width in `evidence`.
- **M. A banned word in a comment** (`balls` in `view.html`): E when the finding names the word and a check refuses it; the defect is a broken gate pin, not a product bug. `also: P`.
- **N. `pinned_by`** may name a gate step or a `RUNS` key as well as `path::test` (the schema takes any string); give the command in `evidence`.
- **O. `home` for glossary lessons** that belong to the domain-modeling skill: `other:domain-modeling skill`.

Facts millstone (the implementing agent) checked before the table: every `grep`/`ls` command in the S lines was re-run (31 commands, all as claimed); every E's named test exists and its quoted assertion is at the quoted line; the numpy repeated-index claim (f-20261110-377b536f) is what numpy's documentation says (no guarantee which value wins) and in numpy 2.5.3 the last one wins in practice.
