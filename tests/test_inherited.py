"""Findings that came with the starter (`knowledge.INHERITED`): how the graph reads them.

Seams, one line each (all public, none reaches into a private helper):
- `recall.search` / `Hit.line` / `recall.detail`: what a hit says and that the line budget holds.
- `review.sweep` / `review.render` / `review.check_line`: inherited findings are listed apart,
  never counted as the user's own, and never make the heartbeat fail, on day one or a year on.
- `watermill drop` (the CLI): one appended line per finding; never a finding somebody wrote.

These run on planted temp roots and need nothing from `starter/`, so a built starter's own
`make verify` runs them. The shipped graph itself is checked in tests/instance/test_inherited_findings.py.
"""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

from watermill import knowledge, recall, review
from watermill.cli import main

TODAY = date(2026, 12, 8)
YEAR_ON = TODAY + timedelta(days=366)


def inherited(root: Path, text: str, *, kind: str = "lesson", observed_at: str = "2026-10-05",
              **kw) -> dict:
    """A finding as the starter ships it: factory-wide, labelled, no cause, no destination."""
    line = knowledge.record(root, "", kind, text, observed_at=observed_at,
                            root_cause="none", tags=("git", knowledge.INHERITED), **kw)
    return line


def own(root: Path, text: str, **kw) -> dict:
    return knowledge.record(root, "", "lesson", text, observed_at="2026-12-01",
                            root_cause="none", tags=("git",), **kw)


def graph_file(root: Path) -> Path:
    return root / knowledge.KNOWLEDGE_FILENAME


# -- recall ---------------------------------------------------------------------------------

def test_a_hit_says_it_is_from_the_authors_factory_and_when(tmp_path):
    found = inherited(tmp_path, "A merge conflict in one shared file is resolved by the lander.")
    answer = recall.search(recall.build(tmp_path), "merge conflict")
    line = answer.hits[0].line()
    assert found["id"] in line
    assert "from the author's factory, observed 2026-10-05" in line


def test_a_finding_of_the_users_own_carries_no_label(tmp_path):
    own(tmp_path, "A merge conflict in one shared file is resolved by the lander.")
    line = recall.search(recall.build(tmp_path), "merge conflict").hits[0].line()
    assert "author's factory" not in line


def test_the_label_never_breaks_the_line_or_the_result_budget(tmp_path):
    for i in range(8):
        inherited(tmp_path, f"merge conflict number {i} " + "word " * 90)
    answer = recall.search(recall.build(tmp_path), "merge conflict", limit=20)
    assert answer.hits
    assert all(len(h.line()) <= recall.LINE_CHARS for h in answer.hits)
    assert len(answer.render()) <= recall.BUDGET_CHARS + 200  # the 'N more match' line


def test_detail_says_whose_belief_it_is_and_how_to_drop_it(tmp_path):
    found = inherited(tmp_path, "Fetch the branch before pushing.")
    text = recall.detail(recall.build(tmp_path), found["id"])
    assert "INHERITED" in text and "2026-10-05" in text
    assert f"watermill drop {found['id']}" in text


def test_the_json_answer_marks_the_hit(tmp_path):
    inherited(tmp_path, "Fetch the branch before pushing.")
    hits = recall.search(recall.build(tmp_path), "fetch branch").to_dict()["hits"]
    assert hits[0]["inherited"] is True


def test_an_inherited_finding_is_not_stale_a_year_on(tmp_path):
    inherited(tmp_path, "Fetch the branch before pushing.")
    graph = recall.build(tmp_path, as_of=YEAR_ON)
    node = recall.search(graph, "fetch branch").hits[0].node
    assert not node.stale and "stale" not in recall.search(graph, "fetch branch").render()


# -- review ---------------------------------------------------------------------------------

def test_inherited_findings_are_listed_apart_and_are_not_the_users_findings(tmp_path):
    inherited(tmp_path, "Fetch the branch before pushing.")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert len(state.inherited) == 1
    assert state.findings == 0
    assert state.actionable == 0
    text = review.render(state)
    assert "## Inherited -- 1 finding(s) from the author's factory" in text
    assert "watermill drop <id>" in text
    assert "Nothing needs a decision" in text


def test_inherited_findings_alone_never_fail_the_check_on_day_one_or_a_year_on(tmp_path):
    # the lesson has no cause and no destination, the two things `review` would otherwise owe
    line = inherited(tmp_path, "Fetch the branch before pushing.")
    raw = json.loads(graph_file(tmp_path).read_text())
    raw.update(root_cause="", destination="")
    graph_file(tmp_path).write_text(json.dumps(raw, sort_keys=True) + "\n")
    for as_of in (TODAY, YEAR_ON):
        state = review.sweep(tmp_path, as_of=as_of)
        message, code = review.check_line(state)
        assert code == 0, (as_of, message)
        assert not state.stale and not state.unstructured and not state.unmechanised
        assert state.inherited[0].id == line["id"]


def test_the_check_exits_0_through_the_cli_with_the_clock_a_year_on(tmp_path, monkeypatch, capsys):
    inherited(tmp_path, "Fetch the branch before pushing.")
    for moment in (TODAY, YEAR_ON):
        monkeypatch.setattr(knowledge, "today", lambda moment=moment: moment)
        assert main(["--root", str(tmp_path), "review", "--check"]) == 0
    assert "no knowledge sweep recorded" in capsys.readouterr().out


def test_the_users_own_stale_finding_is_still_asked_for_beside_inherited_ones(tmp_path):
    inherited(tmp_path, "Fetch the branch before pushing.")
    mine = own(tmp_path, "Run the gate before pushing.")
    state = review.sweep(tmp_path, as_of=YEAR_ON)
    assert [n.id for n in state.stale] == [mine["id"]]
    assert state.findings == 1
    assert review.check_line(state)[1] == 1  # a finding of their own, never swept: overdue


# -- drop -----------------------------------------------------------------------------------

def test_drop_appends_one_line_and_recall_stops_returning_it(tmp_path, capsys):
    found = inherited(tmp_path, "Fetch the branch before pushing.")
    before = graph_file(tmp_path).read_text()
    assert main(["--root", str(tmp_path), "drop", found["id"]]) == 0
    after = graph_file(tmp_path).read_text()
    assert after.startswith(before) and len(after.splitlines()) == len(before.splitlines()) + 1
    assert json.loads(after.splitlines()[-1])["kind_of_line"] == knowledge.REJECT
    assert recall.search(recall.build(tmp_path), "fetch branch").hits == []
    assert review.sweep(tmp_path, as_of=TODAY).inherited == []
    assert "dropped 1" in capsys.readouterr().out


def test_drop_refuses_a_finding_somebody_here_wrote_and_writes_nothing(tmp_path, capsys):
    kept = inherited(tmp_path, "Fetch the branch before pushing.")
    mine = own(tmp_path, "Run the gate before pushing.")
    before = graph_file(tmp_path).read_bytes()
    assert main(["--root", str(tmp_path), "drop", kept["id"], mine["id"]]) == 3
    assert graph_file(tmp_path).read_bytes() == before
    assert mine["id"] in capsys.readouterr().out


def test_drop_all_inherited_drops_every_inherited_one_and_only_those(tmp_path):
    a = inherited(tmp_path, "Fetch the branch before pushing.")
    b = inherited(tmp_path, "Squash merges delete the branch.")
    mine = own(tmp_path, "Run the gate before pushing.")
    assert main(["--root", str(tmp_path), "drop", "--all-inherited"]) == 0
    status = {r.id: r.status for r in knowledge.read(tmp_path, include_superseded=True)}
    assert status == {a["id"]: knowledge.REJECTED, b["id"]: knowledge.REJECTED,
                      mine["id"]: knowledge.ACTIVE}


def test_drop_with_nothing_named_does_nothing(tmp_path):
    inherited(tmp_path, "Fetch the branch before pushing.")
    before = graph_file(tmp_path).read_bytes()
    assert main(["--root", str(tmp_path), "drop"]) == 3
    assert graph_file(tmp_path).read_bytes() == before


def test_drop_refuses_ids_together_with_all_inherited_and_writes_nothing(tmp_path, capsys):
    a = inherited(tmp_path, "Fetch the branch before pushing.")
    inherited(tmp_path, "Squash merges delete the branch.")
    before = graph_file(tmp_path).read_bytes()
    assert main(["--root", str(tmp_path), "drop", a["id"], "--all-inherited"]) == 3
    assert graph_file(tmp_path).read_bytes() == before
    assert "not both" in capsys.readouterr().out


def test_drop_names_an_id_twice_and_appends_one_line(tmp_path):
    a = inherited(tmp_path, "Fetch the branch before pushing.")
    before = len(graph_file(tmp_path).read_text().splitlines())
    assert main(["--root", str(tmp_path), "drop", a["id"], a["id"]]) == 0
    assert len(graph_file(tmp_path).read_text().splitlines()) == before + 1


def test_drop_refuses_a_why_too_long_for_one_line_and_writes_nothing(tmp_path, capsys):
    inherited(tmp_path, "Fetch the branch before pushing.")
    inherited(tmp_path, "Squash merges delete the branch.")
    before = graph_file(tmp_path).read_bytes()
    why = "x" * knowledge.MAX_LINE_BYTES
    assert main(["--root", str(tmp_path), "drop", "--all-inherited", "--why", why]) == 3
    assert graph_file(tmp_path).read_bytes() == before
    assert "Nothing dropped" in capsys.readouterr().out


# -- the empty-state sentences ----------------------------------------------------------------

def test_a_graph_with_no_inherited_lines_prints_exactly_what_it_printed_before(tmp_path):
    # The owner's own factory has no inherited findings: its empty answers must not change.
    assert recall.search(recall.build(tmp_path), "x").render() == (
        "Nothing has been recorded yet. This is a new factory, not a quiet one.")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert review.check_line(state) == (
        "no knowledge sweep recorded, and nothing recorded to sweep", 0)
    assert review.render(state) == (
        f"# Knowledge sweep -- {TODAY.isoformat()}\n\n"
        "**No sweep has ever been recorded.** There is nothing recorded yet, which is the "
        "correct state for a factory that has not run. Nothing to do.\n\n"
        "Nothing needs a decision. Record the sweep:\n\n"
        "    watermill review --record\n")
    own(tmp_path, "Run the gate before pushing.")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert review.check_line(state) == ("knowledge sweep overdue -- last swept never", 1)
    assert "There is 1 finding to look at." in review.render(state)


def test_with_only_inherited_findings_the_sweep_says_none_are_yours(tmp_path):
    inherited(tmp_path, "Fetch the branch before pushing.")
    inherited(tmp_path, "Squash merges delete the branch.")
    state = review.sweep(tmp_path, as_of=TODAY)
    assert review.check_line(state) == (
        "no knowledge sweep recorded, and nothing of yours to sweep "
        "(2 inherited finding(s) only)", 0)
    text = review.render(state)
    assert "There is nothing of your own recorded yet, only the 2 inherited finding(s)" in text
    assert "There is nothing recorded yet" not in text


def test_after_every_inherited_finding_is_dropped_recall_says_so(tmp_path):
    inherited(tmp_path, "Fetch the branch before pushing.")
    assert main(["--root", str(tmp_path), "drop", "--all-inherited"]) == 0
    answer = recall.search(recall.build(tmp_path), "anything")
    assert answer.render() == ("Nothing of your own has been recorded yet, and the 1 "
                               "inherited finding(s) that came with the starter were dropped.")
    assert "dropped" not in json.dumps(answer.to_dict())


# -- review through the command: a count by default, the list on request -----------------------

def said(root: Path, capsys, *flags: str) -> str:
    assert main(["--root", str(root), "review", *flags]) == 0
    return capsys.readouterr().out


def test_review_counts_inherited_findings_and_does_not_list_them(tmp_path, capsys):
    a = inherited(tmp_path, "Fetch the branch before pushing.")
    b = inherited(tmp_path, "Squash merges delete the branch.")
    text = said(tmp_path, capsys)
    assert "## Inherited -- 2 finding(s) from the author's factory" in text
    assert a["id"] not in text and b["id"] not in text
    assert "Fetch the branch" not in text
    assert "    watermill review --inherited    # list them\n" in text
    assert "    watermill drop <id>        # or: watermill drop --all-inherited\n" in text
    # the sentence about the count must not point at a list that is not there
    assert "only the 2 inherited finding(s) counted below. Nothing to do." in text
    assert "listed below" not in text


def test_review_inherited_lists_each_of_them(tmp_path, capsys):
    a = inherited(tmp_path, "Fetch the branch before pushing.")
    b = inherited(tmp_path, "Squash merges delete the branch.")
    text = said(tmp_path, capsys, "--inherited")
    assert f"- `{a['id']}` 2026-10-05: Fetch the branch before pushing.\n" in text
    assert f"- `{b['id']}` 2026-10-05: Squash merges delete the branch.\n" in text
    assert "only the 2 inherited finding(s) listed below. Nothing to do." in text
    assert "watermill review --inherited" not in text


def test_review_counts_or_lists_them_beside_something_to_decide(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(knowledge, "today", lambda: YEAR_ON)
    theirs = inherited(tmp_path, "Fetch the branch before pushing.")
    own(tmp_path, "Run the gate before pushing.")
    for flags, listed in (((), False), (("--inherited",), True)):
        text = said(tmp_path, capsys, *flags)
        assert "## Stale -- 1 finding(s)" in text
        assert "## Inherited -- 1 finding(s)" in text
        assert (theirs["id"] in text) is listed
        assert ("watermill review --inherited" in text) is not listed


def test_review_inherited_changes_nothing_in_a_factory_with_none(tmp_path, capsys):
    graph_file(tmp_path).parent.mkdir()
    graph_file(tmp_path).touch()
    assert said(tmp_path, capsys, "--inherited") == said(tmp_path, capsys)
    own(tmp_path, "Run the gate before pushing.")
    assert said(tmp_path, capsys, "--inherited") == said(tmp_path, capsys)


def test_review_inherited_does_not_go_with_a_form_that_prints_no_list(tmp_path, capsys):
    inherited(tmp_path, "Fetch the branch before pushing.")
    before = graph_file(tmp_path).read_bytes()
    for other in ("--check", "--lag", "--record"):
        assert main(["--root", str(tmp_path), "review", "--inherited", other]) == 3
        assert f"--inherited does not go with {other}" in capsys.readouterr().out
    assert graph_file(tmp_path).read_bytes() == before


def test_the_inherited_section_is_exactly_this_in_both_forms(tmp_path, capsys):
    a = inherited(tmp_path, "Fetch the branch before pushing.")
    b = inherited(tmp_path, "Read the whole log. " + "x" * 200)
    apart = (
        "## Inherited -- 2 finding(s) from the author's factory\n\n"
        "Another factory's observations, each with the date it was made. Nobody here is "
        "asked to confirm, annotate or mechanise them, and they are not counted as yours. "
        "Drop any that do not fit; it appends one line and deletes nothing.\n\n")
    drop = "    watermill drop <id>        # or: watermill drop --all-inherited\n"
    counted, listed = said(tmp_path, capsys), said(tmp_path, capsys, "--inherited")
    assert counted.endswith(
        apart + "    watermill review --inherited    # list them\n" + drop + "\n")
    assert apart in listed
    first, second, blank, last, *_ = listed.partition(apart)[2].split("\n")
    assert first == f"- `{a['id']}` 2026-10-05: Fetch the branch before pushing."
    assert second.startswith(f"- `{b['id']}` 2026-10-05: Read the whole log. xxx")
    # one line each, cut to a hundred characters of the finding's own text
    assert len(second.partition("2026-10-05: ")[2]) == 100
    assert (blank, last + "\n") == ("", drop)
