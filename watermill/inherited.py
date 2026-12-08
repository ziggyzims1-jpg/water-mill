"""The findings a starter ships: another factory's lessons, labelled as such.

`starter.build` calls `ship(root)` for the starter's `knowledge/findings.jsonl`. The input
is the tracked list `starter/inherited-findings.txt` (one finding id per line with a topic
and a reason, strict: `leakcheck.inherited_list`) and this repository's own
`knowledge/findings.jsonl`, which is read and never edited.

**A finding ships only if every check below holds, and the build refuses (naming the id,
writing nothing) when one fails.** The list is the allow-list; the checks are what keep a
listed id from shipping when the world moved under it:

- it is a finding line of the source's graph (no such id, or listed twice: refused);
- it is factory-wide (cell is empty), is not superseded, and is a live finding (not an agent
  proposal nobody promoted, and not rejected);
- AS SHIPPED, after the strip below, it passes every leak rule in full
  (`leakcheck.finding_line_leaks`): the rules are not run on the source line, because the
  source line holds refs and provenance that the strip removes and a rule run on the wrong
  text proves nothing about the right one.

**The strip.** `refs` becomes `{}`, `source_run` and `source_task` become `""`. `author`
becomes `"human"`: `knowledge.Record.status` reads a missing author as human and `"agent"` as
a proposal that quarantine hides from `recall`, so the neutral value is the one a person's own
finding has, and it is written out rather than left missing so the line has the same keys as
any other. `root_cause` and `destination` become `""`: they are the author's judgement about
the author's factory, and `review` counts a finding with a `pending` cause or no destination
as work owed (it does not count an inherited one, `review.sweep`, but a newcomer's later
`annotate-finding` is then the first word on it). `tags` keep what the author gave and gain
`knowledge.INHERITED`. `observed_at` and `recorded_at` are kept: the date it was observed is
what makes an inherited finding readable as another factory's observation.

**Order and bytes.** One line per finding in the order of the finding id (which begins with
the date it was observed, so oldest first), each `json.dumps(line, sort_keys=True)` as
`knowledge._payload` writes it, one trailing newline; the same input gives the same bytes. The
list's own order and the source file's order do not matter.

`python -m watermill.inherited` prints the list as the owner reads it: numbered sentences,
grouped by topic, each the finding's text unedited with its id and observed date after it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from . import knowledge, leakcheck
from .starter import StarterRefusal

#: What each shipped line carries in place of what pointed back at the source.
NEUTRAL = {"refs": {}, "source_run": "", "source_task": "", "author": knowledge.HUMAN,
           "root_cause": "", "destination": ""}


def shipped_line(record: knowledge.Record) -> dict:
    """The line this finding ships as: the source line, stripped, with the label added."""
    line = {**record.finding, **NEUTRAL}
    # The tags as the source reads them (the line's own plus its annotations'), so a tag added
    # later by an annotation line, which does not ship, is not lost.
    tags = [t for t in record.tags if t != knowledge.INHERITED]
    line["tags"] = [*tags, knowledge.INHERITED]
    return line


def _payload(line: dict) -> str:
    payload = json.dumps(line, sort_keys=True) + "\n"
    if len(payload.encode("utf-8")) > knowledge.MAX_LINE_BYTES:
        raise ValueError(f"longer than {knowledge.MAX_LINE_BYTES} bytes as shipped")
    return payload


def ship(root: Path) -> list[dict]:
    """The lines of the starter's graph, or `StarterRefusal` naming every id that fails."""
    root = Path(root)
    if not (root / leakcheck.INHERITED_LIST).is_file():
        raise StarterRefusal(f"no {leakcheck.INHERITED_LIST} in {root}: the build needs the "
                             "list of findings that ship (an empty file ships none)")
    try:
        listed = leakcheck.inherited_list(root)
        src = leakcheck._Source.read(root)
    except ValueError as exc:
        raise StarterRefusal(str(exc)) from exc

    held: dict[str, list[knowledge.Record]] = {}
    for record in knowledge.read(root, include_superseded=True):
        held.setdefault(record.id, []).append(record)

    problems: list[str] = []
    lines: dict[str, dict] = {}
    for number, fid, _topic, _why in listed:
        where = f"{leakcheck.INHERITED_LIST}:{number}: {fid}"
        records = held.get(fid, [])
        if not records:
            problems.append(f"{where} is not a finding of {knowledge.KNOWLEDGE_FILENAME}")
            continue
        if len(records) > 1:
            problems.append(f"{where} is in {knowledge.KNOWLEDGE_FILENAME} more than once")
            continue
        record = records[0]
        if record.cell:
            problems.append(f"{where} is not factory-wide (cell {record.cell!r})")
        if record.status == knowledge.SUPERSEDED:
            problems.append(f"{where} is superseded by {record.superseded_by}")
        elif record.status != knowledge.ACTIVE:
            problems.append(f"{where} is {record.status}, not an active finding")
        if record.inherited:
            problems.append(f"{where} is already tagged {knowledge.INHERITED!r}: it is not "
                            "this factory's own")
        line = shipped_line(record)
        try:
            _payload(line)
        except ValueError as exc:
            problems.append(f"{where} is {exc}")
        for leak in leakcheck.finding_line_leaks(line, src):
            problems.append(f"{where} fails the leak check as shipped: {leak}")
        lines[fid] = line
    if problems:
        raise StarterRefusal(
            "the inherited findings cannot be built, nothing was written:\n  "
            + "\n  ".join(problems))
    return [lines[fid] for fid in sorted(lines)]


def render(lines: list[dict]) -> str:
    """The bytes of the starter's `knowledge/findings.jsonl`."""
    return "".join(_payload(line) for line in lines)


# -- what the owner reads -------------------------------------------------------------------

def owner_list(root: Path) -> str:
    """The list as the owner reads it, from the tracked list and the source's findings."""
    listed = leakcheck.inherited_list(root)
    held = {r.id: r for r in knowledge.read(root, include_superseded=True)}
    by_topic: dict[str, list[tuple[str, knowledge.Record]]] = {t: [] for t in leakcheck.TOPICS}
    for _, fid, topic, _why in listed:
        by_topic[topic].append((fid, held[fid]))
    counts = ", ".join(f"{topic} {len(items)}" for topic, items in by_topic.items() if items)
    out = [
        "# What the starter's graph ships",
        "",
        f"{len(listed)} findings from this factory's own graph ship in the starter, each "
        "tagged `inherited`, each keeping the date it was observed, each the finding's text "
        f"exactly as stored. By topic: {counts}. Regenerate this file with "
        "`.venv/bin/python -m watermill.inherited` after any change to "
        f"`{leakcheck.INHERITED_LIST}`.",
        "",
    ]
    number = 0
    for topic, items in by_topic.items():
        if not items:
            continue
        out += [f"## {topic}", ""]
        for fid, record in sorted(items, key=lambda item: (item[1].observed_at, item[0])):
            number += 1
            out.append(f"{number}. {record.text} [{fid}, {record.observed_at}]")
        out.append("")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    root = Path(args[0]) if args else Path(__file__).resolve().parents[1]
    try:
        sys.stdout.write(owner_list(root))
    except (ValueError, KeyError, OSError) as exc:
        print(f"inherited: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
