"""The description of a session's findings pull request, produced from the diff.

A session that recorded findings ends with one pull request that changes only
`knowledge/findings.jsonl` (and `knowledge/agent-runs/`), appended lines only. Its
description lists every line it adds, in full. Typed by hand, that list can disagree
with the diff; printed from the diff it cannot. This module is a **reader**: it runs
`git merge-base`, `diff --name-only`, `ls-tree`, `show` and `rev-parse`, prints, and changes
nothing. For a supersede of an id already superseded on `base`, or one another edge can change,
it also runs `merge-file -p`, on copies of the findings file in a temporary directory.

Every description names, near its top, `base` and the commit it was at when this was printed.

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

A branch that appends a supersede gets a section ahead of the findings with both texts and
the reason, because merging the pull request is what accepts it. One carrying a crew role is
shown as that agent's proposal and left out of the person's lines at the end; one without
reads as "not recorded" and is listed with a person's lines, because nothing marks it as an
agent's. A branch with no supersede prints no such section.

A supersede of an id `base` already supersedes gets one more line, naming the finding that
replaced it there and the one in force after the merge (and what supersedes that one in turn, if
anything does), or saying that it cannot be told; when that is not the entry's own new finding,
the section's first sentence says so too. An entry `base` does not supersede gets such a line
where another edge means `recall` will not return its new finding: a later edge for the same
old id, or one that supersedes the new finding. Nothing is refused for either.

Then comes "Worth reading together": pairs of findings that share enough words
(`recall.neighbours`), for the person who merges. It reads `base` as it stands now, not the merge
base, so findings that reached main after this branch was cut are compared. Findings in another
open pull request are not: they are in neither file.
"""

from __future__ import annotations

import functools
import json
import subprocess
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

from . import knowledge, recall
from .tasklog import HUMAN_ONLY

FINDINGS = "knowledge/findings.jsonl"
SHIPPED = "starter/inherited-findings.txt"
RUNS_DIR = "knowledge/agent-runs/"

#: The bounds of "Worth reading together": a list the owner does not finish is not read.
PAIRS_PER_FINDING = 3
PAIR_LINES = 30
FIRST_WORDS = 12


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


def _pool(added: list[dict], base: list[dict]) -> list[knowledge.Record]:
    """`base` and the appended lines folded as one graph, an appended finding counted once."""
    ids = {str(r.get("id", "")) for r in added if r.get("kind_of_line") == "finding"}
    return knowledge.fold(
        [r for r in base
         if not (r.get("kind_of_line") == "finding" and str(r.get("id", "")) in ids)] + added)


class Merge(NamedTuple):
    """The findings file as the merge into `against` would leave it, or why that is not known
    and what to do about it."""

    against: str
    rows: list[dict] | None
    why: str = ""


#: What settles a merge that is not known, except where git cannot merge the file at all.
AGAIN = "merge main into this branch and print this description again"


def _no_merge() -> Merge:
    return Merge("", None, f"no merge was worked out: {AGAIN}")


def _edges(rows: list[dict], ident: str) -> list[dict]:
    """The supersede lines of `rows` whose old finding is `ident`, in file order."""
    return [r for r in rows if r.get("kind_of_line") == knowledge.SUPERSEDE
            and str(r.get("id", "")) == ident]


def _named(edge: dict) -> str:
    return _one(edge.get("by") or "") or "an edge that names no finding"


def _in_force(old_id: str, rows: list[dict]) -> list[str]:
    """What replaced `old_id` in the file `rows`, then what replaced that, to the end.

    `knowledge.fold` takes the edge latest in the file, and `recall` does not return a finding
    that is superseded in its turn. A circle ends at the first finding met twice.
    """
    chain, last = [], _edges(rows, old_id)[-1]
    while _named(last) not in chain:
        chain.append(_named(last))
        last = (_edges(rows, str(last.get("by", ""))) or [last])[-1]
    return chain


class Moved(NamedTuple):
    """An entry that needs a line: main's own finding for its old id (None where main does not
    supersede it), and `_in_force` for the old id after the merge (None where that is not known)."""

    there: str | None
    chain: list[str] | None


def _moved(edge: dict, base: list[dict], added: list[dict],
           merge: Callable[[], Merge]) -> Moved | None:
    """What the entry for `edge` has to say about its old id, or None for nothing.

    It says something where `base` already supersedes the old id, and where another edge means
    `recall` will not return its new finding. That takes an appended edge naming a different
    finding for the same old id, or any other edge whose old finding is this entry's new one, and
    only then is a merge worked out: the chain may still end at the new finding. Where GitHub's
    merge puts main's lines and the branch's cannot be read off either file: it depends on what
    main held when it was last merged into the branch, and on what it gained since. So the
    winner is read from the merged file itself (`_merged`).
    """
    old_id, new_id = str(edge.get("id", "")), str(edge.get("by", ""))
    there = _edges(base, old_id)
    if not there:
        rival = any(_named(r) != _named(edge) for r in _edges(added, old_id))
        if not rival and all(r is edge for r in _edges(base + added, new_id)):
            return None
    main = _named(there[-1]) if there else None
    rows = merge().rows
    if rows is None:
        return Moved(main, None)
    chain = _in_force(old_id, rows)
    if main is None and chain[-1] == _named(edge) and not _edges(rows, new_id):
        return None
    return Moved(main, chain)


def _supersedes(added: list[dict], pool: list[knowledge.Record], shipped: frozenset[str],
                base: list[dict], merge: Callable[[], Merge]) -> list[str]:
    """The section listing every supersede the branch appends, agents' proposals first."""
    edges = [r for r in added if r.get("kind_of_line") == knowledge.SUPERSEDE]
    if not edges:
        return []
    by_id = {r.id: r for r in pool}
    # Agents' proposals first; the sort keeps file order within each.
    ordered = sorted(edges, key=lambda e: not e.get("recorded_by"))
    entries = [(e, _moved(e, base, added, merge)) for e in ordered]
    # One merge answers for every entry, so either all of them name a winner or none does.
    untold = [m for _, m in entries if m and m.chain is None]
    differ = [m for e, m in entries
              if m and (m.there is None or m.chain != [_one(e.get("by") or "")])]
    but = ""
    if untold or differ:
        kinds = {m.there is None for m in untold or differ}
        lines = " or ".join(f'"{name}"' for name, other in
                            (("already superseded on main", False), ("another edge", True))
                            if other in kinds)
        says = ("that it is not known which finding will be in force" if untold
                else "a different finding is in force after this merge")
        but = f", except where an entry's {lines} line says {says}"
    out = [f"**Supersedes: {len(edges)}.** Merging this pull request retires each old finding "
           f"below, and `recall` then returns the new one instead{but}.", ""]
    crew = [r for r in added if r.get("kind_of_line") == "finding"]
    if crew and all(r.get("recorded_by") for r in crew) \
            and not all(e.get("recorded_by") for e in edges):
        out += ["Notice: every finding appended here names a crew role, but a supersede below "
                "names none. An agent that forgets `--by` is listed as a person would be.", ""]
    for edge, moved in entries:
        old_id, new_id = str(edge.get("id", "?")), str(edge.get("by", "?"))
        old, new = by_id.get(old_id), by_id.get(new_id)
        role = edge.get("recorded_by")
        who = (f"PROPOSED BY {_one(role)}, an agent: merging this pull request accepts it" if role
               else "role not recorded, so it is listed with a person's lines")
        out.append(f"**{old_id} replaced by {new_id}: {who}**")
        for label, ident, found in (("old", old_id, old), ("new", new_id, new)):
            text = _one(found.text) if found else "no finding with this id in the file"
            out.append(f"- {label} {ident}: {text}")
        out.append(f"- reason: {_one(edge.get('note') or '') or 'none given'}")
        if moved:
            out.append(_moved_line(old_id, moved, merge))
        if old and new and old.cell != new.cell:
            out.append(f"- cross-cell: the old finding is in cell {old.cell or 'factory'}, "
                       f"the new one in {new.cell or 'factory'}")
        if old_id in shipped:
            out.append(f"- ships in the starter: {old_id} is in `{SHIPPED}`, so merging this "
                       "turns the gate red until that list is changed")
        out.append("")
    return out


def _moved_line(old_id: str, moved: Moved, merge: Callable[[], Merge]) -> str:
    there, chain = moved
    if chain is None:
        start = (f"- already superseded on main by {there}" if there
                 else "- another edge may change this")
        return (f"{start}; which finding will be in force after this merge is not known, "
                f"because {merge().why}")
    winner = ", itself superseded by ".join(chain)
    start = (f"- already superseded on main by {there}; the later edge wins, and after this "
             f"merge that is {winner}" if there else
             f"- another edge changes this: after this merge {_one(old_id)} is superseded by "
             f"{winner}")
    return (f"{start} (worked out against {merge().against}; it holds only while main has gained "
            "no further supersede of a finding named here: if it has, fetch main and print "
            "this description again)")


def _worth_reading(added: list[dict], pool: list[knowledge.Record]) -> list[str]:
    """The "Worth reading together" section, or nothing when no pair qualifies.

    Each pair is one line, however many of its two findings are new. No appended finding is in
    more than `PAIRS_PER_FINDING` lines; the closest pairs are kept, nearly-the-same first.
    """
    new = [r for r in added if r.get("kind_of_line") == "finding"]
    ids = [str(r.get("id", "")) for r in new]
    by_id = {r.id: r for r in pool}
    pairs: dict[frozenset, tuple] = {}
    for position, ident in enumerate(ids):
        subject = by_id[ident]
        if subject.status != knowledge.ACTIVE:
            continue
        for label, score, other in recall.neighbours(subject, pool):
            key = frozenset((ident, other.id))
            rank = (label != recall.SAYS_NEARLY, -score, position, other.id)
            pairs.setdefault(key, (rank, ident, label, other))

    uses = dict.fromkeys(ids, 0)
    kept = []
    for _, ident, label, other in sorted(pairs.values(), key=lambda pair: pair[0]):
        ends = [end for end in (ident, other.id) if end in uses]
        if len(kept) < PAIR_LINES and all(uses[end] < PAIRS_PER_FINDING for end in ends):
            for end in ends:
                uses[end] += 1
            words = other.text.split()
            start = " ".join(words[:FIRST_WORDS]) + (" ..." if len(words) > FIRST_WORDS else "")
            where = "in this pull request" if other.id in uses else "already recorded"
            kept.append(f"- {ident} with {other.id} ({label}, {where}): {start}")
    if not kept:
        return []
    if len(pairs) > len(kept):
        kept.append(f"- {len(pairs) - len(kept)} more pair(s) not listed "
                    f"({PAIR_LINES} lines at most, {PAIRS_PER_FINDING} for one appended finding).")
    return ["**Worth reading together** (a reading list by shared words, not a claim that any "
            "two findings contradict):", "", *kept, ""]


def render(lines: list[str], base_text: str = "", shipped: frozenset[str] = frozenset(),
           merge: Callable[[], Merge] = _no_merge, against: str = "") -> str:
    """The pull request description for the appended lines, in full.

    `base_text` is the findings file the appended ones are read against for "Worth reading
    together" and for a supersede's texts; without it they are read against each other only.
    `shipped` is the ids the starter ships, which a supersede is flagged against.
    `merge` is called only for an old id `base_text` already supersedes, or an entry another edge
    can change, to say which edge wins; without it the description says that is not known.
    `against` names the base and its commit ("origin/main at 1a2b3c4") near the top; without it,
    as with no repository to ask, no line is written.
    """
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
    edges = [r for r in rows if r.get("kind_of_line") == knowledge.SUPERSEDE]
    if edges:
        out = [f"{len(found)} finding(s) and {len(edges)} supersede edge(s) appended to "
               f"`{FINDINGS}`, no existing line changed or removed.", ""]
    else:
        out = [f"{len(found)} finding(s) appended to `{FINDINGS}`, no line changed or removed.",
               ""]
    if against:
        out += [f"This description was worked out against {against}.", ""]
    base = knowledge.parse(base_text)
    pool = _pool(rows, base)
    out += _supersedes(rows, pool, shipped, base, merge)
    out += _worth_reading(rows, pool)
    # An agent's proposal is in the section above and is never listed as a person's line.
    other = [r for r in other
             if not (r.get("kind_of_line") == knowledge.SUPERSEDE and r.get("recorded_by"))]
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


def _git_bytes(repo: Path, *args: str) -> bytes:
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if done.returncode != 0:
        raise FindingsPrError(
            f"git {' '.join(args)} failed: {done.stderr.decode('utf-8', 'replace').strip()}")
    return done.stdout


def _git(repo: Path, *args: str) -> str:
    return _git_bytes(repo, *args).decode("utf-8")


def _blob(repo: Path, ref: str, path: str = FINDINGS) -> bytes:
    """The file as `ref` holds it; only a path that is not in the tree reads as empty.

    `git show` and `cat-file -e` exit 128 for that and for a bad ref alike; `ls-tree` exits 0
    and prints nothing for it alone, so no message text has to be read.
    """
    if not _git(repo, "ls-tree", "--full-tree", ref, "--", path):
        return b""
    return _git_bytes(repo, "show", f"{ref}:{path}")


def _merged(repo: Path, base: str, mb: str, head: str, against: str) -> Merge:
    """The findings file as GitHub's merge of `head` into `base` leaves it, from the text merge.

    `merge-file` reads no attribute, so no `merge=union` is applied, as GitHub applies none.
    The answer is for `base` as this repository holds it: nothing is fetched.
    """
    if len(_git(repo, "merge-base", "--all", base, head).split()) > 1:
        return Merge(against, None, f"this branch and {against} have more than one merge "
                                    f"base: {AGAIN}")
    with tempfile.TemporaryDirectory() as tmp:
        sides = []
        for number, ref in enumerate((base, mb, head)):  # ours, the ancestor, theirs
            side = Path(tmp) / str(number)
            side.write_bytes(_blob(repo, ref))
            sides.append(str(side))
        done = subprocess.run(["git", "-C", str(repo), "merge-file", "-p", *sides],
                              capture_output=True)
    if done.returncode == 0:
        return Merge(against, knowledge.parse(done.stdout.decode("utf-8", "replace")))
    # A positive code below 128 counts conflicts; anything else is git failing to merge.
    if 0 < done.returncode < 128:
        return Merge(against, None, f"the findings file conflicts with {against}: {AGAIN}")
    return Merge(against, None, f"git merge-file failed (exit {done.returncode}) on the "
                                f"findings file against {against}: have that file looked at "
                                "before this is merged, printing again will not help")


def from_git(repo: Path, base: str = "origin/main", head: str = "HEAD") -> str:
    """The description for what `head` adds over the merge base with `base`."""
    mb = _git(repo, "merge-base", base, head).strip()
    changed = [p for p in _git(repo, "diff", "--name-only", mb, head).splitlines() if p]
    stray = [p for p in changed if p != FINDINGS and not p.startswith(RUNS_DIR)]
    if stray:
        raise FindingsPrError(
            "a findings pull request changes only knowledge/findings.jsonl and "
            f"knowledge/agent-runs/; this one also changes {', '.join(sorted(stray))}")

    def blob(ref: str, path: str = FINDINGS) -> str:
        return _blob(repo, ref, path).decode("utf-8")

    head_text = blob(head)
    twice = repeated_ids(head_text)
    if twice:
        raise FindingsPrError(
            f"{FINDINGS} holds a finding id twice: {', '.join(twice)}; a line edited after "
            "main moved shows as an added line with the old id. Restore the older line and "
            "supersede it with a new one")
    shipped = frozenset(row.split()[0] for row in blob(base, SHIPPED).splitlines()
                        if row.strip() and not row.startswith("#"))
    against = f"{base} at {_git(repo, 'rev-parse', '--short', base).strip()}"
    return render(appended_lines(blob(mb), head_text), blob(base), shipped,
                  functools.cache(lambda: _merged(repo, base, mb, head, against)), against)
