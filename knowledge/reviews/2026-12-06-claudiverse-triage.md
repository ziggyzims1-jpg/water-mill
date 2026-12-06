# Claudiverse triage: every lesson sorted into what a check holds, could hold, or cannot

Bead water-mill-fg5, 2026-12-06. A report: it builds no check, changes no gate and changes no finding. The owner decides from it.
Findings read at water-mill `5d958c3`; claudiverse read at `476c87d` (read-only; a throwaway copy was mutated and deleted).

## 1. The numbers

**Scope is 166 findings, not 140.** 140 findings are claudiverse's own (`cell: claudiverse`). 26 more belong to another cell or to the factory and name claudiverse in `also-in` (stored as `refs.cells`): 25 factory-level and 1 of `watermill-cell-template`. They were judged against claudiverse only, and 19 of the 26 are N (lessons about the crew, the cloud, git or the owner). Three more findings mention the word "claudiverse" in prose with no cell and no `also-in`; they are out of scope. Two of the 140 were already superseded in the graph and are kept, marked.

| class | meaning | slice readers (unedited) | table before the mutation proof | **final** | share |
|---|---|---|---|---|---|
| E | enforced already | 29 | 29 | **30** | 18.1% |
| C | checkable, not enforced | 9 | 10 | **10** | 6.0% |
| P | a fact about how the code behaves | 33 | 33 | **33** | 19.9% |
| N | not checkable in CI | 62 | 63 | **62** | 37.3% |
| S | stale | 26 | 24 | **24** | 14.5% |
| D | duplicate | 7 | 7 | **7** | 4.2% |

Headline numbers, plainly:
- **Mutation proof: 15 of 15 official E's failed under their named check; 25 of 25 including the ordered extension.** One more (post hoc) also failed. None survived, none failed elsewhere. See section 2, which also says why this is weaker than it sounds.
- **Blind agreement: 26 of 30 against the final table's class before settlement, 25 of 29 without the one worked example that was in the blind sample.** Two independent readers (slice reader against the blind reviewer): 26 of 30.
- **Only 10 of 166 findings are checks that could be built and are not (6%), and they add about 0.23 s to a gate of about 82 s.** A third of the graph's lessons about claudiverse (62 N, 37%) are process or environment that CI cannot see, and another 34% (P 33, S 24) are facts or are stale. The sample of 24 suggested about a third checkable; here 40 of 166 (24%) are checkable, and 30 of those 40 are already enforced.
- 11 of the 24 findings marked `destination: gate` have no check behind them.

## 2. The mutation proof (the number that makes E mean something)

Draw: `draw.py`, `random.Random(20261207)` over the sorted E ids of the table as frozen (29), official sample the first 15, extension the next 10 in the same order, no replacements. The table was hashed before the blind classes were opened (`table-v1.jsonl`, sha256 `858308bc0024e10cb35cd73f324a0433fc2b4ebf5106816a10377a726b3f0612`, frozen 2026-12-06T19:48:56Z). Every mutation was made in a throwaway copy of claudiverse (with its `.git`, so the fingerprint step had a base), one edit, the named check run alone, the file restored from a saved copy, `git status --short` empty, `__pycache__` deleted. Before the first and after the last, the whole suite (827 tests) and the fingerprint step (38 runs) passed unmutated.

| # | sample | finding | result | failing line |
|---|---|---|---|---|
| 1 | official | `20261110-6ff19d5a` | failed-as-named | E       AssertionError: assert b'\xc6g\xb9-\...xd8\xc0N\xf8?' == b'\xc5g\xb9-\...xd8\xc0N\xf8?' // E // E         At index 0 diff: b'\xc6' ! |
| 2 | official | `20261117-e8775e99` | failed-as-named | E       assert 1 == 12 // E        +  where 1 = len([50]) // tests/test_view.py:1490: AssertionError // FAILED tests/test_view.py::test_the_ |
| 3 | official | `20261110-60e6bba5` | failed-as-named | E       AssertionError: assert (b'\x95D.0x5\x...xb8i\x0c\x12@' == b'oJX\xd5\xc1...\xe8\xf8\xf0?' // E // E         At index 0 diff: b'\x95'  |
| 4 | official | `20261117-8eb10222` | failed-as-named | E       AssertionError: assert '  if (marker // next) dirty = true;\n  marker = next;\n}' in 'function setMarker(next) {    // the only plac |
| 5 | official | `20261201-715aeee6` | failed-as-named | assert "catch (error) { watcher.observe(canvas); }" in watch // E       assert 'Math.abs(boxes[0].inlineSize - css.width * ratio) <= 1' in ' |
| 6 | official | `20261117-cc1f8735` | failed-as-named | E       AssertionError: 3d/medium was meant to run the columns broad phase: {'table': 0, 'columns': 0, 'grid': 120} // E       assert 0 > 0  |
| 7 | official | `20261117-3157a416` | failed-as-named | >       assert problems == ["run: these arrays differ from the base: ['vel']"] and notes == [] // E       assert ([] == ["run: these ...ase: |
| 8 | official | `20261110-ec8c706f` | failed-as-named | with pytest.raises(ValueError): // E       assert np.float64(0.03466346824137337) <= 1e-09 // tests/test_space.py:237: AssertionError // FAI |
| 9 | official | `20261110-d425ca71` | failed-as-named | E           assert (1 == 1 and array([0., 0.]) == approx([-2.0 ....0 ± 2.0e-06]) // E // E             comparison failed. Mismatched element |
| 10 | official | `20261201-5455df0c` | failed-as-named | viewer/pour air, erase: these arrays differ from the base: ['rng'] |
| 11 | official | `20261110-2d880ef5` | failed-as-named | E       AssertionError: assert 'setPointerCapture' not in '<!doctype h...>\n</html>\n' // E // E         'setPointerCapture' is contained he |
| 12 | official | `20261027-7ce462` | failed-as-named | claudiverse: REFUSED -- registry calls this project 'claudiverse' but its contract at .../mut/claudiverse/watermill.yaml says 'watermill-cel |
| 13 | official | `20261113-bbd92e27` | failed-as-named | E       assert (10, False) == (10, True) // E // E         At index 1 diff: False != True // E         Use -v to get more diff |
| 14 | official | `20261117-7b3122fb` | failed-as-named | broken = {"error": "AttributeError: no API_V2"} // f"run: the base cannot build it (AttributeError: no API_V2), so it is not compared; " //  |
| 15 | official | `20261113-45abaad3` | failed-as-named | E       assert [-4.0] == [4.0] // E // E         At index 0 diff: -4.0 != 4.0 // E         Use -v to get more diff |
| 16 | extension | `20261113-86555f9c` | failed-as-named | with pytest.raises(ValueError, match="pos"): // E       assert (b"\x00\x00\x...ger': 0}, ...) == (b"\x00\x00\x...ger': 0}, ...) // E // E    |
| 17 | extension | `20261110-b8a1f0c4` | failed-as-named | dense/seed1/steps100: these arrays differ from the base: ['pos'] // dense/seed1/steps600: these arrays differ from the base: ['pos', 'vel']  |
| 18 | extension | `20261112-8472a03d` | failed-as-named | E       assert ('a ball' not in '<!doctype h...>\n</html>\n' // E // E         'a ball' is contained here: // E           y> |
| 19 | extension | `20261113-0e743050` | failed-as-named | E       assert (272 > 0 and 0 == (0 + 1)) // E        +  where 0 = <view.Sandbox object at 0x7fe737cc67b0>.epoch // tests/test_erase.py:87:  |
| 20 | extension | `20261201-15583e9d` | failed-as-named | assert "catch (error) { watcher.observe(canvas); }" in watch // E       AssertionError: assert ('fit(' not in 'function wa...atio();\n}\n' / |
| 21 | extension | `20261113-a388c9a5` | failed-as-named | E       ValueError: substring not found // tests/test_view.py:1311: ValueError // FAILED tests/test_view.py::test_the_pour_waits_one_interva |
| 22 | extension | `20261117-303101fd` | failed-as-named | E       assert 0 == 1 // E        +  where 0 = <function compare at 0x7f61adb4ac00>(root=PosixPath('/tmp/pytest-of-root/pytest-18/test_the_s |
| 23 | extension | `20261110-8a29a68b` | failed-as-named | E       assert array([1. , 0.1, 1. ]) == approx([1.0 ±....0 ± 1.0e-06]) // E // E         comparison failed. Mismatched elements: 1 / 3: //  |
| 24 | extension | `20261110-892ae534` | failed-as-named | E       AssertionError: assert 'floor + CLICK_HEIGHT' in 'function clickPoint(event, spread) {\n  if (!scene) return null;\n  const rect = c |
| 25 | extension | `20261110-230cd7e6` | failed-as-named | E       assert array([0.2, 1. , 0. ]) == approx([0.2 ±....0 ± 1.0e-12]) // E // E         comparison failed. Mismatched elements: 1 / 3: //  |

- **k = 15 of 15 failed as named; with the extension 25 of 25.** No E turned into a C, none needed a different check, none "failed elsewhere". By the exact one-sided 95% bound that is at least 82% (15 of 15) or 89% (25 of 25) of E's biting under their reader's mutation. Of the 30 E's, 25 were mutated; 1 more (`70442d38`) was mutated post hoc, outside the sample, and failed as named; the same mutation covers `038777f3`; **3 are unproven** (`20261112-7bc04af5`, `20261112-b28d95ff`, `20261117-caa5c05f`).
- **Why this is weaker than it sounds.** The mutation for each E was written by the slice reader who found the assertion, so it is the edit that assertion was found to catch. A kill proves the check can see that one break, not every break: `303101fd`'s reader noted that `main()`'s pass-through of `compare()`'s exit code is not pinned, and a mutation of `main()` would survive. Eight of the 25 mutations are edits of `view.html` met by a source pin (a pin is a string, so any edit that removes the string fails it). The proof says the 25 pins and tests are alive; it does not say the lessons they hold are fully guarded.
- `7ce462` is held by a water-mill check (`watermill validate`). It was mutated in a throwaway copy of water-mill whose registry pointed at the mutated claudiverse copy: `REFUSED -- registry calls this project 'claudiverse' but its contract ... says 'watermill-cell-template'`; unmutated the same command exits 0.
- `5455df0c` goes red in `python tests/fingerprints.py --compare HEAD` (run `viewer/pour air, erase`, array `rng`), not in a pytest test; `b8a1f0c4` moved the `dense/*` runs (the run the reader predicted, `3d/pile`, is not among the lines kept); `a388c9a5` fails on the source pin (`substring not found` at `tests/test_view.py:1311`), not in the Node simulation.

## 3. The blind comparison

30 findings drawn with `Random(20261206)`; a reviewer classed them without seeing the table (`blind/sluice-30.jsonl`, 5 minutes). I opened it only after `table-v1.jsonl` was hashed.

- **Agreement with the table (v1): 26 of 30 (87%).** `f-20261110-2d880ef5` is a METHOD worked example and was in the blind sample (the method said none was; the reviewer noticed). Without it, 25 of 29 (86%). `1fbac8a4` is also named in METHOD (as one of a cluster, not classed there) and both agreed on it, so 25 of 28 if it is dropped too. Amendment 1 (written before the blind read) names `038777f3`, `70442d38` and `8e955b9d` as examples of "not D"; the reviewer had read the method before that amendment existed.
- **Reviewer against the slice readers' unedited classes: 26 of 30.** That is the two-independent-readers number.
- **Confusion pairs (table class, reviewer class): N/C 1 (`edd44f`), N/S 1 (`f75371`), N/E 1 (`038777f3`), E/N 1 (`715aeee6`).** There is also one reader/reviewer disagreement the table resolved the reviewer's way: `d6fb816a` (reader S, table and reviewer P).
- **All five disagreements are on Amendment 1's topics**: the reviewer worked from the original method, so A (an instance gone: N or S, `f75371`), K (a rule with nothing to apply to, `edd44f`), B (a third-party fact then a rule, `715aeee6`), C (a rule about tests whose pair of stages is enforced, `038777f3`) and E (a dated measurement, `d6fb816a`) are exactly where the method needed saying more. They are not scattered; they are the method's holes. That the owner wrote the amendment from the readers' own divergence, and the blind reviewer then diverged in the same places, is evidence the holes were real and not evidence the amendment is right.
- **Settled:** `038777f3` to **E** (the reviewer was right: its headline is a rule about what the code must do, enforced for the one pair of stages, and the instance's mutation failed); `715aeee6` stays **E** (the page rule is pinned and the mutation proof failed as named; the environment fact in its first clause is a legitimate reason for N, so confidence medium); `edd44f` stays **N** (a check on a glossary with no `_Avoid_` list is vacuous); `f75371` stays **N** (the np.float64 rule is still usable); `d6fb816a` stays **P**. Each is a field (`settled_class`, `settled_reason`) in the table.

## 4. What changed after the slices (so a later cell can see the method learning)

Five slice readers worked in parallel from the method, ran no test and took 8 to 11 seconds a finding. They met 15 gaps (A to O) and settled them privately in different ways. **Amendment 1** in the method file settles each once, *before* the final table, without rewriting the original text. The owner then went through all 166 lines:
- **7 lines changed class** against the readers' unedited classes (`reader_class` is kept beside `class`): S to P 2 (`d2e25a2b`, `d6fb816a`: the engine can still build the measured configuration), E to N 1 (`de354654`: a test-writing lesson), P to N 1 (`377b536f`: a numpy fact and the rule drawn from it), P to C 1 (`8097433a`: an unpinned one-line setting that makes the page run at three times the frame rate), N to E 2 (`715aeee6` by Amendment 1 B, `038777f3` after the blind read). Another 10 lines lost a second class (`also`) that Amendment 1 removed.
- Re-run before the table was frozen: every `grep` and `ls` in the S lines (31 commands, all as claimed); every E's named test exists and its quoted assertion is at the quoted line (all 29 E lines of the table before settlement, two false alarms from line wrapping); `from_failure` recomputed from `kind` and `root_cause` for all 166.
- Not changed, and said so: the owner did not re-derive each reader's reasoning for the 62 N's, the P's or the S's beyond those commands and the reading. The table is the readers' work with 7 edits, an amended method, and a mutation proof of the E's. It is not a second full independent classification.

## 5. C: what could be built (10 findings, ranked)

All ten, ranked by whether the lesson came from a real failure (kind `failure` or cause `gate-hole`), then by cry-wolf risk, then by size. Only 2 of the 10 come from a failure. **9 of the 10 go in claudiverse's gate and add about 0.23 s in total (estimated, not measured: each is a text read or a few asserts); 1 is a water-mill test and adds nothing to claudiverse.** Claudiverse's full suite was 82.4 s measured on this run (827 tests), under the two-minute limit with the whole list added. **4 are one-line pins, 6 need real work.** 5 risk low, 5 medium, none high.

| # | finding | from failure | risk | kind | lines | s | size | what |
|---|---|---|---|---|---|---|---|---|
| 1 | `20261027-505f87` | yes | low | text-pin | 6 | 0.01 | one-line pin | Read Makefile and assert `.SHELLFLAGS` is set with `--norc` before `-eu`. |
| 2 | `20261117-e9e73ea6` | yes | medium | test | 12 | 0.01 | real work | Assert findings_waived is False for a handoff whose bolter section says 'Findings: none -- no blocking finding' and whose Tailrace section says NEEDS_ |
| 3 | `20261110-8097433a` | no | low | text-pin | 1 | 0.001 | one-line pin | Assert `view.Handler.wbufsize == -1 and view.Handler.disable_nagle_algorithm is True`. |
| 4 | `20261028-0a9da6` | no | low | test | 5 | 0.01 | real work | Call collisions.candidate_pairs (and overlapping_pairs) with all radii 0.0 and assert ValueError matching 'radius must be > 0', so the grid's refusal  |
| 5 | `20261028-8074b8` | no | low | text-pin | 6 | 0.01 | real work | Read every file in tests/invariants/ and assert none mentions `PRESETS`, so a fenced invariant always spells out its own Config. |
| 6 | `20261201-2f84ef09` | no | low | test | 15 | 0.1 | real work | Parse every file under tests/ and assert none calls or decorates with pytest.skip, pytest.mark.skip, skipif, importorskip or xfail. |
| 7 | `20261113-9298fc5a` | no | medium | text-pin | 1 | 0.001 | one-line pin | In the noteSpeed slice of view.html assert that `samples = []` appears exactly once (the cleared-box reset), so a reset on a gap between replies canno |
| 8 | `20261113-4a217d79` | no | medium | text-pin | 1 | 0.001 | one-line pin | In the pointerdown slice of view.html assert `canvas.focus(` appears. |
| 9 | `20261113-438d025e` | no | medium | test | 4 | 0.05 | real work | After the short corner batch (seed 3, air's mix), assert the per-gas counts of the particles added equal the counts of `_share_out(added)` on a fresh  |
| 10 | `20261109-8d87e71b` | no | medium | test | 30 | 0.05 | real work | Collect the NAME of every `# --- anchor: NAME` comment in World.step and assert each (by a small name-to-word table) appears in the step docstring, th |

Notes: `505f87` says `destination: gate` and nothing fails if the `--norc` flag goes. `8d87e71b` would be red the day it is added (the `World.step` docstring omits `ground` and `reactions`), so it ships with two doc fixes. `e9e73ea6` is a defect in water-mill's `landed.py` (a reviewer's routine "Findings: none" line waives a bead), not a claudiverse check. There are no P findings that are worth pinning and unpinned except the one moved to C (`8097433a`).

## 6. N: where the rest belongs

62 findings. By home:

| home | findings |
|---|---|
| `crew-agents` | 30 |
| `runbook` | 13 |
| `other:CODING_STANDARDS.md` | 6 |
| `bead-template` | 6 |
| `graph` | 4 |
| `other:domain-modeling skill` | 2 |
| `other:README` | 1 |

Five are already in their home's text, checked by grep: `99137e` (millstone.md:36,39), `52ba57`, `3e9d6a` and `8e955b9d` (tailrace.md:36,49), `cd06b3f9` (CODING_STANDARDS.md:11-12). `cec95a` (ls-remote before re-pushing) and `1c81eccb` (delete `__pycache__` after a mutation) are in none of the four crew files. The other 57 were not checked one by one against the home's text.

## 7. S: stale, with the sentence that would supersede (not written to the graph)

24 findings; 2 already superseded in the graph. 17 rest on the 2026-11-09 restart (`docs/adr/0001`) plus the absence of the code; the other 7 are 2 already superseded, gaps since closed (`05c8deaf`, `c6739bf1`, `7545a563`), and claims since contradicted (`d74efc29`, `f7416895`).

- `20261027-81c58b`: The pre-restart glossary that paired in-universe and crew senses of agent, memory, run and budget is gone: since 2026-11-09 claudiverse has no inhabitants and CONTEXT.md defines physics terms only.
- `20261027-33074b`: 'Intent' (a request the engine validates) belonged to the pre-restart universe with inhabitants; nothing in claudiverse uses the term since the 2026-11-09 restart.
- `20261027-279efc` (already superseded in the graph): (none: the graph already holds the replacement)
- `20261027-4ec837`: The DATA_DIR derivation and tests/test_architecture.py are gone: since the 2026-11-09 restart a claudiverse run is fully determined by its Config and seed and nothing reads the environment.
- `20261028-6ba213`: The pre-restart chemistry tuning (Ea 24, dH 10, K0 5000) no longer applies: that universe was scrapped on 2026-11-09 and nothing in claudiverse reads those constants.
- `20261028-851e32`: A determinism check for reaction code needs a run that reacts: tests/fingerprints.py has four such runs (FIRES) whose reaction read-outs are hashed, and tests/test_fingerprints.py::test_a_reacting_run_has_a_reaction_fire fails if one stops reacting.
- `20261028-33c4f0`: The sum(temp) - dh*count(C) heat book went with the heat grid on 2026-11-09; in the restarted engine a reaction keeps kinetic_energy() - heat_released constant (CONTEXT.md 'Heat released'; tests/test_reactions.py:577-585).
- `20261028-0583e9`: The per-cell 'can the cell pay' check went with the heat grid on 2026-11-09; an endothermic reaction now needs the energy in the colliding pair's own approach, so there is no shared grid to read stale.
- `20261028-3cab89`: The Phase 1.5 tuning (EA 24, K0 5000, EA_REV 36, K0_REV 5000, DH 4, cooling 0.05) no longer applies: the heat field and that chemistry were scrapped on 2026-11-09 and nothing in claudiverse reads those constants.
- `20261028-497557`: The radius-from-click gate and its 2 x ambient rule went with the heat field on 2026-11-09; claudiverse has no cell temperatures, and a reaction now happens only to a pair that collided.
- `20261028-119bb0`: The cold-mix gate (share of A reacted, no cell above 2 x ambient) went with the chemistry and heat universe on 2026-11-09; nothing in claudiverse has a K0 or a cell temperature to gate.
- `20261028-12577e`: The count of about 250 numpy calls per World.step was measured on the pre-restart engine and no longer applies; the restarted step's cost is recorded in docs/adr/0009.
- `20261029-b2d275e5`: A seeded run in which about zero events are expected cannot gate a rate; gate the expected count on a large draw instead (the k0*exp(-ea/T) form of this lesson went with the chemistry scrapped on 2026-11-09).
- `20261029-e9a723c7`: The pre-restart hot-spot tuning (RENDER_HOTSPOT_HEAT 100, COOLING_RATE 0.05, DH 4, reverse reaction) no longer applies: the heat field and that chemistry were scrapped on 2026-11-09 and nothing in claudiverse reads those constants.
- `20261029-fbf3b8ed`: Bodies with per-body rate bounds went with the restart of 2026-11-09; in today's engine a bound on state is held per step by World.step refusing a non-finite result and leaving the world untouched (tests/invariants/test_finite.py).
- `20261029-15975d1d`: The frozen copy of the draw path went with the renderer on 2026-11-09; the same idea (the old code is the reference for 'nothing moved') is now the fingerprints step, which builds the runs from the base's tree and from the changed one (docs/adr/0010).
- `20261029-ba32e295`: The survival gate for a heat-seeking brain went with the inhabitants on 2026-11-09; what it taught in general is that an outcome test (it survived) needs a second assertion on the mechanism claimed (it moved toward the heater).
- `20261029-fb269a4e`: The Phase 2 survival numbers (a waiting body dies at step 3356 with heat, the RuleBrain lives to 8000) describe the universe scrapped on 2026-11-09 and apply to nothing in claudiverse now.
- `20261110-f80ae18f` (already superseded in the graph): (none: the graph already holds the replacement)
- `20261112-05c8deaf`: The bit-identity check every engine PR needs is in the repository: `make fingerprints` (part of `make verify`) builds 38 runs from the base's tree and the changed tree and fails on an undeclared move (tests/fingerprints.py, docs/adr/0010).
- `20261112-c6739bf1`: The 3D refusal in Sandbox.__init__ is exercised by tests/test_view.py::test_air_needs_a_3d_world_with_its_species (a 2D config that has every species); the lesson that stays is that a refusal no test exercises is not known to exist.
- `20261113-d74efc29`: After the cheaper step (docs/adr/0009) the air's step costs about 3 ms at 8,000 particles and 20 to 22 ms at 50,000 in a cloud container, real time holds to roughly 15,000, and the cap is 100,000, where the viewer runs at about a tenth of real time.
- `20261113-f7416895`: An error thrown inside the viewer's state loop (read() or upload() in loop()) is caught and shown as 'Lost the server. Retrying.', never as a console error; draw() now runs from drawLoop outside that try, so its errors do reach the console.
- `20261113-7545a563`: A fast path needs a plain reference in tests/test_fast_paths.py (compared with ==), and a changed constant that reference cannot see is caught by the fingerprints step, which compares the changed tree with its base on one machine (docs/adr/0010).

## 8. The `destination: gate` claim

24 findings carry `destination: gate`. 13 are E (a check was found). **11 have no check behind them:**

- `20261027-505f87` class C: destination says gate, but `grep -rn 'SHELLFLAGS\|norc' tests/` is empty and tests/test_makefile_shell.py (named in refs) does not exist; Makefile line 9 holds the flag and nothing fails if it goes (C
- `20261028-6ba213` class S: The chemistry-front tuning it records belongs to the pre-restart universe; destination says gate, but the gate file it names is gone.
- `20261028-497557` class S: destination says gate, but the gate it describes (a radius-from-click test over a heat field) is gone with tests/test_fronts.py and claudiverse/metrics.py; the restarted engine has no ambient temperat
- `20261028-119bb0` class S: destination says gate, but the cold-mix gate, the reverse-reaction tuning and K0 are all gone with tests/test_fronts.py.
- `20261029-b2d275e5` class S: The rate-constant gate it describes (k0*exp(-ea/T), r_react, a cold run) belonged to the pre-restart chemistry; the general part (a run expecting ~0 events cannot gate a rate) is a test-writing lesson
- `20261029-fbf3b8ed` class S: About Body fields (damping, harvest_rate) and add_body, which are gone. destination says gate; no such check exists because the code does not. What survives is a different mechanism: World.step refuse
- `20261029-ba32e295` class S: About the RuleBrain survival gate of the pre-restart Phase 2; brains, heater and the test are gone. destination says gate; the gate it names does not exist.
- `20261110-7b96c296` class P: Describes what two opt-in settings do to a pile; changing settling is a legitimate design change (docs/adr/0002), so P not E although destination says gate. tests/test_settling.py:105-108 pins bounds 
- `20261110-f3eef045` class D: The failure (7% of an elastic gas's energy lost in 20 s) whose rule and fix are f-20261110-8a29a68b, recorded in the same minute; the 7% is also in the docstring of tests/test_species.py::test_an_elas
- `20261112-7afb98bb` class P: A fact about the default bounce, written in claudiverse/terrain.py:56-59 and docs/adr/0006 line 26; destination says gate, but no test asserts that the default bounce rewrites a clear sphere's velocit
- `20261112-8290dc3a` class N: destination says gate; no check found that fails for an oracle that spells its arithmetic differently. The lesson lives in a comment (tests/test_terrain_cutoff.py:35-38, `counts = square <= reach * re

## 9. For the owner (not run): destinations for the proven E's

The proven E's that do not yet carry `destination: gate` (13 of them). One command, to be run only if the owner agrees; this review ran nothing of the kind:

```
watermill annotate-finding f-20261027-7ce462 f-20261110-b8a1f0c4 f-20261110-892ae534 f-20261112-8472a03d f-20261113-bbd92e27 f-20261113-a388c9a5 f-20261113-0e743050 f-20261113-45abaad3 f-20261117-cc1f8735 f-20261117-e8775e99 f-20261117-8eb10222 f-20261201-15583e9d f-20261201-715aeee6 --destination gate
```

## 10. Cost, all of it counted

| phase | wall clock | agent-minutes |
|---|---|---|
| A: scope, method, 13 worked examples, slices (one agent) | 9.0 min | 9.0 |
| B1: five slice readers in parallel | 6.1 min elapsed | 24.8 summed (5.2, 4.4, 4.2, 6.0, 5.0) |
| B2: blind reviewer (in parallel with B1) | 5.1 min | 5.1 |
| B3: owner: amendment, table, mutation proof, blind comparison, report, PR | 15 min | 15 |
| review of this PR | not yet run | not counted |
| **total so far** | about 33 min elapsed from the first read to the PR | **about 54 agent-minutes, 0.33 min per finding** |

Token cost: for this agent (the table owner, from the start to the moment of its sign-off record) `watermill agents record` read 133,600 tokens plus 26.5 million cache-read tokens over 110 tool calls and about 33 minutes. The five slice readers and the blind reviewer ran as other agents and their tokens are not readable from here, so the per-finding token cost cannot be given. The gaps between phases (orchestrator turnaround) are not measured and not included.

**Plain extrapolation.** Fixed: the method and its examples (9 min), the blind sample (5 min), the mutation proof (about 7 min, independent of the cell's size), the report (about 10 min). About 31 agent-minutes. Scales with the findings: the readers (0.15 min a finding as run) and the owner's re-check (about 0.1 min a finding as run). So about 31 + 0.25 n agent-minutes: **zimmy-life-tracker 263: about 97; hillel-programming 412: about 134; the factory's own 206: about 83.** Elapsed time is lower because readers run in parallel. Read these as a floor: the readers' 8 to 11 s a finding came from short findings about a small repo and no execution; the owner's check of the readers' work here was shallow (section 4), and a repeat that re-derives each class would cost several times more. Larger repositories also make the code reading per finding longer.

## 11. What made a finding hard (39 of 166 were marked hard)

By tag: `instance-or-rule` 21, `two-claims` 11, `needs-experiment` 3, `claim-vs-code` 2, `other` 2. Three examples:
1. `7545a563`: one finding with two claims (a plain reference per fast path is needed; a changed constant passes unless fingerprints are held). The first is still true, the second was closed by a later gate step. Class S, but half of it is E.
2. `d2e25a2b`: a dated measurement of a configuration the viewer no longer ships but the engine can still build. S ("the code is gone") or P ("a measurement")? Settled by Amendment 1 E.
3. `715aeee6`: a fact about headless Chromium followed by the page rule built on it. Both slice reader and blind reviewer said N; the table says E.

**The one line of structure that would have made most of these easy**: when a finding is recorded, add `holds:` naming the test or gate step that holds it, or `none`, with the fact/rule/measurement/procedure kind it is. The readers spent their time finding whether a check exists; the writer knew.

## 12. Recommendation

- **Go on, but not by the same method on the same terms.** The result is useful and cheap: 62 of 166 are process, crew, tool or environment lessons that no CI check can hold, so "turn every lesson into a check" is mostly the wrong frame for this cell; and the one gap that looks real, 11 findings claiming `gate` with no check, is a graph hygiene problem (annotation) more than a CI problem.
- **Order**: the factory's own 206 first (its findings are mostly crew and tool lessons, so the N/other split is the question, and the code is the one the owner can mutate), then zimmy-life-tracker 263, then hillel-programming 412. Do the cell with the smallest gate first for the same reason claudiverse was first.
- **Change the method first**: (1) fold Amendment 1 into the text so the original and the settled rules read as one; (2) give the readers a rule for the headline-first conflict (B) and for instance-gone lessons (A) before they start; (3) let the readers run existing tests and mutations in a copy, since the E claims are only worth anything once a mutation has been seen to fail, and that proof, not the reading, is the cost; (4) draw the blind sample after the worked examples are chosen, and exclude them; (5) record `holds:` at write time (section 11) so the next triage is a check, not a search.
- Do not annotate the graph from this report without the owner's decision: section 9 is a proposal.

## 13. Not verified (everything here rests on reading alone)

- **The 4 E's outside the mutation** (3 unproven: `20261112-7bc04af5`, `20261112-b28d95ff`, `20261117-caa5c05f`; `038777f3` proven only through `70442d38`'s mutation). Their named assertions exist at the quoted lines; nothing more.
- **Every E's strength against a mutation that was not chosen.** The mutation per E was the reader's, aimed at the assertion; a different break could pass.
- **All C runtimes (0.001 to 0.1 s) and sizes are estimates**; none of the ten was written or run. `8d87e71b` is known to be red on arrival; the others were not tried.
- **The 62 N's, the 33 P's and the 24 S's.** The S commands were re-run; the claims that a lesson "reads true without the gone nouns" (N) or "cannot be built now" (S) are judgements. `pinned_by` for the 9 pinned P's was read, not mutated. "Worth pinning: no" is an opinion.
- **N homes**: 5 of 62 checked against the home's text, the others not.
- **The S evidence for pre-restart findings** is absence at HEAD plus `docs/adr/0001`; the clone is 50 commits deep (to 2026-11-13), so the removal itself was not seen in git history, and `f7416895` (draw() not inside loop()'s try) is by contradiction at the current page, not by history.
- **Cost**: token cost known only for this agent (above), not for the readers or the reviewer; the review of this PR is not yet counted.
- The extrapolation to other cells is arithmetic on one cell; the three other repositories were not looked at.

## 14. Files

- `2026-12-06-claudiverse-triage.jsonl`: the final table, one line per finding (`id`, `class`, `evidence`, class-specific fields, `reader_class`, `class_before_mutation`, `mutation_result`, `blind_class`, `settled_class`, `settled_reason` where they apply). Lines are up to about 1.9 KB.
- `2026-12-06-claudiverse-triage-mutations.jsonl`: the 25 mutations (edit, command, exit code, failing line).
- `2026-12-06-claudiverse-triage-method.md`: the method with Amendment 1 and the recorded seeds (20261206 blind, 20261207 mutation), reusable for another cell. Its paths name a scratch work directory that no longer exists; the scripts it names (`draw.py`, `check_schema.py`) are small and are described in it.
- Every "(the crew's choice)" in the method file is a decision the owner may overrule.
