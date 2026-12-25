"""The monthly sweep, and the thing that notices the sweep stopped happening.

`render` is pure -- a Sweep in, the exact text out -- so every line the person
doing the review reads is asserted here without a clock or a filesystem, the
same rule the morning report follows.
"""

from __future__ import annotations

import shlex
from datetime import date
from pathlib import Path

import pytest

from watermill import cli, knowledge, review, tasklog

TODAY = date(2026, 8, 28)


def _finding(root: Path, text: str, cell: str = "zimmy", **kw) -> dict:
    kw.setdefault("observed_at", "2026-08-20")
    kw.setdefault("root_cause", "none")
    kw.setdefault("tags", ("t",))
    return knowledge.record(root, cell=cell, kind=kw.pop("kind", "lesson"), text=text, **kw)


def test_an_empty_factory_is_not_overdue_for_a_review(tmp_path: Path):
    """An alert that fires on day one is an alert nobody reads by day two."""
    state = review.sweep(tmp_path, as_of=TODAY)
    assert state.never_reviewed
    assert not state.overdue
    assert "Nothing to do" in review.render(state)


def test_findings_with_no_sweep_on_record_are_overdue(tmp_path: Path):
    _finding(tmp_path, "Something worth knowing.")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert state.overdue
    assert "No sweep has ever been recorded" in review.render(state)


def test_a_recent_sweep_is_not_overdue(tmp_path: Path):
    _finding(tmp_path, "Something worth knowing.")
    knowledge.record_review(tmp_path, on="2026-08-20")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert not state.overdue
    assert "Last swept 8 days ago" in review.render(state)


def test_a_sweep_that_stopped_happening_is_the_finding(tmp_path: Path):
    """A monthly job that silently stopped looks exactly like a month with
    nothing to review. Both produce no output, so absence is measured."""
    _finding(tmp_path, "Something worth knowing.")
    knowledge.record_review(tmp_path, on="2026-06-01")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert state.days_since_review == 88
    assert state.overdue
    assert "past the" in review.render(state)


def test_stale_findings_are_listed_with_their_age(tmp_path: Path):
    _finding(tmp_path, "A finding from January.", observed_at="2026-01-05")
    _finding(tmp_path, "A finding from last week.", observed_at="2026-08-24")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert [n.text for n in state.stale] == ["A finding from January."]
    # Scoped to the stale section: the recent one still appears further down
    # under "still only advice", which is a different question about it.
    stale_section = review.render(state).split("## Stale")[1].split("## ")[0]
    assert "A finding from January." in stale_section
    assert "A finding from last week." not in stale_section
    # `remember` refuses a supersede with no reason, so the command offered has to carry one.
    assert '--supersedes <id> --why "<what changed>"' in stale_section


def test_a_confirmed_finding_leaves_the_stale_list(tmp_path: Path):
    line = _finding(tmp_path, "A finding from January.", observed_at="2026-01-05")
    knowledge.confirm(tmp_path, line["id"], on="2026-08-01")
    assert review.sweep(tmp_path, as_of=TODAY).stale == []


def test_a_superseded_finding_is_not_swept_again(tmp_path: Path):
    """It is no longer believed, so nobody has to keep re-confirming it."""
    old = _finding(tmp_path, "The old belief.", observed_at="2026-01-05")
    new = _finding(tmp_path, "What replaced it.")
    knowledge.supersede(tmp_path, old["id"], new["id"])
    assert review.sweep(tmp_path, as_of=TODAY).stale == []


def test_proposals_awaiting_a_person_are_named(tmp_path: Path):
    knowledge.propose(tmp_path, cell="zimmy", kind="lesson", text="An agent's guess.", root_cause="pending", tags=("t",))
    state = review.sweep(tmp_path, as_of=TODAY)
    assert len(state.proposals) == 1
    assert "quarantine" in review.render(state)


def test_a_lesson_in_two_cells_is_raised_for_promotion(tmp_path: Path):
    _finding(tmp_path, "A queue with no show command produces vague work.", cell="zimmy")
    _finding(tmp_path, "A queue with no show command produces vague work.", cell="cell-1b")
    text = review.render(review.sweep(tmp_path, as_of=TODAY))
    assert "Twice, in two cells" in text
    assert "cell-1b, zimmy" in text


def test_advice_that_never_became_a_check_is_raised_every_month(tmp_path: Path):
    _finding(tmp_path, "Never touch the schema.", destination="fence")
    _finding(tmp_path, "The queue must print the whole spec.")
    text = review.render(review.sweep(tmp_path, as_of=TODAY))
    assert "Still only advice" in text
    assert "whole spec" in text
    assert "Never touch the schema" not in text


def test_tasks_with_no_root_cause_are_listed_but_completions_are_not(tmp_path: Path):
    """A completed task needs no post-mortem; a discarded one is the whole
    point of the taxonomy."""
    tasklog.append_run(
        tmp_path,
        {"run_id": "r1", "project": "zimmy", "tasks": [
            {"id": "t-1", "title": "worked", "outcome": "completed"},
            {"id": "t-2", "title": "did not", "outcome": "failed", "reason": "gate failed"},
        ]},
        tmp_path / "logs",
    )
    state = review.sweep(tmp_path, as_of=TODAY)
    assert [row["task_id"] for row in state.unannotated] == ["t-2"]


def test_an_annotated_task_leaves_the_list(tmp_path: Path):
    tasklog.append_run(
        tmp_path,
        {"run_id": "r1", "project": "zimmy", "tasks": [
            {"id": "t-2", "title": "did not", "outcome": "failed", "reason": "gate failed"}]},
        tmp_path / "logs",
    )
    tasklog.annotate(tmp_path, "zimmy", "t-2", "too-large")
    assert review.sweep(tmp_path, as_of=TODAY).unannotated == []


def test_the_sweep_writes_nothing(tmp_path: Path):
    """It is a reader. The only line it may ever add is the one recording that
    it happened, and that is a separate call a person makes."""
    _finding(tmp_path, "Something.")
    before = (tmp_path / knowledge.KNOWLEDGE_FILENAME).read_text()
    review.render(review.sweep(tmp_path, as_of=TODAY))
    assert (tmp_path / knowledge.KNOWLEDGE_FILENAME).read_text() == before


def test_nothing_needing_a_decision_says_so_and_asks_for_the_record(tmp_path: Path):
    knowledge.record_review(tmp_path, on="2026-08-20")
    text = review.render(review.sweep(tmp_path, as_of=TODAY))
    assert "Nothing needs a decision" in text
    assert "watermill review --record" in text


def test_what_needs_a_decision_leads(tmp_path: Path):
    """Same rule as the morning report: the only section that is work goes
    first, so a month of accumulating debt is visible rather than buried."""
    _finding(tmp_path, "An old finding.", observed_at="2026-01-01")
    knowledge.propose(tmp_path, cell="zimmy", kind="lesson", text="A guess.", root_cause="pending", tags=("t",))
    knowledge.record_review(tmp_path, on="2026-08-20")
    text = review.render(review.sweep(tmp_path, as_of=TODAY))
    assert text.index("## Stale") < text.index("## Proposed")


def test_the_heartbeat_tells_three_cases_apart(tmp_path: Path):
    """Overdue, healthy, and nothing-to-sweep-yet are three different answers,
    and only the first may fail. Printing "last run None days ago" for the
    third reads as a broken tool rather than as a correct one."""
    line, code = review.check_line(review.sweep(tmp_path, as_of=TODAY))
    assert code == 0 and "nothing recorded to sweep" in line

    _finding(tmp_path, "Something.")
    knowledge.record_review(tmp_path, on="2026-08-20")
    line, code = review.check_line(review.sweep(tmp_path, as_of=TODAY))
    assert code == 0 and "8 days ago" in line

    knowledge.record_review(tmp_path, on="2026-06-01")
    line, code = review.check_line(review.sweep(tmp_path, as_of=TODAY))
    assert code == 1 and "overdue" in line


def test_the_sweep_reports_what_the_tool_could_not_answer(tmp_path: Path):
    """A percentage is a health check; the list of unanswered questions is
    work. Both are in the sweep because only one of them is actionable."""
    from watermill import usage

    _finding(tmp_path, "A finding about the gate.")
    usage.record(tmp_path, tool="recall", query="gate", hits=1, run_id="r1", task_id="t-1")
    usage.record(tmp_path, tool="recall", query="upstream rate limits", hits=0,
                 run_id="r1", task_id="t-1")
    knowledge.record_review(tmp_path, on="2026-08-20")

    state = review.sweep(tmp_path, as_of=TODAY)
    assert state.usage["searches"] == 2
    assert state.usage["hit_rate"] == 0.5

    text = review.render(state)
    assert "## The tool itself" in text
    assert "50% of them answered" in text
    assert "upstream rate limits" in text


def test_a_tool_nobody_called_adds_no_section(tmp_path: Path):
    """Silence here is reported by `recall --usage`, not by inventing a
    section that says nothing every month."""
    _finding(tmp_path, "A finding.")
    knowledge.record_review(tmp_path, on="2026-08-20")
    assert "## The tool itself" not in review.render(review.sweep(tmp_path, as_of=TODAY))


def test_missing_structure_lists_findings_until_annotated(tmp_path: Path):
    import json

    path = tmp_path / knowledge.KNOWLEDGE_FILENAME
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({
        "kind_of_line": "finding", "id": "f-old", "cell": "zimmy", "kind": "lesson",
        "text": "An old finding with no structure.", "observed_at": "2026-08-20",
        "author": "human",
    }) + "\n")
    _finding(tmp_path, "A structured one.")

    text = review.render(review.sweep(tmp_path, as_of=TODAY))
    assert "Missing structure -- 1 finding(s)" in text
    assert "f-old" in text and "no cause, no tags" in text
    assert "A structured one" not in text.split("Missing structure")[1]

    knowledge.annotate(tmp_path, "f-old", root_cause="none")
    assert "no tags" in review.render(review.sweep(tmp_path, as_of=TODAY))
    knowledge.annotate(tmp_path, "f-old", tags=["x"])
    assert "Missing structure" not in review.render(review.sweep(tmp_path, as_of=TODAY))


def test_a_pending_cause_is_listed_as_missing_structure_until_judged(tmp_path: Path):
    _finding(tmp_path, "Owner to judge this one.", root_cause=knowledge.PENDING)
    text = review.render(review.sweep(tmp_path, as_of=TODAY))
    assert "Missing structure -- 1 finding(s)" in text and "cause pending" in text
    fid = knowledge.read(tmp_path)[0].id
    knowledge.annotate(tmp_path, fid, root_cause="weak-scope")
    assert "Missing structure" not in review.render(review.sweep(tmp_path, as_of=TODAY))


def _old_line(root: Path, finding_id: str, cause: str, author: str = "human") -> None:
    """A hand-written or older finding line: nothing checked its cause on the way in."""
    import json

    path = root / knowledge.KNOWLEDGE_FILENAME
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        handle.write(json.dumps({
            "kind_of_line": "finding", "id": finding_id, "cell": "demo", "kind": "failure",
            "text": "Two clocks disagree about the date.", "observed_at": "2026-08-20",
            "author": author, "root_cause": cause, "tags": [],
        }) + "\n")


def test_a_cause_outside_the_list_is_named_with_the_command_that_fixes_it(
    tmp_path: Path, capsys
):
    _old_line(tmp_path, "f-clock", "clock")
    # A later annotation that adds tags only leaves the bad cause standing.
    knowledge.annotate(tmp_path, "f-clock", tags=["today"])
    knowledge.record_review(tmp_path, on="2026-08-20")

    state = review.sweep(tmp_path, as_of=TODAY)
    # A question for the monthly read, never a reason for the heartbeat to fail.
    assert review.check_line(state)[1] == 0
    text = review.render(state)
    # The only thing needing a decision here, so it must count as one.
    assert "## Unknown root cause -- 1 finding(s)" in text
    section = text.split("## Unknown root cause")[1].split("\n## ")[0]
    assert "`f-clock` [demo] cause 'clock'" in section
    assert ", ".join(sorted(tasklog.ROOT_CAUSES)) in section
    command = "watermill annotate-finding f-clock --cause <root-cause>"
    assert command in section

    # The printed command, with a real cause in its placeholder, takes it off the list.
    argv = shlex.split(command.replace("<root-cause>", "missing-context"))[1:]
    assert cli.main(["--root", str(tmp_path), *argv]) == 0
    capsys.readouterr()
    assert "Unknown root cause" not in review.render(review.sweep(tmp_path, as_of=TODAY))
    assert knowledge.read(tmp_path)[0].root_cause == "missing-context"


def test_known_pending_and_blank_causes_are_not_unknown(tmp_path: Path):
    _finding(tmp_path, "Judged.", cell="demo", root_cause="weak-scope")
    _finding(tmp_path, "Owner to judge.", cell="demo", root_cause=knowledge.PENDING)
    _old_line(tmp_path, "f-blank", "")
    assert "Unknown root cause" not in review.render(review.sweep(tmp_path, as_of=TODAY))


def test_the_unknown_cause_list_is_printed_above_the_long_advice_list(tmp_path: Path):
    _finding(tmp_path, "Advice nobody mechanised.", cell="demo")
    _old_line(tmp_path, "f-clock", "clock")
    text = review.render(review.sweep(tmp_path, as_of=TODAY))
    assert text.index("## Unknown root cause") < text.index("## Still only advice")


def test_a_proposal_with_an_unknown_cause_waits_for_its_promotion(tmp_path: Path):
    _old_line(tmp_path, "f-guess", "clock", author="agent")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert [n.id for n in state.proposals] == ["f-guess"]
    assert state.unknown_cause == []
    knowledge.decide(tmp_path, "f-guess", promote=True)
    assert [n.id for n in review.sweep(tmp_path, as_of=TODAY).unknown_cause] == ["f-guess"]


def test_a_superseded_or_inherited_unknown_cause_asks_nothing(tmp_path: Path):
    _old_line(tmp_path, "f-gone", "clock")
    _old_line(tmp_path, "f-shipped", "clock")
    knowledge.annotate(tmp_path, "f-shipped", tags=[knowledge.INHERITED])
    newer = _finding(tmp_path, "One clock now.", cell="demo")
    knowledge.supersede(tmp_path, "f-gone", newer["id"], note="fixed")
    assert "Unknown root cause" not in review.render(review.sweep(tmp_path, as_of=TODAY))


# -- landed without a finding ---------------------------------------------------


def _checkout(root: Path, name: str = "proj") -> Path:
    """A registered sibling under tmp_path, with a handoff directory."""
    (root / "projects.yaml").write_text(
        f"version: 1\nprojects:\n  - name: {name}\n    path: ../{name}-checkout\n",
        encoding="utf-8",
    )
    handoffs = root.parent / f"{name}-checkout" / "brain" / "handoffs" / "mill"
    handoffs.mkdir(parents=True, exist_ok=True)
    return handoffs


def _landed(handoffs: Path, slug: str, on: str, extra: str = "", title_id: str | None = None):
    title = title_id or f"Proj {slug}"
    (handoffs / f"{slug}.md").write_text(
        f"# Handoff — {title}\n\n**LANDED** (PR #1)\n\n## Millstone (2026-10-01)\n\n"
        f"- done\n{extra}\n## Tailrace ({on})\n\n**LANDED** merged.\n",
        encoding="utf-8",
    )


def _landed_saying(handoffs: Path, slug: str, line: str):
    """A landed note whose lander wrote this Findings line, under Tailrace."""
    _landed(handoffs, slug, "2026-10-06")
    with (handoffs / f"{slug}.md").open("a", encoding="utf-8") as note:
        note.write(f"\n**Findings:** {line}\n")


LAG_TODAY = date(2026, 10, 10)


def _root(tmp_path: Path) -> tuple[Path, Path]:
    root = tmp_path / "mill"
    root.mkdir()
    return root, _checkout(root)


def test_a_landed_bead_with_no_finding_is_lag(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    _landed(handoffs, "abc", "2026-10-06")
    state = review.sweep(root, as_of=LAG_TODAY)
    assert [item.bead for item in state.lag] == ["proj-abc"]
    out = review.render(state)
    assert "## Landed without a finding -- 1 bead(s)" in out
    assert "proj-abc [proj] landed 2026-10-06" in out
    assert str(handoffs / "abc.md") in out
    assert "the only Findings line of the handoff's last Tailrace section" in out


def test_a_finding_citing_the_bead_covers_it_whatever_the_spelling(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    _landed(handoffs, "abc", "2026-10-06", title_id="Proj Name-abc")
    _landed(handoffs, "def", "2026-10-06", title_id="proj-def")
    _finding(root, "x", refs={"tasks": ["proj-name-abc"]})
    _finding(root, "y", refs={"tasks": ["Proj-Def"]})
    assert review.sweep(root, as_of=LAG_TODAY).lag == []


def test_a_none_marker_with_a_reason_covers_it_and_without_does_not(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    _landed_saying(handoffs, "ok", "none -- pure refactor")
    _landed_saying(handoffs, "bare", "none")
    assert [i.bead for i in review.sweep(root, as_of=LAG_TODAY).lag] == ["proj-bare"]


def test_beads_landed_before_the_cutoff_do_not_count(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    _landed(handoffs, "old", "2026-10-04")
    _landed(handoffs, "new", "2026-10-05")
    assert [i.bead for i in review.sweep(root, as_of=LAG_TODAY).lag] == ["proj-new"]
    custom = review.sweep(root, as_of=LAG_TODAY, lag_since=date(2026, 10, 1))
    assert len(custom.lag) == 2


def test_an_unlanded_handoff_is_not_lag(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    (handoffs / "wip.md").write_text("# Handoff — proj-wip\n\n## Millstone (2026-10-06)\n")
    assert review.sweep(root, as_of=LAG_TODAY).lag == []


def test_a_missing_checkout_is_reported_not_an_error(tmp_path: Path):
    root, _ = _root(tmp_path)
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: gone\n    path: ../nowhere\n", encoding="utf-8"
    )
    state = review.sweep(root, as_of=LAG_TODAY)
    assert state.lag == [] and state.lag_missing == ["gone"]
    assert "Checkout not found, so not checked: gone" in "\n".join(review.render_lag(state))
    assert review.check_line(state)[1] == 0


def test_check_fails_only_on_lag_past_the_grace_period(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    _landed(handoffs, "abc", "2026-10-09")  # one day ago: inside the grace
    state = review.sweep(root, as_of=LAG_TODAY)
    assert state.lag and not state.lagging
    assert review.check_line(state)[1] == 0

    _landed(handoffs, "abc", "2026-10-07")  # three days ago
    state = review.sweep(root, as_of=LAG_TODAY)
    line, code = review.check_line(state)
    assert code == 1 and "proj-abc" in line

    assert review.check_line(review.sweep(root, as_of=LAG_TODAY, lag_after_days=5))[1] == 0


def test_a_bare_slug_covers_only_on_a_finding_filed_against_that_cell(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    _landed(handoffs, "abc", "2026-10-06", title_id="proj-abc")
    _landed(handoffs, "def", "2026-10-06", title_id="proj-def")
    _finding(root, "x", cell="proj", refs={"tasks": ["abc"]})
    _finding(root, "y", cell="other", refs={"tasks": ["def"]})
    assert [i.bead for i in review.sweep(root, as_of=LAG_TODAY).lag] == ["proj-def"]


def test_a_none_marker_with_nothing_after_the_dash_does_not_cover(tmp_path: Path):
    """The reason must be on the marker's own line, not the next heading."""
    root, handoffs = _root(tmp_path)
    _landed_saying(handoffs, "empty", "none --\n- next bullet")
    _landed_saying(handoffs, "bare", "none\n- next bullet")
    lag = [i.bead for i in review.sweep(root, as_of=LAG_TODAY).lag]
    assert lag == ["proj-bare", "proj-empty"]


def test_the_landing_date_is_the_last_tailrace_heading(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    (handoffs / "two.md").write_text(
        "# Handoff — proj-two\n\n## Tailrace (2026-10-01)\n\nVERIFY_FAILED\n\n"
        "## Tailrace (2026-10-06)\n\n**LANDED** merged.\n",
        encoding="utf-8",
    )
    assert [i.landed_on for i in review.sweep(root, as_of=LAG_TODAY).lag] == [
        date(2026, 10, 6)
    ]


def test_a_landed_handoff_with_no_tailrace_date_is_reported_and_fails_check(tmp_path: Path):
    """Undatable is not the same as unlanded: dropping it would hide an absence."""
    root, handoffs = _root(tmp_path)
    (handoffs / "nodate.md").write_text(
        "# Handoff — proj-nodate\n\n## Millstone (2026-08-01)\n\n**LANDED** by hand.\n",
        encoding="utf-8",
    )
    state = review.sweep(root, as_of=LAG_TODAY)
    assert [i.bead for i in state.lagging] == ["proj-nodate"]
    assert "proj-nodate [proj] landed on an unknown date" in review.render(state)
    assert review.check_line(state)[1] == 1


def test_lag_is_due_only_strictly_more_than_the_grace_days_after_landing(tmp_path: Path):
    root, handoffs = _root(tmp_path)
    _landed(handoffs, "abc", "2026-10-08")  # exactly two days ago
    assert review.check_line(review.sweep(root, as_of=LAG_TODAY))[1] == 0


# -- the factory's own notes, HANDOFF-mill/ -------------------------------------


def _factory_note(root: Path, stem: str, title: str | None = None) -> Path:
    """A landed note where the factory keeps its own, which is no checkout's folder."""
    notes = root / "HANDOFF-mill"
    notes.mkdir(exist_ok=True)
    head = f"# Handoff — {title}\n\n" if title else ""
    path = notes / f"{stem}.md"
    path.write_text(f"{head}## Tailrace (2026-10-06)\n\n**LANDED** merged.\n",
                    encoding="utf-8")
    return path


def test_the_factorys_own_landed_bead_is_lag_until_a_finding_cites_it(tmp_path, capsys):
    root, _ = _root(tmp_path)
    note = _factory_note(root, "abc", "water-mill-abc")
    (root / "knowledge").mkdir()
    (root / GRAPH).write_bytes(b"")
    assert _review(root, ["--lag"]) == 0
    line = f"- water-mill-abc [water-mill] landed 2026-10-06: {note}"
    assert line in capsys.readouterr().out
    assert _review(root, ["--check"]) == 1
    assert "with no finding: water-mill-abc" in capsys.readouterr().out

    _finding(root, "x", cell="", refs={"tasks": ["water-mill-abc"]})
    assert _review(root, ["--lag"]) == 0
    assert capsys.readouterr().out.strip() == "no landed bead is waiting on a finding"


def test_lag_and_check_each_work_alone_and_are_refused_together(tmp_path, capsys):
    """Together the list was printed with exit 0, so an overdue bead passed the check."""
    root, _ = _root(tmp_path)
    note = _factory_note(root, "abc", "water-mill-abc")  # landed long ago: overdue
    (root / "knowledge").mkdir()
    (root / GRAPH).write_bytes(b"")
    before = _files(tmp_path)

    assert _review(root, ["--lag"]) == 0
    assert capsys.readouterr().out == (
        "The mill landed these and the graph has not heard of them; 1 past the 2-day grace."
        "\n\n"
        f"- water-mill-abc [water-mill] landed 2026-10-06: {note}\n\n"
        '    watermill remember <cell> lesson "..." --cause pending --tag <tag> '
        "--task <bead>\n"
        "    # or, as the only Findings line of the handoff's last Tailrace section:\n"
        "    #   **Findings:** none -- <why nothing was learned>\n")

    assert _review(root, ["--check"]) == 1
    assert capsys.readouterr().out == (
        "1 bead(s) landed more than 2 days ago with no finding: water-mill-abc\n"
        "no knowledge sweep recorded, and nothing recorded to sweep\n")

    assert _review(root, ["--check", "--lag"]) == 3
    assert capsys.readouterr().out == (
        "refused: --check does not go with --lag. Run `watermill review --lag` for the "
        "list and `watermill review --check` for the exit code.\n")
    assert _files(tmp_path) == before


def test_a_factory_note_is_named_through_the_factorys_own_beads(tmp_path: Path):
    """No title gives `water-mill-<stem>`; a role-prefixed one is resolved by the bead file."""
    root, _ = _root(tmp_path)
    _factory_note(root, "bare")
    _factory_note(root, "role", "Millstone, My Factory-9i7.1")
    (root / ".beads").mkdir()
    (root / ".beads" / "issues.jsonl").write_text(
        '{"id": "My Factory-9i7.1"}\n', encoding="utf-8")
    assert [(i.bead, i.project) for i in review.sweep(root, as_of=LAG_TODAY).lag] == [
        ("my-factory-9i7.1", "water-mill"), ("water-mill-bare", "water-mill")]


def test_a_factory_with_no_notes_folder_is_not_a_missing_checkout(tmp_path: Path):
    root, _ = _root(tmp_path)
    state = review.sweep(root, as_of=LAG_TODAY)
    assert state.lag == [] and state.lag_missing == []


def test_a_missing_project_that_shares_the_factorys_name_is_still_reported(tmp_path: Path):
    (tmp_path / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: water-mill\n    path: ../gone\n", encoding="utf-8")
    _factory_note(tmp_path, "abc", "water-mill-abc")
    state = review.sweep(tmp_path, as_of=LAG_TODAY)
    assert [i.bead for i in state.lag] == ["water-mill-abc"]
    assert state.lag_missing == ["water-mill"]


@pytest.mark.parametrize("registry", [None, "nonsense: ["], ids=["absent", "broken"])
def test_the_factorys_notes_are_read_without_a_usable_registry(tmp_path, registry):
    if registry:
        (tmp_path / "projects.yaml").write_text(registry, encoding="utf-8")
    _factory_note(tmp_path, "abc", "water-mill-abc")
    assert [i.bead for i in review.sweep(tmp_path, as_of=LAG_TODAY).lag] == ["water-mill-abc"]


@pytest.mark.parametrize("form", ["--lag", "--check"])
def test_record_is_refused_beside_a_form_that_shows_no_sweep(tmp_path, capsys, form):
    """It used to print and skip the record; recording says a person read the whole sweep."""
    root, _ = _root(tmp_path)
    _finding(root, "x")
    before = (root / GRAPH).read_bytes()
    assert _review(root, [form, "--record"]) == 3
    assert capsys.readouterr().out.startswith(f"refused: --record does not go with {form}")
    assert (root / GRAPH).read_bytes() == before


# -- a missing findings file is not an empty one --------------------------------

GRAPH = "knowledge/findings.jsonl"
FORMS = [[], ["--lag"], ["--check"], ["--record"]]


def _review(root: Path, form: list[str]) -> int:
    return cli.main(["--root", str(root), "review", *form])


def _files(top: Path) -> list[str]:
    return sorted(str(p.relative_to(top)) for p in top.rglob("*"))


@pytest.mark.parametrize("form", FORMS, ids=lambda f: " ".join(f) or "plain")
def test_review_refuses_a_missing_findings_file_and_writes_nothing(tmp_path, capsys, form):
    """With no file every landed bead looks unrecorded, which is not something known."""
    root, handoffs = _root(tmp_path)
    _landed(handoffs, "abc", "2026-10-06")
    before = _files(tmp_path)
    assert _review(root, form) == 3
    out = capsys.readouterr().out
    assert out.startswith(f"refused: no findings file at {root / GRAPH}.")
    assert "proj-abc" not in out
    assert _files(tmp_path) == before


def test_an_empty_findings_file_is_a_graph_with_nothing_in_it(tmp_path, capsys):
    root, handoffs = _root(tmp_path)
    _landed(handoffs, "abc", "2026-10-06")
    (root / "knowledge").mkdir()
    (root / GRAPH).write_bytes(b"")
    assert _review(root, ["--lag"]) == 0
    assert "proj-abc [proj] landed 2026-10-06" in capsys.readouterr().out
    assert _review(root, ["--check"]) == 1
    assert "with no finding: proj-abc" in capsys.readouterr().out
    assert _review(root, []) == 0
    assert _review(root, ["--record"]) == 0
    assert knowledge.last_review(root)


@pytest.mark.parametrize("what", ["folder", "device"])
def test_review_refuses_a_findings_path_that_is_not_a_file(tmp_path, capsys, what):
    """A device opens without an error, so only the check for a regular file stops it."""
    root, _ = _root(tmp_path)
    (root / GRAPH).parent.mkdir()
    if what == "folder":
        (root / GRAPH).mkdir()
    else:
        (root / GRAPH).symlink_to("/dev/null")
    for form in FORMS:
        assert _review(root, form) == 3, form
        assert f"refused: cannot read {root / GRAPH}" in capsys.readouterr().out


def test_review_refuses_a_findings_file_it_may_not_open(tmp_path, capsys, monkeypatch):
    """chmod does not stop root, so the refused open is planted."""
    root, _ = _root(tmp_path)
    _finding(root, "x")
    real = Path.open

    def denied(self, *args, **kwargs):
        if self.name == "findings.jsonl":
            raise PermissionError(13, "Permission denied", str(self))
        return real(self, *args, **kwargs)

    monkeypatch.setattr(Path, "open", denied)
    for form in FORMS:
        assert _review(root, form) == 3, form
        out = capsys.readouterr().out
        assert out.startswith(f"refused: cannot read {root / GRAPH}")
        assert "Permission denied" in out


# -- a registry that cannot be read ------------------------------------------

NOT_READ = "Registry not read, so no other checkout was checked: "
MISSING = None
BROKEN = "version: 1\nprojects: [\n"  # the YAML error for this spans several lines


def _unregistered(tmp_path: Path, registry: str | None) -> tuple[Path, Path]:
    """A factory with a readable graph and `registry` as its projects.yaml."""
    root = tmp_path / "mill"
    (root / "HANDOFF-mill").mkdir(parents=True)
    (root / "knowledge").mkdir()
    (root / "knowledge" / "findings.jsonl").touch()
    if registry is not None:
        (root / "projects.yaml").write_text(registry, encoding="utf-8")
    return root, root / "HANDOFF-mill"


@pytest.mark.parametrize(
    ("registry", "problem"),
    [(MISSING, "no registry at "), (BROKEN, "projects.yaml: ")],
    ids=["missing", "broken"],
)
@pytest.mark.parametrize("beads", [["abc"], []], ids=["with-lag", "no-lag"])
def test_lag_names_a_registry_it_cannot_read_on_one_line(
    tmp_path: Path, capsys, registry, problem, beads
):
    root, handoffs = _unregistered(tmp_path, registry)
    for bead in beads:
        _landed(handoffs, bead, "2026-10-06")
    assert _review(root, ["--lag"]) == 0
    out = capsys.readouterr().out
    said = [line for line in out.splitlines() if line.startswith(NOT_READ)]
    assert len(said) == 1 and problem in said[0], out
    # nothing of a multi-line error spills onto the lines after it
    assert out.rstrip().endswith(said[0]), out
    for bead in beads:
        assert f"- proj-{bead} [water-mill]" in out


def test_the_full_review_names_the_registry_only_beside_a_lag_list(tmp_path: Path, capsys):
    root, handoffs = _unregistered(tmp_path, BROKEN)
    # stale, so the sweep has something to decide and goes past its early return
    _finding(root, "Something worth knowing.", observed_at="2020-01-05")
    assert _review(root, []) == 0
    assert NOT_READ not in capsys.readouterr().out
    _landed(handoffs, "abc", "2026-10-06")
    assert _review(root, []) == 0
    out = capsys.readouterr().out
    assert out.index("## Landed without a finding") < out.index(NOT_READ)


def test_check_says_nothing_about_the_registry(tmp_path: Path, capsys):
    root, _ = _unregistered(tmp_path, BROKEN)
    assert _review(root, ["--check"]) == 0
    assert "egistry" not in capsys.readouterr().out


# -- a checkout with no handoff folder is not a missing checkout ----------------

NO_FOLDER = "No handoff folder brain/handoffs/mill, so not checked: "


def _register(root: Path, **paths: str) -> None:
    entries = "".join(f"  - name: {n}\n    path: {p}\n" for n, p in paths.items())
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n" + entries, encoding="utf-8")


def _lag_lines(root: Path, capsys) -> list[str]:
    assert _review(root, ["--lag"]) == 0
    return capsys.readouterr().out.splitlines()


@pytest.fixture
def empty_mill(tmp_path: Path) -> Path:
    """A factory with an empty findings file, and `here`, a checkout with no notes folder."""
    root = tmp_path / "mill"
    (root / "knowledge").mkdir(parents=True)
    (root / GRAPH).write_bytes(b"")
    (tmp_path / "here").mkdir()
    _register(root, here="../here")
    return root


def test_a_checkout_with_no_handoff_folder_is_not_called_missing(empty_mill, capsys):
    assert _lag_lines(empty_mill, capsys) == [NO_FOLDER + "here"]
    assert _review(empty_mill, ["--record"]) == 0
    capsys.readouterr()
    assert _review(empty_mill, ["--check"]) == 0
    assert "handoff folder" not in capsys.readouterr().out


def test_a_missing_checkout_and_a_missing_folder_are_two_lines(empty_mill, capsys):
    (empty_mill.parent / "file").write_text("not a folder\n", encoding="utf-8")
    (empty_mill.parent / "other").mkdir()
    _register(empty_mill, gone="../gone", here="../here", file="../file", other="../other")
    assert [x for x in _lag_lines(empty_mill, capsys) if x] == [
        "Checkout not found, so not checked: gone, file",
        NO_FOLDER + "here, other",
    ]


def test_a_handoff_folder_that_is_a_file_is_no_handoff_folder(empty_mill, capsys):
    mill_dir = empty_mill.parent / "here" / "brain" / "handoffs"
    mill_dir.mkdir(parents=True)
    (mill_dir / "mill").write_text("not a folder\n", encoding="utf-8")
    assert _lag_lines(empty_mill, capsys) == [NO_FOLDER + "here"]


def test_a_project_called_water_mill_with_no_folder_is_reported(empty_mill, capsys):
    _register(empty_mill, **{"water-mill": "../here"})
    assert _lag_lines(empty_mill, capsys) == [NO_FOLDER + "water-mill"]


def test_a_disabled_project_with_no_folder_is_not_reported(empty_mill, capsys):
    registry = empty_mill / "projects.yaml"
    registry.write_text(registry.read_text(encoding="utf-8") + "    enabled: false\n",
                        encoding="utf-8")
    assert _lag_lines(empty_mill, capsys) == ["no landed bead is waiting on a finding"]


def test_the_full_review_shows_the_folder_line_only_beside_a_lag_list(empty_mill, capsys):
    # something to decide on, so render does not return before the lag section
    _old_line(empty_mill, "f-old", "clock")
    assert _review(empty_mill, []) == 0
    assert NO_FOLDER not in capsys.readouterr().out
    _factory_note(empty_mill, "abc", "water-mill-abc")
    assert _review(empty_mill, []) == 0
    out = capsys.readouterr().out
    assert out.index("## Landed without a finding") < out.index(NO_FOLDER + "here")
