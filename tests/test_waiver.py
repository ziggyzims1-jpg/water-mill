"""Whose `Findings: none` line waives a landed bead: the lander's, and no reviewer's.

The notes are fixtures shaped like the ones the bug was reported from, not copies.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from watermill import crewlog, landed, review

BOLTER_NONE = "**Findings:** none -- no blocking finding, so no repeatable trap to record."
NEEDS_MANUAL = "**Findings:** NEEDS_MANUAL -- filed from the laptop."
TRUE_WAIVER = "**Findings:** none -- landing taught nothing new."


def _note(*sections: tuple[str, str]) -> str:
    body = "\n\n".join(f"## {heading}\n\n{text}" for heading, text in sections)
    return f"# Handoff — demo-1\n\n{body}\n"


def _factory(tmp_path: Path, text: str) -> Path:
    root = tmp_path / "factory"
    root.mkdir()
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: demo\n    path: ../demo\n"
    )
    notes = tmp_path / "demo" / "brain" / "handoffs" / "mill"
    notes.mkdir(parents=True)
    (notes / "1.md").write_text(text, encoding="utf-8")
    return root


def test_a_reviewers_none_does_not_hide_a_bead_the_lander_left_to_be_done(tmp_path: Path):
    note = _note(
        ("Bolter (2026-11-13)", BOLTER_NONE),
        ("Tailrace (2026-11-13)", f"**LANDED**\n\n{NEEDS_MANUAL}"),
    )
    lag, missing = review.uncovered(_factory(tmp_path, note), date(2026, 10, 5))
    assert missing == [] and [item.bead for item in lag] == ["demo-1"]


def _waived(*sections: tuple[str, str]) -> bool:
    return landed.findings_waived(_note(*sections))


def test_the_landers_own_waiver_stands_whatever_a_reviewer_wrote():
    assert _waived(("Bolter", BOLTER_NONE), ("Tailrace (2026-11-13)", TRUE_WAIVER))
    assert _waived(("Millstone", NEEDS_MANUAL), ("Tailrace (2026-11-13)", TRUE_WAIVER))


@pytest.mark.parametrize(
    "role",
    [
        "Millstone (2026-11-13)",
        "Bolter",
        "Sluice, second round",
        "Re-review (sluice)",
        "Second sluice round",
        "Sluice, notes for tailrace",
    ],
)
@pytest.mark.parametrize("tail", ["", "- **LANDED** PR #1"])
def test_with_no_tailrace_section_a_crew_reviewers_none_waives_nothing(role: str, tail: str):
    assert not _waived((role, f"{BOLTER_NONE}\n{tail}"))


def test_with_no_tailrace_section_the_last_findings_line_outside_the_crew_decides():
    assert _waived(("Bolter", NEEDS_MANUAL), ("Landed (2026-11-13)", TRUE_WAIVER))
    assert landed.findings_waived(f"# Handoff — demo-1\n\n{TRUE_WAIVER}\n")
    assert not _waived(("Orchestrator", f"{TRUE_WAIVER}\nFindings: NEEDS_MANUAL"))
    # the last line of the file is a reviewer's, so nothing earlier is read instead
    assert not _waived(("Landed", TRUE_WAIVER), ("Sluice", BOLTER_NONE))


@pytest.mark.parametrize(
    "heading",
    ["Tailrace", "Tailrace — sync PRs", "tailrace, the follow-up (2026-11-13)", "Tailrace and co"],
)
def test_a_tailrace_heading_needs_no_date(heading: str):
    assert _waived((heading, TRUE_WAIVER))
    assert not _waived(("Bolter", BOLTER_NONE), (heading, NEEDS_MANUAL))
    # and it is read as the lander's: with it there, no other section decides
    assert not _waived((heading, "merged"), ("Landed", TRUE_WAIVER))


def test_only_the_last_tailrace_section_is_read():
    first = ("Tailrace (2026-11-13)", TRUE_WAIVER)
    assert not _waived(first, ("Tailrace follow-up", "merged the sync PRs"))
    assert not _waived(first, ("Tailrace follow-up", NEEDS_MANUAL))
    assert _waived(("Tailrace (2026-11-13)", NEEDS_MANUAL), ("Tailrace follow-up", TRUE_WAIVER))


def test_a_tailrace_section_with_no_findings_line_is_not_waived():
    assert not _waived(("Bolter", BOLTER_NONE), ("Tailrace (2026-11-13)", "**LANDED**"))


@pytest.mark.parametrize(
    "other",
    [
        NEEDS_MANUAL,
        "Findings: NEEDS_MANUAL",
        "- Findings: f-x",
        "**Findings**: one recorded",
        "**Findings** -- one recorded",
        "**Findings.** One recorded.",
        "findings: NEEDS_MANUAL",
        f"### Later\n\n{NEEDS_MANUAL}",  # a smaller heading does not end the section
    ],
)
def test_every_findings_line_of_the_tailrace_section_must_waive(other: str):
    assert not _waived(("Tailrace", f"{TRUE_WAIVER}\n{other}"))
    assert not _waived(("Tailrace", f"{other}\n{TRUE_WAIVER}"))


@pytest.mark.parametrize(
    "line",
    [
        "**Findings:** none -- NEEDS_MANUAL, filed from the laptop.",
        "**Findings:** none -- needs_manual, filed from the laptop.",
        "**Findings:** none recorded (session rule).",
        "**Findings:** NEEDS_MANUAL",
        "**Findings:** none\n-- why on the next line",
        "**Findings:**\nnone -- why",
        "- Findings: none -- not the bold form.",
        "The bolter wrote **Findings:** none -- why, mid-sentence.",
    ],
)
def test_these_are_no_waiver_in_a_tailrace_section(line: str):
    assert not _waived(("Tailrace", line))


def test_a_reason_may_wrap_and_a_mid_sentence_quote_changes_nothing():
    assert _waived(("Tailrace", "**Findings:** none -- the lesson is\nalready held."))
    assert _waived(("Tailrace", f"{TRUE_WAIVER}\nIt first said Findings: NEEDS_MANUAL."))


@pytest.mark.parametrize("fence", ["```", "~~~", "````markdown"])
def test_a_line_inside_a_fenced_block_is_a_quotation(fence: str):
    closer = fence.removesuffix("markdown")
    quoted = f"{fence}\n## Tailrace\n{TRUE_WAIVER}\n{closer}"
    assert not _waived(("Tailrace", quoted))
    assert not _waived(("Tailrace", NEEDS_MANUAL), ("Sluice", quoted))
    held = f"{fence}\nFindings: NEEDS_MANUAL\n{closer}"
    assert _waived(("Tailrace", f"{TRUE_WAIVER}\n{held}"))


@pytest.mark.parametrize(("fence", "inside"), [("````", "```"), ("```", "```python")])
def test_a_fence_is_closed_only_by_its_own_closer(fence: str, inside: str):
    held = f"{fence}\n{inside}\nFindings: NEEDS_MANUAL\n{fence}"
    assert _waived(("Tailrace", f"{TRUE_WAIVER}\n{held}"))


def test_a_fence_that_never_closes_waives_nothing():
    assert not _waived(("Tailrace", f"{TRUE_WAIVER}\n```\n{NEEDS_MANUAL}"))


def test_a_line_that_opens_with_inline_code_is_not_a_fence():
    assert _waived(("Tailrace", f"```make verify``` passed.\n{TRUE_WAIVER}"))


def test_the_crew_history_records_the_same_answer(tmp_path: Path):
    note = tmp_path / "1.md"
    note.write_text(
        _note(("Bolter", BOLTER_NONE), ("Tailrace (2026-11-13)", f"**LANDED**\n{NEEDS_MANUAL}"))
    )
    record = crewlog.parse_record(note, "demo", {}, {})
    assert record is not None and record["detail"]["findings_waived"] is False
