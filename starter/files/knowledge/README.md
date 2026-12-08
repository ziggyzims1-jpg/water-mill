# Findings

The context graph is one file, `findings.jsonl`: what this factory has learned,
one JSON line per finding, append-only and committed. It starts with a set of lessons about
the mill itself, from the factory this starter was built from: each is tagged `inherited`,
carries the date it was observed there, and is marked as another factory's observation
whenever `recall` returns it. They are not yours, `watermill review` lists them apart, and
`watermill drop <id>` (or `watermill drop --all-inherited`) drops any of them.

```bash
watermill remember <cell> <kind> "one sentence"   # append a finding
watermill recall "a question"                     # ask the graph
```

Everything else is in [`docs/KNOWLEDGE.md`](../docs/KNOWLEDGE.md). A fuller
guide is coming.
