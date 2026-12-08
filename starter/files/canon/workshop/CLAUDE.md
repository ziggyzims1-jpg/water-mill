# Workshop (starter placeholder)

`watermill sync workshop` copies this file to the folder that holds your
checkouts (`WATERMILL_WORKSHOP`), so every session opened there reads it. The
guide that explains what belongs here is coming; until then it carries the one
rule the crew files point at.

## Auto-mill follow-ups

The crew is millstone, then bolter (standards review, report-only), then sluice
(spec review, the only reviewer that pushes), then tailrace. Sluice files a bead
for a clearly-defined smell (file, smell, concrete fix) labelled `auto-mill`,
P3, in the same repo; the orchestrator that landed the parent runs it through
the full crew right after. **Depth 1** (a smell found while working an
`auto-mill` bead is filed normally and never auto-run), **at most 2 per parent**,
**never auto-run anything touching the fence, security code, schema or CI**.
