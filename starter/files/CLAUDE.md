# Water Mill (starter)

A copy of Water Mill for running your own projects. It starts with no projects
registered, no nights run, and a context graph that holds only lessons inherited
from the factory it was built from (`knowledge/README.md`). Read
[docs/START-HERE.md](docs/START-HERE.md) first: it is written for someone who has
never seen this repository. `STARTER.md` says which commit of Water Mill this
copy was built from.

**Read [docs/SAFETY.md](docs/SAFETY.md) before changing anything in
`engine.py`, `preflight.py`, `gitwork.py` or `caps.py`.** Those four files are
the safety model.

## Working here

```bash
make install     # .venv + dependencies
make verify      # THE MERGE GATE: guard, ruff, the full suite
make test-fast   # everything except the tests that drive real subprocesses
make doctor      # preflight every registered project
```

This copy must be a git repository, because some of its tests need git. A copy
made with "Use this template" is one. After a plain download, run
`git init -b main`, `git add -A` and make a first commit.

Handoffs for the crew live in `HANDOFF-mill/` here, not `brain/handoffs/mill/`;
the crew files read the location from this file.

## Auto-mill follow-ups

The crew is millstone, then bolter (standards review, report-only), then sluice
(spec review, the only reviewer that pushes), then tailrace. Sluice files a bead
for a clearly-defined smell (file, smell, concrete fix) labelled `auto-mill`,
P3, in the same repo; the orchestrator that landed the parent runs it through
the full crew right after. **Depth 1** (a smell found while working an
`auto-mill` bead is filed normally and never auto-run), **at most 2 per parent**,
**never auto-run anything touching the fence, security code, schema or CI**. The
workshop copy of this rule is `canon/workshop/CLAUDE.md`.

## Beads

Use `bd` for task tracking, not markdown lists. `bd prime` prints the commands.
Do not commit or push unless your instructions say to.
