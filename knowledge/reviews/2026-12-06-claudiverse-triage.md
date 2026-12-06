# Claudiverse triage: every lesson sorted into what a check holds, could hold, or cannot

Bead water-mill-fg5, 2026-12-06. A report: it builds no check, changes no gate and changes no finding. The owner decides from it.
Findings read at water-mill `5d958c3`; claudiverse read at `476c87d` (read-only; a throwaway copy was mutated and deleted).

**How the classes were made, plainly.** The classes are essentially the five slice readers'. Each reader classed its 33 or 34 findings in 4 to 6 minutes (7.6 to 11 s a finding), by reading, and ran no test and no mutation. Millstone (the implementing agent) then wrote Amendment 1 and built the table in about 3 minutes (19:45:52 to 19:48:56 UTC). Its re-check was a script (it re-ran the S lines' `grep`/`ls` commands and located each E's quoted assertion) plus reading, and it changed 7 of the 166 classes. Review changed 1 more (section 4). Only the E's in the mutation sample were tested against the code (section 2). The rest of this report should be read with that in mind.

## 1. The numbers

**Scope is 166 findings, not 140.** 140 findings are claudiverse's own (`cell: claudiverse`). 26 more belong to another cell or to the factory and name claudiverse in `also-in` (stored as `refs.cells`): 25 factory-level and 1 of `watermill-cell-template`. They were judged against claudiverse only, and 19 of the 26 are N (lessons about the crew, the cloud, git or the owner). Three more findings mention the word "claudiverse" in prose with no cell and no `also-in`; they are out of scope. Two of the 140 were already superseded in the graph and are kept, marked.

| class | meaning | slice readers (unedited) | table before the mutation proof | as the PR was opened | **final, after review** | share |
|---|---|---|---|---|---|---|
| E | enforced already | 29 | 29 | 30 | **30** (27 seen to fail under a mutation, 3 unproven) | 18.1% |
| C | checkable, not enforced | 9 | 10 | 10 | **10** | 6.0% |
| P | a fact about how the code behaves | 33 | 33 | 33 | **32** | 19.3% |
| N | not checkable in CI | 62 | 63 | 62 | **63** | 38.0% |
| S | stale | 26 | 24 | 24 | **24** | 14.5% |
| D | duplicate | 7 | 7 | 7 | **7** | 4.2% |

The review moved one line, `f-20261110-e6631d03`, from P to N so that Amendment 1 B is applied the same way to every finding it covers (section 4). Of the 30 E's, 26 were mutated and their named check failed (25 in the sample, 1 post hoc). `038777f3` rests on the same check and the same mutation as `70442d38`. That makes 27 seen to fail. The other 3 were never mutated (section 2).

Headline numbers, plainly:
- **Mutation proof: 15 of 15 official E's failed under their named check; 25 of 25 including the ordered extension.** One more (post hoc) also failed. None survived, none failed elsewhere. Review re-ran 7 of them in its own copy, and all 7 failed as named. Review also tried a different break of the same lesson for 3 of them: **1 of 3 survived the whole suite** (`715aeee6`, held only by a source string). See section 2, which also says why the proof is weaker than it sounds. After the merge the master session tried one more alternative break and it survived too: **2 of 4 alternative breaks survived, both of them on E's held only by a source-text pin** (section 2a).
- **Blind agreement: 26 of 30 against the final table's class before settlement, 25 of 29 without the one worked example that was in the blind sample.** Two independent readers (slice reader against the blind reviewer): 26 of 30.
- **Only 10 of 166 findings are checks that could be built and are not (6%). Nine would go in claudiverse's gate, and by estimate they would add about 0.23 s to a gate of about 82 s.** None of the ten was written or run, so that runtime is an estimate. More than a third of the graph's lessons about claudiverse (63 N, 38%) are process or environment that CI cannot see. Another 34% (P 32, S 24) are facts or are stale. The sample of 24 suggested about a third checkable; here 40 of 166 (24%) are checkable. 30 of those 40 are already enforced, 27 of them seen to fail under a mutation and 3 unproven.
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

- **k = 15 of 15 failed as named; with the extension 25 of 25.** Read beside it: of 4 alternative breaks of the same lessons, 2 survived (section 2a). No E turned into a C, none needed a different check, none "failed elsewhere". By the exact one-sided 95% lower bound (0.05^(1/n)), at least 82% (15 of 15) or 89% (25 of 25) of E's bite under their reader's own mutation. That bound is about the reader's chosen mutation, not about every break of the lesson (see review's alternatives below). Of the 30 E's, 25 were mutated; 1 more (`70442d38`) was mutated post hoc, outside the sample, and failed as named; the same mutation covers `038777f3`; **3 are unproven** (`20261112-7bc04af5`, `20261112-b28d95ff`, `20261117-caa5c05f`).
- **Why this is weaker than it sounds.** The mutation for each E was written by the slice reader who found the assertion, so it is the edit that assertion was found to catch. A kill proves the check can see that one break, not every break: `303101fd`'s reader noted that `main()`'s pass-through of `compare()`'s exit code is not pinned, and a mutation of `main()` would survive. Seven of the 25 mutations are edits of `view.html` met only by a source pin (a pin is a string, so any edit that removes the string fails it); an eighth `view.html` edit, `e8775e99`, is met by the Node simulation of the pour loop, which is behaviour. (Corrected after the merge: this sentence said eight.) The proof says the 25 pins and tests are alive; it does not say the lessons they hold are fully guarded.
- `7ce462` is held by a water-mill check (`watermill validate`). It was mutated in a throwaway copy of water-mill whose registry pointed at the mutated claudiverse copy: `REFUSED -- registry calls this project 'claudiverse' but its contract ... says 'watermill-cell-template'`; unmutated the same command exits 0.
- **Raw evidence.** 24 of the 25 sample results are in the run's raw files (`mut_raw_*.json`, in the scratch directory, not kept), each with exit 1 and `restored_clean` true. The 25th, `7ce462`, was run by hand in the two-repository copy, and its only record is its line in `-mutations.jsonl`. Review reproduced it (below).
- **Review's re-run** (sluice, in its own throwaway copies of claudiverse at `476c87d` and of water-mill on this branch, never in `/home/user/claudiverse`). It drew 6 of the official 15 with `random.Random(20261208).sample(sorted(official_15), 6)` and got `3157a416`, `60e6bba5`, `8eb10222`, `7ce462`, `715aeee6`, `ec8c706f`. It added `5455df0c`, the only official E whose check is the fingerprint gate step, because the draw had none. For all 7, the unmutated check passed, the mutated check failed, and the failing assertion was the named one (`tests/test_species.py:91`, `tests/test_view.py:993`, `tests/test_view.py:1364`, `tests/test_fingerprints.py:216`, `tests/test_space.py:237`, and the fingerprint step's line `viewer/pour air, erase: these arrays differ from the base: ['rng']`). `watermill validate claudiverse` exited 0 before the edit and 1 after it, with the REFUSED line quoted below. No collection or import error occurred. After each run the file was restored, `git status --short` was empty and `__pycache__` was deleted.
- **Does each mutation break the lesson, or only the assert?** Five of the 7 break the lesson itself: `60e6bba5` (the own kind takes another species' value), `3157a416` (an undeclared move becomes a note), `ec8c706f` (the first-order lift instead of the exact one), `5455df0c` (an extra draw in the share rule) and `7ce462` (the stale contract name). Two only delete or rewrite the string a source pin looks for: `8eb10222` (`dirty = true` unconditional, against a pinned line) and `715aeee6` (the believed-box condition deleted). They prove the pin exists, which is the bead's bar, and no more.
- **A different break of the same lesson, chosen by review, for 3 of them** (the honest strength number). (1) `60e6bba5`: the own kind's value rounded to float32 (`+ [float(np.float32(own))]`) was caught by the named test. (2) `3157a416`: a run whose only moved array is `rng` treated as declared (`or which == ["rng"]` in `judge`) was caught, but by `test_a_tree_whose_share_rule_draws_once_too_often_is_caught_in_the_pour_of_air`, not by the named check. (3) `715aeee6`: the page used the device-pixel box whether believed or not (`pixels: boxes && boxes.length ? ...` in place of `pixels: believed ? ...`). That one **survived the whole suite (827 passed)**, because the pin checks that the condition's text is present, not that it is used. **1 of 3 survived.** Three is too few for a bound. The result says that a source pin's E holds the text, not the behaviour.
- `5455df0c` goes red in `python tests/fingerprints.py --compare HEAD` (run `viewer/pour air, erase`, array `rng`), not in a pytest test; `b8a1f0c4` moved the `dense/*` runs (the run the reader predicted, `3d/pile`, is not among the lines kept); `a388c9a5` fails on the source pin (`substring not found` at `tests/test_view.py:1311`), not in the Node simulation.

## 2a. The master's spot-check (added after the merge, 2026-12-06)

This section was added in the docs pull request that carries the LANDED lines. The check below is the master session's, as it reported it to the crew; the crew did not re-run it. The count of source-pin E's at the end is the crew's.

- **Six lines re-read.** The master drew six lines of the table with `random.Random(4242)` (two E, and one each of C, N, S, P) and read each against claudiverse at origin/main. All six classes hold.
- **The two E's, broken by the master in a copy.** `8472a03d` (a comment containing "balls") failed its named test. `15583e9d` (a ResizeObserver must not size the canvas) failed its named test under the reader's break (`fit(` inside the observer), and **passed all 133 tests of `tests/test_view.py` under a different break of the same lesson** that the master chose (`canvas.height = ...` inside the observer): the pin names `fit(`, `draw(` and `canvas.width`, not `canvas.height`.
- **Alternative breaks, all four that were tried.** Review tried three (section 2) and the master one. **2 of 4 survived.** The two tried on E's whose check is behaviour were caught (`60e6bba5` by the named test, `3157a416` by a different test). The two tried on E's held only by a source-text pin both survived (`715aeee6`, `15583e9d`). Four is too few for a rate. What it shows is the pattern: a source pin fails when its string is edited and says nothing about a break that leaves the string alone.
- **How many of the 30 E's rest only on a source-text pin of `view.html`: 8** (the crew's count, made by reading each E's named assertion in the table; it is a count of what the assertion is, not a test of it). They are `2d880ef5` (`"setPointerCapture" not in page`), `892ae534` (`"floor + CLICK_HEIGHT" in aim`), `8472a03d` (`"balls" not in page`), `a388c9a5` (the one line after the full-box break is the wait; its second named test is also string asserts over the page), `8eb10222` (the `setMarker` lines), `15583e9d` and `715aeee6` (strings in `watchSize`), and `caa5c05f` (`"mode = next;\n  showMode();" in page`; one of the 3 unproven E's). For `8472a03d` the lesson is itself about the page's text, so the pin is the lesson and not a stand-in for behaviour. That leaves **7 E's where a string stands in for behaviour**, of which 2 have been shown to pass a break of the lesson and 5 have not been tried. The other 22 E's are held by a test of behaviour, the fingerprint step or `watermill validate`.
- **What this does to the headline.** "30 enforced, 27 seen to fail" stays true as a statement about the named checks. As a statement about the lessons, read it as 22 held by behaviour (20 of them seen to fail under a mutation, 2 unproven: `7bc04af5`, `b28d95ff`), 1 text rule held by a text pin, and 7 held by a string that a different edit can get past.

## 3. The blind comparison

30 findings drawn with `Random(20261206)`; a reviewer classed them without seeing the table (`blind/sluice-30.jsonl`, 5 minutes). Millstone opened it only after `table-v1.jsonl` was hashed (the file times agree: the blind file was written at 19:43:22 and the table at 19:48:46, then hashed at 19:48:56; that order is what the times show, nothing more). Review recomputed the draw and it reproduces `blind-30.jsonl` byte for byte.

- **Agreement with the table (v1): 26 of 30 (87%).** `f-20261110-2d880ef5` is a METHOD worked example and was in the blind sample (the method said none was; the reviewer noticed). Without it, 25 of 29 (86%). `1fbac8a4` is also named in METHOD (as one of a cluster, not classed there) and both agreed on it, so 25 of 28 if it is dropped too. Amendment 1 (written before the blind read) names `038777f3`, `70442d38` and `8e955b9d` as examples of "not D"; the reviewer had read the method before that amendment existed.
- **Reviewer against the slice readers' unedited classes: 26 of 30.** That is the two-independent-readers number.
- **Confusion pairs (table class, reviewer class): N/C 1 (`edd44f`), N/S 1 (`f75371`), N/E 1 (`038777f3`), E/N 1 (`715aeee6`).** There is also one reader/reviewer disagreement the table resolved the reviewer's way: `d6fb816a` (reader S, table and reviewer P).
- **All five disagreements are on Amendment 1's topics**: the reviewer worked from the original method, so A (an instance gone: N or S, `f75371`), K (a rule with nothing to apply to, `edd44f`), B (a third-party fact then a rule, `715aeee6`), C (a rule about tests whose pair of stages is enforced, `038777f3`) and E (a dated measurement, `d6fb816a`) are exactly where the method needed saying more. They are not scattered; they are the method's holes. That millstone wrote the amendment from the readers' own divergence, and the blind reviewer then diverged in the same places, is evidence the holes were real and not evidence the amendment is right.
- **Settled:** `038777f3` to **E** (the reviewer was right: its headline is a rule about what the code must do, enforced for the one pair of stages, and the instance's mutation failed); `715aeee6` stays **E** (the page rule is pinned and the mutation proof failed as named; the environment fact in its first clause is a legitimate reason for N, so confidence medium); `edd44f` stays **N** (a check on a glossary with no `_Avoid_` list is vacuous); `f75371` stays **N** (the np.float64 rule is still usable); `d6fb816a` stays **P**. Each is a field (`settled_class`, `settled_reason`) in the table.
- **The reviewer on these settlements** (written by the reviewer, after the blind read was sealed). `038777f3` and `d6fb816a` agree. `edd44f` (N by Amendment 1 K) and `f75371` (N by Amendment 1 A) were settled against the reviewer. The reviewer accepts both under the amended rules, which did not exist when it classed them. The reviewer's C and S were right under the original method, and that is where the amendment was needed. `715aeee6` was settled against the reviewer as E by Amendment 1 B. The reviewer accepts E by the letter of the method, with one standing reservation. Review's own alternative mutation (the page uses the device-pixel box without its check) passes all 827 tests. The E therefore holds a string, not the page's behaviour, and its confidence should stay medium. No settlement is forced. The one standing disagreement is that reservation, plus `2804ffde` (section 4).

## 4. What changed after the slices (so a later cell can see the method learning)

Five slice readers worked in parallel from the method, ran no test and took 7.6 to 11 seconds a finding. They met 15 gaps (A to O) and settled them privately in different ways. **Amendment 1** in the method file settles each once, *before* the final table, without rewriting the original text. Millstone then built the table from all 166 lines in about 3 minutes, using a script plus reading (not a second classification):
- **7 lines changed class** against the readers' unedited classes (`reader_class` is kept beside `class`): S to P 2 (`d2e25a2b`, `d6fb816a`: the engine can still build the measured configuration), E to N 1 (`de354654`: a test-writing lesson), P to N 1 (`377b536f`: a numpy fact and the rule drawn from it), P to C 1 (`8097433a`: an unpinned one-line setting that makes the page run at three times the frame rate), N to E 2 (`715aeee6` by Amendment 1 B, `038777f3` after the blind read). Another 10 lines lost a second class (`also`) that Amendment 1 removed.
- Re-run before the table was frozen: every `grep` and `ls` in the S lines (31 commands, all as claimed); every E's named test exists and its quoted assertion is at the quoted line (all 29 E lines of the table before settlement, two false alarms from line wrapping); `from_failure` recomputed from `kind` and `root_cause` for all 166.
- Not changed, and said so: millstone did not re-derive each reader's reasoning for the 62 N's, the P's or the S's beyond those commands and the reading. The table is the readers' work with 7 edits, an amended method, and a mutation proof of the E's. It is not a second full independent classification.
- **Changed in review.** The reviewer checked Amendment 1 against every finding the reader notes list under topics A, B, C, E and F (36 ids). Topic B was not applied uniformly. `377b536f` (a numpy fact, then a rule) and `8097433a` (a standard-library fact, then a rule) were classed by the rule, but `e6631d03` (any sort gives one order over distinct keys, so the default sort may be used, *but say in a comment why the keys are distinct*) stayed P. Its rule is a code-review rule no program can see, so by B it is **N** (`other:CODING_STANDARDS.md`, also P). The line carries a `review_change` field. `bbd92e27` keeps its class, but its `also` moved from N to P, since B puts the third-party fact in `also` as P. The other ids of A, C, E and F carry the class their rule gives. Two calls in topic A are close, and the reviewer left them: `15975d1d` is S because its remedy, a copy of the draw path, is gone, while `f75371` is N because its remedy, an assertion over a payload, still applies. `2f84ef09` is C rather than N under topic C, because a mechanical check (no skip in `tests/`) can see the next violation, as 3.C allows.
- **Review's spot-check of lines it had not seen.** The reviewer drew 15 of the 136 findings outside the blind sample: 2 from each of N, P, S, C and D, then 5 from the rest, each draw with `random.Random(20261209)` over the sorted ids. The ids are `e7317e55`, `a3c2fcc1`, `2804ffde`, `c2414b27`, `851e32`, `fb269a4e`, `2f84ef09`, `8097433a`, `6ed54b50`, `abfc86db`, `8472a03d`, `87841c8e`, `76473bd6`, `230cd7e6` and `0139bd6c`. The reviewer re-derived each against the code and the amended method, and would change **1 of 15**: `2804ffde` (bit-identity holds only on one machine; hashes from one machine fail on another), from P to N, at low confidence, because it measures the environment (3.P puts a measurement of the environment in N). It is not changed in the table and stands as a disagreement.

## 5. C: what could be built (10 findings, ranked)

All ten, ranked by whether the lesson came from a real failure (kind `failure` or cause `gate-hole`), then by cry-wolf risk, then by size. Only 2 of the 10 come from a failure. **9 of the 10 go in claudiverse's gate and add about 0.23 s in total (estimated, not measured: each is a text read or a few asserts); 1 is a water-mill test and adds nothing to claudiverse.** Claudiverse's full suite was 82.4 s measured on this run (827 tests), under the two-minute limit with the whole list added. **4 are one-line pins, 6 need real work.** 5 risk low, 5 medium, none high.

| # | finding | from failure | risk | kind | lines | s | size | what |
|---|---|---|---|---|---|---|---|---|
| 1 | `20261027-505f87` | yes | low | text-pin | 6 | 0.01 | one-line pin | Read Makefile and assert `.SHELLFLAGS` is set with `--norc` before `-eu`. |
| 2 | `20261117-e9e73ea6` | yes | medium | test | 12 | 0.01 | real work | Assert findings_waived is False for a handoff whose bolter section says 'Findings: none -- no blocking finding' and whose Tailrace section says NEEDS_MANUAL, and True only when the lander's own Findings line waives. |
| 3 | `20261110-8097433a` | no | low | text-pin | 1 | 0.001 | one-line pin | Assert `view.Handler.wbufsize == -1 and view.Handler.disable_nagle_algorithm is True`. |
| 4 | `20261028-0a9da6` | no | low | test | 5 | 0.01 | real work | Call collisions.candidate_pairs (and overlapping_pairs) with all radii 0.0 and assert ValueError matching 'radius must be > 0', so the grid's refusal of a zero cell size cannot be removed silently. |
| 5 | `20261028-8074b8` | no | low | text-pin | 6 | 0.01 | real work | Read every file in tests/invariants/ and assert none mentions `PRESETS`, so a fenced invariant always spells out its own Config. |
| 6 | `20261201-2f84ef09` | no | low | test | 15 | 0.1 | real work | Parse every file under tests/ and assert none calls or decorates with pytest.skip, pytest.mark.skip, skipif, importorskip or xfail. |
| 7 | `20261113-9298fc5a` | no | medium | text-pin | 1 | 0.001 | one-line pin | In the noteSpeed slice of view.html assert that `samples = []` appears exactly once (the cleared-box reset), so a reset on a gap between replies cannot be added unseen. |
| 8 | `20261113-4a217d79` | no | medium | text-pin | 1 | 0.001 | one-line pin | In the pointerdown slice of view.html assert `canvas.focus(` appears. |
| 9 | `20261113-438d025e` | no | medium | test | 4 | 0.05 | real work | After the short corner batch (seed 3, air's mix), assert the per-gas counts of the particles added equal the counts of `_share_out(added)` on a fresh box, so gases named before placing cannot pass. |
| 10 | `20261109-8d87e71b` | no | medium | test | 30 | 0.05 | real work | Collect the NAME of every `# --- anchor: NAME` comment in World.step and assert each (by a small name-to-word table) appears in the step docstring, the module docstring and the CONTEXT.md Step entry. |

Notes: `505f87` says `destination: gate` and nothing fails if the `--norc` flag goes. `8d87e71b` would be red the day it is added (the `World.step` docstring omits `ground` and `reactions`), so it ships with two doc fixes. `e9e73ea6` is a defect in water-mill's `landed.py` (a reviewer's routine "Findings: none" line waives a bead), not a claudiverse check. There are no P findings that are worth pinning and unpinned except the one moved to C (`8097433a`).

## 6. N: where the rest belongs

63 findings (62 as the PR was opened, plus `e6631d03` moved in review). By home:

| home | findings |
|---|---|
| `crew-agents` | 30 |
| `runbook` | 13 |
| `other:CODING_STANDARDS.md` | 7 (one moved here in review, `e6631d03`) |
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

- `20261027-505f87` class C: destination says gate, but `grep -rn 'SHELLFLAGS\|norc' tests/` is empty and tests/test_makefile_shell.py (named in refs) does not exist; Makefile line 9 holds the flag and nothing fails if it goes (CI's runner never reads the bashrc).
- `20261028-6ba213` class S: The chemistry-front tuning it records belongs to the pre-restart universe; destination says gate, but the gate file it names is gone.
- `20261028-497557` class S: destination says gate, but the gate it describes (a radius-from-click test over a heat field) is gone with tests/test_fronts.py and claudiverse/metrics.py; the restarted engine has no ambient temperature grid and no spontaneous reaction away from a collision.
- `20261028-119bb0` class S: destination says gate, but the cold-mix gate, the reverse-reaction tuning and K0 are all gone with tests/test_fronts.py.
- `20261029-b2d275e5` class S: The rate-constant gate it describes (k0*exp(-ea/T), r_react, a cold run) belonged to the pre-restart chemistry; the general part (a run expecting ~0 events cannot gate a rate) is a test-writing lesson, so N is the second class. destination says gate; no such check exists now.
- `20261029-fbf3b8ed` class S: About Body fields (damping, harvest_rate) and add_body, which are gone. destination says gate; no such check exists because the code does not. What survives is a different mechanism: World.step refuses a non-finite result (world.py:43; tests/invariants/test_finite.py:85 test_a_force_returning_non_finite_refuses_the_step_and_changes_nothing).
- `20261029-ba32e295` class S: About the RuleBrain survival gate of the pre-restart Phase 2; brains, heater and the test are gone. destination says gate; the gate it names does not exist.
- `20261110-7b96c296` class P: Describes what two opt-in settings do to a pile; changing settling is a legitimate design change (docs/adr/0002), so P not E although destination says gate. tests/test_settling.py:105-108 pins bounds (`assert speed < 0.05`, `assert overlap < 0.12`), not the 2% and 0.03 (METHOD.md P example 1, lines re-read).
- `20261110-f3eef045` class D: The failure (7% of an elastic gas's energy lost in 20 s) whose rule and fix are f-20261110-8a29a68b, recorded in the same minute; the 7% is also in the docstring of tests/test_species.py::test_an_elastic_gas_on_hills_under_gravity_keeps_its_energy (lines 163-167). A reader with only 8a29a68b loses nothing to act on.
- `20261112-7afb98bb` class P: A fact about the default bounce, written in claudiverse/terrain.py:56-59 and docs/adr/0006 line 26; destination says gate, but no test asserts that the default bounce rewrites a clear sphere's velocity. What is tested is the other side (tests/test_terrain_cutoff.py:144-145: with a cut-off a clear sphere is untouched) and the default being off (claudiverse/config.py:251 `ground_cutoff: float | None = None`); the fingerprint run '3d/hills friction settling' would move if the default bounce changed.
- `20261112-8290dc3a` class N: destination says gate; no check found that fails for an oracle that spells its arithmetic differently. The lesson lives in a comment (tests/test_terrain_cutoff.py:35-38, `counts = square <= reach * reach`) and the edge is exercised by test_the_ground_with_a_cutoff_equals_the_oracle_exactly_at_the_reach_and_on_cell_edges (:102). Premise reproduced outside the repo: numpy 2.5.3 scalar x ** 2 != x * x for 54 of 60,000 reach values, and never for arrays. Whether :102 goes red if the oracle is reverted to `reach ** 2` was not run (about 420 hill reaches in that test, so under one expected to differ); if it does, this is E for the one oracle.

## 9. For the owner (not run): destinations for the proven E's

The proven E's that do not yet carry `destination: gate` (13 of them: the 17 E's without it, less the 3 unproven and `038777f3`, which is proven only through `70442d38`'s mutation). One command, to be run only if the owner agrees; this review ran nothing of the kind:

```
watermill annotate-finding f-20261027-7ce462 f-20261110-b8a1f0c4 f-20261110-892ae534 f-20261112-8472a03d f-20261113-bbd92e27 f-20261113-a388c9a5 f-20261113-0e743050 f-20261113-45abaad3 f-20261117-cc1f8735 f-20261117-e8775e99 f-20261117-8eb10222 f-20261201-15583e9d f-20261201-715aeee6 --destination gate
```

## 10. Cost, all of it counted

| phase | wall clock | agent-minutes |
|---|---|---|
| A: scope, method, 13 worked examples, slices (one agent) | 9.0 min | 9.0 |
| B1: five slice readers in parallel | 6.1 min elapsed | 24.8 summed (5.2, 4.4, 4.2, 6.0, 5.0) |
| B2: blind reviewer (in parallel with B1) | 5.1 min | 5.1 |
| B3: millstone: amendment, table, mutation proof, blind comparison, report, PR | 15 min | 15 |
| **up to the PR** | about 35 min elapsed (19:28 to the PR at 20:03) | **53.9 agent-minutes, 0.32 min per finding** |
| review: bolter (standards) | 2.5 min | 2.5 |
| review: sluice (spec: draws checked, 7 mutations re-run and 3 alternatives, 15-line spot-check, recount, fixes) | 13.6 min | 13.6 |
| **total with review** | | **70.0 agent-minutes, 0.42 min per finding** |

Token cost: for millstone (the implementing agent, from the start to the moment of its sign-off record) `watermill agents record` read 133,600 tokens plus 26.5 million cache-read tokens over 110 tool calls and about 33 minutes. The five slice readers and the blind reviewer ran as other agents and their tokens are not readable from here, so the per-finding token cost cannot be given. The gaps between phases (orchestrator turnaround) are not measured and not included.

**Extrapolation (arithmetic on one cell, not a measurement of the other three).** The PR as opened gave 31 + 0.25 n agent-minutes. That formula did not reproduce claudiverse itself: 31 + 0.25 × 166 = 72.5, against the 53.9 measured. It had two faults. Its fixed part counted the mutation proof (7 min) and the report (10 min) separately, although all of B3 took 15 min. And its 0.1 min a finding for millstone's re-check matches no measurement: the re-check took about 3 minutes, 0.02 min a finding. The figures below come from the measured phases instead.
- Per finding: the readers, 24.8 / 166 = 0.149, plus the re-check, 3 / 166 = 0.018, so **0.17 min**.
- Fixed: phase A 9.0, plus the blind read 5.1, plus the rest of B3 (15 − 3 = 12), so **26.1 min**.
- Check: 26.1 + 0.167 × 166 = 53.8, which is claudiverse's measured total.

On that basis the other cells would take **zimmy-life-tracker 263: about 70; hillel-programming 412: about 95; the factory's own 206: about 61 agent-minutes**. Add the review each time, about 16.1 min here, which grows with how much the review re-derives. Elapsed time is lower, because the readers run in parallel.

The figures assume:
1. The readers keep claudiverse's 7.6 to 11 s a finding. But 39 of claudiverse's 166 findings (23%) predate the restart of 2026-11-09 and were quick S or N, and the other cells were never restarted, so they may have few such findings.
2. The re-check stays a script plus reading, as shallow as it was here.
3. The mutation proof stays at 15 to 25 mutations, whatever the cell's size.
4. The cell's code is about as quick to read as claudiverse's small tree.

Read the figures as a floor: a re-check that re-derives each class, or readers that run tests, would cost several times more.

## 11. What made a finding hard (39 of 166 were marked hard)

By tag: `instance-or-rule` 21, `two-claims` 11, `needs-experiment` 3, `claim-vs-code` 2, `other` 2. Three examples:
1. `7545a563`: one finding with two claims (a plain reference per fast path is needed; a changed constant passes unless fingerprints are held). The first is still true, the second was closed by a later gate step. Class S, but half of it is E.
2. `d2e25a2b`: a dated measurement of a configuration the viewer no longer ships but the engine can still build. S ("the code is gone") or P ("a measurement")? Settled by Amendment 1 E.
3. `715aeee6`: a fact about headless Chromium followed by the page rule built on it. Both slice reader and blind reviewer said N; the table says E.

**The one line of structure that would have made most of these easy**: when a finding is recorded, add `holds:` naming the test or gate step that holds it, or `none`, with the fact/rule/measurement/procedure kind it is. The readers spent their time finding whether a check exists; the writer knew.

## 12. Recommendation

- **Go on, but not by the same method on the same terms.** The result is useful and cheap: 63 of 166 are process, crew, tool or environment lessons that no CI check can hold, so "turn every lesson into a check" is mostly the wrong frame for this cell; and the one gap that looks real, 11 findings claiming `gate` with no check, is a graph hygiene problem (annotation) more than a CI problem.
- **Order**: the factory's own 206 first (its findings are mostly crew and tool lessons, so the N/other split is the question, and the code is water-mill's own, which the crew can mutate in a copy without a second repository), then zimmy-life-tracker 263, then hillel-programming 412. Do the cell with the smallest gate first for the same reason claudiverse was first.
- **Change the method first**: (1) fold Amendment 1 into the text so the original and the settled rules read as one; (2) give the readers a rule for the headline-first conflict (B) and for instance-gone lessons (A) before they start; (3) let the readers run existing tests and mutations in a copy, since the E claims are only worth anything once a mutation has been seen to fail, and that proof, not the reading, is the cost; (4) draw the blind sample after the worked examples are chosen, and exclude them; (5) record `holds:` at write time (section 11) so the next triage is a check, not a search.
- Do not annotate the graph from this report without the owner's decision: section 9 is a proposal.

## 13. Not verified (everything here rests on reading alone)

- **The 4 E's outside the mutation** (3 unproven: `20261112-7bc04af5`, `20261112-b28d95ff`, `20261117-caa5c05f`; `038777f3` proven only through `70442d38`'s mutation). Their named assertions exist at the quoted lines; nothing more.
- **Every E's strength against a mutation that was not chosen.** The mutation per E was the reader's, aimed at the assertion; a different break could pass. Review tried 3 such breaks, and 1 passed the whole suite (`715aeee6`, section 2).
- **All C runtimes (0.001 to 0.1 s) and sizes are estimates**; none of the ten was written as a test or timed. Review checked each against today's code for "red on day one":
  - `8d87e71b` would be red (the `World.step` docstring omits `ground` and `reactions`).
  - `e9e73ea6` would be red until `watermill/landed.py` is fixed, by design.
  - `0a9da6` and `438d025e` would be green: review ran each check's body against `476c87d` in its copy. Zero radii raise `radius must be > 0 everywhere` from both broad-phase entry points, in 2D and in 3D. The seed-3 corner batch places 49, and its gases match `_share_out(49)` on a fresh box (N2 38, O2 10, Ar 1).
  - `505f87`, `8074b8` (`PRESETS` still exists in `claudiverse/config.py`, so the check is not vacuous), `8097433a`, `9298fc5a`, `4a217d79` and `2f84ef09` would be green by reading.
  - The risk ratings were re-read and none was changed.
- **The 63 N's, the 32 P's and the 24 S's.** The S commands were re-run; the claims that a lesson "reads true without the gone nouns" (N) or "cannot be built now" (S) are judgements. `pinned_by` for the 9 pinned P's was read, not mutated. "Worth pinning: no" is an opinion.
- **N homes**: 5 of 63 checked against the home's text, the others not.
- **The S evidence for pre-restart findings** is absence at HEAD plus `docs/adr/0001`; the clone is 50 commits deep (to 2026-11-13), so the removal itself was not seen in git history, and `f7416895` (draw() not inside loop()'s try) is by contradiction at the current page, not by history.
- **Cost**: token cost known only for millstone (above), not for the readers or the reviewers. The review's minutes are counted in section 10.
- The extrapolation to other cells is arithmetic on one cell; the three other repositories were not looked at.

## 14. Files

- `2026-12-06-claudiverse-triage.jsonl`: the final table, one line per finding (`id`, `class`, `evidence`, class-specific fields, `reader_class`, `class_before_mutation`, `mutation_result`, `blind_class`, `settled_class`, `settled_reason` where they apply). Lines are up to about 1.9 KB.
- `2026-12-06-claudiverse-triage-mutations.jsonl`: the 25 mutations (edit, command, exit code, failing line). `command` is run from the claudiverse copy's root with that copy's interpreter (`.venv/bin/python`). The PR as opened dropped the interpreter from it, and review restored it. `7ce462`'s command names the run's scratch copy of water-mill (`mut/water-mill/bin/watermill`).
- `2026-12-06-claudiverse-triage-method.md`: the method with Amendment 1 and the recorded seeds (20261206 blind, 20261207 mutation), reusable for another cell. Its paths name a scratch work directory that is not kept. The scripts it names (`draw.py`, `check_schema.py`) were in that directory and are not committed, but each draw is given there in full (a seed and one `random.Random(...).sample` call), so it can be reproduced without them.
- Every "(the crew's choice)" in the method file is a decision the owner may overrule.
