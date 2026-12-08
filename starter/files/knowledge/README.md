# Findings

The context graph is one file, `findings.jsonl`: what this factory has learned,
one JSON line per finding, append-only and committed. It starts empty.

```bash
watermill remember <cell> <kind> "one sentence"   # append a finding
watermill recall "a question"                     # ask the graph
```

Everything else is in [`docs/KNOWLEDGE.md`](../docs/KNOWLEDGE.md). A fuller
guide is coming.
