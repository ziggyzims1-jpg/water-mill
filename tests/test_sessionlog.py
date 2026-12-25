"""Transcripts to agents.jsonl: metadata only, deduplicated streaming, linked crew."""

from __future__ import annotations

import json
from pathlib import Path

from watermill import agentlog, cli, sessionlog

FIXTURES = Path(__file__).parent / "fixtures" / "sessions"
SESSION = "11111111-aaaa-bbbb-cccc-222222222222"
CANARY = "CANARY-PRIVATE-TEXT"

CREW = [
    agentlog.make_record(
        key="crew:zimmy-life-tracker-qyz", agent_kind="mill-crew", source="handoff",
        project="zimmy-life-tracker", subject="zimmy-life-tracker-qyz", outcome="landed",
        detail={"pr_number": 218},
    )
]


def _by_key(records):
    return {r["key"]: r for r in records}


def _collect(crew=CREW):
    known = [("zimmy-life-tracker", Path("/Users/x/code/demo"))]
    return _by_key(sessionlog.collect(FIXTURES, crew, known))


def test_a_session_counts_each_streamed_message_once():
    s = _collect()[f"session:{SESSION}"]
    d = s["detail"]
    # msg_1 was written three times with output_tokens 1 -> 5 -> 50: the largest, once.
    assert d["output_tokens"] == 50 + 7
    assert d["input_tokens"] == 2 + 2
    assert d["tokens_total"] == (50 + 7) + (2 + 2)  # input + output, never cache
    assert d["cache_creation_tokens"] == 100
    assert d["cache_read_tokens"] == 1000 + 2000
    assert (d["message_count"], d["tool_call_count"]) == (2, 2)
    assert d["models"] == ["claude-opus-5"]  # "<synthetic>" is not a model
    assert d["error_count"] == 1
    assert d["interrupted"] is True
    assert d["subagent_count"] == 4
    assert s["agent_kind"] == "session"
    assert s["cost_usd"] == 1.25  # stated by the transcript's own cost-state
    assert s["outcome"] is None and s["title"] is None
    assert s["project"] == s["detail"]["cwd_repo"] == "zimmy-life-tracker"


def test_a_subagent_uses_its_meta_and_never_guesses_outcome():
    r = _collect()[f"session:{SESSION}:agent-aexplore1"]
    assert r["agent_kind"] == "subagent:explore"
    assert r["outcome"] is None and r["cost_usd"] is None
    assert r["duration_seconds"] == 60.0
    assert r["detail"]["tool_call_count"] == 1
    assert r["detail"]["output_tokens"] == 30
    assert r["detail"]["tokens_total"] == 30 + 4
    # a non-crew description is a model's summary of private work: never kept
    assert r["title"] is None


def test_a_subagent_without_meta_is_still_recorded():
    r = _collect()[f"session:{SESSION}:agent-bnometa"]
    assert r["agent_kind"] == "subagent:unknown"
    assert r["title"] is None
    assert r["detail"]["output_tokens"] == 3


def test_a_crew_subagent_links_to_its_bead_without_a_second_outcome():
    recs = _collect()
    mill = recs[f"session:{SESSION}:agent-cmill"]
    assert mill["agent_kind"] == "mill-crew"
    assert mill["source"] == "transcript" and mill["outcome"] is None
    assert mill["detail"]["crew_key"] == "crew:zimmy-life-tracker-qyz"
    assert mill["subject"] == "zimmy-life-tracker-qyz"
    assert mill["project"] == "zimmy-life-tracker"
    assert mill["detail"]["role"] == "millstone"
    assert mill["detail"]["output_tokens"] == 90  # one message, streamed twice
    assert mill["detail"]["tool_call_count"] == 1  # its tool_use block, written twice
    assert mill["title"] == "Millstone: build thing zimmy-life-tracker-qyz"
    assert mill["detail"]["interrupted"] is True  # stoppedByUser in the meta
    assert "detail.crew_key" in mill["fields_inferred"]
    # a reviewer named only by its PR number links through the note's pr_number
    sluice = recs[f"session:{SESSION}:agent-dsluice"]
    assert sluice["detail"]["crew_key"] == "crew:zimmy-life-tracker-qyz"


def test_an_unknown_bead_links_nothing():
    mill = _collect(crew=[])[f"session:{SESSION}:agent-cmill"]
    assert mill["detail"]["crew_key"] is None and mill["subject"] is None
    assert mill["agent_kind"] == "mill-crew"


def test_no_transcript_content_reaches_a_record():
    records = sessionlog.collect(FIXTURES, CREW)
    assert len(records) == 5
    # message text, thinking, tool input, tool output (tool_result and toolUseResult),
    # summaries, the last prompt, ai-title, non-crew descriptions and the other
    # .meta.json fields all carry the canary in the fixtures: none may surface.
    assert CANARY not in json.dumps(records)
    for r in records:
        _assert_no_long_strings(r)


def _assert_no_long_strings(node, path="record"):
    safe = {"record.detail.transcript"}  # a path, not content
    if isinstance(node, dict):
        for k, v in node.items():
            _assert_no_long_strings(v, f"{path}.{k}")
    elif isinstance(node, list):
        for v in node:
            _assert_no_long_strings(v, path)
    elif isinstance(node, str) and path not in safe:
        assert len(node) <= sessionlog.TITLE_CAP, f"{path} carries {len(node)} chars"


def test_only_a_crew_label_is_free_text_and_it_is_clipped(tmp_path):
    agent = tmp_path / "-p" / "s1" / "subagents" / "agent-a1.jsonl"
    agent.parent.mkdir(parents=True)
    agent.write_text((FIXTURES / "-Users-x-code-demo" / SESSION / "subagents"
                      / "agent-cmill.jsonl").read_text())
    agent.with_suffix(".meta.json").write_text(json.dumps(
        {"agentType": "sluice", "description": "Sluice: " + "pasted text " * 40}))
    (r,) = sessionlog.collect(tmp_path)
    assert r["title"].startswith("Sluice: pasted") and len(r["title"]) <= sessionlog.TITLE_CAP
    assert all("pasted" not in json.dumps(v) for v in r["detail"].values())


def test_a_short_id_never_links_across_projects_from_inside_a_repo():
    other = agentlog.make_record(
        key="crew:water-mill-abc", agent_kind="mill-crew", source="handoff",
        project="water-mill", subject="water-mill-abc", outcome="landed")
    known = [("water-mill", Path("/w/code/water-mill"))]
    # a run inside an unregistered repo naming its own bead "abc" is not water-mill's
    assert sessionlog._anchored("/w/code/cheme-solver", known)
    assert sessionlog._link("abc", "cheme-solver", [other], anchored=True) is None
    # from the workshop root above the checkouts, a unique suffix is fair game
    assert not sessionlog._anchored("/w/code", known)
    assert sessionlog._link("abc", "code", [other], anchored=False) is other


def _sweep(root, *extra):
    return cli.main(["--root", str(root), "agents", "sweep", "--sessions-dir", str(FIXTURES),
                     "--settle-seconds", "0", *extra])


def test_sweep_is_idempotent_and_dry_run_writes_nothing(tmp_path, capsys):
    assert _sweep(tmp_path, "--dry-run") == 0
    assert not (tmp_path / "runs" / "agents.jsonl").exists()
    assert "5 record(s) new" in capsys.readouterr().out
    _sweep(tmp_path)
    first = (tmp_path / "runs" / "agents.jsonl").read_text()
    out = capsys.readouterr().out
    assert "mill-crew" in out and "session" in out
    _sweep(tmp_path)
    assert (tmp_path / "runs" / "agents.jsonl").read_text() == first
    assert CANARY not in first


def test_a_missing_sessions_dir_is_reported_not_raised(tmp_path, capsys):
    rc = cli.main(["--root", str(tmp_path), "agents", "sweep", "--sessions-dir",
                   str(tmp_path / "nope")])
    assert rc == 0 and "not found" in capsys.readouterr().out


def test_recently_modified_transcripts_are_left_for_later():
    now = FIXTURES.stat().st_mtime
    assert sessionlog.collect(FIXTURES, settle_seconds=10**9, now=now) == []


def _session(base: Path, sid: str, cwd: Path) -> None:
    (base / "p").mkdir(parents=True, exist_ok=True)
    line = {"type": "user", "timestamp": "2026-12-06T20:00:00Z", "cwd": str(cwd),
            "message": {"content": "hello"}}
    (base / "p" / f"{sid}.jsonl").write_text(json.dumps(line) + "\n")


def test_a_project_named_water_mill_does_not_take_the_factorys_folder(tmp_path):
    """Both folders are water-mill; before, only the project's was."""
    root = tmp_path / "factory"
    root.mkdir()
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: water-mill\n    path: ../other\n")
    base = tmp_path / "sessions"
    for sid, cwd in (("s1", root), ("s2", root / "x"), ("s3", tmp_path / "other" / "x")):
        _session(base, sid, cwd)
    assert cli.main(["--root", str(root), "agents", "sweep", "--sessions-dir", str(base),
                     "--settle-seconds", "0"]) == 0
    assert [r["project"] for r in agentlog.read(root)] == ["water-mill"] * 3


def test_a_name_may_hold_two_checkouts():
    known = [("water-mill", Path("/a/factory")), ("water-mill", Path("/b/other"))]
    for cwd in ("/a/factory/x", "/b/other/x"):
        assert sessionlog.repo_name(cwd, known) == "water-mill"
    assert not sessionlog._anchored("/a", known)
    assert not sessionlog._anchored("/b", known)
    assert sessionlog._anchored("/c/elsewhere", known)


def test_repo_name_follows_worktrees_and_registered_checkouts():
    known = [("zimmy-life-tracker", Path("/a/zimmy"))]
    assert sessionlog.repo_name("/a/zimmy/frontend", known) == "zimmy-life-tracker"
    assert sessionlog.repo_name("/Users/x/code/cheme-solver/.claude/worktrees/agent-1") \
        == "cheme-solver"
    assert sessionlog.repo_name(None) is None


def test_output_tokens_is_a_floor_when_messages_never_got_their_final_usage():
    records = _collect()
    s = records[f"session:{SESSION}"]
    assert s["detail"]["output_messages_final"] == 2  # a stop_reason line, whatever its value
    assert s["detail"]["output_messages_partial"] == 0
    assert s["detail"]["output_tokens_floor"] is False
    assert "detail.output_tokens" not in s["fields_inferred"]
    sub = records[f"session:{SESSION}:agent-aexplore1"]  # m1 never finished, m2 did
    assert (sub["detail"]["output_messages_final"], sub["detail"]["output_messages_partial"]) == (1, 1)
    assert sub["detail"]["output_tokens_floor"] is True
    assert {"detail.output_tokens", "detail.tokens_total"} <= set(sub["fields_inferred"])


def test_a_run_with_a_few_cut_off_messages_is_not_a_floor(tmp_path):
    # 1 partial in 40 (a session's last message cut off) is not a measurement bias.
    t = tmp_path / "-p" / "s1.jsonl"
    t.parent.mkdir(parents=True)
    rows = [{"type": "assistant", "timestamp": "2026-10-01T10:00:00Z",
             "message": {"id": f"m{i}", "model": "claude-opus-5",
                         "stop_reason": None if i == 0 else "end_turn",
                         "usage": {"output_tokens": 5}}} for i in range(40)]
    t.write_text("".join(json.dumps(r) + "\n" for r in rows))
    d = sessionlog.record_for(t, tmp_path)["detail"]
    assert (d["output_messages_partial"], d["output_tokens_floor"]) == (1, False)


def _stamped(kind, clock=None, **more):
    stamp = {"timestamp": f"2026-10-01T{clock}.000Z"} if clock else {}
    return {"type": kind, **stamp, **more}


def _queued(clock):
    return _stamped("attachment", clock, attachment={"type": "queued_command"})


def _reply(clock):
    return _stamped("assistant", clock, message={"id": "m1"})


def _times(tmp_path, *rows, name="p/s1/subagents/agent-a1.jsonl"):
    """(started_at, ended_at, duration_seconds) of a transcript holding `rows`."""
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    r = sessionlog.record_for(path, tmp_path)
    (swept,) = sessionlog.collect(tmp_path)
    assert (swept["started_at"], swept["duration_seconds"]) == (
        r["started_at"], r["duration_seconds"])
    return r["started_at"], r["ended_at"], r["duration_seconds"]


def test_a_message_queued_before_the_agent_started_is_not_its_start(tmp_path):
    assert _times(
        tmp_path, _queued("10:00:00"), _queued("10:05:00"),
        _stamped("user", "10:20:00"), _reply("10:21:30"),
    ) == ("2026-10-01T10:20:00.000Z", "2026-10-01T10:21:30.000Z", 90.0)


def test_attachment_lines_after_the_first_other_line_still_count(tmp_path):
    # one in the middle changes nothing, one at the end is still the end
    assert _times(
        tmp_path, _stamped("user", "10:20:00"), _queued("10:20:30"),
        _reply("10:21:00"), _queued("10:21:30"),
    ) == ("2026-10-01T10:20:00.000Z", "2026-10-01T10:21:30.000Z", 90.0)


def test_a_first_other_line_without_a_timestamp_still_ends_the_leading_run(tmp_path):
    assert _times(
        tmp_path, _queued("10:00:00"), _stamped("user"), _queued("10:20:00"), _reply("10:21:00"),
    ) == ("2026-10-01T10:20:00.000Z", "2026-10-01T10:21:00.000Z", 60.0)


def test_a_transcript_of_attachment_lines_only_has_no_times(tmp_path):
    assert _times(tmp_path, _queued("10:00:00"), _queued("10:05:00")) == (None, None, None)


def test_a_top_level_session_starts_at_its_first_stamp_even_on_an_attachment(tmp_path):
    # the trial's duration is a session's first to last timestamp (docs/TRIAL.md section 5)
    hook = _stamped("attachment", "10:00:00", attachment={"type": "hook_success"})
    rows = [hook, _stamped("user", "10:20:00"), _reply("10:21:30")]
    assert _times(tmp_path, *rows, name="p/s1.jsonl") == (
        "2026-10-01T10:00:00.000Z", "2026-10-01T10:21:30.000Z", None)


def test_sweep_rejects_json(tmp_path, capsys):
    assert cli.main(["--root", str(tmp_path), "agents", "sweep", "--json"]) == 2
    assert "--json" in capsys.readouterr().err
    assert not (tmp_path / "runs").exists()
