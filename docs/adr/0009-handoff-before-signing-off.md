---
status: accepted
---
# Every agent writes a handoff before signing off

Owner's rule, 2026-08-28: no agent ends its turn without a handoff, written by the agent that still holds the context, because a compaction summary is a mechanical squeeze of a transcript. It says what failed, names files and functions, carries no diffs, fits one page, and is written even when blocked. Per bead it is one file with a dated section per agent; in this repo it is `HANDOFF-mill/<slug>.md`, in others `brain/handoffs/mill/`. It is never part of the PR (in repos that fence `brain/`, a handoff in the diff is a fence violation) except in cloud mode, where the container is thrown away. Source: memory note `agent-handoff-rule`, workshop `CLAUDE.md`, water-mill PR #12.

**Amended 2026-12-09.** The sentence above is the rule where nothing else says otherwise. Two things changed. (1) A repository's own rule (its `CLAUDE.md` or an ADR) that puts handoffs on the bead's pull request overrides it: millstone commits its section with the code, sluice bolter's and its own, and the crew files defer to that rule. (2) On the laptop, where no such rule exists, the note is still never part of the bead's PR, but it is no longer left for "the orchestrator": tailrace commits it after the merge, on the default branch or, where that takes pull requests only, on a handoff-only pull request that tailrace merges itself (the `mill` skill and tailrace's "Commit the handoff" hold the steps).
