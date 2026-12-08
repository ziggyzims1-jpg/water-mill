# Water Mill (starter)

The starter copy of Water Mill: no projects registered yet, an empty context
graph. The full guide is coming; `STARTER.md` says what this was built from.

**Read [docs/SAFETY.md](docs/SAFETY.md) before changing anything in
`engine.py`, `preflight.py`, `gitwork.py` or `caps.py`.**

```bash
make install     # .venv + dependencies
make verify      # THE MERGE GATE: guard, ruff, the full suite
```

Handoffs for the crew live in `HANDOFF-mill/` here, not `brain/handoffs/mill/`;
the crew files read the location from this file.

## Auto-mill follow-ups

The crew is millstone, then bolter (standards review, report-only), then sluice
(spec review, the only reviewer that pushes), then tailrace. Sluice files a bead
for a clearly-defined smell (file, smell, concrete fix) labelled `auto-mill`,
P3, in the same repo; the orchestrator that landed the parent runs it through
the full crew right after. **Depth 1** (a smell found while working an
`auto-mill` bead is filed normally and never auto-run), **at most 2 per parent**,
**never auto-run anything touching the fence, security code, schema or CI**.
