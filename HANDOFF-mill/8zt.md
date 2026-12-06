# Handoff -- water-mill-8zt

## Millstone (2026-12-06)

**Where things stand.** Branch `claude/8zt-cloud-wm-attach`, PR opened by the
single push. `make verify` green on the head (942 passed, "verify passed").
`watermill validate` prints no warning (the REFUSED/NOT CHECKED lines are
projects with no checkout in this container, as on main). Not blocked. Changes:
`docs/AI.md` section 8 (new bullet, new subsection with the paste paragraph),
one test in `tests/test_cli_recall.py`, this handoff, one agent-run record
(recorded without `--pr`: the PR number is unknown before the one push).

### Proof, from the cell (cwd /home/user/claudiverse, `WM=/home/user/water-mill`)

Setup the orchestrator did (full record in its scratchpad `setup-record.md`):
`add_repo` read access -> colon check printed nothing -> `git clone --depth 1`
-> `register_repo_root` -> `scripts/cloud-setup.sh` from water-mill (exit 0, 6.8 s;
it also built claudiverse's beads database) -> `make install` in the cell.

```
$ "$WM/bin/watermill" recall "what breaks the fingerprint gate" --cell claudiverse
f-20261201-5455df0c  [measurement] claudiverse 2026-12-01  The fingerprint gate had a hole a mutation showed: ...
f-20261117-303101fd  [lesson] claudiverse 2026-11-17  Tests of a gate script must pin its exit code end to end ...
f-20261113-438d025e  [lesson] ...
f-20261117-cc1f8735  [lesson] ...
f-20261117-7b3122fb  [lesson] ...
... 20 more match. Narrow the query, or open one with detail(id).
exit 0
$ "$WM/bin/watermill" recall --detail f-20261201-5455df0c --cell claudiverse
(kind measurement, provenance judged, "mechanised as: gate", refs tests/fingerprints.py, claudiverse-88u) exit 0
$ "$WM/bin/watermill" agents whoami
wm-run-266b05c5c81a        exit 0
$ "$WM/bin/watermill" review --lag
The mill landed these and the graph has not heard of them; 1 past the 2-day grace.
- claudiverse-6ng.2 [claudiverse] landed 2026-11-09: /home/user/claudiverse/brain/handoffs/mill/6ng-2.md
Checkout not found, so not checked: zimmy-life-tracker, zim-dashboard-demo-cell-1b, cheme-solver, hillel-programming, watermill-cell-template
exit 0
```
After all of these, `git status --short` in water-mill and in the cell printed
nothing, and `/home/user/water-mill/runs` does not exist: the CLI reads write nothing.

### Which command writes what (read in code, then run in a throwaway)

- `recall`, `recall --detail`, `agents whoami`, `review --lag`: no write.
  `usage.record` (`runs/recall.jsonl`) is called only from the MCP tool
  (`watermill/mcp.py`), not from `cmd_recall`.
- `remember` (and `confirm`, `supersede`, `annotate-finding`): `knowledge/findings.jsonl`
  in `factory_root()`, which is the directory `bin/watermill` lives in, never the
  cwd. Run in a throwaway clone (since deleted) with cwd = the cell:
  `f-20261206-edcacc0e  [lesson] claudiverse  2026-12-06`, and then that clone's
  `git status` showed ` M knowledge/findings.jsonl`, +1 line. The real checkout's
  `git status` stayed empty. `remember --cell` checks only that the name is
  registered in `projects.yaml`; it does not use the path.
- `agents record`: `knowledge/agent-runs/<role>-<bead>-<hash>.jsonl` in the repo of
  the **cwd** (not `$WM`). It found this session's transcript (`--transcript auto`,
  `transcript_located=True`), so recording works in a cloud session.

### What was tried and did not work

- My probe `agents record` was run from the cell as cwd with the throwaway `$WM`, so
  it wrote `knowledge/agent-runs/millstone-claudiverse-probe-*.jsonl` into the real
  claudiverse clone. I noticed from `git status`, deleted the whole new
  `knowledge/` directory there, and confirmed the cell clean. Nothing was
  committed or pushed; the container is read-only attached anyway.
- `--depth 1` clone breaks claudiverse's fingerprint gate (orchestrator found it);
  `git fetch --depth=50 origin main` fixes it. It is a property of the cell's gate
  and not of the water-mill clone.
- Whether `bin/watermill` needs `.venv`: a fresh clone of water-mill, no `.venv`,
  run with `PYTHONNOUSERSITE=1` from the cell, worked: `/usr/bin/python3` here has
  PyYAML in `/usr/lib/python3/dist-packages`. That is a fact about this image, not a
  guarantee (CLAUDE.md says CI's python has none), so the paste paragraph still runs
  `cloud-setup.sh`.
- `cloud-setup.sh` from the cell: cells do not carry it (`claudiverse/scripts` has only
  `beads_merge.py`), so it is run from water-mill. Its sibling scan uses the
  script's own location, so layout is `<parent>/water-mill` + siblings under
  `/home/user`. `tests/test_cloud_setup.py` already covers that scan; the `$WM`
  resolution itself is a convention in the agent definitions and `bin/watermill`
  finds the graph from its own path, so there is no setup-script behaviour left to pin.
- The one test I added (`test_recall_from_a_cell_checkout_reads_the_factory_graph_and_writes_nothing`)
  passes without any code change: it pins existing behaviour (cwd-independent graph,
  no write in the cell, no `runs/recall.jsonl` line). So there is no red run to show;
  the PR is docs plus a characterisation test.

### Recommendation (point 2)

Recall only. Writes with `access: "read"` stay in the container and vanish, so
the crew writes lessons in the handoff and ends `Findings: NEEDS_MANUAL`; the
master files them. The push alternative is described in AI.md section 8.

### Decisions the bead did not make (the crew's choice)

- No edit to `canon/workshop/CLAUDE.md`: the workshop folder is laptop-only
  (`sync_workshop` skips in the cloud) and is a non-git folder written directly,
  so a cloud master never reads it; editing canon would also change what
  `watermill sync workshop` writes. The owner may still want the one line below there.
- Registered the record without `--pr`.

Line the owner could add to `canon/workshop/CLAUDE.md` if wanted:
"A cloud crew session started by a master has no `$WM` unless the master attaches
water-mill read-only; the paragraph is in water-mill `docs/AI.md` section 8,
'Attaching water-mill to a crew session'."

### Lessons for the graph

- `bin/watermill` resolves the graph from the directory it lives in, not the cwd, so `$WM/bin/watermill recall` works from any cell checkout.
- `agents record` writes into the repo of the cwd, not into `$WM`; running it from the wrong directory drops a record into another checkout.
- `remember` writes `knowledge/findings.jsonl` in the water-mill checkout it runs from, so with a read-only attach the line is lost with the container.
- `recall --cell` is only a label filter on findings (a misspelt cell is not refused); it is `review --lag` that finds a cell through its `projects.yaml` path `../<checkout dir>`, so the cell must be cloned beside water-mill.
- A `--depth 1` clone has no parent commit, so any gate that compares to the base commit fails until the cell is fetched with `--depth=50`.
- A CLI recall writes no usage line; only the MCP tool writes `runs/recall.jsonl`.

### Seams

`bin/watermill recall` as a subprocess with a foreign cwd (the thing a crew agent
actually calls). No other test.

### Look here first

`docs/AI.md` section 8, "Attaching water-mill to a crew session".

### Open questions for the human

Whether to adopt the push option later; whether the workshop line above is wanted.

### Follow-ups worth a bead

`add_repo`'s prescribed `--depth 1` clone is wrong for cells that gate on a base;
worth a note in each such cell's contract `notes` or setup.

## Bolter (2026-12-06)

PR #156, head 7f8f913, bead water-mill-8zt. Cloud mode. Read via `git diff origin/main...origin/claude/8zt-cloud-wm-attach` (no worktree needed, nothing written in a checkout).

**Sources.** Present: `CODING_STANDARDS.md`, `CONTEXT.md`, `docs/adr/0001`-`0004`, root `CLAUDE.md`. Missing: `CONTRIBUTING.md` (not a finding).

**Run-specific checks (all pass).** `knowledge/findings.jsonl`, `engine.py`, `preflight.py`, `gitwork.py`, `caps.py` and the fence untouched (diff is 4 files: `docs/AI.md`, `tests/test_cli_recall.py`, `HANDOFF-mill/8zt.md`, one `knowledge/agent-runs/` record). Handoff ends `Findings: NEEDS_MANUAL`. No model name in the PR title/body, docs, test or handoff; the commit's only one is the attribution trailer. The millstone agent-run record carries `"model"`/`"models"` fields, but that is the `agents record` schema (88 of 92 existing records have it), not prose; noted, not a finding. Commit style is conventional (`docs(cloud): ...`).

**Blocking:** none against a written standard.

**Accuracy (asked for by the orchestrator; a fix for sluice):**
- `docs/AI.md:453-455` says "the cell name resolves through `projects.yaml`, whose paths are `../<cell>`, which is why the cell must be a sibling of water-mill", attached to the `recall --cell` sentence. Not true for recall: `cmd_recall` (`watermill/cli.py` ~719-745) passes `--cell` straight to `recall.search` as a label filter on findings; no registry lookup. The registry is used by `remember --cell` (`Registry.load(root).get(args.cell)`, cli.py ~786-789: name check only, not path) and by `review --lag` (`landed.py` ~151-156 walks `project.path / HANDOFF-mill`), and only `review --lag` needs the sibling layout. Also the paths are `../<checkout dir>`, not always `../<cell>` (`hillel-programming` -> `../Hillel-Programming`). Fix: "`--cell` is a filter on the findings' cell label; `review --lag` finds the cell's handoffs through the `projects.yaml` path (`../<dir>`), which is why the cell must sit beside water-mill." Same correction to `HANDOFF-mill/8zt.md:108` "Lessons for the graph" line before the master files it.
- Verified true: only `watermill/mcp.py:177` calls `usage.record` (`runs/recall.jsonl`); `factory_root()` (cli.py:57-66) is the package's own directory, never cwd; `agents record` writes under the cwd's `git rev-parse --show-toplevel` (cli.py ~1097-1133); `review --lag` only renders.

**Test** (`tests/test_cli_recall.py:96-122`): asserts on disk (cell dir empty, `runs/recall.jsonl` bytes unchanged), not on the tool's account. Good.

**Advisory:**
- Test runs the REAL factory root (`factory = Path(cli.__file__)...`, line 108) and its committed `findings.jsonl`; a regression would append to the real `runs/recall.jsonl`, which the guard (CODING_STANDARDS "so it can never touch `runs/`") is meant to rule out, and the hit assertion leans on the live graph containing "gate" rather than an independent fixture. Fix: build a temp `water-mill/` as `tests/test_canon_drift.py:build_world` does (copy `watermill/` + `bin/watermill`, seed one findings line), run from a sibling cell, assert that seeded id is printed. [auto-mill candidate]
- Local imports `subprocess`, `sys`, `Path` inside the test (lines 104-106); move to module top. Trivial.
- Paste paragraph (`docs/AI.md:484-495`) does not say what to do if `add_repo` is refused; finding f-20261027-1f813f records exactly that denial for a child session. Suggest one sentence: "If `add_repo` is denied, report BLOCKED with the reason and run without `$WM`, as the Cloud mode section says." Judgement.

Bolter's own findings (reworded after the merge: the bold `Findings: none` form anywhere in a handoff makes `landed.findings_waived` waive the whole bead, the defect finding f-20261117-e9e73ea6 describes, and this bead's lessons are NEEDS_MANUAL): no blocking finding; the `--cell` inaccuracy is a docs fix, and the corrected lesson belongs to the master via NEEDS_MANUAL.

**Run record:** `knowledge/agent-runs/bolter-water-mill-8zt-a945cd354423.jsonl` (role=bolter bead=water-mill-8zt pr=156, transcript_located=True).

## Sluice (2026-12-06)

**Verdict: approve_after_fixes.** The PR does what the bead asks (proof, writes,
recommendation, paste paragraph in `docs/AI.md` section 8; no canon, fence,
safety-file or `knowledge/findings.jsonl` change). One factual error fixed, one
test rebuilt, two paste-paragraph additions. One push.

**Red before green.** None possible and none claimed: no code changes, and the
one test pins existing behaviour (bead: "a test only if there is something to
test"). In its place, three mutations of `watermill/cli.py`, each run against
the rebuilt test and reverted with `git checkout -- watermill/cli.py`:
`factory_root()` returning the cwd, `cmd_recall` writing `runs/recall.jsonl`,
`cmd_recall` writing a file in the cwd. All three failed the test.

**Bolter's accuracy fix: confirmed and made.** `cmd_recall` (cli.py ~719-748)
passes `--cell` to `recall.search` as a label; `remember --cell` only checks the
name is registered; `landed.read` walks `project.path / HANDOFF-mill` for
`review --lag`. Observed: `recall ... --cell nosuchcell` exits 0 with other
cells' hits; from a non-sibling water-mill (`/home/user/.wt/8zt-sluice`) recall
still hits but `review --lag` lists claudiverse under "Checkout not found".
Fixed in `docs/AI.md` step 3, the handoff's "Which command writes what" bullet
(it said the same of `remember --cell`) and its "Lessons for the graph" line.

**Advisories (the crew's choice).** (1) Done: the test now builds a temporary
`water-mill/` (copied `watermill/` + `bin/watermill`, one seeded finding) beside
an empty cell, asserts the seeded id is printed, no `runs/`, findings bytes and
cell unchanged; it no longer touches the real checkout. (2) Done: imports at
module top. (3) Done: paste paragraph now says on an `add_repo` denial report
BLOCKED to the master and run without `$WM` (finding f-20261027-1f813f is that
denial). Also added to the clone line why the clone must sit beside the cell.

**Verified independently** (cwd `/home/user/claudiverse`, `WM=/home/user/water-mill`):
`recall "gate fingerprint base" --cell claudiverse` 5 hits + "21 more";
`recall --detail f-20261117-7b3122fb` opened it; `agents whoami` printed
`wm-run-e9bd53bdcdb4`; `review --lag` listed claudiverse-6ng.2. Afterwards both
checkouts `git status --short` empty, claudiverse HEAD unchanged at 476c87d,
`findings.jsonl` sha1 unchanged, no `runs/` in water-mill. Not run: `remember`
or any other write against a real checkout, `add_repo`/clone/`cloud-setup.sh`
(millstone's and the orchestrator's account only), the push alternative.
`make verify` on the final tree: 942 passed, "verify: passed". `watermill
validate`: no warning.

**Not fixed.** `docs/AI.md` says `cloud-setup.sh` "scans `/home/user`"; it
scans the parent of the checkout it runs from, which is `/home/user` in a cloud
session. Left as is.

**Auto-mill beads:** none filed. **Follow-ups:** a misspelt `recall --cell` is
silently answered with other cells' hits; worth a bead to warn when the label
names no registered cell (owner's call: it touches the recall schema).

### Lessons for the graph (sluice)

- `recall --cell` does no registry lookup, so a misspelt cell returns other cells' findings with exit 0; check the cell name against `projects.yaml` when a recall looks off-topic.
- A characterisation test of the CLI should run on a temporary water-mill with a seeded finding, never on the real checkout's graph and `runs/`.

## Tailrace (2026-12-06)

Tailrace confirmed CI on the final head and did not merge; the master session merged. This section was written by the crew's orchestrator after the merge.

**LANDED** PR #156 squash-merged by the master session at d0c3213c2b7c5b69290efd27e2734403e942d238 (verified head bdc84e4, check run `verify` 146220100872 success; main had gained nothing since the head was cut). Bead closed by bead line on `claude/8zt-beads`; follow-ups filed: water-mill-6be, water-mill-36d.

Findings: NEEDS_MANUAL
