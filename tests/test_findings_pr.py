"""The findings pull request's description is produced from the diff, never typed.

Seams (and why there):
  1. `watermill findings-pr` through `cli.main` against a real temporary git repository:
     the one boundary a session uses, and the only one that sees a real merge base.
  2. `findingspr.appended_lines` / `render`, pure: the refusal of a changed or removed line
     and the text of the listing.
Expected values are literals written here, not recomputed from the module.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from watermill import cli, findingspr


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t",
                           *args], capture_output=True, text=True, check=True)
    return done.stdout


def line(fid: str, text: str, task: str = "water-mill-xyz", cause: str = "pending") -> str:
    return json.dumps({"kind_of_line": "finding", "id": fid, "kind": "lesson", "cell": "",
                       "text": text, "detail": "", "observed_at": "2026-12-09",
                       "root_cause": cause, "tags": ["t"],
                       "refs": {"tasks": [task], "paths": ["a.py"]}}, sort_keys=True)


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-b", "main")
    (r / "knowledge").mkdir()
    (r / "knowledge" / "findings.jsonl").write_text(line("f-old", "Old belief.") + "\n")
    (r / "code.py").write_text("x = 1\n")
    git(r, "add", "-A")
    git(r, "commit", "-m", "base")
    git(r, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(r, "checkout", "-b", "claude/x-findings")
    return r


def append(repo: Path, *lines: str) -> None:
    with (repo / "knowledge" / "findings.jsonl").open("a") as f:
        for item in lines:
            f.write(item + "\n")
    git(repo, "commit", "-am", "findings")


def test_two_recorded_findings_are_listed_in_full_and_nothing_else(repo, capsys):
    append(repo, line("f-1", "First lesson, whole sentence."),
           line("f-2", "Second lesson.", task="water-mill-abc", cause="weak-scope"))
    assert cli.main(["--root", str(repo), "findings-pr"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("2 finding(s) appended to `knowledge/findings.jsonl`")
    assert "### f-1" in out and "### f-2" in out and "f-old" not in out
    assert "- text: First lesson, whole sentence." in out
    assert "cause: weak-scope" in out and "beads: water-mill-abc" in out


def test_a_main_that_moved_on_is_not_read_as_lines_this_branch_removed(repo, capsys):
    append(repo, line("f-1", "Mine."))
    git(repo, "checkout", "main")
    append(repo, line("f-other", "Another session's."))
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "claude/x-findings")
    assert cli.main(["--root", str(repo), "findings-pr"]) == 0
    out = capsys.readouterr().out
    assert "### f-1" in out and "f-other" not in out


def test_a_description_names_the_commit_of_main_and_not_where_the_branch_was_cut(repo, capsys):
    append(repo, line("f-1", "Mine."))
    git(repo, "checkout", "main")
    append(repo, line("f-other", "Another session's."))
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "claude/x-findings")
    tip = git(repo, "rev-parse", "--short", "origin/main").strip()
    assert tip != git(repo, "rev-parse", "--short", "main~1").strip()  # main did move
    assert cli.main(["--root", str(repo), "findings-pr"]) == 0
    assert capsys.readouterr().out.startswith(
        "1 finding(s) appended to `knowledge/findings.jsonl`, no line changed or removed.\n\n"
        f"This description was worked out against origin/main at {tip}.\n\n### f-1\n")


def test_with_another_base_that_ref_and_its_commit_are_named(repo, capsys):
    git(repo, "checkout", "-b", "release", "main")
    (repo / "code.py").write_text("x = 3\n")
    git(repo, "commit", "-am", "on release only")
    git(repo, "checkout", "claude/x-findings")
    append(repo, line("f-1", "Mine."))
    tip = git(repo, "rev-parse", "--short", "release").strip()
    assert cli.main(["--root", str(repo), "findings-pr", "--base", "release"]) == 0
    out = capsys.readouterr().out
    assert f"\n\nThis description was worked out against release at {tip}.\n\n" in out
    assert "origin/main" not in out


def test_rendered_without_a_repository_no_commit_is_named():
    assert "worked out against" not in findingspr.render([line("f-1", "A.")])


def test_main_merged_into_the_branch_by_union_is_still_only_appended_lines(repo, capsys):
    # The skill merges origin/main in before opening the pull request; `merge=union` puts this
    # branch's lines before main's, so main's lines sit after ours. That is not an edit.
    (repo / ".gitattributes").write_text("knowledge/findings.jsonl merge=union\n")
    git(repo, "add", ".gitattributes")
    git(repo, "commit", "-m", "attrs")
    git(repo, "checkout", "main")
    git(repo, "merge", "--ff-only", "claude/x-findings")
    git(repo, "checkout", "claude/x-findings")
    append(repo, line("f-1", "Mine."))
    git(repo, "checkout", "main")
    append(repo, line("f-other", "Another session's."))
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "claude/x-findings")
    git(repo, "merge", "--no-edit", "origin/main")
    assert cli.main(["--root", str(repo), "findings-pr"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("1 finding(s) appended") and "### f-1" in out and "f-other" not in out


def test_a_line_inserted_between_older_lines_is_an_addition_but_a_reordering_is_not():
    a, b, new = line("f-a", "A."), line("f-b", "B."), line("f-n", "N.")
    assert findingspr.appended_lines(f"{a}\n{b}\n", f"{a}\n{new}\n{b}\n") == [new]
    with pytest.raises(findingspr.FindingsPrError, match="changes line 2"):
        findingspr.appended_lines(f"{a}\n{b}\n", f"{b}\n{a}\n")


def test_a_changed_existing_line_is_refused(repo, capsys):
    p = repo / "knowledge" / "findings.jsonl"
    p.write_text(line("f-old", "Edited belief.") + "\n" + line("f-1", "New.") + "\n")
    git(repo, "commit", "-am", "edit")
    assert cli.main(["--root", str(repo), "findings-pr"]) == 3
    assert "changes line 1" in capsys.readouterr().out


def test_a_removed_existing_line_is_refused(repo, capsys):
    (repo / "knowledge" / "findings.jsonl").write_text("")
    git(repo, "commit", "-am", "drop")
    assert cli.main(["--root", str(repo), "findings-pr"]) == 3
    assert "loses line 1" in capsys.readouterr().out


def test_a_code_file_in_the_diff_is_refused(repo, capsys):
    (repo / "code.py").write_text("x = 2\n")
    git(repo, "commit", "-am", "code")
    append(repo, line("f-1", "New."))
    assert cli.main(["--root", str(repo), "findings-pr"]) == 3
    assert "also changes code.py" in capsys.readouterr().out


def test_a_non_json_appended_line_is_refused():
    with pytest.raises(findingspr.FindingsPrError, match="not JSON"):
        findingspr.render(["not json"])


def test_other_appended_lines_are_listed_by_kind():
    out = findingspr.render([line("f-1", "A."), json.dumps(
        {"kind_of_line": "confirm", "id": "f-old", "note": "still holds"})])
    assert out.startswith("1 finding(s)")
    assert "1 other line(s) appended" in out and "- confirm f-old still holds" in out


def test_the_command_changes_nothing(repo):
    append(repo, line("f-1", "A."))
    before = git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain")
    cli.main(["--root", str(repo), "findings-pr"])
    assert (git(repo, "rev-parse", "HEAD"), git(repo, "status", "--porcelain")) == before


# -- who recorded it (crew `remember --by`) ---------------------------------------------------

def test_a_crew_recorded_line_carries_its_role_and_a_person_s_does_not(tmp_path, capsys):
    base = ["--root", str(tmp_path), "remember", "", "lesson", "A sentence.", "--cause", "pending",
            "--tag", "t"]
    assert cli.main(base + ["--by", "millstone"]) == 0
    assert cli.main(base) == 0
    rows = [json.loads(x) for x in (tmp_path / "knowledge" / "findings.jsonl").read_text().splitlines()]
    assert rows[0]["recorded_by"] == "millstone" and rows[0]["author"] == "human"
    assert "recorded_by" not in rows[1]


def test_a_crew_agent_cannot_record_a_human_only_cause(tmp_path, capsys):
    for cause in ("none", "gate-hole", "agent-error"):
        code = cli.main(["--root", str(tmp_path), "remember", "", "lesson", "S.", "--cause", cause,
                         "--tag", "t", "--by", "sluice"])
        assert code == 2
        assert "only a person may make" in capsys.readouterr().out
    assert not (tmp_path / "knowledge" / "findings.jsonl").exists()
    assert cli.main(["--root", str(tmp_path), "remember", "", "lesson", "S.", "--cause", "none",
                     "--tag", "t"]) == 0          # a person's own is unchanged


def test_the_listing_names_who_recorded_each_line_and_refuses_a_forged_cause():
    mine = json.loads(line("f-1", "A."))
    mine["recorded_by"] = "sluice"
    out = findingspr.render([json.dumps(mine), line("f-2", "B.")])
    assert "recorded by: sluice" in out and "recorded by: not recorded" in out
    mine["root_cause"] = "none"
    with pytest.raises(findingspr.FindingsPrError, match="only a person may make"):
        findingspr.render([json.dumps(mine)])


def test_crew_roles_are_the_recorded_roles_and_a_crew_line_is_an_ordinary_active_finding(tmp_path):
    from watermill import agentlog, knowledge, recorded
    assert knowledge.CREW_ROLES is agentlog.CREW_ROLES is recorded.CREW_ROLES  # one definition
    stored = knowledge.record(tmp_path, "", "lesson", "A.", root_cause="pending", tags=("t",),
                              recorded_by="tailrace")
    assert stored["author"] == "human"
    assert knowledge.read(tmp_path)[-1].status == knowledge.ACTIVE


def test_record_refuses_a_role_that_is_not_in_the_crew_and_writes_nothing(tmp_path):
    # A direct caller of record() never meets the command line's --by choices.
    from watermill import knowledge
    with pytest.raises(knowledge.KnowledgeError, match="unknown role 'someone'"):
        knowledge.record(tmp_path, "", "lesson", "A.", root_cause="pending", tags=("t",),
                         recorded_by="someone")
    assert not (tmp_path / "knowledge" / "findings.jsonl").exists()


def test_the_beads_come_from_refs_tasks_and_source_task_only_when_that_is_empty():
    row = json.loads(line("f-1", "A.", task="water-mill-abc"))
    row["source_task"] = "water-mill-engine"
    assert "beads: water-mill-abc;" in findingspr.render([json.dumps(row)])
    row["refs"]["tasks"] = []
    assert "beads: water-mill-engine;" in findingspr.render([json.dumps(row)])
    row["source_task"] = ""
    assert "beads: none;" in findingspr.render([json.dumps(row)])


# -- one id, one line --------------------------------------------------------------------------

def test_a_finding_id_held_twice_is_refused_naming_the_id_and_prints_no_description(repo, capsys):
    # After a union merge of main, an edit of an old line is one more line with the old id,
    # which the append check reads as an addition. Two lines with one id is the tell.
    append(repo, line("f-old", "Old belief, edited."), line("f-1", "Mine."))
    assert cli.main(["--root", str(repo), "findings-pr"]) == 3
    out = capsys.readouterr().out
    assert "f-old" in out and "twice" in out and "finding(s) appended" not in out


def test_every_repeated_id_is_named_and_a_non_finding_line_may_repeat_an_id(repo, capsys):
    confirm = json.dumps({"kind_of_line": "confirm", "id": "f-old", "note": "still holds"})
    append(repo, confirm, confirm, line("f-1", "A."))
    assert cli.main(["--root", str(repo), "findings-pr"]) == 0       # confirms may repeat
    capsys.readouterr()
    append(repo, line("f-1", "A again."), line("f-old", "Old, edited."))
    assert cli.main(["--root", str(repo), "findings-pr"]) == 3
    out = capsys.readouterr().out
    assert "f-1" in out and "f-old" in out and "### " not in out


# -- a git failure is not an empty file ----------------------------------------------------------

def lose_object(repo: Path, ref: str) -> str:
    """Delete the loose object of the findings file at `ref`; return git's own complaint.

    After this the tree still names the file but git cannot read it, which is a real failure
    that comes after the merge base and the changed-path list have both succeeded.
    """
    spec = f"{ref}:knowledge/findings.jsonl"
    sha = git(repo, "rev-parse", spec).strip()
    (repo / ".git" / "objects" / sha[:2] / sha[2:]).unlink()
    done = subprocess.run(["git", "-C", str(repo), "show", spec], capture_output=True, text=True)
    assert done.returncode != 0 and done.stderr.strip()
    return done.stderr.strip()


@pytest.mark.parametrize("side", ["head", "merge base"])
def test_a_findings_file_git_cannot_read_is_refused_with_git_s_own_words(repo, capsys, side):
    append(repo, line("f-1", "Mine."))
    # The command names the base side by the merge base's hash, so ask git the same way.
    ref = "HEAD" if side == "head" else git(repo, "merge-base", "origin/main", "HEAD").strip()
    said = lose_object(repo, ref)
    assert cli.main(["--root", str(repo), "findings-pr"]) == 3
    out = capsys.readouterr().out
    assert "git show" in out and "knowledge/findings.jsonl failed" in out
    assert said in out
    assert "loses line" not in out and "finding(s) appended" not in out


def test_a_findings_file_the_base_does_not_have_is_empty_not_a_failure(repo, capsys):
    git(repo, "checkout", "main")
    git(repo, "rm", "-q", "knowledge/findings.jsonl")
    git(repo, "commit", "-m", "no findings yet")
    git(repo, "update-ref", "refs/remotes/origin/main", "HEAD")
    git(repo, "checkout", "-B", "claude/x-findings")
    (repo / "knowledge").mkdir(exist_ok=True)
    (repo / "knowledge" / "findings.jsonl").write_text(line("f-1", "The first one.") + "\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "findings")
    assert cli.main(["--root", str(repo), "findings-pr"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("1 finding(s) appended") and "### f-1" in out


def test_a_findings_file_the_branch_deletes_is_refused_as_lost_lines(repo, capsys):
    git(repo, "rm", "-q", "knowledge/findings.jsonl")
    git(repo, "commit", "-m", "gone")
    assert cli.main(["--root", str(repo), "findings-pr"]) == 3
    assert "loses line 1" in capsys.readouterr().out


def test_a_root_below_the_top_of_the_repository_reads_the_same_file(repo, capsys):
    append(repo, line("f-1", "Mine."))
    assert cli.main(["--root", str(repo / "knowledge"), "findings-pr"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("1 finding(s) appended") and "f-old" not in out
