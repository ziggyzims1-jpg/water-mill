"""`agents record` / `whoami`: an agent's own facts, metadata only, one record per run."""

from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
from pathlib import Path

import pytest

from watermill import agentlog, cli, knowledge, recorded, sessionlog

FIXTURES = Path(__file__).parent / "fixtures" / "sessions"
SESSION = "11111111-aaaa-bbbb-cccc-222222222222"
CANARY = "CANARY-PRIVATE-TEXT"
PROJ = FIXTURES / "-Users-x-code-demo"
SUB = PROJ / SESSION / "subagents"


@pytest.fixture(autouse=True)
def _no_ambient_session(monkeypatch):
    monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)


def _record(tmp_path, *argv, sessions=FIXTURES):
    out = tmp_path / "out"
    rc = cli.main(["agents", "record", "--sessions-dir", str(sessions), "--project", "demo",
                   "--out-dir", str(out), *argv])
    return rc, out


def _lines(out):
    return [json.loads(x) for p in sorted(out.glob("*.jsonl")) for x in p.read_text().splitlines()]


def test_a_record_carries_flags_and_transcript_numbers(tmp_path, capsys):
    rc, out = _record(tmp_path, "--role", "millstone", "--bead", "demo-qyz", "--pr", "7",
                      "--verdict", "landed", "--sluice-rounds", "2", "--arm", "A",
                      "--transcript", str(SUB / "agent-cmill.jsonl"))
    assert rc == 0
    (r,) = _lines(out)
    assert r["source"] == "recorded" and r["agent_kind"] == "mill-crew"
    assert r["key"] == f"session:{SESSION}:agent-cmill"  # the transcript's own key
    d = r["detail"]
    assert (d["role"], d["bead"], d["pr_number"], d["verdict"], d["sluice_rounds"], d["arm"]) \
        == ("millstone", "demo-qyz", 7, "landed", 2, "A")
    assert d["output_tokens"] == 90 and d["tokens_total"] > 0 and d["transcript_located"]
    assert d["crew_key"] == "crew:demo-qyz" and r["subject"] == "demo-qyz"
    assert r["duration_seconds"] is not None
    assert "tokens_total=" in capsys.readouterr().out


def test_the_record_path_leaks_no_transcript_content(tmp_path, capsys):
    """The 61r canary, on the path that writes into a TRACKED file."""
    for transcript in (SUB / "agent-cmill.jsonl", SUB / "agent-dsluice.jsonl",
                       PROJ / f"{SESSION}.jsonl"):
        rc, out = _record(tmp_path, "--role", "solo", "--bead", "demo-qyz",
                          "--transcript", str(transcript))
        assert rc == 0
    text = "".join(p.read_text() for p in out.glob("*.jsonl"))
    assert text and CANARY not in text
    assert CANARY not in capsys.readouterr().out + capsys.readouterr().err
    for r in _lines(out):
        for k, v in r["detail"].items():
            if isinstance(v, str) and k != "transcript":
                assert len(v) <= sessionlog.TITLE_CAP, k
        assert r["title"] is None  # not even a crew label


def test_flags_are_never_free_text(tmp_path, capsys):
    with pytest.raises(SystemExit):
        _record(tmp_path, "--verdict", CANARY)
    rc, out = _record(tmp_path, "--bead", f"x; {CANARY} \n rm -rf /")
    assert rc == 2 and not out.exists()
    assert "not a bead id" in capsys.readouterr().err


def test_a_tag_search_returns_a_path_and_keeps_nothing(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)
    sess = tmp_path / "sess"
    shutil.copytree(FIXTURES, sess)
    tag = sessionlog.new_tag()
    with (sess / "-Users-x-code-demo" / SESSION / "subagents" / "agent-dsluice.jsonl").open("a") as h:
        h.write(json.dumps({"type": "user", "timestamp": "2026-01-01T00:00:00Z",
                            "message": {"content": [{"type": "tool_result", "content": tag}]}}) + "\n")
    rc, out = _record(tmp_path, "--role", "sluice", "--bead", "demo-qyz", "--run-tag", tag,
                      "--transcript", "auto", sessions=sess)
    # no CLAUDE_CODE_SESSION_ID needed when the tag is unique across the dir
    assert rc == 0, capsys.readouterr().err
    (r,) = _lines(out)
    assert r["key"].endswith("agent-dsluice") and tag not in json.dumps(r)
    assert CANARY not in json.dumps(r)


def _live_tree(tmp_path, *names):
    base = tmp_path / "proj"
    sid = "sess-1"
    (base / "-d").mkdir(parents=True)
    (base / "-d" / f"{sid}.jsonl").write_text(
        (PROJ / f"{SESSION}.jsonl").read_text())
    for n, role in names:
        f = base / "-d" / sid / "subagents" / f"agent-{n}.jsonl"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text((SUB / "agent-cmill.jsonl").read_text())
        f.with_suffix(".meta.json").write_text(json.dumps({"agentType": role}))
    return base, sid


def test_self_location_never_guesses_a_crew_file(tmp_path):
    base, sid = _live_tree(tmp_path, ("a1", "millstone"), ("b2", "sluice"))
    solo = sessionlog.locate_own(base, session_id=sid, role="solo")
    assert solo.name == "sess-1.jsonl"  # the session's CLAUDE_CODE_SESSION_ID names it
    # even ONE fresh file of the role is not taken on trust: its twin may be
    # sitting in a long tool call and look stale
    with pytest.raises(sessionlog.LocateError, match="--run-tag") as err:
        sessionlog.locate_own(base, session_id=sid, role="millstone")
    assert err.value.refuse
    with pytest.raises(sessionlog.LocateError) as err:
        sessionlog.locate_own(base, session_id="no-such-session", role="solo")
    assert not err.value.refuse  # nothing to find here: flags alone are fine
    with pytest.raises(sessionlog.LocateError) as err:
        sessionlog.locate_own(tmp_path / "absent", session_id=sid, role="solo")
    assert not err.value.refuse


def _tag_into(path, tag):
    with path.open("a") as h:
        h.write(json.dumps({"type": "user", "timestamp": "2026-01-01T00:00:00Z",
                            "message": {"content": [{"type": "tool_result", "content": tag}]}})
                + "\n")


def test_a_tag_picks_the_right_twin_and_a_doubled_tag_is_refused(tmp_path):
    base, sid = _live_tree(tmp_path, ("a1", "millstone"), ("a2", "millstone"))
    tag = sessionlog.new_tag()
    twin = base / "-d" / sid / "subagents" / "agent-a2.jsonl"
    _tag_into(twin, tag)
    assert sessionlog.locate_own(base, session_id=sid, role="millstone", tag=tag) == twin
    _tag_into(base / "-d" / sid / "subagents" / "agent-a1.jsonl", tag)
    with pytest.raises(sessionlog.LocateError) as err:
        sessionlog.locate_own(base, session_id=sid, role="millstone", tag=tag)
    assert err.value.refuse


@pytest.mark.parametrize("tag", [None, "wm-run-notinanyfile"])
def test_a_crew_record_that_cannot_find_itself_writes_nothing(tmp_path, monkeypatch,
                                                              capsys, tag):
    """No tag, or a tag in no transcript (whoami in the SAME call): exit 2, no file.

    A flags-only line there would sit beside the laptop transcript's line for
    the same run under another key, and count the run twice.
    """
    base, sid = _live_tree(tmp_path, ("a1", "millstone"))
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", sid)
    argv = ["--role", "millstone", "--transcript", "auto"] + (["--run-tag", tag] if tag else [])
    rc, out = _record(tmp_path, *argv, sessions=base)
    assert rc == 2 and not out.exists()
    assert "nothing recorded" in capsys.readouterr().err


def test_an_unlocatable_transcript_still_records_the_flags(tmp_path, monkeypatch, capsys):
    """A cloud container may have no transcript: the facts are not lost with it."""
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", "nope")
    rc, out = _record(tmp_path, "--role", "solo", "--arm", "B", "--pr", "3",
                      "--transcript", "auto", sessions=tmp_path / "missing")
    assert rc == 0
    (r,) = _lines(out)
    assert r["detail"]["transcript_located"] is False and "tokens_total" not in r["detail"]
    assert r["detail"]["arm"] == "B" and r["key"].startswith("recorded:demo:solo")
    assert "transcript not located" in capsys.readouterr().err


def test_whoami_prints_a_fresh_tag(capsys):
    cli.main(["agents", "whoami"])
    a = capsys.readouterr().out.strip()
    cli.main(["agents", "whoami"])
    assert a.startswith(sessionlog.TAG_PREFIX) and a != capsys.readouterr().out.strip()


def _sweep(root, *extra):
    return cli.main(["--root", str(root), "agents", "sweep", "--sessions-dir", str(FIXTURES),
                     "--settle-seconds", "0", *extra])


@pytest.mark.parametrize("record_first", [True, False])
def test_a_recorded_line_and_the_laptop_transcript_are_one_record(tmp_path, record_first):
    root = tmp_path / "factory"
    (root / "runs").mkdir(parents=True)
    runs = root / "knowledge" / "agent-runs"
    cli.main(["agents", "record", "--sessions-dir", str(FIXTURES), "--project", "demo",
              "--out-dir", str(runs), "--role", "millstone", "--bead", "demo-qyz",
              "--transcript", str(SUB / "agent-cmill.jsonl")])
    if not record_first:
        # the sweep ran first: the transcript line is already in the log
        runs_moved = tmp_path / "held"
        runs.rename(runs_moved)
        _sweep(root)
        runs_moved.rename(runs)
    _sweep(root)
    _sweep(root)  # and idempotent
    rows = [r for r in agentlog.read(root) if r["key"] == f"session:{SESSION}:agent-cmill"]
    assert len(rows) == 1
    assert rows[0]["source"] == "recorded" and rows[0]["detail"]["bead"] == "demo-qyz"
    raw = [r for r in agentlog.read_all(root) if r["key"] == rows[0]["key"]]
    assert sum(r["source"] == "recorded" for r in raw) == 1  # ingested once
    if record_first:
        assert all(r["source"] == "recorded" for r in raw)  # the sweep did not add its own
    assert CANARY not in (root / "runs" / "agents.jsonl").read_text()


@pytest.mark.parametrize("recorded_first", [True, False])
def test_a_recorded_line_outranks_a_later_transcript_line_in_read(tmp_path, recorded_first):
    """The fold itself, whatever order the lines reached the log in."""
    t = agentlog.make_record(key="k1", agent_kind="mill-crew", source="transcript",
                             project="p", outcome=None, detail={"tokens_total": 10})
    r = agentlog.make_record(key="k1", agent_kind="mill-crew", source="recorded",
                             project="p", outcome=None, detail={"tokens_total": 12})
    log = tmp_path / agentlog.AGENTLOG_FILENAME
    log.parent.mkdir(parents=True)
    log.write_text("".join(json.dumps(x) + "\n" for x in ((r, t) if recorded_first else (t, r))))
    (row,) = agentlog.read(tmp_path)
    assert row["source"] == "recorded"
    assert agentlog.unseen(tmp_path, [t]) == []


def test_recorded_lines_count_in_per_run_stats_once(tmp_path):
    from watermill import agentcompare
    t = agentlog.make_record(key="k1", agent_kind="mill-crew", source="transcript",
                             project="p", outcome=None, detail={"tokens_total": 10})
    r = agentlog.make_record(key="k1", agent_kind="mill-crew", source="recorded",
                             project="p", outcome=None, detail={"tokens_total": 12})
    agentlog.append_new(tmp_path, [t])
    agentlog.append_new(tmp_path, [r])
    metric = next(m for m in agentcompare.METRICS if m.name == "tokens_total")
    pool = agentcompare._collect(agentlog.read(tmp_path), "crew", metric, None, True)
    assert pool["values"] == [12]


def test_the_recorded_directory_is_only_read_for_recorded_lines(tmp_path):
    d = tmp_path / "knowledge" / "agent-runs"
    d.mkdir(parents=True)
    forged = agentlog.make_record(key="x", agent_kind="session", source="handoff",
                                  project="p", outcome="landed")
    (d / "a.jsonl").write_text(json.dumps(forged) + "\nnot json\n")
    assert recorded.read_dir(d) == []


def test_a_recorded_floor_run_stays_inferred_for_compare(tmp_path):
    # water-mill-658: the flags replace prose guesses, never the floor marking
    rc, out = _record(tmp_path, "--role", "millstone", "--bead", "demo-qyz",
                      "--transcript", str(SUB / "agent-cmill.jsonl"))
    assert rc == 0
    (r,) = _lines(out)
    assert r["detail"]["output_tokens_floor"] is True
    assert set(sessionlog.FLOOR_FIELDS) <= set(r["fields_inferred"])


@pytest.mark.parametrize("action", ["whoami", "record"])
def test_json_is_rejected_off_compare(tmp_path, capsys, action):
    rc = cli.main(["agents", action, "--json", "--out-dir", str(tmp_path / "out")])
    assert rc == 2 and "--json is a compare-only flag" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


def _tree(root):
    """Every file and folder under `root`, with each file's bytes."""
    return {p.relative_to(root).as_posix(): p.read_bytes() if p.is_file() else None
            for p in sorted(root.rglob("*"))}


def test_a_dry_run_record_writes_nothing_and_prints_the_line(tmp_path, capsys):
    """water-mill-t30: `--dry-run` was accepted by `record`, ignored, and the file written."""
    repo = tmp_path / "repo"
    repo.mkdir()
    argv = ["--role", "solo", "--bead", "demo-qyz", "--pr", "7", "--verdict", "landed",
            "--outcome", "landed", "--dry-run"]
    rc, out = _record(tmp_path, *argv)
    assert rc == 0
    assert _tree(tmp_path) == {"repo": None}  # not even the folder
    printed = capsys.readouterr().out
    assert "dry run -- nothing written" in printed and "recorded recorded:" not in printed
    (line,) = [x for x in printed.splitlines() if x.startswith("{")]
    row = json.loads(line)
    assert (row["source"], row["detail"]["bead"], row["detail"]["pr_number"]) \
        == ("recorded", "demo-qyz", 7)
    assert str(out / "solo-demo-qyz-") in printed


def test_a_dry_run_record_leaves_the_default_folder_and_an_existing_file_alone(
        tmp_path, monkeypatch, capsys):
    """No --out-dir: the folder is the cwd's <repo>/knowledge/agent-runs."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    argv = ["agents", "record", "--sessions-dir", str(FIXTURES), "--project", "demo",
            "--role", "millstone", "--bead", "demo-qyz",
            "--transcript", str(SUB / "agent-cmill.jsonl")]
    assert cli.main([*argv, "--dry-run"]) == 0
    assert _tree(tmp_path) == {}
    assert cli.main(argv) == 0  # a real record, then a dry run beside it
    before = _tree(tmp_path)
    assert any(name.startswith("knowledge/agent-runs/millstone-demo-qyz-") for name in before)
    capsys.readouterr()
    assert cli.main([*argv, "--dry-run"]) == 0
    assert _tree(tmp_path) == before
    # the preview is the real record: same file, same line but for the second it was made
    printed = capsys.readouterr().out
    (written,) = (tmp_path / "knowledge" / "agent-runs").iterdir()
    assert f"-> {written}\n" in printed
    (line,) = [x for x in printed.splitlines() if x.startswith("{")]
    stamp = re.compile(r'"recorded_at": "[^"]+"')
    assert stamp.sub("", line) == stamp.sub("", written.read_text().removesuffix("\n"))


@pytest.mark.parametrize("other_time", ["2026-11-10T04:35:38+00:00", "2026-11-11T03:35:38+00:00"])
def test_flags_only_runs_at_different_times_get_different_files(tmp_path, other_time):
    """No transcript and no tag: the name was the key's last 12 characters,
    '-35-38-00-00', so it read oddly and any two runs at the same mm:ss shared a file."""
    def name(when):
        record = {"key": f"recorded:p:solo:p-1:{when}", "detail": {"role": "solo", "bead": "p-1"}}
        return recorded.path_for(tmp_path, record).name

    first = name("2026-11-10T03:35:38+00:00")
    assert re.fullmatch(r"solo-p-1-[0-9a-f]{12}\.jsonl", first), first
    assert name(other_time) != first
    assert name("2026-11-10T03:35:38+00:00") == first  # one key, one file


# -- how often this agent asked the context graph -----------------------------

_RECALL_FIELDS = ("recall_calls", "recall_no_hit", "recall_hits_shown",
                  "recall_detail_opens", "recall_failed", "recall_unread")


def _graph(tmp_path):
    """What the command line really prints for a hit, a miss and an open, on a
    two-finding graph, so a change to a printed shape fails here."""
    root = tmp_path / "graph"
    for text in ("A sluice gate opens from the cell side only.",
                 "A sluice gate sticks after a frost."):
        fid = knowledge.record(root, "", "lesson", text, root_cause="pending",
                               tags=("t",))["id"]

    def say(*args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            assert cli.main(["--root", str(root), "recall", *args]) == 0
        return out.getvalue().rstrip("\n")

    return say("sluice gate"), say(f"zzz {CANARY}"), say("--detail", fid)


def _transcript(tmp_path, *bash, name="agent-x.jsonl"):
    """A subagent transcript of Bash calls: (command, output) or (command, output, is_error)."""
    path = tmp_path / "sess" / "subagents" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for n, (command, output, *error) in enumerate(bash):
        use = {"type": "tool_use", "id": f"t{n}", "name": "Bash", "input": {"command": command}}
        rows.append({"type": "assistant", "timestamp": "2026-01-01T00:00:00Z",
                     "message": {"id": f"m{n}", "model": "m", "content": [use]}})
        result = {"type": "tool_result", "tool_use_id": f"t{n}", "content": output,
                  "is_error": bool(error)}
        rows.append({"type": "user", "timestamp": "2026-01-01T00:00:01Z",
                     "message": {"content": [result]}})
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return path


def _counts(calls=0, no_hit=0, hits=0, opens=0, failed=0, unread=0):
    return dict(zip(_RECALL_FIELDS, (calls, no_hit, hits, opens, failed, unread), strict=True))


@pytest.mark.parametrize("args", ["q", "--detail f-x", "q --json"])
def test_the_not_a_regular_file_warning_changes_no_recall_count(tmp_path, capsys, args):
    (tmp_path / knowledge.KNOWLEDGE_FILENAME).mkdir(parents=True)
    assert cli.main(["--root", str(tmp_path), "recall", *args.split()]) == 0
    said = capsys.readouterr()
    assert said.err
    # Two calls in one command and only one answer in the output, so a line read as an
    # empty answer or as an error would add to the counts. A transcript holds the two
    # streams together.
    command = f"watermill recall {args}; watermill recall {args} >/dev/null"
    alone = recorded.recall_use(_transcript(tmp_path, (command, said.out)))
    assert recorded.recall_use(_transcript(tmp_path, (command, said.err + said.out))) == alone


def test_a_record_carries_the_recall_counts_and_no_query_text(tmp_path, capsys):
    hit, miss, detail = _graph(tmp_path)
    path = _transcript(
        tmp_path,
        (f'$WM/bin/watermill recall "sluice gate {CANARY}" --cell x', hit),
        (f"$WM/bin/watermill recall 'zzz {CANARY}'", miss),
        (f"$WM/bin/watermill recall --detail {CANARY}", detail))
    rc, out = _record(tmp_path, "--role", "millstone", "--transcript", str(path))
    assert rc == 0
    (r,) = _lines(out)
    assert {k: r["detail"][k] for k in _RECALL_FIELDS} == _counts(2, 1, 2, 1)
    assert CANARY not in json.dumps(r) and "sluice gate" not in json.dumps(r)
    assert CANARY not in "".join(capsys.readouterr())


def test_an_agent_that_never_asked_records_zeros(tmp_path):
    path = _transcript(tmp_path, ("git status", "clean"))
    rc, out = _record(tmp_path, "--role", "millstone", "--transcript", str(path))
    assert rc == 0
    (r,) = _lines(out)
    assert {k: r["detail"].get(k) for k in _RECALL_FIELDS} == _counts()


@pytest.mark.parametrize("content", [None, "not json\n", '{"type": "user"}\n'])
def test_without_a_readable_transcript_no_count_is_claimed(tmp_path, content):
    argv = ["--role", "solo"]
    if content is not None:
        path = tmp_path / "t.jsonl"
        path.write_text(content)
        argv += ["--transcript", str(path)]
    rc, out = _record(tmp_path, *argv)
    assert rc == 0
    (r,) = _lines(out)
    assert not set(_RECALL_FIELDS) & set(r["detail"])


def _use(tmp_path, *bash):
    return recorded.recall_use(_transcript(tmp_path, *bash))


@pytest.mark.parametrize("command", [
    "watermill recall q",
    ".venv/bin/python bin/watermill recall q",
    "python3 -m watermill recall q",
    "cd /x && timeout 60 $WM/bin/watermill --root /x recall q 2>&1 | head -20",
    'B="/x/.venv/bin/python bin/watermill"; $B recall q',
    "X=1 ${WM}/.venv/bin/python $FW/bin/watermill recall q",
    "watermill \\\n  recall q",
    "test -x bin/watermill && bin/watermill recall q || echo none",
    "cat <<EOF > n.md\nnotes\nbin/watermill recall x\nEOF\nbin/watermill recall q",
    "2>/dev/null bin/watermill recall q",
    "out=$(bin/watermill recall q); echo \"$out\"",
    "git status # what's here\nbin/watermill recall q",
    "echo a#b; bin/watermill recall 'q; r'",
    "export W=bin/watermill; $W recall q",
    'PY=/x/python; W="$PY /x/bin/watermill"; $W recall q',
    'D=/x/bin; "${D}/watermill" recall q',
    "bin/watermill recall q <<< 'x'; diff <(cat a) b 2>&1",
])
def test_the_shapes_an_agent_calls_recall_in(tmp_path, command):
    hit, _, _ = _graph(tmp_path)
    assert _use(tmp_path, (command, hit)) == _counts(calls=1, hits=2)


@pytest.mark.parametrize("command", [
    "grep -rn 'watermill recall' docs",
    "echo watermill recall q",
    'echo "run: bin/watermill recall q"',
    "cat > n.md <<'EOF'\nbin/watermill recall q\nEOF\ngit status",
    "# bin/watermill recall q\nls",
    "bin/watermill recall --usage",
    "bin/watermill recall --help",
    "bin/watermill remember '' lesson 'recall is cheap'",
])
def test_a_mention_of_recall_is_not_a_call(tmp_path, command):
    hit, _, _ = _graph(tmp_path)  # output that looks like hits is not read either
    assert _use(tmp_path, (command, hit)) == _counts()


def test_several_calls_and_loops_in_one_command(tmp_path):
    hit, miss, detail = _graph(tmp_path)
    assert _use(tmp_path, ("bin/watermill recall a; bin/watermill recall b\nbin/watermill recall c",
                           f"{hit}\n{miss}\n{miss}")) == _counts(calls=3, no_hit=2, hits=2)
    # a literal word list is multiplied out even when head cuts the output
    assert _use(tmp_path, ("for i in a b c; do bin/watermill recall --detail $i | head -1; done",
                           detail.splitlines()[0])) == _counts(opens=3, unread=3)
    # a list the command does not spell out is counted from the answers
    assert _use(tmp_path, ("for i in $IDS; do bin/watermill recall --detail $i; done",
                           f"{detail}\n{detail}")) == _counts(opens=2)


def test_failed_and_unread_calls(tmp_path):
    hit, miss, _ = _graph(tmp_path)
    usage_error = "usage: watermill recall [-h]\nwatermill: error: unrecognized arguments: --path"
    assert _use(tmp_path, ("bin/watermill recall --path x", usage_error)) == _counts(1, failed=1)
    gone = "bash: ../water-mill/bin/watermill: No such file or directory"
    assert _use(tmp_path, ("../water-mill/bin/watermill recall q", gone, True)) \
        == _counts(1, failed=1)
    assert _use(tmp_path, ("bin/watermill recall q", "Permission denied", True)) \
        == _counts(1, failed=1)
    # a later command in the chain failing does not fail an answered call
    assert _use(tmp_path, ("bin/watermill recall q; false", hit, True)) == _counts(1, hits=2)
    assert _use(tmp_path, ("bin/watermill recall q >/dev/null", "")) == _counts(1, unread=1)


def test_a_neighbouring_command_does_not_change_an_answered_call(tmp_path):
    hit, miss, detail = _graph(tmp_path)
    crash = "Traceback (most recent call last):\nValueError: x"
    assert _use(tmp_path, ("bin/watermill recall q; python3 x.py", f"{hit}\n{crash}", True)) \
        == _counts(1, hits=2)
    assert _use(tmp_path, ("bin/watermill recall q; bin/watermill recall --bad",
                           f"{hit}\nwatermill: error: unrecognized arguments: --bad", True)) \
        == _counts(2, hits=2, failed=1)
    # saved output printed beside one search does not make it three
    assert _use(tmp_path, ("bin/watermill recall q; cat saved.txt", f"{miss}\n{miss}\n{miss}")) \
        == _counts(1, no_hit=1)
    assert _use(tmp_path, ("bin/watermill recall --detail f-1; cat saved.txt",
                           f"{detail}\n{detail}\n{hit}")) == _counts(opens=1)


@pytest.mark.parametrize("command", [
    "for i in $QS; do bin/watermill recall $i; done",
    "for i in {1..3}; do bin/watermill recall $i; done",
    "while read q; do bin/watermill recall $q; done < qs",
    'ask() { bin/watermill recall "$1"; }; ask a; ask b; ask c',
])
def test_a_call_that_may_repeat_is_raised_to_the_answers_seen(tmp_path, command):
    hit, miss, _ = _graph(tmp_path)
    assert _use(tmp_path, (command, f"{miss}\n{hit}\n{miss}")) == _counts(3, no_hit=2, hits=2)


def test_json_output_is_read_too(tmp_path):
    out = json.dumps({"query": "q", "hits": [{"id": "a"}, {"id": "b"}]}, indent=2)
    empty = json.dumps({"query": "q", "hits": []}, indent=2)
    assert _use(tmp_path, ("bin/watermill recall q --json", f"{out}\n{empty}")) \
        == _counts(1, no_hit=1, hits=2)


def _printed(root, capsys, *argv):
    """What `watermill recall` really prints (stdout, then stderr), on the graph at `root`."""
    (root / "projects.yaml").write_text("version: 1\nprojects:\n  - name: x\n    path: ../x\n")
    capsys.readouterr()
    cli.main(["--root", str(root), "recall", *argv])
    got = capsys.readouterr()
    return got.out + got.err


@pytest.mark.parametrize("command, argv", [
    ("$WM/bin/watermill recall --path zzz.py --cell x", ("--path", "zzz.py", "--cell", "x")),
    ('bin/watermill recall --diff origin/main..origin/b --repo "$REPO" | head -5',
     ("--path", "zzz.py")),
    ("bin/watermill recall zebra --path a.py", ("zebra", "--path", "a.py")),
])
def test_a_file_question_with_no_hit_is_a_search_that_found_nothing(tmp_path, capsys,
                                                                    command, argv):
    knowledge.record(tmp_path, "x", "lesson", "A lesson.", root_cause="pending",
                     tags=("t",), refs={"paths": ["a.py"]})
    printed = _printed(tmp_path, capsys, *argv)
    assert printed.startswith("No finding about these files")
    assert _use(tmp_path, (command, printed)) == _counts(1, no_hit=1)


def test_a_file_question_that_is_answered_counts_its_hits(tmp_path, capsys):
    knowledge.record(tmp_path, "x", "lesson", "A lesson.", root_cause="pending",
                     tags=("t",), refs={"paths": ["a.py", "b.py"]})
    printed = _printed(tmp_path, capsys, "--path", "a.py")
    assert _use(tmp_path, ("bin/watermill recall --path a.py --path b.py", printed)) \
        == _counts(1, hits=1)
    empty = _printed(tmp_path, capsys, "--path", "zzz.py", "--json")
    assert _use(tmp_path, ("bin/watermill recall --path zzz.py --json", empty)) \
        == _counts(1, no_hit=1)


@pytest.mark.parametrize("argv", [
    ("q", "--cell", "nosuch"), ("--path", ""), ("--diff", "main"),
    ("--diff", "a..b", "--repo", "/no/such/folder"),
])
@pytest.mark.parametrize("command, is_error", [
    ("bin/watermill recall q", True),                  # the exit code is the call's
    ("bin/watermill recall q 2>&1 | head -3", False),  # hidden by a pipe
    ("bin/watermill recall q; true", False),           # hidden by a later command
])
def test_a_refused_question_is_a_failed_one_however_it_is_run(tmp_path, capsys, argv,
                                                              command, is_error):
    printed = _printed(tmp_path, capsys, *argv)
    assert printed.startswith("watermill: refused: --")
    run = (command, printed, True) if is_error else (command, printed)  # a third item: error
    assert _use(tmp_path, run) == _counts(1, failed=1)


@pytest.mark.parametrize("command, is_error", [
    ("bin/watermill recall", True),
    ("bin/watermill recall '' --factory-only 2>&1 | head -3", False),
    ("bin/watermill recall --since 2026-01-01; true", False),
])
def test_a_call_that_asked_nothing_is_a_failed_one(tmp_path, capsys, command, is_error):
    printed = _printed(tmp_path, capsys)
    run = (command, printed, True) if is_error else (command, printed)
    assert _use(tmp_path, run) == _counts(1, failed=1)


def test_another_commands_refusal_is_not_recalls(tmp_path):
    hit, _, _ = _graph(tmp_path)
    assert _use(tmp_path, ("bin/watermill recall q; bin/watermill confirm f-x",
                           f"{hit}\nrefused: no finding f-x", True)) == _counts(1, hits=2)


def test_a_call_written_on_two_transcript_lines_is_one_call(tmp_path):
    hit, _, _ = _graph(tmp_path)
    path = _transcript(tmp_path, ("bin/watermill recall q", hit))
    first = path.read_text().splitlines()[0]
    path.write_text(path.read_text() + first + "\n")  # the same tool_use id again
    assert recorded.recall_use(path) == _counts(calls=1, hits=2)


def test_the_mcp_tools_are_counted(tmp_path):
    hit, _, detail = _graph(tmp_path)
    path = _transcript(tmp_path, ("x", hit), ("x", detail))
    text = path.read_text()
    text = text.replace('"name": "Bash"', '"name": "mcp__watermill__recall"', 1)
    path.write_text(text.replace('"name": "Bash"', '"name": "mcp__watermill__detail"', 1))
    assert recorded.recall_use(path) == _counts(calls=1, hits=2, opens=1)


def _run_line(tokens, when, key="session:s:agent-a"):
    row = agentlog.make_record(key=key, agent_kind="mill-crew", source="recorded",
                               project="demo", outcome=None, detail={"output_tokens": tokens})
    if when is None:
        del row["recorded_at"]
    else:
        row["recorded_at"] = when
    return row


def _run_file(checkout, name, *rows):
    d = checkout / "knowledge" / "agent-runs"
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text("".join(json.dumps(r) + "\n" for r in rows))


def _sweep_twice(root, capsys):
    """Sweep, then sweep again: the lines the second one added, and what is read."""
    log = root / agentlog.AGENTLOG_FILENAME
    assert _sweep(root, "--no-sessions") == 0
    first = log.read_text()
    capsys.readouterr()
    assert _sweep(root, "--no-sessions") == 0
    assert "0 record(s) new" in capsys.readouterr().out
    assert log.read_text() == first
    return [r["detail"]["output_tokens"] for r in agentlog.read(root)]


EARLY, LATE = "2026-12-06T20:01:05+00:00", "2026-12-06T20:01:16+00:00"


@pytest.mark.parametrize("files", [
    {"a.jsonl": [_run_line(1, EARLY), _run_line(2, LATE)]},
    # across two files, the later line in the file that sorts first
    {"a.jsonl": [_run_line(2, LATE)], "b.jsonl": [_run_line(1, EARLY)]},
], ids=["one-file", "two-files"])
def test_a_key_recorded_twice_is_swept_once_with_its_latest_line(tmp_path, capsys, files):
    """water-mill-3472: every sweep appended both lines again."""
    for name, rows in files.items():
        _run_file(tmp_path, name, *rows)
    assert _sweep_twice(tmp_path, capsys) == [2]


@pytest.mark.parametrize("holder", ["water-mill", "demo"])
def test_a_key_recorded_in_two_checkouts_is_swept_once(tmp_path, capsys, holder):
    """The later line wins from either checkout, and is listed under its own; the
    other checkout stays in the answer with nothing."""
    root = tmp_path / "factory"
    root.mkdir()
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: demo\n    path: ../demo\n")
    checkouts = {"water-mill": root, "demo": tmp_path / "demo"}
    late, early = _run_line(2, LATE), _run_line(1, EARLY)
    for name, checkout in checkouts.items():
        _run_file(checkout, "a.jsonl", late if name == holder else early)
    assert recorded.collect(root) == {n: [late] if n == holder else [] for n in checkouts}
    assert _sweep_twice(root, capsys) == [2]


def test_a_project_named_water_mill_keeps_the_factorys_recorded_lines(tmp_path, capsys):
    """The project's folder replaced the factory's under the one name."""
    root = tmp_path / "factory"
    root.mkdir()
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: water-mill\n    path: ../other\n")
    mine = _run_line(1, EARLY)
    _run_file(root, "a.jsonl", mine)
    (tmp_path / "other" / "knowledge" / "agent-runs").mkdir(parents=True)
    assert recorded.collect(root) == {"water-mill": [mine]}
    theirs = _run_line(2, EARLY, key="session:s:agent-b")
    _run_file(tmp_path / "other", "a.jsonl", theirs)
    assert recorded.collect(root) == {"water-mill": [mine, theirs]}
    assert _sweep_twice(root, capsys) == [1, 2]


@pytest.mark.parametrize("first, second", [
    (LATE, LATE),   # equal: the line read later
    (None, None),   # neither dated: the line read later
    (None, EARLY),  # an undated line loses to a dated one, wherever it is read
    (5, EARLY),     # a stamp that is not text counts as none
], ids=["equal", "undated", "undated-first", "not-text"])
def test_equal_or_missing_recorded_at_picks_one_line(tmp_path, first, second):
    _run_file(tmp_path, "a.jsonl", _run_line(1, first))
    _run_file(tmp_path, "b.jsonl", _run_line(2, second))
    (row,) = recorded.collect(tmp_path)["water-mill"]
    assert row["detail"]["output_tokens"] == 2


@pytest.mark.parametrize("stamp", [None, 5], ids=["missing", "not-text"])
def test_an_undated_line_read_last_does_not_displace_a_dated_one(tmp_path, stamp):
    _run_file(tmp_path, "a.jsonl", _run_line(1, EARLY))
    _run_file(tmp_path, "b.jsonl", _run_line(2, stamp))
    (row,) = recorded.collect(tmp_path)["water-mill"]
    assert row["detail"]["output_tokens"] == 1
