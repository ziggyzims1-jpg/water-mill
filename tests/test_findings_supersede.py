"""A crew agent proposes a supersede, and the owner sees it before merging.

Seams (and why there), all `cli.main`:
  1. `watermill remember --supersedes`: what an agent runs; the exit code, stdout and the
     lines on disk (not what the command says about itself).
  2. `watermill findings-pr` against a real temporary git repository: the description the
     owner reads before merging, and the only seam that sees the base ref.
  3. `watermill recall`: what an agent gets back after the edge exists.
Expected values are literals written here.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from watermill import cli

FILE = "knowledge/findings.jsonl"


def row(fid: str, text: str, cell: str = "", **more) -> str:
    return json.dumps({"kind_of_line": "finding", "id": fid, "kind": "lesson", "cell": cell,
                       "text": text, "observed_at": "2026-01-05", "root_cause": "pending",
                       "tags": ["t"], "refs": {}, **more}, sort_keys=True)


OLD = row("f-old", "The linter needs Node twenty.")


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t",
                           *args], capture_output=True, text=True, check=True).stdout


def commit(repo: Path, message: str = "findings") -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-m", message)


def factory(tmp_path: Path, *base: str, shipped: str = "") -> Path:
    """A repository whose main holds `base`, checked out on a findings branch."""
    repo = tmp_path / "repo"
    (repo / "knowledge").mkdir(parents=True)
    (repo / FILE).write_text("".join(line + "\n" for line in base))
    if shipped:
        (repo / "starter").mkdir()
        (repo / "starter" / "inherited-findings.txt").write_text(shipped)
    git(repo, "init", "-b", "main")
    commit(repo, "base")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "-b", "claude/x-findings")
    return repo


def remember(repo: Path, capsys, *extra: str, text: str = "The linter needs Node twenty-two.",
             by: str = "millstone") -> tuple[int, str]:
    role = ["--by", by] if by else []
    code = cli.main(["--root", str(repo), "remember", "", "lesson", text, "--cause", "pending",
                     "--tag", "t", *role, *extra])
    return code, capsys.readouterr().out


def lines(repo: Path) -> list[dict]:
    return [json.loads(x) for x in (repo / FILE).read_text().splitlines()]


def description(repo: Path, capsys) -> str:
    commit(repo)
    assert cli.main(["--root", str(repo), "findings-pr"]) == 0
    return capsys.readouterr().out


PROPOSE = ("--supersedes", "f-old", "--why", "CI moved to Node twenty-two in pull request 7")


def test_a_supersede_appends_and_carries_the_role_and_the_reason(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    before = (repo / FILE).read_bytes()
    assert remember(repo, capsys, *PROPOSE)[0] == 0
    assert (repo / FILE).read_bytes().startswith(before)  # the old line is untouched
    finding, edge = lines(repo)[1:]
    assert edge["kind_of_line"] == "supersede"
    assert (edge["id"], edge["by"], edge["recorded_by"]) == ("f-old", finding["id"], "millstone")
    assert edge["note"] == "CI moved to Node twenty-two in pull request 7"


def test_a_supersede_without_a_role_has_no_recorded_by(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    assert remember(repo, capsys, *PROPOSE, by="")[0] == 0
    assert "recorded_by" not in lines(repo)[-1]


def test_no_why_or_a_blank_one_exits_3_and_writes_neither_line(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    before = (repo / FILE).read_bytes()
    for extra in (("--supersedes", "f-old"), ("--supersedes", "f-old", "--why", "  "),
                  ("--supersedes", "f-nope")):
        code, out = remember(repo, capsys, *extra)
        assert code == 3 and "needs --why" in out, extra
        assert (repo / FILE).read_bytes() == before, extra


def test_a_blank_old_id_is_refused_and_writes_nothing(tmp_path, capsys):
    """`--supersedes "$OLD"` with OLD unset must not record a finding that replaces nothing."""
    repo = factory(tmp_path, OLD)
    before = (repo / FILE).read_bytes()
    for blank in ("", "  "):
        code, out = remember(repo, capsys, "--supersedes", blank, "--why", "it changed")
        assert code == 3 and "given no id" in out
        assert (repo / FILE).read_bytes() == before


def test_the_code_lets_three_roles_propose_and_refuses_tailrace(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    before = (repo / FILE).read_bytes()
    code, out = remember(repo, capsys, *PROPOSE, by="tailrace")
    assert code == 3 and "tailrace may not propose a supersede" in out
    assert (repo / FILE).read_bytes() == before
    assert remember(repo, capsys, by="tailrace")[0] == 0  # an ordinary finding is still its to record
    for role in ("millstone", "bolter", "sluice"):
        assert remember(repo, capsys, *PROPOSE, by=role)[0] == 0
        assert lines(repo)[-1]["recorded_by"] == role


def test_a_why_past_the_line_cap_writes_neither_line(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    before = (repo / FILE).read_bytes()
    code, out = remember(repo, capsys, "--supersedes", "f-old", "--why", "x" * 5000)
    assert code == 2 and "longer than" in out
    assert (repo / FILE).read_bytes() == before


def test_an_unknown_old_id_records_the_finding_and_warns_as_before(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    code, out = remember(repo, capsys, "--supersedes", "f-nope", "--why", "it changed")
    assert code == 0 and "warning: no finding f-nope -- nothing was superseded" in out
    assert [x["kind_of_line"] for x in lines(repo)] == ["finding", "finding"]


def test_an_old_id_already_superseded_takes_the_later_edge(tmp_path, capsys):
    gone = json.dumps({"kind_of_line": "supersede", "id": "f-old", "by": "f-else"})
    repo = factory(tmp_path, OLD, row("f-else", "Something else."), gone)
    assert remember(repo, capsys, *PROPOSE)[0] == 0
    finding, edge = lines(repo)[-2:]
    assert (edge["id"], edge["by"]) == ("f-old", finding["id"])


def test_recall_drops_the_old_finding_and_its_detail_names_the_new_one(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[1]["id"]
    assert cli.main(["--root", str(repo), "recall", "linter needs Node", "--everywhere"]) == 0
    hits = capsys.readouterr().out
    assert new in hits and "f-old" not in hits
    assert cli.main(["--root", str(repo), "recall", "--detail", "f-old"]) == 0
    assert new in capsys.readouterr().out


def test_findings_pr_shows_the_proposal_with_both_texts_and_the_reason(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[1]["id"]
    out = description(repo, capsys)
    assert out.startswith("1 finding(s) and 1 supersede edge(s) appended to "
                          "`knowledge/findings.jsonl`, no existing line changed or removed.\n")
    section = out.split("**Supersedes: 1.**", 1)[1].split("\n### ", 1)[0]
    assert (f"**f-old replaced by {new}: PROPOSED BY millstone, an agent: merging this pull "
            "request accepts it**\n"
            "- old f-old: The linter needs Node twenty.\n"
            f"- new {new}: The linter needs Node twenty-two.\n"
            "- reason: CI moved to Node twenty-two in pull request 7\n") in section
    assert out.index("**Supersedes") < out.index(f"### {new}")  # ahead of the findings
    assert "a person's" not in out  # an agent's proposal is never listed as a person's line
    assert "cross-cell" not in out and "ships in the starter" not in out and "Notice" not in out


def test_one_without_a_role_stays_among_a_persons_lines_and_is_noticed(tmp_path, capsys):
    repo = factory(tmp_path, OLD, row("f-two", "A second old one."))
    # Written first, so that agents' proposals come first by sorting and not by file order.
    edge = {"kind_of_line": "supersede", "id": "f-old", "by": "f-two", "note": "by hand"}
    with (repo / FILE).open("a") as handle:
        handle.write(json.dumps(edge) + "\n")
    remember(repo, capsys, *PROPOSE)
    cli.main(["--root", str(repo), "remember", "", "lesson", "Newer.", "--cause", "pending",
              "--tag", "t", "--by", "bolter", "--supersedes", "f-two", "--why", "r"])
    capsys.readouterr()
    out = description(repo, capsys)
    assert "2 finding(s) and 3 supersede edge(s)" in out
    assert ("**f-old replaced by f-two: role not recorded, so it is listed with a person's "
            "lines**") in out
    assert out.index("PROPOSED BY bolter") < out.index("role not recorded")
    persons = out.split("1 other line(s) appended (a person's: confirm, supersede, annotation):")[1]
    assert persons == "\n- supersede f-old by hand\n"
    assert "Notice: every finding appended here names a crew role" in out


def test_a_cross_cell_supersede_is_marked(tmp_path, capsys):
    repo = factory(tmp_path, row("f-old", "The linter needs Node twenty.", cell="demo"))
    remember(repo, capsys, *PROPOSE)
    assert ("- cross-cell: the old finding is in cell demo, the new one in factory\n"
            in description(repo, capsys))


def test_an_old_id_the_starter_ships_is_flagged(tmp_path, capsys):
    repo = factory(tmp_path, OLD, shipped="# comment\nf-old  Git: why it ships\n")
    remember(repo, capsys, *PROPOSE)
    assert ("- ships in the starter: f-old is in `starter/inherited-findings.txt`, so merging "
            "this turns the gate red until that list is changed\n") in description(repo, capsys)


def test_a_branch_with_no_supersede_reads_as_it_did(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    remember(repo, capsys, text="uniform victor whiskey")
    out = description(repo, capsys)
    assert out.startswith("1 finding(s) appended to `knowledge/findings.jsonl`, "
                          "no line changed or removed.\n\n### ")


# -- the old finding is already superseded on main ----------------------------------------------

MARK = "- already superseded on main by "


def edge(old: str, by) -> str:
    return json.dumps({"kind_of_line": "supersede", "id": old, "by": by, "note": "n"})


ELSE = row("f-else", "Something else.")
TWO = row("f-two", "A second one.")


def by_hand(repo: Path, line: str) -> None:
    with (repo / FILE).open("a") as handle:
        handle.write(line + "\n")


def marks(out: str) -> list[str]:
    return [x for x in out.splitlines() if x.startswith(MARK)]


def printed(repo: Path, capsys) -> str:
    """The description of what is committed already."""
    assert cli.main(["--root", str(repo), "findings-pr"]) == 0
    return capsys.readouterr().out


def move_main(repo: Path, line: str) -> None:
    """Another session's line reaches main after the findings branch was cut."""
    git(repo, "checkout", "main")
    by_hand(repo, line)
    commit(repo, "main moves")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "claude/x-findings")


def union(repo: Path) -> None:
    """Main merges the findings file as a union, as this repository's does, and the branch has it."""
    git(repo, "checkout", "main")
    (repo / ".gitattributes").write_text(f"{FILE} merge=union\n")
    commit(repo, "union")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "claude/x-findings")
    git(repo, "merge", "main")


HEADER = ("Merging this pull request retires each old finding below, and `recall` then returns "
          "the new one instead")
EXCEPT = (", except where an entry's \"already superseded on main\" line says a different "
          "finding is in force after this merge")


def test_an_old_id_superseded_on_main_is_marked_with_the_finding_in_force_there(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, edge("f-old", "f-else"))
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    out = description(repo, capsys)
    assert ("- reason: CI moved to Node twenty-two in pull request 7\n"
            f"{MARK}f-else; the later edge wins, and after this merge that is {new}\n\n") in out
    assert f"**Supersedes: 1.** {HEADER}.\n" in out  # it does win, so the header stands
    assert cli.main(["--root", str(repo), "recall", "--detail", "f-old"]) == 0
    assert new in capsys.readouterr().out  # what the line says is what the graph does


def test_two_edges_on_main_name_the_later_one(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO, edge("f-old", "f-two"), edge("f-old", "f-else"))
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    assert marks(description(repo, capsys)) == [
        f"{MARK}f-else; the later edge wins, and after this merge that is {new}"]


def test_an_edge_on_main_naming_the_same_new_finding_is_marked(tmp_path, capsys):
    repo = factory(tmp_path, OLD, TWO, edge("f-old", "f-two"))
    by_hand(repo, edge("f-old", "f-two").replace('"n"', '"again"'))
    assert marks(description(repo, capsys)) == [
        f"{MARK}f-two; the later edge wins, and after this merge that is f-two"]


def test_an_edge_only_on_this_branch_is_not_marked(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE)
    by_hand(repo, edge("f-old", "f-else"))
    remember(repo, capsys, *PROPOSE)
    out = description(repo, capsys)
    assert "**Supersedes: 2.**" in out and "already superseded" not in out


def test_main_moved_and_not_merged_in_the_appended_edge_wins(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE)
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    commit(repo)
    move_main(repo, edge("f-old", "f-else"))
    assert marks(printed(repo, capsys)) == [
        f"{MARK}f-else; the later edge wins, and after this merge that is {new}"]
    git(repo, "checkout", "main")  # now merge it, as the owner would
    (repo / ".gitattributes").write_text(f"{FILE} merge=union\n")
    git(repo, "merge", "claude/x-findings", "-m", "owner merges")
    assert cli.main(["--root", str(repo), "recall", "--detail", "f-old"]) == 0
    assert f"SUPERSEDED by {new}" in capsys.readouterr().out


def test_main_merged_into_the_branch_puts_its_edge_later_so_it_wins(tmp_path, capsys):
    """`merge=union` puts the branch's lines first, so main's edge is the later one."""
    repo = factory(tmp_path, OLD, ELSE)
    union(repo)
    remember(repo, capsys, *PROPOSE)
    commit(repo)
    move_main(repo, edge("f-old", "f-else"))
    git(repo, "merge", "main", "-m", "merge main")
    assert lines(repo)[-1]["by"] == "f-else"  # main's edge ended up after the branch's
    out = printed(repo, capsys)
    assert marks(out) == [
        f"{MARK}f-else; the later edge wins, and after this merge that is f-else"]
    assert f"**Supersedes: 1.** {HEADER}{EXCEPT}.\n" in out
    assert cli.main(["--root", str(repo), "recall", "--detail", "f-old"]) == 0
    assert "SUPERSEDED by f-else" in capsys.readouterr().out


def test_main_superseding_again_after_that_merge_still_wins(tmp_path, capsys):
    """`head` holds main's older edge after the branch's, but not the one now in force."""
    repo = factory(tmp_path, OLD, ELSE, TWO)
    union(repo)
    remember(repo, capsys, *PROPOSE)
    commit(repo)
    move_main(repo, edge("f-old", "f-else"))
    git(repo, "merge", "main", "-m", "merge main")
    move_main(repo, edge("f-old", "f-two"))
    out = printed(repo, capsys)
    assert marks(out) == [
        f"{MARK}f-two; the later edge wins, and after this merge that is f-two"]
    assert f"**Supersedes: 1.** {HEADER}{EXCEPT}.\n" in out
    git(repo, "checkout", "main")
    git(repo, "merge", "claude/x-findings", "-m", "owner merges")
    assert cli.main(["--root", str(repo), "recall", "--detail", "f-old"]) == 0
    assert "SUPERSEDED by f-two" in capsys.readouterr().out


def test_of_two_appended_edges_the_header_does_not_promise_the_one_that_loses(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO, edge("f-old", "f-else"))
    by_hand(repo, edge("f-old", "f-two"))
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    out = description(repo, capsys)
    assert marks(out) == [
        f"{MARK}f-else; the later edge wins, and after this merge that is {new}"] * 2
    assert f"**Supersedes: 2.** {HEADER}{EXCEPT}.\n" in out


def test_an_edge_on_main_whose_old_finding_is_not_in_the_file_is_still_marked(tmp_path, capsys):
    repo = factory(tmp_path, ELSE, TWO, edge("f-gone", "f-else"))
    by_hand(repo, edge("f-gone", "f-two"))
    assert marks(description(repo, capsys)) == [
        f"{MARK}f-else; the later edge wins, and after this merge that is f-two"]


def test_an_edge_on_main_that_names_no_finding_or_names_it_oddly(tmp_path, capsys):
    cases = [("", "an edge that names no finding"), (None, "an edge that names no finding"),
             (" \n ", "an edge that names no finding"), (42, "42"), ("f-a\n- b", "f-a - b")]
    for number, (by, shown) in enumerate(cases):
        repo = factory(tmp_path / str(number), OLD, TWO, edge("f-old", by))
        by_hand(repo, edge("f-old", "f-two"))
        assert marks(description(repo, capsys)) == [
            f"{MARK}{shown}; the later edge wins, and after this merge that is f-two"], by
