"""The one LANDED rule and bead-id resolution, shared by landed.py and crewlog.py."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from watermill import crewlog, landed


def _note(tmp_path: Path, body: str, title: str = "zimmy-life-tracker-abc") -> Path:
    path = tmp_path / "abc.md"
    path.write_text(f"# Handoff — {title}\n\n## Tailrace (2026-10-02)\n\n{body}\n", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "body",
    ["**LANDED**", "**LANDED.** PR #12 merged", "- **LANDED** PR #12", "  **LANDED — PR #12**"],
)
def test_every_form_tailrace_writes_counts_as_landed(tmp_path: Path, body: str):
    found = landed.parse(_note(tmp_path, body), "zimmy-life-tracker")
    assert found is not None and found.bead == "zimmy-life-tracker-abc"
    assert found.landed_on is not None and found.landed_on.isoformat() == "2026-10-02"


@pytest.mark.parametrize(
    "body", ["not LANDED", "will be **LANDED** once CI is green", "Not yet **LANDED**.", "LANDED"]
)
def test_prose_that_mentions_the_word_is_not_landed(tmp_path: Path, body: str):
    assert landed.parse(_note(tmp_path, body), "zimmy-life-tracker") is None


def test_crewlog_uses_the_same_rule(tmp_path: Path):
    for body, want in [("**LANDED.** PR #1", True), ("will be **LANDED** once", False)]:
        rec = crewlog.parse_record(_note(tmp_path, body), "zimmy-life-tracker", {}, {})
        assert rec is not None and (rec["detail"].get("landed_at") is not None) is want


def test_a_role_prefixed_title_resolves_through_the_repos_beads(tmp_path: Path):
    repo = tmp_path / "repo"
    (repo / ".beads").mkdir(parents=True)
    (repo / ".beads" / "issues.jsonl").write_text(
        json.dumps({"id": "Zimmy Life Tracker-9i7.1"}) + "\n", encoding="utf-8"
    )
    path = _note(tmp_path, "**LANDED.** PR #1", title="Millstone, Zimmy Life Tracker-9i7.1")
    found = landed.parse(path, "zimmy-life-tracker", landed.load_beads(repo))
    assert found is not None and found.bead == "zimmy-life-tracker-9i7.1"
    # without the repo's beads the title cannot be resolved (the old behaviour)
    bare = landed.parse(path, "zimmy-life-tracker")
    assert bare is not None and bare.bead == "millstone-zimmy-life-tracker-9i7.1"


def test_read_resolves_titles_through_each_checkouts_beads(tmp_path: Path):
    """`review --lag` goes through read(), so it must hand parse() the checkout's beads."""
    root = tmp_path / "factory"
    root.mkdir()
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: zimmy-life-tracker\n    path: ../zimmy-life-tracker\n"
    )
    checkout = tmp_path / "zimmy-life-tracker"
    (checkout / ".beads").mkdir(parents=True)
    (checkout / ".beads" / "issues.jsonl").write_text(
        json.dumps({"id": "Zimmy Life Tracker-9i7.1"}) + "\n", encoding="utf-8"
    )
    notes = checkout / "brain" / "handoffs" / "mill"
    notes.mkdir(parents=True)
    _note(notes, "**LANDED.** PR #1", title="Millstone, Zimmy Life Tracker-9i7.1")
    found, missing = landed.read(root)
    assert missing == []
    assert [item.bead for item in found] == ["zimmy-life-tracker-9i7.1"]


def test_tailrace_dates_lists_each_heading_date_in_file_order():
    text = (
        "# Handoff -- x\n\n## Tailrace (2026-10-01)\nmerged\n\n"
        "## Tailrace (2026-10-03, follow-up)\nmore\n\n## Tailrace soon\n"
    )
    assert landed.tailrace_dates(text) == ["2026-10-01", "2026-10-03"]
    assert landed.tailrace_dates("# Handoff -- x\nno heading\n") == []


def test_findings_waived_needs_a_reason_on_the_same_line():
    assert landed.findings_waived("- **Findings:** none -- nothing surprising\n")
    assert not landed.findings_waived("**Findings:** none\n- a bullet\n")
    assert not landed.findings_waived("no waiver here\n")


# The title-line form. These are fixtures shaped like the one example the report of
# the bug quotes, not copies of the notes it was found in.
def _titled(tmp_path: Path, title: str, body: str = "## Millstone\n\ndone") -> Path:
    path = tmp_path / "266-1.md"
    path.write_text(f"{title}\n\n{body}\n", encoding="utf-8")
    return path


@pytest.mark.parametrize("dash", ["—", "–", "-", "--"])
@pytest.mark.parametrize(
    "tail",
    [
        "**LANDED** (#122, d1c4dbc, 2026-10-26)",
        "**LANDED.** (#122, d1c4dbc, 2026-10-26)",
        "**LANDED**",
        "**LANDED** by hand, PR #122",
        "— **LANDED**",
    ],
)
def test_a_marker_on_the_title_line_counts_and_stays_out_of_the_bead_id(
    tmp_path: Path, dash: str, tail: str
):
    found = landed.parse(_titled(tmp_path, f"# Handoff {dash} demo-266.1 {tail}"), "demo")
    assert found is not None and found.bead == "demo-266.1"


@pytest.mark.parametrize(
    "tail, want",
    [
        ("**LANDED** (#122, d1c4dbc, 2026-10-26)", "2026-10-26"),
        ("**LANDED.** (2026-10-26)", "2026-10-26"),
        ("**LANDED** 2026-10-26", "2026-10-26"),
        ("**LANDED** — 2026-10-26", "2026-10-26"),
        ("**LANDED 2026-10-26**", "2026-10-26"),
        ("**LANDED (#122, 2026-10-26)**", "2026-10-26"),
        ("**LANDED** (2026-10-26, #122)", "2026-10-26"),
        ("**LANDED**", None),
        ("**LANDED** by hand, PR #122", None),
        # A date that is not the landing's: further along the line, or invalid.
        ("**LANDED**, reopens the work of 2026-09-01", None),
        ("**LANDED** (#122) after the 2026-09-01 note", None),
        ("**LANDED** (fixes the 2026-09-01 bug)", None),
        ("**LANDED** (fixes the bug of 2026-09-01)", None),
        ("**LANDED** (#122, 2026-09-01 bug)", None),
        ("**LANDED, fixes the 2026-09-01 bug**", None),
        ("**LANDED** 2026-09-01 bug fixed", None),
        ("**LANDED** (#122, 2026-13-45)", None),
    ],
)
def test_a_title_marker_is_dated_only_by_its_own_tail(tmp_path: Path, tail: str, want):
    found = landed.parse(_titled(tmp_path, f"# Handoff — demo-266.1 {tail}"), "demo")
    assert found is not None
    assert (found.landed_on and found.landed_on.isoformat()) == want


def test_a_date_before_the_marker_is_not_the_landing_date(tmp_path: Path):
    title = "# Handoff — 2026-09-01 retry of demo-266.1 **LANDED**"
    found = landed.parse(_titled(tmp_path, title), "demo")
    assert found is not None and found.landed_on is None


def test_a_tailrace_heading_outranks_the_titles_date(tmp_path: Path):
    path = _titled(
        tmp_path,
        "# Handoff — demo-266.1 **LANDED** (#122, d1c4dbc, 2026-10-26)",
        "## Tailrace (2026-10-28)\n\nmerged",
    )
    found = landed.parse(path, "demo")
    assert found is not None and str(found.landed_on) == "2026-10-28"


@pytest.mark.parametrize(
    "title",
    [
        "# Handoff — demo-266.1 LANDED (#122, 2026-10-26)",
        "# Handoff — demo-266.1 not **LANDED** yet",
        "# Handoff — demo-266.1 (not **LANDED**)",
        "# Handoff — demo-266.1 will be **LANDED** once green",
        "# Handoff — what counts as **LANDED**",
        "## Handoff — demo-266.1 **LANDED**",
    ],
)
def test_a_title_that_only_mentions_the_word_is_not_landed(tmp_path: Path, title: str):
    assert landed.parse(_titled(tmp_path, title), "demo") is None


def test_a_title_quoted_further_down_is_not_the_notes_title(tmp_path: Path):
    body = "The form is:\n\n```\n# Handoff — demo-266.1 **LANDED** (2026-10-26)\n```"
    assert landed.parse(_titled(tmp_path, "# Handoff — water-mill-x1", body), "w") is None


def test_a_role_prefixed_title_with_a_marker_resolves_through_the_repos_beads(tmp_path: Path):
    beads = {"my-project-9i7.1": {}}
    path = _titled(tmp_path, "# Handoff — Millstone, My Project-9i7.1 **LANDED**")
    found = landed.parse(path, "my-project", beads)
    assert found is not None and found.bead == "my-project-9i7.1"


@pytest.mark.parametrize("body, when", [("done", "2026-10-26"), ("## Tailrace (2026-10-28)", "2026-10-28")])
def test_crewlog_records_a_title_marked_note_as_landed(tmp_path: Path, body: str, when: str):
    path = _titled(tmp_path, "# Handoff — demo-266.1 **LANDED** (#122, d1c4dbc, 2026-10-26)", body)
    rec = crewlog.parse_record(path, "demo", {}, {})
    assert rec is not None
    assert (rec["subject"], rec["outcome"]) == ("demo-266.1", "landed")
    assert rec["detail"]["landed_at"] == when and rec["ended_at"] == when


# A title is free text, so a date read from it is named as inferred; a Tailrace
# heading's is not, and neither is an end time that came from the bead.
@pytest.mark.parametrize(
    "body, row, want",
    [
        ("done", {}, {"detail.landed_at", "ended_at"}),
        ("done", {"closed_at": "2026-10-27T01:02:03Z"}, {"detail.landed_at"}),
        ("## Tailrace (2026-10-28)", {}, set()),
    ],
)
def test_crewlog_names_a_date_read_from_the_title_as_inferred(
    tmp_path: Path, body: str, row: dict, want: set
):
    path = _titled(tmp_path, "# Handoff — demo-266.1 **LANDED** (#122, d1c4dbc, 2026-10-26)", body)
    rec = crewlog.parse_record(path, "demo", {"demo-266.1": row}, {})
    assert rec is not None
    assert {"detail.landed_at", "ended_at"} & set(rec["fields_inferred"]) == want


def test_a_title_marker_with_no_date_infers_no_date(tmp_path: Path):
    rec = crewlog.parse_record(_titled(tmp_path, "# Handoff — demo-266.1 **LANDED**"), "demo", {}, {})
    assert rec is not None and rec["ended_at"] is None
    assert not {"detail.landed_at", "ended_at"} & set(rec["fields_inferred"])


def test_an_invalid_tailrace_date_is_unknown_to_both_readers(tmp_path: Path):
    title = "# Handoff — demo-266.1 **LANDED** (2026-10-26)"
    path = _titled(tmp_path, title, "## Tailrace (2026-13-45)")
    found, rec = landed.parse(path, "demo"), crewlog.parse_record(path, "demo", {}, {})
    assert found is not None and found.landed_on is None
    assert rec is not None and rec["detail"]["landed_at"] is None and rec["ended_at"] is None


def test_the_bead_id_comes_from_the_same_title_as_the_marker(tmp_path: Path):
    body = "## Tailrace (2026-10-28)\n\n**LANDED**\n\n# Handoff — demo-9"
    found = landed.parse(_titled(tmp_path, "# Notes on the import", body), "demo")
    assert found is not None and found.bead == "demo-266-1"


def test_a_line_above_the_heading_does_not_stop_it_being_the_title(tmp_path: Path):
    path = _titled(tmp_path, "**LANDED**\n\n# Handoff — demo-266.1 **LANDED** (2026-10-26)")
    found = landed.parse(path, "demo")
    assert found is not None and (found.bead, str(found.landed_on)) == ("demo-266.1", "2026-10-26")


@pytest.mark.parametrize(
    "title",
    [
        "# Handoff: demo-9i7.1 (the newcomer's guide)",
        "# Handoff — demo-9i7.1 (second half)",
        "# Handoff — demo-9i7.1 (second half) **LANDED** (PR #1)",
    ],
    ids=["colon", "bracket", "bracket-then-marker"],
)
def test_a_colon_or_a_closing_bracket_in_a_title_is_not_part_of_the_bead(tmp_path, title):
    path = tmp_path / "9i7-1.md"
    path.write_text(f"{title}\n\n**LANDED** PR #1\n", encoding="utf-8")
    found = landed.parse(path, "demo")
    assert found is not None and found.bead == "demo-9i7.1"


@pytest.mark.parametrize(
    ("title", "bead"),
    [
        ("# Handoff — Fix the till (demo-abc)", "demo-abc"),
        ("# Handoff — Fix the till (demo-abc) **LANDED** (PR #1)", "demo-abc"),
        ("# Handoff — demo-xyz (after demo-abc)", "demo-xyz"),
    ],
    ids=["in-bracket", "in-bracket-then-marker", "bracket-names-another"],
)
def test_an_id_in_the_closing_bracket_counts_when_nothing_before_it_is_one(tmp_path, title, bead):
    path = tmp_path / "abc.md"
    path.write_text(f"{title}\n\n**LANDED** PR #1\n", encoding="utf-8")
    found = landed.parse(path, "demo", {"demo-abc": {}, "demo-xyz": {}})
    assert found is not None and found.bead == bead
