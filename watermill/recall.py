"""The context graph, and the one way to ask it a question.

Everything this factory knows is already written down: `ledger.py` has the
runs, `tasklog.py` the tasks and their root causes, `knowledge.py` the findings
a person wrote by hand. What none of them had was a way for the thing actually
doing the work -- an agent, mid-task, in a cell it has never seen -- to ask
whether this has bitten anyone before.

This module builds those three sources into one graph of nodes and edges and
answers queries against it, by words (`search`), by file (`search` with `paths`, matched
against a finding's `refs.paths`) or both.

**It is queried, never loaded.** That is the whole design constraint and it is
about cost: this graph reaches an agent's context, and a context surface that
returns everything it has costs tokens on every task forever, gets worse as the
factory learns more, and is the reason a knowledge base ends up switched off.
So `search()` returns a handful of one-line hits under a hard character budget,
`detail()` opens exactly one id, and the prompt itself carries no findings
at all -- only four lines saying the tool exists. Knowledge growing must make
the answers *better*, never bigger.

**The graph is derived, and rebuilt on every call.** The three sources are the
truth; nothing here is a cache to invalidate, because there is no cache. At the
scale this operates at -- hundreds of tasks, tens of findings -- building it in
memory is milliseconds, and an index would be a staleness bug bought with
nothing. The moment that stops being true, measure it before believing it.

**Provenance is carried, never flattened.** A finding a person judged, an
outcome the machine observed and a proposal an agent guessed are three
different things, and an answer that presents them identically is worse than no
answer. Proposals are quarantined outright: `search()` will not return one, so
an agent can never read its own guess back as though somebody had agreed.
"""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass, field
from datetime import date
from functools import lru_cache
from pathlib import Path

from . import knowledge, ledger, tasklog

#: Node kinds. `finding` is a human judgement, `task` a mechanical outcome,
#: `run` a night. Paths and cells are nodes so a query can be a filename.
FINDING = "finding"
TASK = "task"
RUN = "run"

#: Provenance tiers, in descending order of what an answer may claim.
#:
#: `REJECTED` is its own tier rather than a flavour of `PROPOSED` because the
#: two are read differently -- a proposal is waiting for a person, a rejection
#: has had one -- but they are searched identically: neither is ever returned.
#: Deriving the tier from anything other than the record's status is how the
#: quarantine leaked once already; see `build`.
JUDGED = "judged"
OBSERVED = "observed"
PROPOSED = "proposed"
REJECTED = "rejected"

#: The result budget. Small on purpose -- see the module docstring. A caller
#: may lower these, and `MAX_LIMIT` is the ceiling nobody can raise.
DEFAULT_LIMIT = 5
MAX_LIMIT = 20
LINE_CHARS = 200
BUDGET_CHARS = 1200
#: The least of a text shown for each item when `detail` has several to fit; older items
#: are left out, and counted, rather than shown with less.
SHARE_CHARS = 90

#: What a hit says in front of its date when the finding came with the starter.
INHERITED_LABEL = "from the author's factory, observed"

#: How a finding's `refs.paths` entry is about a file that was asked about, nearest highest:
#: it names the file's own folder, something beneath it (it is a folder), or the file itself.
OWN_FOLDER, BENEATH, EXACT = 1, 2, 3

_WORD = re.compile(r"[a-z0-9_.\-/]+")
_SEPARATOR = re.compile(r"[./_\-]")
_STOP = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from", "has",
    "have", "how", "if", "in", "is", "it", "its", "of", "on", "or", "that", "the",
    "this", "to", "was", "were", "what", "when", "where", "which", "who", "why",
    "with", "you", "your",
})


@dataclass(frozen=True)
class Node:
    """One thing the factory knows about."""

    id: str
    kind: str
    cell: str
    text: str
    date: str
    provenance: str
    label: str = ""
    stale: bool = False
    meta: dict = field(default_factory=dict)

    @property
    def tokens(self) -> frozenset[str]:
        return _tokenize(f"{self.text} {self.label} {self.cell} {_refs_text(self.meta)}")

    @property
    def inherited(self) -> bool:
        """A finding shipped from another factory (`knowledge.INHERITED`), not the user's own."""
        return self.kind == FINDING and knowledge.INHERITED in (self.meta.get("tags") or ())


@dataclass(frozen=True)
class Edge:
    src: str
    kind: str
    dst: str


@dataclass
class Graph:
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)

    def by_id(self, node_id: str) -> Node | None:
        for node in self.nodes:
            if node.id == node_id:
                return node
        return None

    def neighbours(self, node_id: str) -> list[Edge]:
        return [e for e in self.edges if e.src == node_id or e.dst == node_id]

    @property
    def cells(self) -> list[str]:
        return sorted({n.cell for n in self.nodes if n.cell})


@dataclass(frozen=True)
class Hit:
    node: Node
    score: float

    def line(self, width: int = LINE_CHARS) -> str:
        """One hit, on one line, under `width` characters."""
        head = f"{self.node.id}  [{self.node.label or self.node.kind}]"
        if self.node.cell:
            head += f" {self.node.cell}"
        # The label replaces the bare date rather than adding to it, and the line is still
        # clipped to `width` below: the text gives up the room, never the budget.
        head += (f" {INHERITED_LABEL} {self.node.date}" if self.node.inherited
                 else f" {self.node.date}")
        flags = " (stale -- unconfirmed)" if self.node.stale else ""
        room = max(40, width - len(head) - len(flags) - 2)
        return f"{head}  {_clip(self.node.text, room)}{flags}"


@dataclass
class Answer:
    """What a query returns: a few lines, and an honest count of the rest."""

    query: str
    hits: list[Hit] = field(default_factory=list)
    matched: int = 0
    searched: int = 0
    total: int = 0
    note: str = ""
    #: Inherited findings that were dropped (`watermill drop`): zero in a factory that never
    #: had any, so its empty answer reads exactly as before.
    dropped: int = 0
    #: Set only when files were asked about: how many findings in the cell name any path
    #: (`scope` says which cell), and how many are about these files (the factory's own
    #: included) before the words and the other filters narrow.
    with_paths: int | None = None
    about: int = 0
    scope: str = ""
    #: Only the factory's own findings were searched, so an empty answer says so.
    factory_only: bool = False
    #: What the scope held before `since`, `cause` and `kinds` narrowed it: `searched` is
    #: counted after them, so on its own a zero there does not mean an empty scope.
    in_scope: int = 0
    #: At least one item those left out holds a word of the query, so an empty answer
    #: cannot say that nothing is known.
    left_matching: bool = False

    @property
    def truncated(self) -> bool:
        return self.matched > len(self.hits)

    def render(self, everywhere: str = "scope 'everywhere'") -> str:
        """The lines a caller prints. `everywhere` is that caller's spelling of the wider
        search; the default is the MCP tool's."""
        if not self.hits and self.with_paths is not None:
            # "Nothing about these files" and "this cell records no paths" are told apart
            # by the count. `recorded._EMPTY` knows this line by how it starts.
            narrowed = (f" matches the query and its filters ({self.about} are about them)"
                        if self.about else "")
            return (f"No finding about these files{narrowed}: {self.with_paths} finding(s) of "
                    f"{self.scope} name a path.")
        if not self.hits:
            # Different empty answers, because they mean different things and
            # only one of them is "nobody knows". Collapsing them told an agent
            # the factory was new when in fact it was looking in the wrong cell.
            if not self.total and self.dropped:
                return (
                    "Nothing of your own has been recorded yet, and the "
                    f"{self.dropped} inherited finding(s) that came with the starter "
                    "were dropped."
                )
            if not self.total:
                return "Nothing has been recorded yet. This is a new factory, not a quiet one."
            # `recorded._EMPTY` knows each line below by how it starts.
            where = " (the factory itself)" if self.factory_only else ""
            if not self.searched and self.in_scope:
                others = " Other cells were not searched." if self.factory_only else ""
                return (
                    f"Nothing recorded for this scope{where} passes the filters (--since, "
                    f"--cause): it has {self.in_scope} items without them.{others}"
                )
            if not self.searched:
                return (
                    f"Nothing recorded for this scope{where}, though {self.total} items exist "
                    f"elsewhere. Try {everywhere}."
                )
            if self.factory_only:
                known = "Those are the factory's own; other cells were not searched."
            elif self.left_matching:
                # Counts what was left out, not what matched: which of them is about the
                # question is for the caller to find by dropping the filters.
                known = (f"The filters (--since, --cause) left out "
                         f"{self.in_scope - self.searched} more.")
            else:
                known = "Nothing is known about this."
            return f"No match in {self.searched} recorded items. {known}"
        lines = [h.line() for h in self.hits]
        if self.truncated:
            lines.append(
                f"... {self.matched - len(self.hits)} more match. Narrow the query, "
                "or open one with detail(id)."
            )
        if self.note:
            lines.append(self.note)
        return "\n".join(lines)

    def to_dict(self) -> dict:
        by_file = {} if self.with_paths is None else {"findings_with_paths": self.with_paths}
        return {
            **by_file,
            "query": self.query,
            "hits": [
                {
                    "id": h.node.id,
                    "kind": h.node.kind,
                    "label": h.node.label,
                    "cell": h.node.cell,
                    "date": h.node.date,
                    "provenance": h.node.provenance,
                    "stale": h.node.stale,
                    "inherited": h.node.inherited,
                    "text": _clip(h.node.text, LINE_CHARS),
                }
                for h in self.hits
            ],
            "matched": self.matched,
            "searched": self.searched,
            "total": self.total,
            "truncated": self.truncated,
        }


# -- building --------------------------------------------------------------


def build(root: Path, as_of: date | None = None) -> Graph:
    """Assemble the graph from the three append-only sources.

    Superseded findings are carried as nodes so that looking one up by id says
    what replaced it, and excluded from search by `_searchable`. A finding that
    vanishes when it stops being true takes the reason with it.
    """
    graph = Graph()
    seen_cells: set[str] = set()

    for record in knowledge.read(root, include_superseded=True):
        status = record.status
        # Every status that is not a person's standing judgement gets its own
        # tier. Written as a mapping rather than as `PROPOSED if ... else
        # JUDGED`, which is what this was: that spelling made *rejected* the
        # one status it did not name, so rejecting a proposal promoted it --
        # out of quarantine and into `search` labelled as a human judgement,
        # which is the exact opposite of what the person deciding asked for.
        provenance = {
            knowledge.PROPOSED: PROPOSED,
            knowledge.REJECTED: REJECTED,
        }.get(status, JUDGED)
        graph.nodes.append(
            Node(
                id=record.id,
                kind=FINDING,
                cell=record.cell,
                text=record.text,
                date=record.observed_at,
                provenance=provenance,
                label=record.kind,
                # An inherited finding is never stale: it is another factory's observation,
                # dated on its own line, and nobody here can have vouched for it.
                stale=record.is_stale(as_of) and not record.inherited,
                meta={
                    "status": status,
                    "detail": record.detail,
                    "destination": record.destination,
                    "root_cause": record.root_cause,
                    "tags": record.tags,
                    "refs": record.refs,
                    "confirmed_at": record.confirmed_at,
                    "superseded_by": record.superseded_by,
                    "author": record.author,
                    "age_days": record.age_days(as_of),
                },
            )
        )
        if record.cell:
            seen_cells.add(record.cell)
        if record.superseded_by:
            graph.edges.append(Edge(record.id, "superseded_by", record.superseded_by))
        for task_id in record.refs.get("tasks", []):
            graph.edges.append(Edge(record.id, "about", _task_node_id(record.cell, task_id)))
        for run_id in record.refs.get("runs", []):
            graph.edges.append(Edge(record.id, "from_run", run_id))
        for path in record.refs.get("paths", []):
            graph.edges.append(Edge(record.id, "touches", path))
        for cell in record.refs.get("cells", []):
            graph.edges.append(Edge(record.id, "also_in", cell))

    for record in tasklog.read(root):
        row = record.outcome
        cell = str(row.get("project", ""))
        task_id = str(row.get("task_id", ""))
        node_id = _task_node_id(cell, task_id)
        outcome = str(row.get("outcome", ""))
        parts = tuple(part for part in (
            str(row.get("title", "")),
            str(row.get("reason", "")),
            f"root cause: {record.root_cause}" if record.root_cause else "",
            record.note,
        ) if part)
        text = " -- ".join(parts)
        graph.nodes.append(
            Node(
                id=node_id,
                kind=TASK,
                cell=cell,
                text=text or task_id,
                date=str(row.get("recorded_at", ""))[:10],
                provenance=OBSERVED,
                label=outcome,
                meta={
                    "parts": parts,
                    "task_id": task_id,
                    "run_id": row.get("run_id", ""),
                    "commit": row.get("commit", ""),
                    "root_cause": record.root_cause,
                    "hint": row.get("hint", ""),
                    "cost_cents": row.get("cost_cents"),
                },
            )
        )
        if cell:
            seen_cells.add(cell)
        if row.get("run_id"):
            graph.edges.append(Edge(node_id, "in_run", str(row["run_id"])))

    for row in ledger.read(root):
        run_id = str(row.get("run_id", ""))
        if not run_id:
            continue
        cell = str(row.get("project", ""))
        graph.nodes.append(
            Node(
                id=run_id,
                kind=RUN,
                cell=cell,
                text=(
                    f"kept {row.get('completed', 0)}, discarded {row.get('failed', 0)}, "
                    f"escalated {row.get('escalated', 0)}"
                    + (f" -- halted: {row.get('halt_reason')}" if row.get("halt_reason") else "")
                ),
                date=str(row.get("started_at", ""))[:10],
                provenance=OBSERVED,
                label="run",
                meta={"refused": row.get("refused"), "spend_cents": row.get("spend_cents")},
            )
        )
        if cell:
            seen_cells.add(cell)

    return graph


# -- querying --------------------------------------------------------------


def search(
    graph: Graph,
    query: str,
    *,
    cell: str = "",
    kinds: tuple[str, ...] = (),
    since: str = "",
    cause: str = "",
    limit: int = DEFAULT_LIMIT,
    budget_chars: int = BUDGET_CHARS,
    include_proposed: bool = False,
    paths: list[str] | None = None,
    factory_only: bool = False,
) -> Answer:
    """The one read an agent makes. Ranked, filtered, and budgeted.

    Three things are enforced here rather than left to callers, because a
    caller that forgets any of them is a caller that quietly costs tokens or
    leaks a guess:

    * a **proposal is never returned** unless a person's tool asked for it;
    * `limit` is capped at `MAX_LIMIT` whatever was passed;
    * the rendered result stops at `budget_chars`, and says how many it left.

    `since` and `cause` are structured filters, and they are here rather than
    in the agent's tool schema on purpose. Free text is the right query surface
    for somebody with a problem in front of them; a date window and a
    root-cause bucket are what somebody *auditing* the graph wants, and every
    parameter added to the tool is paid for in the prompt on every task. What
    agents actually reach for is a measurement (`usage.py`), not a guess --
    a filter earns its place in the tool schema once the log shows the
    questions being asked in words instead.

    `paths` (not in the tool schema either) keeps only the findings about those files:
    nearest first (`EXACT`, `BENEATH`, `OWN_FOLDER`), and within that by the query's words,
    which then narrow as well as order. None means no file filter; an empty list matches
    nothing.

    `factory_only` (not in the tool schema either, and it overrides `cell`) keeps only what
    was filed with no project: a blank `cell` means every cell, so it cannot say this. A
    task or a run carries the project it ran on, so it is that project's.
    """
    pool = [n for n in graph.nodes if _searchable(n, include_proposed)]
    total = len(pool)
    if factory_only:
        cell = ""
        pool = [n for n in pool if not n.cell]
    with_paths = None
    if paths is not None:
        with_paths = sum(1 for n in pool if _ref_paths(n.meta.get("refs"))
                         and (not cell or n.cell == cell))
    if cell:
        pool = [n for n in pool if n.cell == cell or not n.cell]
    scoped = pool
    in_scope = len(pool)
    # id -> (nearness, how many of the files so near). Read before the filters below, so an
    # empty answer they caused is not called "nothing about these files".
    about: dict[str, tuple[int, int]] = {}
    if paths is not None:
        wanted = {clean_path(p) for p in paths}
        nearness = {n.id: _nearness(n, wanted) for n in pool}
        about = {node_id: near for node_id, near in nearness.items() if near[0]}
    if kinds:
        pool = [n for n in pool if n.kind in kinds]
    if since:
        pool = [n for n in pool if n.date >= since]
    if cause:
        pool = [n for n in pool if n.meta.get("root_cause") == cause]

    terms = _tokenize(query)
    left_matching = False
    if len(pool) < in_scope:
        # Told apart as objects, not by id: two attempts at one task share an id.
        searched = {id(n) for n in pool}
        left_matching = any(terms & n.tokens for n in scoped if id(n) not in searched)
    idf = _idf(pool)
    scored: list[Hit] = []
    for node in pool:
        if paths is not None and node.id not in about:
            continue
        if paths is None or query.strip():
            score = _score(node, terms, idf, cell)
        else:
            score = _weigh(1.0, node, cell)
        if score > 0:
            scored.append(Hit(node=node, score=score))

    # Deterministic: score, then the more recent, then the id. Two answers to
    # the same question on the same data must be the same answer. Two stable
    # sorts rather than one clever key -- the second is the tie-break, and a
    # string cannot be negated the way a score can.
    scored.sort(key=lambda h: (h.node.date, h.node.id), reverse=True)
    scored.sort(key=lambda h: -h.score)
    if paths is not None:
        scored.sort(key=lambda h: (-about[h.node.id][0], -h.score, -about[h.node.id][1]))

    kept: list[Hit] = []
    spent = 0
    for hit in scored[: max(1, min(limit, MAX_LIMIT))]:
        line = hit.line()
        if kept and spent + len(line) > budget_chars:
            break
        kept.append(hit)
        spent += len(line)

    dropped = sum(1 for n in graph.nodes if n.inherited and n.provenance == REJECTED)
    return Answer(
        query=query, hits=kept, matched=len(scored), searched=len(pool), total=total,
        dropped=dropped, with_paths=with_paths, about=len(about),
        scope="the factory itself" if factory_only
        else f"cell {cell}" if cell else "every cell",
        factory_only=factory_only, in_scope=in_scope, left_matching=left_matching,
    )


def detail(graph: Graph, node_id: str, budget_chars: int = 2000) -> str:
    """Open one id. The only place long text is ever returned.

    A superseded finding answers with what replaced it rather than with
    nothing: somebody arriving with an old id has to be told the belief moved,
    or they will conclude the factory never knew it.

    An id can stand for several items (each attempt at a task is one): all are
    answered, newest first, inside the same `budget_chars` (`_several`).
    """
    nodes = [n for n in graph.nodes if n.id == node_id]
    if not nodes:
        return f"No such id: {node_id}"
    if len(nodes) > 1:
        return _several(graph, nodes, budget_chars)
    node = nodes[0]

    lines = [f"{node.id}  [{node.label or node.kind}] {node.cell} {node.date}".rstrip()]
    lines.append(f"provenance: {node.provenance}")
    lines.extend(_warnings(graph, node))
    lines.append("")
    lines.append(_clip(node.text, 600))
    body = str(node.meta.get("detail", ""))
    if body:
        lines.append("")
        lines.append(_clip(body, 900))
    if node.meta.get("destination"):
        lines.append("")
        lines.append(f"mechanised as: {node.meta['destination']}")
    lines.extend(_refs_line(node))
    lines.extend(_related_line(graph, node_id))
    return _clip("\n".join(lines), budget_chars)


def _warnings(graph: Graph, node: Node) -> list[str]:
    """What a reader must be told before believing `node`."""
    lines = []
    if node.provenance == REJECTED:
        # Reachable with an id from a sweep or a commit message. Saying nothing
        # would render a rejected guess as ordinary text under an id, which is
        # the shape somebody trusts.
        lines.append("REJECTED: a person looked at this and did not agree with it.")
    elif node.provenance == PROPOSED:
        lines.append("PROPOSED: an agent's guess, not yet reviewed by anybody.")
    if node.inherited:
        lines.append(
            f"INHERITED: {INHERITED_LABEL} {node.date}. Another factory's belief, not "
            "confirmed here; weigh it by its date. Drop it with: watermill drop " + node.id
        )
    if node.stale:
        age = node.meta.get("age_days")
        lines.append(
            f"STALE: nobody has confirmed this in {age} days. Weigh it accordingly."
        )
    superseded_by = node.meta.get("superseded_by")
    if superseded_by:
        replacement = graph.by_id(str(superseded_by))
        lines.append(f"SUPERSEDED by {superseded_by}. This is no longer current.")
        if replacement is not None:
            lines.append(f"  now: {_clip(replacement.text, 300)}")
    return lines


def _refs_line(node: Node) -> list[str]:
    refs = node.meta.get("refs") or {}
    if not refs:
        return []
    return ["refs: " + "; ".join(f"{k}: {', '.join(v[:6])}" for k, v in refs.items())]


def _related_line(graph: Graph, node_id: str, said: frozenset[str] = frozenset()) -> list[str]:
    """What `node_id` is linked to, without what the answer has already `said`."""
    related = {_other(e, node_id) for e in graph.neighbours(node_id) if e.kind != "superseded_by"}
    related -= said
    return ["related: " + ", ".join(sorted(related)[:8])] if related else []


def _several(graph: Graph, nodes: list[Node], budget_chars: int) -> str:
    """Every item under one id, newest first: by its date, then the later line of its log.

    What they all have (provenance, a part of the text, refs, related) is said once. The
    room is shared, so a long item cannot push out the others; when not all fit, the
    oldest are left out and the first line says how many, and what warnings they carried.
    One `provenance:` line only: `recorded._OPENED` counts an open by it.
    """
    node_id = nodes[0].id
    newest = sorted(reversed(nodes), key=lambda n: n.date, reverse=True)
    noun = "attempts, " if all(n.kind == TASK for n in nodes) else "records share this id, "
    parts = [n.meta.get("parts") or (n.text,) for n in newest]
    shared = [p for p in parts[0] if all(p in other for other in parts)]
    provenance = newest[0].provenance
    refs = [_refs_line(n) for n in newest]
    same_refs = all(r == refs[0] for r in refs)

    def block(index: int) -> tuple[list[str], list[tuple[int, str]]]:
        """One item's lines, and where in them its long texts go."""
        node = newest[index]
        head = f"[{node.label or node.kind}] {node.cell} {node.date}".rstrip()
        if node.meta.get("run_id"):
            head += f", run {node.meta['run_id']}"
        if node.provenance != provenance:
            head += f", provenance differs: {node.provenance}"
        lines = ["", head, *_warnings(graph, node)]
        slots = []
        own = " -- ".join(p for p in parts[index] if p not in shared)
        for text, cap in ((own, 600), (str(node.meta.get("detail", "")), 900)):
            if text:
                slots.append((len(lines), _clip(" ".join(text.split()), cap)))
                lines.append("")
        if node.meta.get("destination"):
            lines.append(f"mechanised as: {node.meta['destination']}")
        if not same_refs:
            lines.extend(refs[index])
        return lines, slots

    for shown in range(len(newest), 0, -1):
        count = f"{node_id}  {len(newest)} {noun}newest first"
        left = newest[shown:]
        if left:
            count += f"; {len(left)} older left out to stay within {budget_chars} characters"
            lost = sorted({w.split()[0].rstrip(":") for n in left for w in _warnings(graph, n)
                           if not w.startswith(" ")})
            if lost:
                count += f" (among them: {', '.join(lost)})"
        lines = [count, f"provenance: {provenance}"]
        if shared:
            every = "every attempt: " if noun.startswith("attempts") else "every record: "
            lines.append(every + _clip(" ".join(" -- ".join(shared).split()), 600))
        texts: list[tuple[int, str]] = []
        for index in range(shown):
            own_lines, slots = block(index)
            texts.extend((len(lines) + at, text) for at, text in slots)
            lines.extend(own_lines)
        tail = (refs[0] if same_refs else []) + _related_line(
            graph, node_id, frozenset(str(n.meta.get("run_id", "")) for n in newest[:shown]))
        if tail:
            lines.extend(["", *tail])
        room = budget_chars - len("\n".join(lines))
        if room >= sum(min(len(text), SHARE_CHARS) for _, text in texts):
            break

    # Shortest first, so what a short text does not use goes to the longer ones.
    for position, (at, text) in enumerate(sorted(texts, key=lambda t: len(t[1]))):
        width = min(len(text), max(SHARE_CHARS, room // (len(texts) - position)))
        lines[at] = _clip(text, width)
        room -= len(lines[at])
    return _clip("\n".join(lines), budget_chars)


def _own_active_findings(graph: Graph) -> list[Node]:
    """The user's own findings that still stand: judged, not inherited, not superseded."""
    return [
        n for n in graph.nodes
        if n.kind == FINDING
        and n.provenance == JUDGED
        and not n.inherited
        and not n.meta.get("superseded_by")
    ]


def promotable(graph: Graph) -> list[tuple[str, list[Node]]]:
    """Lessons that have now appeared in two cells.

    Water Mill's filing rule -- a lesson is promoted when it has been seen
    twice, in two repositories -- has until now been enforced by memory. It is
    a graph query: findings whose text overlaps strongly and whose cells
    differ. Reported, never promoted automatically; the promotion is an edit to
    this repository's own doctrine and that is a person's to make.
    """
    findings = _own_active_findings(graph)
    groups: list[tuple[str, list[Node]]] = []
    used: set[str] = set()
    for index, node in enumerate(findings):
        if node.id in used:
            continue
        cluster = [node]
        for other in findings[index + 1:]:
            if other.id in used or other.cell == node.cell:
                continue
            if _overlap(node.tokens, other.tokens) >= 0.5:
                cluster.append(other)
        if len({n.cell for n in cluster if n.cell}) >= 2:
            for member in cluster:
                used.add(member.id)
            groups.append((node.text, cluster))
    return groups


def unmechanised(graph: Graph) -> list[Node]:
    """Active lessons that never became a gate check or a fence path.

    A lesson in prose is a suggestion; the same lesson in the gate cannot be
    ignored. Advice that has survived a sweep and is still only advice is the
    most common way knowledge here decays, so the sweep names it every month
    until somebody either mechanises it or says why it cannot be.
    """
    return [
        n for n in _own_active_findings(graph)
        if n.label == "lesson" and not n.meta.get("destination")
    ]


def missing_structure(graph: Graph) -> list[Node]:
    """Active findings still lacking a judged root cause or a tag after annotations
    merge. A `pending` cause is listed: it is the owner's judgement still owed."""
    return [
        n for n in _own_active_findings(graph)
        if n.meta.get("root_cause") in ("", knowledge.PENDING) or not n.meta.get("tags")
    ]


def unknown_cause(graph: Graph) -> list[Node]:
    """Active findings whose merged root cause is not one `FINDING_CAUSES` holds.

    Writing refuses such a value, so only an older or hand-written line carries one.
    A blank cause is `missing_structure`'s, not this list's.
    """
    return [
        n for n in _own_active_findings(graph)
        if n.meta.get("root_cause")
        and n.meta["root_cause"] not in knowledge.FINDING_CAUSES
    ]


def inherited(graph: Graph) -> list[Node]:
    """Findings that came with the starter and are still live (not dropped, not superseded).

    Listed apart by the sweep and never counted as the user's own: nobody here wrote them,
    so nobody here is asked to confirm, annotate or mechanise them.
    """
    return [
        n for n in graph.nodes
        if n.inherited and n.provenance == JUDGED and not n.meta.get("superseded_by")
    ]


def proposals(graph: Graph) -> list[Node]:
    """Agent proposals still waiting on a person. Never returned by search."""
    return [n for n in graph.nodes if n.provenance == PROPOSED]


def stale(graph: Graph) -> list[Node]:
    """Active findings nobody has vouched for inside the review window."""
    return [
        n for n in graph.nodes
        if n.kind == FINDING and n.provenance == JUDGED
        and n.stale and not n.meta.get("superseded_by")
    ]


# -- neighbours ------------------------------------------------------------

#: The measure under `neighbours`: the share of the two findings' words they have in common
#: (`_overlap` of `_tokenize`, over the finding's `text` alone). It takes nothing from the rest
#: of the graph, so `remember` and `findings-pr` give the same number for the same two.
#: Both thresholds were tried against the 131 findings of the six findings pull requests of
#: 2026-12-21 to 2026-12-23 (water-mill 277, 283, 284, 285, 289, 290) on a graph of about
#: 1,650. Four pairs a person had found by hand measured 0.21, 0.25, 0.28 and 0.29, all on a
#: shared file. The same thing said in other words scores low, so both thresholds are low, and
#: some pairs that say one thing will still be missed.
NEARLY_THE_SAME = 0.24
#: With a `refs.paths` entry and the cell in common: two findings about one file may disagree
#: in few shared words. Over those six pull requests 0.18 lists 9 lines in place of 24 and still
#: the four pairs, but loses two timings of one gate that disagree and a recorded fault that a
#: new finding describes fixing; about a third of the 15 extra lines are of no use to a reader.
SAME_FILES = 0.15

SAYS_NEARLY = "says nearly the same"
ON_SAME_FILES = "same files"


def neighbours(subject: knowledge.Record, pool: list[knowledge.Record]
               ) -> list[tuple[str, float, knowledge.Record]]:
    """`(label, score, record)` for the findings in `pool` worth reading beside `subject`.

    Those that say nearly the same come first, then those on the same files, closest first.
    Only an active finding is a neighbour: a superseded one is no longer believed, and an
    agent's proposal must not reach anybody this way. It says two findings are worth reading
    together, never that they disagree.
    """
    words = _tokenize(subject.text)
    paths = _ref_paths(subject.refs)
    found = []
    for other in pool:
        if other.id == subject.id or other.status != knowledge.ACTIVE:
            continue
        score = _overlap(words, _tokenize(other.text))
        if score >= NEARLY_THE_SAME:
            found.append((SAYS_NEARLY, score, other))
        elif score >= SAME_FILES and subject.cell == other.cell and paths & _ref_paths(other.refs):
            found.append((ON_SAME_FILES, score, other))
    found.sort(key=lambda hit: (hit[0] != SAYS_NEARLY, -hit[1], hit[2].id))
    return found


# -- files -----------------------------------------------------------------


class PathError(ValueError):
    """A file question that cannot be asked. `flag` is the argument at fault."""

    def __init__(self, flag: str, reason: str):
        super().__init__(reason)
        self.flag = flag


def clean_path(path: str) -> str:
    """A repository path as two of them are compared: no `./`, `//` or trailing slash."""
    return "/".join(part for part in path.strip().split("/") if part not in ("", "."))


def asked_path(path: str) -> str:
    """One `--path`, cleaned, or refused: it must name something inside the repository."""
    cleaned = clean_path(path)
    if not cleaned or path.strip().startswith("/") or ".." in cleaned.split("/"):
        raise PathError("--path", f"{path!r} is not a path from the repository's root")
    return cleaned


def changed_paths(repo: str, spec: str) -> list[str]:
    """What `git diff --name-only BASE...HEAD` names in `repo`, for `spec` BASE..HEAD.

    A renamed file counts under both names and a deleted one under its old name, so what
    was recorded before the change is still found.
    """
    if not repo.strip():
        raise PathError("--repo", "it is blank")
    ends = re.split(r"\.\.\.?", spec)
    if len(ends) != 2 or not all(end.strip() and not end.startswith("-") for end in ends):
        raise PathError("--diff", f"{spec!r} is not a range BASE..HEAD")
    # These would send git to another repository than `repo`.
    env = {k: v for k, v in os.environ.items()
           if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR")}

    def git(flag: str, reason: str, *args: str) -> str:
        try:
            done = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True,
                                  errors="replace", env=env, timeout=60)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise PathError(flag, f"git could not run: {exc}") from exc
        if done.returncode:
            raise PathError(flag, f"{reason} {done.stderr.strip()}".strip())
        return done.stdout

    git("--repo", f"{repo} is not a git repository.", "rev-parse", "--git-dir")
    for end in ends:
        git("--diff", f"{end!r} is not a commit in {repo}.",
            "rev-parse", "--verify", "--quiet", f"{end}^{{commit}}")
    out = git("--diff", f"git cannot compare {spec!r}.", "diff", "--name-only", "-z",
              "--no-renames", "--no-relative", f"{ends[0]}...{ends[1]}", "--")
    return [path for path in out.split("\0") if path]


def _ref_paths(refs: dict | None) -> set[str]:
    """The `paths` of a finding's `refs`, cleaned: they are typed by hand."""
    listed = (refs or {}).get("paths")
    if not isinstance(listed, list):
        return set()
    return {clean_path(str(p)) for p in listed} - {""}


def _nearness(node: Node, wanted: set[str]) -> tuple[int, int]:
    """(the nearest way `node` is about any of `wanted`, how many it is that near to)."""
    refs = _ref_paths(node.meta.get("refs"))
    near = []
    for path in wanted if refs else ():
        if path in refs:
            near.append(EXACT)
        elif any(ref.startswith(path + "/") for ref in refs):
            near.append(BENEATH)
        elif path.rpartition("/")[0] in refs:
            near.append(OWN_FOLDER)
    best = max(near, default=0)
    return best, near.count(best)


# -- internals -------------------------------------------------------------


def _searchable(node: Node, include_proposed: bool) -> bool:
    if node.meta.get("superseded_by"):
        return False
    if node.provenance == REJECTED:
        # Not even for `--include-proposed`, which is a person asking to see
        # what is *waiting* on them. A rejection is a decision already taken,
        # and re-surfacing it is asking the same question twice.
        return False
    return include_proposed or node.provenance != PROPOSED


def _score(node: Node, terms: frozenset[str], idf: dict[str, float], cell: str) -> float:
    hits = terms & node.tokens
    if not hits:
        return 0.0
    return _weigh(sum(idf.get(term, 1.0) for term in hits), node, cell,
                  in_refs=bool(terms & _tokenize(_refs_text(node.meta))))


def _weigh(score: float, node: Node, cell: str, in_refs: bool = False) -> float:
    """What a node's standing does to a score, whatever matched it."""
    # A human judgement outranks a mechanical outcome at equal relevance: the
    # outcome says a gate failed, the finding says why it keeps failing.
    if node.kind == FINDING:
        score *= 1.4
    if cell and node.cell == cell:
        score *= 1.5
    # A path named in a finding's refs is a strong signal -- an agent about to
    # edit `db.py` asking "db.py" wants exactly those.
    if in_refs:
        score *= 1.6
    if node.stale:
        # Weighed down, never hidden. A stale finding may be the only thing
        # anybody knows about this, and it is labelled when it is returned.
        score *= 0.7
    return score


def _idf(nodes: list[Node]) -> dict[str, float]:
    """Rarer words count for more. Without this every query matches every gate."""
    total = len(nodes) or 1
    counts: dict[str, int] = {}
    for node in nodes:
        for token in node.tokens:
            counts[token] = counts.get(token, 0) + 1
    return {token: 1.0 + (total / (1 + count)) ** 0.5 for token, count in counts.items()}


@lru_cache(maxsize=8192)
def _tokenize(text: str) -> frozenset[str]:
    """Words, with their punctuation stripped and their paths broken up.

    Two details earn their place. Trailing punctuation is stripped, because
    `migrations.` at the end of a sentence and `migrations` in a query are the
    same word and the first version of this matched neither against the other.
    And a path contributes its parts as well as itself, so an agent asking
    about `db` finds a finding about `db.py` -- while the whole token survives,
    so an exact path match still scores as the stronger signal.
    """
    words: set[str] = set()
    for raw in _WORD.findall((text or "").lower()):
        word = raw.strip("._-/")
        if len(word) < 2 or word in _STOP:
            continue
        words.add(word)
        for part in _SEPARATOR.split(word):
            if len(part) > 2 and part not in _STOP:
                words.add(part)
    return frozenset(words)


def _refs_text(meta: dict) -> str:
    refs = meta.get("refs") or {}
    return " ".join(" ".join(values) for values in refs.values() if isinstance(values, list))


def _overlap(left: frozenset[str], right: frozenset[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def _task_node_id(cell: str, task_id: str) -> str:
    return f"{cell}:{task_id}" if cell else task_id


def _other(edge: Edge, node_id: str) -> str:
    return edge.dst if edge.src == node_id else edge.src


def _clip(text: str, width: int) -> str:
    text = " ".join((text or "").split()) if "\n" not in (text or "") else (text or "")
    return text if len(text) <= width else text[: width - 3].rstrip() + "..."
