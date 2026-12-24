"""The context graph: what it returns, what it refuses to return, and its cost.

The assertions that matter most here are about *absence* -- a proposal that
must not come back, a superseded finding that must not come back, and a result
set that must not grow without bound. A retrieval layer fails silently in
exactly those three directions.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from watermill import cli, knowledge, ledger, mcp, recall, tasklog

TODAY = date(2026, 8, 28)


def _finding(root: Path, text: str, cell: str = "zimmy", **kw) -> dict:
    kw.setdefault("observed_at", "2026-08-20")
    kw.setdefault("root_cause", "none")
    kw.setdefault("tags", ("t",))
    return knowledge.record(root, cell=cell, kind=kw.pop("kind", "lesson"), text=text, **kw)


def _task(root: Path, task_id: str, project: str = "zimmy", **kw) -> None:
    tasklog.append_run(
        root,
        {
            "run_id": kw.pop("run_id", "20260820-030000"),
            "project": project,
            "tasks": [{
                "id": task_id,
                "title": kw.pop("title", "a task"),
                "outcome": kw.pop("outcome", "failed"),
                "reason": kw.pop("reason", ""),
            }],
        },
        root / "logs",
    )


def test_an_empty_factory_says_so_rather_than_returning_nothing(tmp_path: Path):
    """"Nothing recorded" and "nothing matched" are different answers, and a
    new factory being told it is a quiet one is how a tool loses its user."""
    answer = recall.search(recall.build(tmp_path), "anything")
    assert "Nothing has been recorded yet" in answer.render()


def test_no_match_is_reported_as_no_match(tmp_path: Path):
    _finding(tmp_path, "Migrations are append-only.")
    assert "No match" in recall.search(recall.build(tmp_path), "zzzzz").render()


def test_a_query_finds_the_finding_that_is_about_it(tmp_path: Path):
    _finding(tmp_path, "An index over a new column belongs in MIGRATIONS, not SCHEMA.")
    _finding(tmp_path, "The Libby sentry host moved and role=pointer is required.")
    answer = recall.search(recall.build(tmp_path), "migrations schema index")
    assert len(answer.hits) >= 1
    assert "MIGRATIONS" in answer.hits[0].node.text


def test_a_file_path_is_a_usable_query(tmp_path: Path):
    """An agent about to edit db.py asks "db.py"."""
    _finding(tmp_path, "Schema changes crash on boot if the index ships in SCHEMA.",
             refs={"paths": ["db.py"]})
    _finding(tmp_path, "Something about the frontend.", refs={"paths": ["frontend/src"]})
    answer = recall.search(recall.build(tmp_path), "db.py")
    assert answer.hits[0].node.meta["refs"]["paths"] == ["db.py"]


def test_an_agent_proposal_is_never_returned_by_search(tmp_path: Path):
    """The quarantine is enforced here, in the one place every reader goes
    through, rather than in each caller that might forget."""
    knowledge.propose(tmp_path, cell="zimmy", kind="lesson", text="A guess about migrations.", root_cause="pending", tags=("t",))
    graph = recall.build(tmp_path)
    assert recall.search(graph, "migrations").hits == []
    assert len(recall.proposals(graph)) == 1
    assert len(recall.search(graph, "migrations", include_proposed=True).hits) == 1


def test_a_promoted_proposal_becomes_visible(tmp_path: Path):
    line = knowledge.propose(tmp_path, cell="zimmy", kind="lesson", text="About migrations.", root_cause="pending", tags=("t",))
    knowledge.decide(tmp_path, line["id"], promote=True)
    assert recall.search(recall.build(tmp_path), "migrations").hits


def test_a_rejected_proposal_stays_invisible(tmp_path: Path):
    """Rejecting must not be the thing that publishes it.

    The provenance tier was derived as "proposed, else judged", which left
    `rejected` falling through to `judged`: a person who disagreed with a guess
    made it searchable by every agent, wearing the label reserved for a human
    judgement. The one decision that is supposed to bury a finding was the only
    one that released it.
    """
    line = knowledge.propose(
        tmp_path, cell="zimmy", kind="lesson", text="The gate is safe to skip on Fridays.",
        root_cause="pending", tags=("t",),
    )
    knowledge.decide(tmp_path, line["id"], promote=False, why="wrong and dangerous")
    graph = recall.build(tmp_path)

    assert recall.search(graph, "gate skip fridays").hits == []
    assert recall.search(graph, "gate skip fridays", include_proposed=True).hits == []
    assert graph.by_id(line["id"]).provenance == recall.REJECTED
    # It is not waiting on anybody either -- the sweep already heard about it.
    assert recall.proposals(graph) == []
    assert recall.unmechanised(graph) == []
    # Still openable by id, and honest about what happened to it.
    assert "REJECTED" in recall.detail(graph, line["id"])


def test_a_superseded_finding_is_not_returned_but_is_still_findable_by_id(tmp_path: Path):
    old = _finding(tmp_path, "The academic solver licence is current.")
    new = _finding(tmp_path, "The solver licence expired; HiGHS is the fallback.")
    knowledge.supersede(tmp_path, old["id"], new["id"])
    graph = recall.build(tmp_path)

    hits = recall.search(graph, "solver licence").hits
    assert [h.node.id for h in hits] == [new["id"]]

    text = recall.detail(graph, old["id"])
    assert "SUPERSEDED" in text and new["id"] in text
    assert "HiGHS" in text, "somebody arriving with the old id is told what replaced it"


def test_a_stale_finding_is_returned_and_labelled_rather_than_hidden(tmp_path: Path):
    """It may be the only thing anybody knows. Weighed down, never dropped."""
    _finding(tmp_path, "Something learned long ago about the gate.", observed_at="2026-01-01")
    answer = recall.search(recall.build(tmp_path, as_of=TODAY), "gate")
    assert answer.hits
    assert "stale" in answer.render()


def test_confirming_a_finding_clears_the_stale_label(tmp_path: Path):
    line = _finding(tmp_path, "Something about the gate.", observed_at="2026-01-01")
    knowledge.confirm(tmp_path, line["id"], on="2026-08-25")
    assert "stale" not in recall.search(recall.build(tmp_path, as_of=TODAY), "gate").render()


def test_the_result_set_is_capped_however_much_is_known(tmp_path: Path):
    """The cost of asking must not grow with the size of what is remembered."""
    for index in range(60):
        _finding(tmp_path, f"A finding about the gate, number {index}.")
    answer = recall.search(recall.build(tmp_path), "gate")
    assert len(answer.hits) == recall.DEFAULT_LIMIT
    assert answer.matched == 60
    assert answer.truncated
    assert "more match" in answer.render()


def test_the_limit_has_a_ceiling_no_caller_can_raise(tmp_path: Path):
    """The ceiling, with the character budget taken out of the way.

    Asserted against an effectively unbounded `budget_chars` on purpose. With
    the default budget the answer is cut to a handful of lines before `limit`
    is ever consulted, so this passed with the `MAX_LIMIT` clamp deleted --
    it was measuring the budget and reporting on the ceiling.
    """
    for index in range(80):
        _finding(tmp_path, f"A finding about the gate, number {index}.")
    answer = recall.search(
        recall.build(tmp_path), "gate", limit=500, budget_chars=10**6
    )
    assert len(answer.hits) == recall.MAX_LIMIT
    assert answer.matched == 80
    assert answer.truncated


def test_the_rendered_answer_stays_under_the_character_budget(tmp_path: Path):
    for index in range(40):
        _finding(tmp_path, "A very long finding about the gate " * 10 + str(index))
    answer = recall.search(recall.build(tmp_path), "gate", limit=20, budget_chars=600)
    body = "\n".join(h.line() for h in answer.hits)
    assert len(body) <= 600 + recall.LINE_CHARS
    assert answer.truncated


def test_one_hit_is_returned_even_when_it_exceeds_the_budget(tmp_path: Path):
    """An answer of nothing is worse than an answer of one line over budget."""
    _finding(tmp_path, "A very long finding about the gate " * 10)
    answer = recall.search(recall.build(tmp_path), "gate", budget_chars=10)
    assert len(answer.hits) == 1


def test_the_same_question_on_the_same_data_gives_the_same_answer(tmp_path: Path):
    for index in range(20):
        _finding(tmp_path, f"A finding about the gate, number {index}.")
    graph = recall.build(tmp_path)
    first = [h.node.id for h in recall.search(graph, "gate").hits]
    second = [h.node.id for h in recall.search(recall.build(tmp_path), "gate").hits]
    assert first == second


def test_a_human_finding_outranks_a_mechanical_outcome_at_equal_relevance(tmp_path: Path):
    _task(tmp_path, "t-1", title="fix the gate", reason="gate failed after the change")
    _finding(tmp_path, "The gate failed because make verify differs from CI.")
    # TODAY, not the clock: a stale finding is weighed down, so without the date
    # pinned this went red the day the helper's observed_at aged past review.
    hits = recall.search(recall.build(tmp_path, TODAY), "gate failed").hits
    assert hits[0].node.kind == recall.FINDING


def test_task_outcomes_and_runs_are_searchable_too(tmp_path: Path):
    """The mechanical history is most of what exists before anybody writes a
    finding, and a graph that ignored it would be empty for months."""
    _task(tmp_path, "t-7", title="add the reading plan", reason="modified fenced path(s): db.py")
    ledger.append(
        tmp_path,
        ledger.Entry.from_summary(
            {"run_id": "20260820-030000", "project": "zimmy", "started_at": "2026-08-20T03:00:00",
             "ended_at": "", "halt_reason": "queue exhausted",
             "counts": {"attempted": 1, "completed": 0, "failed": 1}},
            tmp_path / "logs",
        ),
    )
    graph = recall.build(tmp_path)
    assert recall.search(graph, "fenced path db.py").hits[0].node.kind == recall.TASK
    assert any(n.kind == recall.RUN for n in graph.nodes)


def test_a_cell_scoped_query_still_sees_factory_wide_findings(tmp_path: Path):
    """A lesson about the factory itself is true in every cell."""
    _finding(tmp_path, "A gate that differs from CI is two gates.", cell="")
    _finding(tmp_path, "Something about another project's gate.", cell="other")
    hits = recall.search(recall.build(tmp_path), "gate", cell="zimmy").hits
    assert [h.node.cell for h in hits] == [""]


def test_the_same_lesson_in_two_cells_is_reported_as_promotable(tmp_path: Path):
    """Water Mill's filing rule -- twice, in two repositories -- as a query
    rather than as something somebody has to remember."""
    _finding(tmp_path, "A queue with no show command produces vague work.", cell="zimmy")
    _finding(tmp_path, "A queue with no show command produces vague work.", cell="cell-1b")
    groups = recall.promotable(recall.build(tmp_path))
    assert len(groups) == 1
    assert {n.cell for n in groups[0][1]} == {"zimmy", "cell-1b"}


def test_the_same_lesson_twice_in_one_cell_is_not_promotable(tmp_path: Path):
    """One project's frictions are indistinguishable from its idiosyncrasies."""
    _finding(tmp_path, "A queue with no show command produces vague work.", cell="zimmy")
    _finding(tmp_path, "A queue with no show command produces vague work.", cell="zimmy")
    assert recall.promotable(recall.build(tmp_path)) == []


def test_a_lesson_that_never_became_a_check_is_named(tmp_path: Path):
    _finding(tmp_path, "Never edit the schema directly.", destination="fence")
    _finding(tmp_path, "The queue must print the whole spec.")
    pending = recall.unmechanised(recall.build(tmp_path))
    assert [n.text for n in pending] == ["The queue must print the whole spec."]


def test_the_sweep_lists_hold_only_judged_findings_of_your_own_that_still_stand():
    """Built by hand: `build` marks tasks and runs observed, so no file yields a judged node
    that is not a finding."""
    def node(node_id, cell="gamma", kind=recall.FINDING, provenance=recall.JUDGED,
             cause="no-such-cause", tags=(), **meta):
        return recall.Node(
            id=node_id, kind=kind, cell=cell, text="The same lesson.", date="2026-08-20",
            provenance=provenance, label="lesson",
            meta={"root_cause": cause, "tags": list(tags), **meta},
        )

    graph = recall.Graph(nodes=[
        node("first", cell="alpha"),
        node("second", cell="beta"),
        node("task", kind=recall.TASK),
        node("proposed", provenance=recall.PROPOSED),
        node("superseded", superseded_by="second"),
        node("shipped-pending", cause=knowledge.PENDING, tags=[knowledge.INHERITED]),
        node("shipped-unknown", tags=[knowledge.INHERITED]),
    ])

    def ids(nodes):
        return [n.id for n in nodes]

    assert [ids(cluster) for _, cluster in recall.promotable(graph)] == [["first", "second"]]
    assert ids(recall.unmechanised(graph)) == ["first", "second"]
    assert ids(recall.missing_structure(graph)) == ["first", "second"]
    assert ids(recall.unknown_cause(graph)) == ["first", "second"]


def test_detail_returns_the_body_that_search_deliberately_does_not(tmp_path: Path):
    _finding(tmp_path, "Short version.", detail="The long version, " * 20)
    graph = recall.build(tmp_path)
    node_id = recall.search(graph, "short version").hits[0].node.id
    assert "The long version" in recall.detail(graph, node_id)
    assert "The long version" not in recall.search(graph, "short version").render()


def test_detail_on_an_unknown_id_says_so(tmp_path: Path):
    assert "No such id" in recall.detail(recall.build(tmp_path), "f-nope")


def test_annotations_reach_the_graph_and_cause_filter_but_not_the_rendered_hit(tmp_path: Path):
    import json

    path = tmp_path / knowledge.KNOWLEDGE_FILENAME
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "kind_of_line": "finding", "id": "f-old", "cell": "zimmy", "kind": "lesson",
        "text": "Migrations must be idempotent.", "observed_at": "2026-08-20",
        "author": "human",
    }) + "\n")
    before = recall.search(recall.build(tmp_path), "migrations idempotent", cell="zimmy").render()
    assert not recall.search(recall.build(tmp_path), "migrations", cause="gate-hole").hits

    knowledge.annotate(tmp_path, "f-old", root_cause="gate-hole", tags=["db"])
    graph = recall.build(tmp_path)
    assert recall.search(graph, "migrations", cause="gate-hole").hits
    assert recall.missing_structure(graph) == []
    # Structure is metadata: the budgeted text an agent reads is unchanged.
    assert recall.search(graph, "migrations idempotent", cell="zimmy").render() == before


# -- a findings path that is not a regular file -----------------------------

NOTHING_YET = "Nothing has been recorded yet. This is a new factory, not a quiet one."
FORMS = {
    "search": (["gate"], NOTHING_YET + "\n"),
    "detail": (["--detail", "f-x"], "No such id: f-x\n"),
    "json": (["gate", "--json"],
             '{\n  "query": "gate",\n  "hits": [],\n  "matched": 0,\n  "searched": 0,\n'
             '  "total": 0,\n  "truncated": false\n}\n'),
}


def _findings_path(root: Path, what: str) -> Path:
    path = root / knowledge.KNOWLEDGE_FILENAME
    path.parent.mkdir(parents=True)
    if what == "folder":
        path.mkdir()
    elif what == "device":
        path.symlink_to("/dev/null")
    elif what == "empty":
        path.touch()
    return path


def _ask(root: Path, capsys, args: list[str]) -> tuple[int, str, str]:
    code = cli.main(["--root", str(root), "recall", *args])
    said = capsys.readouterr()
    return code, said.out, said.err


@pytest.mark.parametrize("what", ["folder", "device"])
@pytest.mark.parametrize("form", FORMS)
def test_recall_says_when_the_findings_path_is_not_a_regular_file(tmp_path, capsys, what, form):
    path = _findings_path(tmp_path, what)
    args, answer = FORMS[form]
    assert _ask(tmp_path, capsys, args) == (
        0, answer, f"watermill: warning: cannot read {path}: it is not a regular file.\n")


@pytest.mark.parametrize("what", ["missing", "empty"])
@pytest.mark.parametrize("form", FORMS)
def test_recall_says_nothing_about_a_missing_or_empty_findings_file(tmp_path, capsys, what, form):
    _findings_path(tmp_path, what)
    args, answer = FORMS[form]
    assert _ask(tmp_path, capsys, args) == (0, answer, "")


@pytest.mark.parametrize("args", [
    ["gate", "--path", "/abs"],
    ["gate", "--cell", "no-such-project"],
    ["gate", "--cell", "x", "--factory-only"],
])
def test_a_refused_question_gives_its_reason_and_no_findings_warning(tmp_path, capsys, args):
    _findings_path(tmp_path, "folder")
    (tmp_path / "projects.yaml").write_text("version: 1\nprojects: []\n", encoding="utf-8")
    code, out, err = _ask(tmp_path, capsys, args)
    assert (code, out) == (3, "")
    assert err.startswith("watermill: refused: ")
    assert "warning" not in err


def test_recall_usage_does_not_read_the_findings_and_says_nothing(tmp_path, capsys):
    _findings_path(tmp_path, "folder")
    code, _, err = _ask(tmp_path, capsys, ["--usage"])
    assert (code, err) == (0, "")


@pytest.mark.parametrize("what", ["folder", "device", "missing", "empty"])
def test_the_mcp_tool_answers_an_unreadable_graph_as_it_did(tmp_path, capsys, what):
    _findings_path(tmp_path, what)
    server = mcp.Server(tmp_path)
    assert server.call("recall", {"query": "gate"}) == (NOTHING_YET, False)
    assert server.call("detail", {"id": "f-x"}) == ("No such id: f-x", False)
    assert capsys.readouterr() == ("", "")
