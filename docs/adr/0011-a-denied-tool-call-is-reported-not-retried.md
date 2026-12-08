---
status: accepted
---
# A denied tool call is reported as BLOCKED, never retried or routed around

Owner's rule, 2026-09-24. When the permission system or classifier denies a command the agent stops that step and reports BLOCKED to the orchestrator, quoting the command and the reason verbatim; the orchestrator decides and takes anything serious to the owner. The trigger was a tailrace that retried denials until they cleared: the merges were authorized, but retrying past a denial defeats it. Source: memory note `mill-permission-denial-escalation`, `canon/common/.claude/agents/*.md` ("When a tool call is denied").

**Amended 2026-12-08** (owner's decision). A crew agent's own `git commit` that is refused is still never reworded or retried, but the agent does not stop at reporting BLOCKED: it hands the uncommitted tree (file list, message body, its `Mill-Agent`, `Mill-Bead` and model lines) to the orchestrator, which commits it with the same `Mill-Agent` and `Mill-Bead` lines, and each handoff section counts crew commits attempted, accepted and refused so the owner can see whether this holds. The trigger was four refused crew commits in one evening whose cause was not established. Every other denied call is handled as above. Source: `canon/common/.claude/agents/*.md` ("Crew commit lines"), `docs/AI.md` section 2.
