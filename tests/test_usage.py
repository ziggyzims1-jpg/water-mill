"""What was asked of the context graph, and whether it answered.

This log exists because the graph's failure modes are silent in both
directions: a tool nobody calls and a tool that answers everything produce the
same run summary, and so do a tool that answers nothing and a tool nobody
needed.
"""

from __future__ import annotations

import json
from pathlib import Path

from watermill import cli, knowledge, mcp, usage


def _server(tmp_path: Path, **kwargs) -> mcp.Server:
    defaults = {"cell": "zimmy", "run_id": "20260828-030000", "task_id": "t-4"}
    defaults.update(kwargs)
    return mcp.Server(root=tmp_path, **defaults)


def test_an_absent_log_is_no_calls_not_an_error(tmp_path: Path):
    assert usage.read(tmp_path) == []
    assert usage.stats([])["calls"] == 0
    assert usage.stats([])["hit_rate"] is None


def test_every_tool_call_is_recorded_with_the_task_that_made_it(tmp_path: Path):
    knowledge.record(tmp_path, cell="zimmy", kind="lesson", text="A finding about the gate.", root_cause="none", tags=("t",))
    server = _server(tmp_path)
    server.call("recall", {"query": "gate"})

    row = usage.read(tmp_path)[0]
    assert row["tool"] == "recall"
    assert row["query"] == "gate"
    assert row["hits"] == 1
    assert (row["run_id"], row["task_id"], row["cell"]) == ("20260828-030000", "t-4", "zimmy")


def test_a_question_that_came_back_empty_is_recorded_as_such(tmp_path: Path):
    """The point of the whole file: an unanswered question is the factory
    telling you which finding to write next, in the agent's own words."""
    knowledge.record(tmp_path, cell="zimmy", kind="lesson", text="Something unrelated.", root_cause="none", tags=("t",))
    server = _server(tmp_path)
    server.call("recall", {"query": "rate limits on the upstream API"})
    server.call("recall", {"query": "rate limits on the upstream API"})

    stats = usage.stats(usage.read(tmp_path))
    assert stats["empty"] == 2
    assert stats["hit_rate"] == 0.0
    assert stats["unanswered"] == {"rate limits on the upstream API": 2}


def test_the_hit_rate_counts_searches_and_not_the_other_tools(tmp_path: Path):
    knowledge.record(tmp_path, cell="zimmy", kind="lesson", text="A finding about the gate.", root_cause="none", tags=("t",))
    server = _server(tmp_path)
    server.call("recall", {"query": "gate"})
    server.call("recall", {"query": "nothing at all like it"})
    server.call("propose", {"root_cause": "pending", "tags": ["t"], "text": "Something learned."})

    stats = usage.stats(usage.read(tmp_path))
    assert (stats["searches"], stats["proposed"]) == (2, 1)
    assert stats["hit_rate"] == 0.5
    assert stats["tasks"] == 1


def test_a_window_excludes_what_came_before_it(tmp_path: Path):
    usage.record(tmp_path, tool="recall", query="old")
    rows = usage.read(tmp_path, since="2099-01-01")
    assert rows == []


def test_telemetry_never_fails_a_tool_call(tmp_path: Path):
    """A tool call that worked and a log line that did not write are different
    events, and only one of them is worth interrupting an agent for."""
    unwritable = tmp_path / "runs"
    unwritable.write_text("this is a file, so the log directory cannot be created")
    usage.record(tmp_path, tool="recall", query="x")  # must not raise
    assert usage.read(tmp_path) == []


def test_a_corrupt_line_does_not_hide_the_others(tmp_path: Path):
    usage.record(tmp_path, tool="recall", query="one")
    (tmp_path / usage.USAGE_FILENAME).open("a").write("{not json\n")
    usage.record(tmp_path, tool="recall", query="two")
    assert [r["query"] for r in usage.read(tmp_path)] == ["one", "two"]


def test_the_log_is_never_readable_through_the_graph(tmp_path: Path):
    """A tool that could see its own usage statistics would be a tool with an
    incentive. The telemetry lives beside the run history, not the findings."""
    from watermill import recall

    usage.record(tmp_path, tool="recall", query="a distinctive phrase nobody wrote down")
    graph = recall.build(tmp_path)
    assert recall.search(graph, "distinctive phrase").hits == []


def _run_line(root: Path, key: str, role: str, counts: dict | None = None,
              recorded_at: str = "2026-03-02T00:00:00+00:00", project: str = "demo") -> None:
    directory = root / "knowledge" / "agent-runs"
    directory.mkdir(parents=True, exist_ok=True)
    line = {"key": key, "source": "recorded", "project": project, "recorded_at": recorded_at,
            "detail": {"role": role, **(counts or {})}}
    with (directory / f"{key}.jsonl").open("a") as handle:
        handle.write(json.dumps(line) + "\n")


def _asked(calls=0, no_hit=0, opens=0):
    return {"recall_calls": calls, "recall_no_hit": no_hit, "recall_hits_shown": 4 * calls,
            "recall_detail_opens": opens, "recall_failed": 0, "recall_unread": 0}


def test_usage_reads_the_tracked_run_records_with_no_local_log(tmp_path: Path, capsys):
    _run_line(tmp_path, "a", "millstone", _asked(2, 1, 1))
    _run_line(tmp_path, "b", "millstone", _asked())
    _run_line(tmp_path, "c", "millstone")  # recorded before the counts existed
    _run_line(tmp_path, "d", "sluice", _asked(opens=1))
    _run_line(tmp_path, "e", "sluice", _asked(9))
    _run_line(tmp_path, "e", "sluice", _asked(3))  # a correction: the later line wins

    assert cli.main(["--root", str(tmp_path), "recall", "--usage"]) == 0

    local, tracked = capsys.readouterr().out.split("From the tracked run records", 1)
    assert "From the local log (runs/recall.jsonl" in local
    assert "The context graph has never been called." in local
    rows = [line.split() for line in tracked.splitlines()]
    assert rows[1] == ["project", "role", "runs", "no-counts", "asked", "never-asked", "calls", "no-hit", "hits", "opened", "failed", "unread"]
    assert rows[2] == ["demo", "millstone", "3", "1", "1", "1", "2", "1", "8", "1", "0", "0"]
    assert rows[3] == ["demo", "sluice", "2", "0", "2", "0", "3", "0", "12", "1", "0", "0"]
    assert "1 of 5 run(s) carry no recall counts" in tracked


def test_a_row_with_no_counts_at_all_shows_unknown_not_zero(tmp_path: Path, capsys):
    _run_line(tmp_path, "a", "bolter")
    cli.main(["--root", str(tmp_path), "recall", "--usage"])
    rows = [line.split() for line in capsys.readouterr().out.splitlines()]
    assert ["demo", "bolter", "1", "1", "0", "0", *"------"] in rows


def test_usage_names_the_registered_projects_with_no_checkout_here(tmp_path: Path, capsys):
    root, here = tmp_path / "factory", tmp_path / "here"
    _run_line(here, "a", "sluice", _asked(1), project="here")
    root.mkdir()
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: here\n    path: ../here\n"
        "  - name: gone\n    path: ../gone\n")
    cli.main(["--root", str(root), "recall", "--usage"])
    out = capsys.readouterr().out
    assert "Not counted (no checkout here): gone\n" in out
    assert "  here     sluice     1 " in out


def test_usage_since_filters_the_run_records_and_says_when_there_are_none(tmp_path: Path, capsys):
    _run_line(tmp_path, "a", "millstone", _asked(1), recorded_at="2026-03-01T23:00:00+00:00")
    cli.main(["--root", str(tmp_path), "recall", "--usage", "--since", "2026-03-02"])
    assert "no run recorded" in capsys.readouterr().out
