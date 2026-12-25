"""Mill crew history: parsing handoffs into agents.jsonl records, idempotently."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from watermill import agentlog, cli, crewlog

LANDED_NOTE = """# Handoff — Zimmy Life Tracker-qyz

## Millstone (2026-10-01)

- branch `bead/qyz`, PR #218 (https://example/pull/218). Not blocked.

## Sluice (2026-10-02)

- **Verdict: approve_after_fixes.** I pushed one commit.

## Sluice (2026-10-02)

- **Verdict: approve.** Nothing to fix. Cites f-20261001-abc123.

## Tailrace (2026-10-02)

**LANDED** — PR #218 MERGED.

- **Findings:** none -- nothing surprising
"""

UNLANDED_NOTE = """# Handoff — zimmy-life-tracker-abc

## Millstone (2026-10-03)

- branch `bead/abc`. Blocked.
"""


def _factory(tmp_path: Path, notes: dict[str, str], beads: list[dict] | None = None,
             present: bool = True) -> Path:
    root = tmp_path / "factory"
    root.mkdir()
    checkout = tmp_path / "zimmy-life-tracker"
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: zimmy-life-tracker\n"
        "    path: ../zimmy-life-tracker\n"
    )
    if present:
        d = checkout / "brain" / "handoffs" / "mill"
        d.mkdir(parents=True)
        for name, text in notes.items():
            (d / name).write_text(text)
        (checkout / ".beads").mkdir()
        (checkout / ".beads" / "issues.jsonl").write_text(
            "\n".join(json.dumps(b) for b in beads or []) + "\n"
        )
    return root


BEAD = {
    "id": "Zimmy Life Tracker-qyz", "title": "Fix the thing",
    "created_at": "2026-09-30T10:00:00Z", "started_at": "2026-10-01T09:00:00Z",
    "closed_at": "2026-10-02T12:00:00Z",
}


def _records(root: Path) -> dict[str, dict]:
    found, _ = crewlog.collect(root)
    return {r["key"]: r for r in found["zimmy-life-tracker"]}


def test_a_landed_note_becomes_one_full_record(tmp_path):
    root = _factory(tmp_path, {"qyz.md": LANDED_NOTE}, [BEAD])
    rec = _records(root)["crew:zimmy-life-tracker-qyz"]
    assert rec["agent_kind"] == "mill-crew"
    assert rec["outcome"] == "landed"
    assert rec["title"] == "Fix the thing"
    assert rec["started_at"] == "2026-10-01T09:00:00Z"
    assert rec["ended_at"] == "2026-10-02T12:00:00Z"
    d = rec["detail"]
    assert d["pr_number"] == 218 and d["landed_at"] == "2026-10-02"
    assert d["sluice_rounds"] == 2 and d["sluice_pushed_fixes"] is True
    assert d["sluice_verdict"] == "approve"
    assert d["findings_waived"] is True and d["findings_count"] == 1
    assert "detail.pr_number" in rec["fields_inferred"]


def test_an_unlanded_note_is_recorded_as_unlanded_with_no_sluice(tmp_path):
    root = _factory(tmp_path, {"abc.md": UNLANDED_NOTE})
    rec = _records(root)["crew:zimmy-life-tracker-abc"]
    assert rec["outcome"] == "unlanded"
    assert rec["detail"]["sluice_rounds"] == 0
    assert rec["detail"]["sluice_pushed_fixes"] is None
    assert rec["started_at"] is None and rec["ended_at"] is None


def test_bold_landed_with_a_full_stop_counts(tmp_path):
    note = LANDED_NOTE.replace("**LANDED** —", "**LANDED.** Squash-merged")
    rec = _records(_factory(tmp_path, {"qyz.md": note}))["crew:zimmy-life-tracker-qyz"]
    assert rec["outcome"] == "landed"


def test_cost_and_duration_are_null_not_guessed(tmp_path):
    rec = _records(_factory(tmp_path, {"qyz.md": LANDED_NOTE}, [BEAD]))[
        "crew:zimmy-life-tracker-qyz"
    ]
    assert rec["cost_usd"] is None and rec["duration_seconds"] is None


def test_stated_cost_is_taken_and_marked_inferred(tmp_path):
    note = LANDED_NOTE + "\nTotal cost: $1.25 for the run.\n"
    rec = _records(_factory(tmp_path, {"qyz.md": note}))["crew:zimmy-life-tracker-qyz"]
    assert rec["cost_usd"] == 1.25 and "cost_usd" in rec["fields_inferred"]


def test_bead_ids_normalise_so_spaced_and_hyphenated_match(tmp_path):
    # The note is titled with spaces; the bead row uses hyphens.
    bead = dict(BEAD, id="zimmy-life-tracker-qyz")
    rec = _records(_factory(tmp_path, {"qyz.md": LANDED_NOTE}, [bead]))[
        "crew:zimmy-life-tracker-qyz"
    ]
    assert rec["title"] == "Fix the thing"


def test_a_missing_checkout_is_reported_not_raised(tmp_path):
    root = _factory(tmp_path, {}, present=False)
    found, missing = crewlog.collect(root)
    assert "zimmy-life-tracker" not in found
    assert missing == ["zimmy-life-tracker"]


def test_the_factorys_own_handoff_mill_is_read(tmp_path):
    root = _factory(tmp_path, {}, present=False)
    (root / "HANDOFF-mill").mkdir()
    (root / "HANDOFF-mill" / "a7z.md").write_text(
        "# Handoff -- water-mill-a7z\n\n## Millstone (2026-10-13)\n\n- ok\n"
    )
    found, _ = crewlog.collect(root)
    assert found["water-mill"][0]["key"] == "crew:water-mill-a7z"


def test_a_second_sweep_appends_nothing(tmp_path, capsys):
    root = _factory(tmp_path, {"qyz.md": LANDED_NOTE, "abc.md": UNLANDED_NOTE}, [BEAD])
    assert cli.main(["--root", str(root), "agents", "sweep"]) == 0
    first = (root / "runs" / "agents.jsonl").read_text()
    assert len(first.splitlines()) == 2
    cli.main(["--root", str(root), "agents", "sweep"])
    assert (root / "runs" / "agents.jsonl").read_text() == first
    assert "0 record(s) new" in capsys.readouterr().out


def test_dry_run_writes_nothing(tmp_path, capsys):
    root = _factory(tmp_path, {"qyz.md": LANDED_NOTE})
    cli.main(["--root", str(root), "agents", "sweep", "--dry-run"])
    assert not (root / "runs" / "agents.jsonl").exists()
    assert "1 record(s) new" in capsys.readouterr().out


def test_a_bead_that_lands_later_supersedes_without_destroying(tmp_path):
    root = _factory(tmp_path, {"abc.md": UNLANDED_NOTE})
    cli.main(["--root", str(root), "agents", "sweep"])
    note = root.parent / "zimmy-life-tracker/brain/handoffs/mill/abc.md"
    note.write_text(UNLANDED_NOTE + "\n## Tailrace (2026-10-04)\n\n**LANDED** PR #9\n")
    cli.main(["--root", str(root), "agents", "sweep"])
    assert len(agentlog.read_all(root)) == 2
    (only,) = agentlog.read(root)
    assert only["outcome"] == "landed"


@pytest.mark.parametrize("junk", ["not json", "[1]", '{"no": "key"}'])
def test_corrupt_lines_are_skipped(tmp_path, junk):
    p = tmp_path / "runs"
    p.mkdir()
    (p / "agents.jsonl").write_text(junk + "\n")
    assert agentlog.read(tmp_path) == []


@pytest.mark.parametrize("line", [
    "Not **LANDED** yet: CI is red.",
    "It will be **LANDED** once CI settles.",
    "The lander marks the file `**LANDED**`.",
])
def test_landed_mentioned_in_prose_is_not_a_landing(tmp_path, line):
    note = UNLANDED_NOTE + "\n" + line + "\n"
    rec = _records(_factory(tmp_path, {"abc.md": note}))["crew:zimmy-life-tracker-abc"]
    assert rec["outcome"] == "unlanded"


def _sluice_only(body: str) -> str:
    return UNLANDED_NOTE + "\n## Sluice (2026-10-04)\n\n" + body + "\n"


@pytest.mark.parametrize("body, verdict, pushed", [
    ("**Verdict: approve.** Nothing found to fix, nothing pushed.", "approve", False),
    ("- **Verdict: approve** (no fixes pushed).", "approve", False),
    # The verdict outranks prose: here "pushed" is about the implementer.
    ("**Verdict: approve.** Millstone pushed a docs commit before review.", "approve", False),
    ("### Verdict: approve_after_fixes\n\nCommit `83f2c31` pushed.", "approve_after_fixes", True),
    ("**Verdict still approve_after_fixes on all four**", "approve_after_fixes", True),
    ("**Verdict: do_not_merge.** I pushed one fix; the race remains.", "do_not_merge", True),
    ("**Verdict: do_not_merge.** Nothing was pushed.", "do_not_merge", False),
    ("No verdict line. I pushed no fix.", None, False),
])
def test_sluice_verdict_and_pushed_fixes(tmp_path, body, verdict, pushed):
    rec = _records(_factory(tmp_path, {"abc.md": _sluice_only(body)}))[
        "crew:zimmy-life-tracker-abc"
    ]
    assert rec["detail"]["sluice_verdict"] == verdict
    assert rec["detail"]["sluice_pushed_fixes"] is pushed
    assert "detail.sluice_pushed_fixes" in rec["fields_inferred"]


def test_a_title_with_a_role_prefix_still_finds_its_bead(tmp_path):
    note = LANDED_NOTE.replace("# Handoff — Zimmy Life Tracker-qyz",
                               "# Handoff — Millstone, Zimmy Life Tracker-qyz")
    recs = _records(_factory(tmp_path, {"qyz-1.md": note}, [BEAD]))
    assert recs["crew:zimmy-life-tracker-qyz"]["title"] == "Fix the thing"


def _registered_water_mill(tmp_path: Path, notes: dict[str, str]) -> Path:
    """A factory with one note of its own and a project that is also called water-mill."""
    root = _factory(tmp_path, {}, present=False)
    (root / "HANDOFF-mill").mkdir()
    (root / "HANDOFF-mill" / "a7z.md").write_text("# Handoff -- water-mill-a7z\n")
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: water-mill\n    path: ../other\n"
    )
    if notes:
        d = tmp_path / "other" / "brain" / "handoffs" / "mill"
        d.mkdir(parents=True)
        for name, text in notes.items():
            (d / name).write_text(text)
    return root


def test_a_project_named_water_mill_keeps_the_factorys_records_too(tmp_path, capsys):
    root = _registered_water_mill(tmp_path, {"b2c.md": "# Handoff -- water-mill-b2c\n"})
    keys = ["crew:water-mill-a7z", "crew:water-mill-b2c@project"]
    found, missing = crewlog.collect(root)
    assert [r["key"] for r in found["water-mill"]] == keys and missing == []
    assert cli.main(["--root", str(root), "agents", "sweep", "--no-sessions"]) == 0
    assert sorted(r["key"] for r in agentlog.read(root)) == keys


def test_a_missing_project_named_water_mill_is_reported(tmp_path):
    found, missing = crewlog.collect(_registered_water_mill(tmp_path, {}))
    assert missing == ["water-mill"]
    assert [r["key"] for r in found["water-mill"]] == ["crew:water-mill-a7z"]


def _titled(root: Path, name: str, bead: str) -> None:
    (root / "HANDOFF-mill").mkdir(exist_ok=True)
    (root / "HANDOFF-mill" / f"{name}.md").write_text(f"# Handoff -- {bead}\n")


def _sweep(root: Path) -> list[str]:
    """One handoff-only sweep; the keys the log is then read as."""
    assert cli.main(["--root", str(root), "agents", "sweep", "--no-sessions"]) == 0
    return [r["key"] for r in agentlog.read(root)]


def test_a_note_whose_id_changed_between_sweeps_is_read_once(tmp_path):
    """The old row stays on disk; reading takes the note's latest one."""
    root = _factory(tmp_path, {}, present=False)
    log = root / "runs" / "agents.jsonl"
    _titled(root, "a", "water-mill-r3j-6")
    _titled(root, "b", "water-mill-other")
    assert _sweep(root) == ["crew:water-mill-r3j-6", "crew:water-mill-other"]
    before = log.read_text()
    _titled(root, "a", "water-mill-r3j.6")
    assert _sweep(root) == ["crew:water-mill-other", "crew:water-mill-r3j.6"]
    after = log.read_text()
    assert after.startswith(before)
    _sweep(root)
    assert log.read_text() == after
    _titled(root, "a", "water-mill-r3j-6")  # an id that changes back wins again
    assert _sweep(root) == ["crew:water-mill-r3j-6", "crew:water-mill-other"]
    back = log.read_text()
    _sweep(root)
    assert log.read_text() == back


@pytest.mark.parametrize("mover, stayer", [("a", "b"), ("b", "a")])
def test_a_note_leaving_a_shared_id_does_not_take_the_other_note_with_it(tmp_path, mover, stayer):
    root = _factory(tmp_path, {}, present=False)
    _titled(root, "a", "water-mill-one")
    _titled(root, "b", "water-mill-one")
    assert _sweep(root) == ["crew:water-mill-one"]
    _titled(root, mover, "water-mill-two")
    assert sorted(_sweep(root)) == ["crew:water-mill-one", "crew:water-mill-two"]
    notes = {r["key"]: Path(r["detail"]["handoff"]).stem for r in agentlog.read(root)}
    assert notes == {"crew:water-mill-one": stayer, "crew:water-mill-two": mover}


def test_a_note_taking_an_id_another_note_holds_is_read_under_it(tmp_path):
    root = _factory(tmp_path, {}, present=False)
    _titled(root, "a", "water-mill-one")
    _titled(root, "b", "water-mill-old")
    _sweep(root)
    _titled(root, "b", "water-mill-one")
    assert _sweep(root) == ["crew:water-mill-one"]


def _row(key: str, source: str, detail: dict) -> dict:
    return agentlog.make_record(
        key=key, agent_kind="x", source=source, project="p", outcome="landed", detail=detail)


def test_only_handoff_rows_with_a_note_path_are_folded_by_note(tmp_path):
    note = {"handoff": "/n.md"}
    agentlog.append_new(tmp_path, [
        _row("t1", "transcript", note), _row("t2", "transcript", note),
        _row("r1", agentlog.RECORDED, note), _row("h0", "handoff", {}),
        _row("h1", "handoff", {}), _row("h2", "handoff", note),
        _row("t3", "transcript", note), _row("r2", agentlog.RECORDED, note),
    ])
    assert [r["key"] for r in agentlog.read(tmp_path)] == [
        "t1", "t2", "r1", "h0", "h1", "h2", "t3", "r2"]


def test_a_recorded_line_stays_when_the_note_behind_the_key_has_moved(tmp_path):
    note = {"handoff": "/n.md"}
    agentlog.append_new(tmp_path, [
        _row("old", "handoff", note), _row("old", agentlog.RECORDED, {}),
        _row("new", "handoff", note)])
    assert [(r["key"], r["source"]) for r in agentlog.read(tmp_path)] == [
        ("old", "recorded"), ("new", "handoff")]


def test_one_bead_in_both_water_mill_folders_is_two_rows_and_a_second_sweep_adds_nothing(tmp_path):
    """Under one key the two notes displaced each other: 2, then 4, then 6 lines."""
    root = _registered_water_mill(tmp_path, {"a7z.md": "# Handoff -- water-mill-a7z\n\nPR #2\n"})
    log = root / "runs" / "agents.jsonl"
    keys = ["crew:water-mill-a7z", "crew:water-mill-a7z@project"]
    _sweep(root)
    first = log.read_bytes()
    swept = _sweep(root)
    assert log.read_bytes() == first
    assert swept == keys


def test_a_water_mill_projects_key_does_not_depend_on_the_factorys_notes(tmp_path):
    root = _registered_water_mill(tmp_path, {"b2c.md": "# Handoff -- water-mill-b2c\n"})
    assert _sweep(root) == ["crew:water-mill-a7z", "crew:water-mill-b2c@project"]
    _titled(root, "b2c", "water-mill-b2c")  # now the factory holds the bead too
    assert sorted(_sweep(root)) == [
        "crew:water-mill-a7z", "crew:water-mill-b2c", "crew:water-mill-b2c@project"]


def test_a_row_logged_under_the_old_key_is_replaced_by_the_same_notes_new_row(tmp_path):
    root = _registered_water_mill(tmp_path, {"b2c.md": "# Handoff -- water-mill-b2c\n"})
    note = tmp_path / "other" / "brain" / "handoffs" / "mill" / "b2c.md"
    agentlog.append_new(root, [_row(
        "crew:water-mill-b2c", agentlog.HANDOFF, {"handoff": str(note)})])
    assert _sweep(root) == ["crew:water-mill-a7z", "crew:water-mill-b2c@project"]
