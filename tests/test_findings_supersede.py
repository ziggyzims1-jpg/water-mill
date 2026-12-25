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
import re
import subprocess
from pathlib import Path

import pytest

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
    tip = git(repo, "rev-parse", "--short", "origin/main").strip()
    assert out.startswith("1 finding(s) and 1 supersede edge(s) appended to "
                          "`knowledge/findings.jsonl`, no existing line changed or removed.\n\n"
                          f"This description was worked out against origin/main at {tip}.\n\n"
                          "**Supersedes: 1.**")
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


def test_a_branch_with_no_supersede_has_no_supersede_section(tmp_path, capsys):
    repo = factory(tmp_path, OLD)
    remember(repo, capsys, text="uniform victor whiskey")
    out = description(repo, capsys)
    tip = git(repo, "rev-parse", "--short", "origin/main").strip()
    assert out.startswith("1 finding(s) appended to `knowledge/findings.jsonl`, "
                          "no line changed or removed.\n\n"
                          f"This description was worked out against origin/main at {tip}."
                          "\n\n### ")
    assert "Supersedes" not in out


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


def github_merge(repo: Path) -> Path | None:
    """Squash-merge the branch into main as GitHub does, in a clone, with `merge=union` not applied.

    The clone as merged, or None when the merge conflicts. `repo` itself is left alone.
    """
    clone = repo.parent / f"github-{len(list(repo.parent.glob('github-*')))}"
    git(repo, "clone", "-q", "-b", "main", str(repo), str(clone))
    (clone / ".git" / "info").mkdir(exist_ok=True)
    (clone / ".git" / "info" / "attributes").write_text(f"{FILE} merge=text\n")
    assert git(clone, "check-attr", "merge", "--", FILE).strip().endswith(": merge: text")
    done = subprocess.run(["git", "-C", str(clone), "-c", "user.name=t", "-c", "user.email=t@t",
                           "merge", "--squash", "origin/claude/x-findings"],
                          capture_output=True, text=True)
    if done.returncode != 0:
        assert "CONFLICT" in done.stdout, done.stdout + done.stderr
        return None
    return clone


def in_force(repo: Path, capsys, old: str = "f-old") -> str:
    """The finding `recall --detail` says replaced `old`."""
    assert cli.main(["--root", str(repo), "recall", "--detail", old]) == 0
    return re.search(r"SUPERSEDED by (f-[0-9a-z-]+)", capsys.readouterr().out).group(1)


def short(repo: Path) -> str:
    return git(repo, "rev-parse", "--short", "origin/main").strip()


def wins(repo: Path, there: str, winner: str) -> str:
    """The line that names a winner."""
    return (f"{MARK}{there}; the later edge wins, and after this merge that is {winner} (worked "
            f"out against origin/main at {short(repo)}; it holds only while main has gained no "
            "further supersede of a finding named here: if it has, fetch main and print this "
            "description again)")


def not_known(repo: Path, there: str, why: str = "") -> str:
    """The line that names none."""
    why = why or (f"the findings file conflicts with origin/main at {short(repo)}: merge main "
                  "into this branch and print this description again")
    return (f"{MARK}{there}; which finding will be in force after this merge is not known, "
            f"because {why}")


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
EXCEPT_WHERE = ", except where an entry's \"already superseded on main\" line says "
EXCEPT = EXCEPT_WHERE + "a different finding is in force after this merge"
UNTOLD = "that it is not known which finding will be in force"


def test_an_old_id_superseded_on_main_is_marked_with_the_finding_in_force_there(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, edge("f-old", "f-else"))
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    out = description(repo, capsys)
    assert ("- reason: CI moved to Node twenty-two in pull request 7\n"
            f"{wins(repo, 'f-else', new)}\n\n") in out
    assert f"**Supersedes: 1.** {HEADER}.\n" in out  # it does win, so the header stands
    assert cli.main(["--root", str(repo), "recall", "--detail", "f-old"]) == 0
    assert new in capsys.readouterr().out  # what the line says is what the graph does


def test_two_edges_on_main_name_the_later_one(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO, edge("f-old", "f-two"), edge("f-old", "f-else"))
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    out = description(repo, capsys)
    assert marks(out) == [wins(repo, "f-else", new)]


def test_an_edge_on_main_naming_the_same_new_finding_is_marked(tmp_path, capsys):
    repo = factory(tmp_path, OLD, TWO, edge("f-old", "f-two"))
    by_hand(repo, edge("f-old", "f-two").replace('"n"', '"again"'))
    out = description(repo, capsys)
    assert marks(out) == [wins(repo, "f-two", "f-two")]


def test_an_edge_only_on_this_branch_is_not_marked(tmp_path, capsys):
    """Not as superseded on main; the one the branch's later edge overrides says so."""
    repo = factory(tmp_path, OLD, ELSE)
    by_hand(repo, edge("f-old", "f-else"))
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    out = description(repo, capsys)
    assert "**Supersedes: 2.**" in out and "already superseded" not in out
    assert changed(out) == {"f-else": changes(repo, "f-old", new)}  # nothing on the winner


# Main's edge and the branch's edge on f-old, in the orders they can reach main. `before` is on
# main when the branch is cut; `then` is what happens after the branch's commit, MERGE being
# main merged into the branch. `first` is the winner a description printed then can name, or
# None where GitHub would refuse the merge; `merged_in` is the winner once main is merged in.
MERGE = "merge main into the branch"
UNRELATED = row("f-unrelated", "Whiskey tango foxtrot.")
TO_ELSE, TO_TWO = edge("f-old", "f-else"), edge("f-old", "f-two")
ORDERS = [
    pytest.param([TO_ELSE], [], "NEW", "NEW", id="main-edge-before-the-cut"),
    pytest.param([], [TO_ELSE], None, "f-else", id="main-edge-after-the-cut-not-merged-in"),
    pytest.param([], [TO_ELSE, MERGE], "f-else", "f-else", id="main-edge-merged-in"),
    pytest.param([], [TO_ELSE, MERGE, TO_TWO], "f-two", "f-two", id="merged-in-then-another"),
    pytest.param([], [UNRELATED, MERGE, TO_ELSE], "f-else", "f-else",
                 id="unrelated-merged-in-then-mains-first-edge"),
    pytest.param([TO_ELSE], [UNRELATED, MERGE, TO_TWO], "f-two", "f-two",
                 id="unrelated-merged-in-then-mains-second-edge"),
    pytest.param([TO_ELSE], [UNRELATED], None, "NEW",
                 id="main-edge-before-the-cut-unrelated-lines-after"),
]


def in_order(tmp_path: Path, capsys, before: list, then: list) -> tuple[Path, str]:
    repo = factory(tmp_path, OLD, ELSE, TWO, *before)
    union(repo)
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    commit(repo)
    for step in then:
        if step == MERGE:
            git(repo, "merge", "main", "-m", "merge main")
        else:
            move_main(repo, step)
    return repo, new


@pytest.mark.parametrize("before, then, first, merged_in", ORDERS)
def test_a_named_winner_is_the_one_githubs_merge_leaves_in_force(
        tmp_path, capsys, before, then, first, merged_in):
    repo, _ = in_order(tmp_path, capsys, before, then)
    (mark,) = marks(printed(repo, capsys))
    named = re.search(r"after this merge that is (f-[0-9a-z-]+)", mark)
    merged = github_merge(repo)
    assert (merged is None) == (first is None)
    if merged is None:
        git(repo, "merge", "main", "-m", "merge main")
        merged = github_merge(repo)
    assert (named is None) == (first is None)  # silent only where GitHub refuses the merge
    if named:
        assert named.group(1) == in_force(merged, capsys)


@pytest.mark.parametrize("before, then, first, merged_in", ORDERS)
def test_the_line_names_the_winner_or_says_it_cannot(
        tmp_path, capsys, before, then, first, merged_in):
    repo, new = in_order(tmp_path, capsys, before, then)
    first, merged_in = (new if x == "NEW" else x for x in (first, merged_in))
    there = [x for x in [*before, *then] if x in (TO_ELSE, TO_TWO)]
    there = json.loads(there[-1])["by"]
    out = printed(repo, capsys)
    if first is None:
        assert marks(out) == [not_known(repo, there)]
        assert f"**Supersedes: 1.** {HEADER}{EXCEPT_WHERE}{UNTOLD}.\n" in out
        assert github_merge(repo) is None  # GitHub refuses it too
        git(repo, "merge", "main", "-m", "merge main")
        out = printed(repo, capsys)
    assert marks(out) == [wins(repo, there, merged_in)]
    stands = "" if merged_in == new else EXCEPT
    assert f"**Supersedes: 1.** {HEADER}{stands}.\n" in out
    assert in_force(github_merge(repo), capsys) == merged_in


def test_a_merge_file_that_fails_names_no_winner(tmp_path, capsys):
    """git merges no file with a NUL byte in it: exit 255, which is not a count of conflicts."""
    repo = factory(tmp_path, OLD, ELSE, TO_ELSE, "a torn line \x00")
    remember(repo, capsys, *PROPOSE)
    out = description(repo, capsys)  # nothing is refused for it
    assert marks(out) == [not_known(repo, "f-else", "git merge-file failed (exit 255) on the "
                                    f"findings file against origin/main at {short(repo)}: have that "
                                    "file looked at before this is merged, printing again will "
                                    "not help")]
    assert f"**Supersedes: 1.** {HEADER}{EXCEPT_WHERE}{UNTOLD}.\n" in out


def test_two_merge_bases_name_no_winner(tmp_path, capsys):
    """git merges over both at once; a three-way merge of files over one of them is a guess."""
    repo = factory(tmp_path, OLD, ELSE, TO_ELSE)
    union(repo)
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    commit(repo)
    git(repo, "branch", "as-committed")
    move_main(repo, UNRELATED)
    git(repo, "merge", "main", "-m", "merge main")
    git(repo, "checkout", "main")
    git(repo, "merge", "--no-ff", "as-committed", "-m", "main takes the branch's commit")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "claude/x-findings")
    assert len(git(repo, "merge-base", "--all", "origin/main", "HEAD").split()) == 2
    assert marks(printed(repo, capsys)) == [not_known(
        repo, new, f"this branch and origin/main at {short(repo)} have more than one "
        "merge base: merge main into this branch and print this description again")]


def test_a_winner_that_is_itself_superseded_says_by_which(tmp_path, capsys):
    """`recall` returns the end of the chain, so naming only the winner would mislead."""
    repo = factory(tmp_path, OLD, ELSE, TWO)
    union(repo)
    remember(repo, capsys, *PROPOSE)
    commit(repo)
    for step in (TO_ELSE, edge("f-else", "f-two")):
        move_main(repo, step)
    git(repo, "merge", "main", "-m", "merge main")
    out = printed(repo, capsys)
    assert marks(out) == [wins(repo, "f-else", "f-else, itself superseded by f-two")]
    assert f"**Supersedes: 1.** {HEADER}{EXCEPT}.\n" in out
    merged = github_merge(repo)
    assert in_force(merged, capsys) == "f-else"
    assert in_force(merged, capsys, "f-else") == "f-two"


def test_the_branchs_own_winner_superseded_on_the_branch_is_not_promised(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO, TO_ELSE)
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    by_hand(repo, edge(new, "f-two"))
    out = description(repo, capsys)
    assert marks(out) == [wins(repo, "f-else", f"{new}, itself superseded by f-two")]
    assert f"**Supersedes: 2.** {HEADER}{EXCEPT}.\n" in out


def test_supersedes_that_go_round_in_a_circle_still_print(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO, TO_ELSE)
    by_hand(repo, TO_TWO)
    by_hand(repo, edge("f-two", "f-old"))
    out = description(repo, capsys)
    assert marks(out) == [
        wins(repo, "f-else", "f-two, itself superseded by f-old")]


def test_of_two_appended_edges_the_header_does_not_promise_the_one_that_loses(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO, edge("f-old", "f-else"))
    by_hand(repo, edge("f-old", "f-two"))
    remember(repo, capsys, *PROPOSE)
    new = lines(repo)[-2]["id"]
    out = description(repo, capsys)
    assert marks(out) == [wins(repo, "f-else", new)] * 2
    assert f"**Supersedes: 2.** {HEADER}{EXCEPT}.\n" in out


def test_an_edge_on_main_whose_old_finding_is_not_in_the_file_is_still_marked(tmp_path, capsys):
    repo = factory(tmp_path, ELSE, TWO, edge("f-gone", "f-else"))
    by_hand(repo, edge("f-gone", "f-two"))
    out = description(repo, capsys)
    assert marks(out) == [wins(repo, "f-else", "f-two")]


def test_an_edge_on_main_that_names_no_finding_or_names_it_oddly(tmp_path, capsys):
    cases = [("", "an edge that names no finding"), (None, "an edge that names no finding"),
             (" \n ", "an edge that names no finding"), (42, "42"), ("f-a\n- b", "f-a - b")]
    for number, (by, shown) in enumerate(cases):
        repo = factory(tmp_path / str(number), OLD, TWO, edge("f-old", by))
        by_hand(repo, edge("f-old", "f-two"))
        out = description(repo, capsys)
        assert marks(out) == [wins(repo, shown, "f-two")], by


# -- main does not supersede the old finding, another edge still changes the entry ---------------

OTHER = "- another edge "


def changed(out: str) -> dict[str, str]:
    """For each entry carrying an "another edge" line: its new finding's id, and the line."""
    found, new = {}, ""
    for text in out.splitlines():
        if heading := re.match(r"\*\*\S+ replaced by (\S+): ", text):
            new = heading.group(1)
        elif text.startswith(OTHER):
            found[new] = text
    return found


def changes(repo: Path, old: str, winner: str) -> str:
    """The line that names what is in force for an entry main does not supersede."""
    return (f"{OTHER}changes this: after this merge {old} is superseded by {winner} (worked out "
            f"against origin/main at {short(repo)}; it holds only while main has gained no "
            "further supersede of a finding named here: if it has, fetch main and print this "
            "description again)")


def unsettled(repo: Path) -> str:
    """The same line where the merge is not known."""
    return (f"{OTHER}may change this; which finding will be in force after this merge is not "
            f"known, because the findings file conflicts with origin/main at {short(repo)}: "
            "merge main into this branch and print this description again")


def end_of_chain(repo: Path, capsys, old: str) -> str:
    """Follow `recall --detail` from `old` until a finding nothing has replaced."""
    seen = [old]
    while True:
        assert cli.main(["--root", str(repo), "recall", "--detail", seen[-1]]) == 0
        found = re.search(r"SUPERSEDED by (f-[0-9a-z-]+)", capsys.readouterr().out)
        if not found or found.group(1) in seen:
            return seen[-1]
        seen.append(found.group(1))


EXCEPT_OTHER = (", except where an entry's \"another edge\" line says a different finding is in "
                "force after this merge")


def test_a_later_edge_on_the_branch_is_named_on_the_one_it_overrides(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO)
    by_hand(repo, TO_ELSE)
    by_hand(repo, TO_TWO)
    out = description(repo, capsys)
    assert changed(out) == {"f-else": changes(repo, "f-old", "f-two")}
    assert f"**Supersedes: 2.** {HEADER}{EXCEPT_OTHER}.\n" in out
    assert end_of_chain(github_merge(repo), capsys, "f-old") == "f-two"


def test_a_new_finding_superseded_on_the_branch_says_by_which(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO)
    by_hand(repo, TO_ELSE)
    by_hand(repo, edge("f-else", "f-two"))
    out = description(repo, capsys)
    assert changed(out) == {
        "f-else": changes(repo, "f-old", "f-else, itself superseded by f-two")}
    assert f"**Supersedes: 2.** {HEADER}{EXCEPT_OTHER}.\n" in out
    assert end_of_chain(github_merge(repo), capsys, "f-old") == "f-two"


def test_supersedes_on_the_branch_that_go_round_in_a_circle_still_print(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE)
    by_hand(repo, TO_ELSE)
    by_hand(repo, edge("f-else", "f-old"))
    assert changed(description(repo, capsys)) == {
        "f-else": changes(repo, "f-old", "f-else, itself superseded by f-old"),
        "f-old": changes(repo, "f-else", "f-old, itself superseded by f-else")}


def test_without_another_edge_nothing_is_added_even_where_a_merge_would_conflict(tmp_path, capsys):
    """Main moved past the cut, so a merge worked out here would conflict: nothing says so.
    An edge repeated word for word changes nothing either."""
    repo = factory(tmp_path, OLD, ELSE, TWO, row("f-four", "A fourth."))
    by_hand(repo, TO_ELSE)
    by_hand(repo, TO_ELSE.replace('"n"', '"again"'))
    by_hand(repo, edge("f-two", "f-four"))
    commit(repo)
    move_main(repo, UNRELATED)
    out = printed(repo, capsys)
    assert f"**Supersedes: 3.** {HEADER}.\n" in out
    assert not changed(out) and not marks(out) and "not known" not in out


def test_where_the_merge_is_not_known_the_line_says_so(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO)
    by_hand(repo, TO_ELSE)
    by_hand(repo, TO_TWO)
    commit(repo)
    move_main(repo, UNRELATED)
    out = printed(repo, capsys)
    assert changed(out) == {"f-else": unsettled(repo), "f-two": unsettled(repo)}
    assert f"**Supersedes: 2.** {HEADER}{EXCEPT_WHERE.replace('already superseded on main', 'another edge')}{UNTOLD}.\n" in out


def test_the_first_sentence_names_both_kinds_of_line(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO, row("f-four", "A fourth."), edge("f-two", "f-four"))
    by_hand(repo, edge("f-two", "f-else"))  # main's f-two edge is earlier, so this one wins
    by_hand(repo, TO_ELSE)
    by_hand(repo, TO_TWO)
    out = description(repo, capsys)
    both = changes(repo, "f-old", "f-two, itself superseded by f-else")
    assert changed(out) == {"f-two": both}  # the chain ends at f-else, that entry's own finding
    assert marks(out) == [wins(repo, "f-four", "f-else")]
    assert f"**Supersedes: 3.** {HEADER}{EXCEPT_OTHER}.\n" in out  # the marked one does win
    by_hand(repo, edge("f-two", "f-four").replace('"n"', '"back"'))
    out = description(repo, capsys)
    assert (f"**Supersedes: 4.** {HEADER}, except where an entry's \"already superseded on main\" "
            "or \"another edge\" line says a different finding is in force after this merge.\n"
            ) in out


def test_an_overridden_entry_whose_finding_is_in_force_all_the_same_says_nothing(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE, TWO)
    for line in (TO_ELSE, TO_TWO, edge("f-two", "f-else")):
        by_hand(repo, line)
    out = description(repo, capsys)
    assert changed(out) == {"f-two": changes(repo, "f-old", "f-two, itself superseded by f-else")}
    assert f"**Supersedes: 3.** {HEADER}{EXCEPT_OTHER}.\n" in out
    assert end_of_chain(github_merge(repo), capsys, "f-old") == "f-else"
    # Superseded in its turn, f-else is only where the circle is cut off: recall returns neither.
    by_hand(repo, edge("f-else", "f-two"))
    assert description(repo, capsys).count(OTHER) == 4  # every entry, the f-old to f-else one too


def test_an_edge_that_supersedes_a_finding_by_itself_is_not_another_edge(tmp_path, capsys):
    """The command refuses to write one; typed by hand, it is the entry's own edge."""
    repo = factory(tmp_path, OLD)
    by_hand(repo, edge("f-old", "f-old"))
    assert not changed(description(repo, capsys))
    move_main(repo, UNRELATED)
    assert not changed(printed(repo, capsys))


def test_an_entry_whose_new_finding_supersedes_itself_is_not_said_to_be_in_force(tmp_path, capsys):
    repo = factory(tmp_path, OLD, ELSE)
    by_hand(repo, TO_ELSE)
    by_hand(repo, edge("f-else", "f-else"))
    out = description(repo, capsys)
    assert out.count(OTHER) == 1 and changed(out) == {"f-else": changes(repo, "f-old", "f-else")}
    assert f"**Supersedes: 2.** {HEADER}{EXCEPT_OTHER}.\n" in out


# f-old -> f-else is the branch's; what happens to f-else, on main and on the branch.
ELSE_TO_TWO, ELSE_TO_FOUR = edge("f-else", "f-two"), edge("f-else", "f-four")
CHAINS = [
    pytest.param([ELSE_TO_TWO], [], [], True, id="main-before-the-cut"),
    pytest.param([], [], [ELSE_TO_TWO], False, id="main-after-the-cut-not-merged-in"),
    pytest.param([], [], [ELSE_TO_TWO, MERGE], True, id="main-merged-in"),
    pytest.param([], [], [UNRELATED, MERGE, ELSE_TO_TWO], True, id="mains-edge-after-a-merge"),
    pytest.param([], [ELSE_TO_FOUR], [ELSE_TO_TWO], False, id="both-sides-not-merged-in"),
    pytest.param([], [ELSE_TO_FOUR], [ELSE_TO_TWO, MERGE], True, id="both-sides-merged-in"),
    pytest.param([], [ELSE_TO_FOUR], [UNRELATED, MERGE, ELSE_TO_TWO], True,
                 id="both-sides-mains-edge-after-a-merge"),
]


@pytest.mark.parametrize("before, ours, then, merges", CHAINS)
def test_the_finding_named_is_where_recalls_chain_ends(
        tmp_path, capsys, before, ours, then, merges):
    repo = factory(tmp_path, OLD, ELSE, TWO, row("f-four", "A fourth."), *before)
    union(repo)
    for line in (TO_ELSE, *ours):
        by_hand(repo, line)
    commit(repo)
    for step in then:
        if step == MERGE:
            git(repo, "merge", "main", "-m", "merge main")
        else:
            move_main(repo, step)
    line = changed(printed(repo, capsys))["f-else"]
    merged = github_merge(repo)
    assert (merged is not None) == merges
    if merged is None:
        assert line == unsettled(repo)
        git(repo, "merge", "main", "-m", "merge main")
        line = changed(printed(repo, capsys))["f-else"]
        merged = github_merge(repo)
    named = re.findall(r"f-[a-z]+", line.split(" is superseded by ")[1].split(" (")[0])
    assert named[-1] == end_of_chain(merged, capsys, "f-old")
    assert line == changes(repo, "f-old", ", itself superseded by ".join(named))
