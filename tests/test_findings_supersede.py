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
