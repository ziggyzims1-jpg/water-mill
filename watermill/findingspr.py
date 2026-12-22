"""The description of a session's findings pull request, produced from the diff.

A session that recorded findings ends with one pull request that changes only
`knowledge/findings.jsonl` (and `knowledge/agent-runs/`), appended lines only. Its
description lists every line it adds, in full. Typed by hand, that list can disagree
with the diff; printed from the diff it cannot. This module is a **reader**: it runs
`git merge-base`, `diff --name-only`, `ls-tree` and `show`, prints, and changes nothing.

It refuses (a `FindingsPrError`, exit 3 at the command) a branch that

- changes or removes a line the merge base already had (a belief that changed is
  superseded by a new line, never edited), or
- changes any path but the two above (a findings pull request is never mixed into a
  code one), or
- adds a crew-recorded finding (`recorded_by` set) whose cause only a person may judge
  (`tasklog.HUMAN_ONLY`), or
- adds a line that is not a JSON object (the graph would skip it silently), or
- leaves the branch's whole findings file holding one finding id (`kind_of_line` of
  `finding`) on more than one line. After a union merge of main, an edit of an older line
  is one more line with the old id, which the check above reads as an append once main has
  moved; a repeated id is how it shows.

It refuses too when git fails, with git's own stderr: only a findings file that is not in
the tree of the merge base or `head` reads as empty.

The comparison is against the merge base of `base` and `head`, not `base` itself, so
a main that moved on (other sessions appended) is not read as lines this branch removed.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .tasklog import HUMAN_ONLY

FINDINGS = "knowledge/findings.jsonl"
RUNS_DIR = "knowledge/agent-runs/"


class FindingsPrError(ValueError):
    """The branch is not a findings pull request."""


def appended_lines(base_text: str, head_text: str) -> list[str]:
    """The lines `head_text` adds to `base_text`; refuses any other change.

    Every base line must still be there, in order; anything else in `head` is an addition.
    Additions need not be at the end: once main is merged into the branch, `merge=union`
    puts the branch's own lines before the lines main gained since, so the base's tail can
    sit after them.
    """
    base = base_text.splitlines()
    head = head_text.splitlines()
    added: list[str] = []
    kept = 0
    for row in head:
        if kept < len(base) and row == base[kept]:
            kept += 1
        else:
            added.append(row)
    if kept < len(base):
        number = kept + 1
        if len(head) < len(base):
            raise FindingsPrError(
                f"{FINDINGS} loses line {number} (and after): findings are only ever "
                "appended; a belief that changed is superseded, never removed")
        raise FindingsPrError(
            f"{FINDINGS} changes line {number}: findings are only ever appended; "
            "a belief that changed is superseded, never edited")
    return added


def _one(line: str) -> str:
    return " ".join(str(line).split())


def render(lines: list[str]) -> str:
    """The pull request description for the appended lines, in full."""
    rows = []
    for raw in lines:
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except ValueError:
            raise FindingsPrError(f"an appended line is not JSON: {raw[:80]!r}") from None
        if not isinstance(row, dict):
            raise FindingsPrError(f"an appended line is not an object: {raw[:80]!r}")
        if row.get("recorded_by") and row.get("root_cause") in HUMAN_ONLY:
            raise FindingsPrError(
                f"{row.get('id', '?')} is recorded by {row['recorded_by']} with cause "
                f"{row['root_cause']!r}, a judgement only a person may make")
        rows.append(row)
    found = [r for r in rows if r.get("kind_of_line") == "finding"]
    other = [r for r in rows if r.get("kind_of_line") != "finding"]
    out = [f"{len(found)} finding(s) appended to `{FINDINGS}`, no line changed or removed.", ""]
    for r in found:
        refs = r.get("refs") or {}
        # The beads are `refs.tasks` (what `remember --task` fills); `source_task` is the
        # engine's own field, read only when `refs.tasks` is empty.
        tasks = refs.get("tasks") or ([r["source_task"]] if r.get("source_task") else [])
        beads = ", ".join(tasks) or "none"
        out += [
            f"### {r.get('id', '?')}",
            f"- kind: {r.get('kind', '?')}; cause: {r.get('root_cause') or 'none given'}; "
            f"cell: {r.get('cell') or 'factory'}; observed: {r.get('observed_at', '?')}",
            f"- recorded by: {r.get('recorded_by') or 'not recorded'}; beads: {beads}; "
            f"tags: {', '.join(r.get('tags') or []) or 'none'}",
        ]
        if refs.get("paths"):
            out.append(f"- paths: {', '.join(refs['paths'])}")
        out.append(f"- text: {_one(r.get('text', ''))}")
        if r.get("detail"):
            out.append(f"- detail: {_one(r['detail'])}")
        out.append("")
    if other:
        out.append(f"{len(other)} other line(s) appended "
                   "(a person's: confirm, supersede, annotation):")
        for r in other:
            note = r.get("note") or r.get("why") or ""
            out.append(f"- {r.get('kind_of_line', '?')} {r.get('id', '')} {_one(note)}".rstrip())
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def repeated_ids(text: str) -> list[str]:
    """The finding ids that more than one line of `text` carries, sorted.

    Only `kind_of_line: finding` counts: a confirm or a supersede names a finding's id on
    purpose, and may do so more than once. A line that is not JSON is left to `render`.
    """
    seen: dict[str, int] = {}
    for raw in text.splitlines():
        try:
            row = json.loads(raw)
        except ValueError:
            continue
        if isinstance(row, dict) and row.get("kind_of_line") == "finding":
            ident = str(row.get("id", "?"))
            seen[ident] = seen.get(ident, 0) + 1
    return sorted(i for i, n in seen.items() if n > 1)


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if done.returncode != 0:
        raise FindingsPrError(f"git {' '.join(args)} failed: {done.stderr.strip()}")
    return done.stdout


def from_git(repo: Path, base: str = "origin/main", head: str = "HEAD") -> str:
    """The description for what `head` adds over the merge base with `base`."""
    mb = _git(repo, "merge-base", base, head).strip()
    changed = [p for p in _git(repo, "diff", "--name-only", mb, head).splitlines() if p]
    stray = [p for p in changed if p != FINDINGS and not p.startswith(RUNS_DIR)]
    if stray:
        raise FindingsPrError(
            "a findings pull request changes only knowledge/findings.jsonl and "
            f"knowledge/agent-runs/; this one also changes {', '.join(sorted(stray))}")

    def blob(ref: str) -> str:
        # Only a path that is not in the tree reads as empty. `git show` and `cat-file -e` exit
        # 128 for that and for a bad ref alike; `ls-tree` exits 0 and prints nothing for it
        # alone, so no message text has to be read.
        if not _git(repo, "ls-tree", "--full-tree", ref, "--", FINDINGS):
            return ""
        return _git(repo, "show", f"{ref}:{FINDINGS}")

    head_text = blob(head)
    twice = repeated_ids(head_text)
    if twice:
        raise FindingsPrError(
            f"{FINDINGS} holds a finding id twice: {', '.join(twice)}; a line edited after "
            "main moved shows as an added line with the old id. Restore the older line and "
            "supersede it with a new one")
    return render(appended_lines(blob(mb), head_text))
