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
  `git status` stayed empty. `--cell` is checked against `projects.yaml`, whose
  paths are `../<cell>`.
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
- `--cell <name>` resolves through `projects.yaml` paths of the form `../<name>`, so the cell must be cloned beside water-mill.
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

Findings: NEEDS_MANUAL
