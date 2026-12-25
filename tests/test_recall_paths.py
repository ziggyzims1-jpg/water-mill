"""`watermill recall --path` and `--diff`: asking the context graph by file.

Seam: the command line (`cli.main`), on a small graph built under `tmp_path`, and a real
temporary git repository for `--diff`. A finding is named by a word in its text, so the
expected order is written out, never recomputed the way the code ranks.
`--factory-only` is here too, by file and by words; its one other seam is the agent's MCP
server, which passes a blank cell and must not be narrowed by it.
"""
from __future__ import annotations

import json
import re
import subprocess

import pytest
from test_record import _transcript

from watermill import cli, knowledge, mcp, recorded


def _finding(root, name, paths=(), cell="", on="2026-12-01", text=""):
    """A lesson whose text starts with `name`, recorded against `paths`."""
    return knowledge.record(
        root, cell, "lesson", f"{name} lesson. {text}", observed_at=on,
        root_cause="pending", tags=("t",), refs={"paths": list(paths)} if paths else None)["id"]


def _recall(root, capsys, *argv):
    code = cli.main(["--root", str(root), "recall", *argv])
    got = capsys.readouterr()
    return code, got.out, got.err


def _names(out):
    """The hit lines' first words, in the order they were printed."""
    return re.findall(r"\d{4}-\d{2}-\d{2}  (\S+) lesson", out)


@pytest.fixture
def root(tmp_path):
    (tmp_path / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: demo\n    path: ../demo\n")
    return tmp_path


def test_an_exact_file_ranks_above_a_directory_and_nothing_else_is_returned(root, capsys):
    _finding(root, "Parent", ["pkg"], on="2026-12-09")
    _finding(root, "Exact", ["pkg/mod.py"], on="2026-12-01")
    _finding(root, "Sibling", ["pkg/other.py"])
    _finding(root, "Longer", ["pkg/mod.pyc"])
    _finding(root, "Elsewhere", ["docs/a.md"], text="pkg/mod.py")
    _finding(root, "Pathless", text="pkg/mod.py")
    code, out, err = _recall(root, capsys, "--path", "pkg/mod.py")
    assert (code, err) == (0, "")
    assert _names(out) == ["Exact", "Parent"]
    assert out.rstrip().endswith("Open one:  watermill recall --detail <id>")


def test_a_directory_returns_what_is_beneath_it_between_exact_and_its_own_parent(root, capsys):
    _finding(root, "Above", ["a"], on="2026-12-09")
    _finding(root, "Beneath", ["a/docs/deep/x.md"], on="2026-12-08")
    _finding(root, "Itself", ["a/docs"], on="2026-12-01")
    _finding(root, "Lookalike", ["a/docs-old/x.md", "a/docsx"])
    _, out, _ = _recall(root, capsys, "--path", "a/docs")
    assert _names(out) == ["Itself", "Beneath", "Above"]


@pytest.mark.parametrize("typed", ["pkg/mod.py", "./pkg/mod.py", "pkg//mod.py", "pkg/./mod.py"])
def test_a_path_typed_by_hand_matches_however_either_side_spells_it(root, capsys, typed):
    _finding(root, "Dotted", ["./pkg/mod.py"])
    _finding(root, "Plain", ["pkg/mod.py"])
    _, out, _ = _recall(root, capsys, "--path", typed)
    assert sorted(_names(out)) == ["Dotted", "Plain"]


@pytest.mark.parametrize("typed", [".github/x", ".github/x/", "./.github/x/"])
def test_a_leading_dot_and_a_trailing_slash_survive(root, capsys, typed):
    _finding(root, "Dot", [".github/x/"])
    _finding(root, "Bare", ["github/x"])
    _, out, _ = _recall(root, capsys, "--path", typed)
    assert _names(out) == ["Dot"]


def test_several_paths_are_a_union_and_the_more_matched_comes_first(root, capsys):
    _finding(root, "Both", ["a.py", "b.py"], on="2026-11-01")
    _finding(root, "One", ["b.py"], on="2026-12-01")
    _, out, _ = _recall(root, capsys, "--path", "a.py", "--path", "b.py")
    assert _names(out) == ["Both", "One"]


def test_a_query_narrows_the_files_and_orders_within_the_exact_match(root, capsys):
    _finding(root, "Weak", ["pkg/mod.py"], on="2026-12-09", text="sluice")
    _finding(root, "Strong", ["pkg/mod.py"], on="2026-12-01", text="sluice gate")
    _finding(root, "Silent", ["pkg/mod.py"], text="nothing")
    _finding(root, "Parent", ["pkg"], text="sluice gate")
    _finding(root, "Offfile", ["x.py"], text="sluice gate")
    _, out, _ = _recall(root, capsys, "sluice gate", "--path", "pkg/mod.py")
    assert _names(out) == ["Strong", "Weak", "Parent"]


def test_the_cell_filter_applies_and_keeps_the_factory_findings(root, capsys):
    _finding(root, "Factory", ["m.py"])
    _finding(root, "Mine", ["m.py"], cell="demo")
    _finding(root, "Theirs", ["m.py"], cell="other")
    _, out, _ = _recall(root, capsys, "--path", "m.py", "--cell", "demo")
    assert _names(out) == ["Mine", "Factory"]
    _, out, _ = _recall(root, capsys, "--path", "m.py", "--cell", "demo", "--everywhere")
    assert sorted(_names(out)) == ["Factory", "Mine", "Theirs"]


def test_since_limit_and_the_left_out_line_work_as_today(root, capsys):
    for n in range(7):
        _finding(root, f"N{n}", ["m.py"], on=f"2026-12-0{n + 1}")
    _, out, _ = _recall(root, capsys, "--path", "m.py")
    assert _names(out) == ["N6", "N5", "N4", "N3", "N2"]
    assert "... 2 more match." in out
    _, out, _ = _recall(root, capsys, "--path", "m.py", "--since", "2026-12-06", "--limit", "1")
    assert _names(out) == ["N6"]
    assert "... 1 more match." in out


def test_the_character_budget_still_holds(root, capsys):
    for n in range(20):
        _finding(root, f"N{n}", ["m.py"], text="long " * 60)
    _, out, _ = _recall(root, capsys, "--path", "m.py", "--limit", "20")
    shown = out.split("\n... ")[0]
    assert len(shown) <= 1200 + shown.count("\n")
    assert f"... {20 - len(_names(out))} more match." in out


def test_no_hit_says_how_many_findings_of_the_cell_name_any_path(root, capsys):
    _finding(root, "Mine", ["a.py"], cell="demo")
    _finding(root, "Pathless", cell="demo")
    _finding(root, "Factory", ["b.py"])
    _finding(root, "Theirs", ["c.py"], cell="other")
    code, out, _ = _recall(root, capsys, "--path", "zzz.py", "--cell", "demo")
    assert (code, out) == (
        0, "No finding about these files: 1 finding(s) of cell demo name a path.\n")
    _, out, _ = _recall(root, capsys, "--path", "zzz.py")
    assert out == "No finding about these files: 3 finding(s) of every cell name a path.\n"


def test_a_cell_that_records_no_paths_reads_differently(root, capsys):
    _finding(root, "Pathless", cell="demo")
    _finding(root, "Factory", ["b.py"])
    _, out, _ = _recall(root, capsys, "--path", "zzz.py", "--cell", "demo")
    assert out == "No finding about these files: 0 finding(s) of cell demo name a path.\n"


@pytest.mark.parametrize("narrowed_by", [
    ("zebra",), ("--since", "2027-01-01"), ("--cause", "vague-goal"),
])
def test_when_the_words_or_a_filter_left_none_it_does_not_say_nothing_is_known(
        root, capsys, narrowed_by):
    _finding(root, "About", ["a.py"])
    _finding(root, "Theirs", ["a.py"], cell="other")
    _, out, _ = _recall(root, capsys, *narrowed_by, "--path", "a.py", "--cell", "demo")
    assert out == ("No finding about these files matches the query and its filters "
                   "(1 are about them): 0 finding(s) of cell demo name a path.\n")


def test_json_carries_the_count_that_tells_the_two_empties_apart(root, capsys):
    _finding(root, "About", ["a.py"])
    _, out, _ = _recall(root, capsys, "--path", "zzz.py", "--json")
    got = json.loads(out)
    assert got["hits"] == [] and got["findings_with_paths"] == 1
    _, out, _ = _recall(root, capsys, "lesson", "--json")
    assert "findings_with_paths" not in json.loads(out)


def test_a_superseded_finding_is_not_returned_or_counted(root, capsys):
    old = _finding(root, "Old", ["a.py"])
    new = _finding(root, "New", ["b.py"])
    knowledge.supersede(root, old, new, note="moved")
    _, out, _ = _recall(root, capsys, "--path", "a.py")
    assert out == "No finding about these files: 1 finding(s) of every cell name a path.\n"


@pytest.mark.parametrize("argv", [
    ("--path", ""), ("--path", "  "), ("--path", "."), ("--path", "./"),
    ("--path", "/etc/passwd"), ("--path", "a/../b"),
    ("--path", "a.py", "--path", ""),
    ("--diff", "", "--repo", "."), ("--diff", "a..b"), ("--diff", "a..b", "--repo", ""),
    ("--repo", "."), ("--repo", "", "--path", "a.py"),
])
@pytest.mark.parametrize("extra", [(), ("--json",)])
def test_an_unusable_file_question_is_refused(root, capsys, argv, extra):
    _finding(root, "About", ["a.py"])
    code, out, err = _recall(root, capsys, *argv, *extra)
    assert (code, out) == (3, "")
    assert err.startswith(("watermill: refused: --path: ", "watermill: refused: --diff: ",
                           "watermill: refused: --repo: "))


# -- --factory-only ----------------------------------------------------------


def _both(root):
    """One factory finding and one project finding about the same file name."""
    _finding(root, "Factory", ["Makefile"], text="sluice")
    _finding(root, "Project", ["Makefile"], cell="demo", text="sluice")


@pytest.mark.parametrize("ask", [("--path", "Makefile"), ("sluice",),
                                 ("sluice", "--path", "Makefile")])
@pytest.mark.parametrize("cell", [(), ("--cell", "")], ids=["no-cell", "blank-cell"])
def test_factory_only_leaves_out_every_projects_findings(root, capsys, ask, cell):
    _both(root)
    code, out, err = _recall(root, capsys, *ask, *cell, "--factory-only")
    assert (code, err) == (0, "")
    assert _names(out) == ["Factory"]
    _, out, _ = _recall(root, capsys, *ask, *cell)
    assert sorted(_names(out)) == ["Factory", "Project"]


def test_factory_only_narrows_a_diff_too(root, repo, capsys):
    _finding(root, "Factory", ["keep.py"])
    _finding(root, "Project", ["src/edited.py"], cell="demo")
    _finding(root, "Mine", ["src/new.py"])
    _, out, _ = _recall(root, capsys, "--diff", "main..work", "--repo", str(repo),
                        "--factory-only")
    assert _names(out) == ["Mine"]


def test_everywhere_wins_over_factory_only_as_it_does_over_cell(root, capsys):
    _both(root)
    _, out, _ = _recall(root, capsys, "--path", "Makefile", "--factory-only", "--everywhere")
    assert sorted(_names(out)) == ["Factory", "Project"]
    _, out, _ = _recall(root, capsys, "--path", "zzz", "--factory-only", "--everywhere")
    assert out == "No finding about these files: 2 finding(s) of every cell name a path.\n"


def test_factory_only_with_a_named_project_is_refused(root, capsys):
    _both(root)
    code, out, err = _recall(root, capsys, "sluice", "--cell", "demo", "--factory-only")
    assert (code, out) == (3, "")
    assert err.startswith("watermill: refused: --cell: ") and "--factory-only" in err


def test_a_cell_the_registry_does_not_hold_is_told_about_factory_only(root, capsys):
    code, _, err = _recall(root, capsys, "sluice", "--cell", "water-mill")
    assert code == 3 and "--factory-only" in err


def test_factory_only_no_hit_by_file_names_the_factory_as_what_it_counted(root, capsys):
    _finding(root, "Factory", ["a.py"])
    _finding(root, "Project", ["b.py"], cell="demo")
    _, out, _ = _recall(root, capsys, "--path", "b.py", "--factory-only")
    assert out == ("No finding about these files: 1 finding(s) of the factory itself "
                   "name a path.\n")
    _, out, _ = _recall(root, capsys, "zebra", "--path", "a.py", "--factory-only")
    assert out == ("No finding about these files matches the query and its filters "
                   "(1 are about them): 1 finding(s) of the factory itself name a path.\n")


def test_factory_only_no_hit_by_words_does_not_say_nothing_is_known(root, capsys):
    _finding(root, "Project", cell="demo", text="zebra")
    _, out, _ = _recall(root, capsys, "zebra", "--factory-only")
    assert out == ("Nothing recorded for this scope (the factory itself), though 1 items "
                   "exist elsewhere. Try --everywhere.\n")
    _finding(root, "Factory")
    _, out, _ = _recall(root, capsys, "zebra", "--factory-only")
    assert out == ("No match in 1 recorded items. Those are the factory's own; "
                   "other cells were not searched.\n")


@pytest.mark.parametrize("narrow", [("--since", "2099-01-01"), ("--cause", "too-large")])
def test_factory_only_no_hit_left_by_a_filter_does_not_say_the_factory_has_nothing(
        root, capsys, narrow):
    _both(root)
    _, out, _ = _recall(root, capsys, "sluice", "--factory-only", *narrow)
    assert out == ("Nothing recorded for this scope (the factory itself) passes the filters "
                   "(--since, --cause): it has 1 items without them. Other cells were not "
                   "searched.\n")
    assert recorded._EMPTY.match(out)
    _, out, _ = _recall(root, capsys, "sluice", *narrow)
    assert out == ("Nothing recorded for this scope passes the filters (--since, --cause): "
                   "it has 2 items without them.\n")


def test_factory_only_leaves_out_a_projects_tasks_and_runs(root, capsys):
    """A task or run carries the project it ran on as its cell, so it is that project's."""
    (root / "runs").mkdir()
    (root / "runs" / "tasks.jsonl").write_text(json.dumps({
        "kind": "task", "project": "demo", "task_id": "t-1", "run_id": "r-1",
        "title": "zebra task", "outcome": "completed", "recorded_at": "2026-12-01"}) + "\n")
    (root / "runs" / "index.jsonl").write_text(json.dumps({
        "run_id": "r-1", "project": "demo", "completed": 1, "halt_reason": "zebra",
        "started_at": "2026-12-01"}) + "\n")
    _, out, _ = _recall(root, capsys, "zebra")
    assert "[completed]" in out and "[run]" in out
    _, out, _ = _recall(root, capsys, "zebra", "--factory-only")
    assert out.startswith("Nothing recorded for this scope (the factory itself)")


def test_the_mcp_tool_with_a_blank_cell_still_answers_from_every_cell(root):
    _both(root)
    text, is_error = mcp.Server(root=root, cell="").call("recall", {"query": "sluice"})
    assert not is_error
    assert "Factory lesson" in text and "Project lesson" in text


# -- an empty answer with no --factory-only ----------------------------------

_FILTERS = [("--since", "2099-01-01"), ("--cause", "too-large"),
            ("--since", "2099-01-01", "--cause", "too-large")]


def _counted_no_hit(tmp_path, out):
    """What the reader of an agent's transcript counts for one recall that printed `out`."""
    use = recorded.recall_use(_transcript(tmp_path, ("watermill recall sluice", out)))
    return use["recall_calls"], use["recall_no_hit"], use["recall_unread"]


@pytest.mark.parametrize("scope, held", [
    ((), 2), (("--cell", "demo"), 2), (("--everywhere",), 2),
    (("--cell", "demo", "--everywhere"), 2), (("--cell", "other"), 1),
])
@pytest.mark.parametrize("narrow", _FILTERS, ids=["since", "cause", "both"])
def test_a_filter_that_leaves_nothing_does_not_say_the_scope_has_nothing(
        root, capsys, scope, held, narrow):
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: demo\n    path: ../demo\n"
        "  - name: other\n    path: ../other\n")
    _both(root)  # one finding of the factory's own, one of demo's
    code, out, err = _recall(root, capsys, "sluice", *scope, *narrow)
    assert (code, err) == (0, "")
    assert out == ("Nothing recorded for this scope passes the filters (--since, --cause): "
                   f"it has {held} items without them.\n")
    assert _counted_no_hit(root, out) == (1, 1, 0)


@pytest.mark.parametrize("narrow", [(), *_FILTERS], ids=["none", "since", "cause", "both"])
def test_an_empty_scope_suggests_everywhere_as_the_command_line_spells_it(root, capsys, narrow):
    _finding(root, "Elsewhere", cell="other", text="sluice")
    _, out, _ = _recall(root, capsys, "sluice", "--cell", "demo", *narrow)
    assert out == ("Nothing recorded for this scope, though 1 items exist elsewhere. "
                   "Try --everywhere.\n")
    assert _counted_no_hit(root, out) == (1, 1, 0)


@pytest.mark.parametrize("scope", [(), ("--cell", "demo"), ("--everywhere",)])
def test_a_filter_that_leaves_items_but_no_word_match_counts_what_it_left(root, capsys, scope):
    _finding(root, "Old", on="2026-11-01")
    _finding(root, "New", on="2026-12-09")
    _, out, _ = _recall(root, capsys, "zebra", *scope, "--since", "2026-12-01")
    assert out == "No match in 1 recorded items. Nothing is known about this.\n"


def _old_zebra_new_without(root):
    """An older finding that holds the word, filed `pending`, and a newer one that does
    not, filed `too-large`."""
    _finding(root, "Old", on="2026-11-01", text="zebra")
    knowledge.record(root, "", "lesson", "New lesson.", observed_at="2026-12-09",
                     root_cause="too-large", tags=("t",))


@pytest.mark.parametrize("scope", [(), ("--cell", "demo"), ("--everywhere",)])
@pytest.mark.parametrize("narrow", [("--since", "2026-12-01"), ("--cause", "too-large"),
                                    ("--since", "2026-12-01", "--cause", "too-large")],
                         ids=["since", "cause", "both"])
def test_a_filter_that_leaves_out_a_match_counts_what_it_left_out(root, capsys, scope, narrow):
    _old_zebra_new_without(root)
    _finding(root, "Older", on="2026-10-01")  # left out too, and holds no asked word
    code, out, err = _recall(root, capsys, "zebra", *scope, *narrow)
    assert (code, err) == (0, "")
    assert out == ("No match in 1 recorded items. The filters (--since, --cause) left out "
                   "2 more.\n")
    assert _counted_no_hit(root, out) == (1, 1, 0)


@pytest.mark.parametrize("narrow", [("--since", "2026-10-01"), ("--since", "2026-11-01")])
def test_a_filter_that_leaves_out_nothing_keeps_the_old_line(root, capsys, narrow):
    _old_zebra_new_without(root)
    _, out, _ = _recall(root, capsys, "quagga", *narrow)
    assert out == "No match in 2 recorded items. Nothing is known about this.\n"


def test_an_earlier_attempt_at_a_task_left_out_by_a_filter_is_not_hidden_by_a_later_one(
        root, capsys):
    """Two attempts at one task are two items under one id."""
    (root / "runs").mkdir()
    (root / "runs" / "tasks.jsonl").write_text("".join(json.dumps({
        "kind": "task", "project": "demo", "task_id": "t-1", "run_id": run, "title": "A task",
        "reason": reason, "outcome": outcome, "recorded_at": on}) + "\n"
        for run, reason, outcome, on in [("r-1", "zebra", "failed", "2026-11-01"),
                                         ("r-2", "", "completed", "2026-12-09")]))
    _, out, _ = _recall(root, capsys, "zebra", "--since", "2026-12-01")
    assert out == ("No match in 1 recorded items. The filters (--since, --cause) left out "
                   "1 more.\n")


def test_a_match_outside_the_cell_is_not_one_the_filters_left_out(root, capsys):
    _finding(root, "Elsewhere", cell="other", on="2026-11-01", text="zebra")
    _finding(root, "Own", cell="demo", on="2026-12-09")
    _, out, _ = _recall(root, capsys, "zebra", "--cell", "demo", "--since", "2026-12-01")
    assert out == "No match in 1 recorded items. Nothing is known about this.\n"


def test_factory_only_keeps_its_line_when_a_filter_leaves_out_a_match(root, capsys):
    _old_zebra_new_without(root)
    _, out, _ = _recall(root, capsys, "zebra", "--factory-only", "--since", "2026-12-01")
    assert out == ("No match in 1 recorded items. Those are the factory's own; "
                   "other cells were not searched.\n")


def test_the_mcp_tools_answers_do_not_change_where_a_filtered_one_does(root, capsys):
    _old_zebra_new_without(root)
    _, out, _ = _recall(root, capsys, "zebra", "--cell", "demo", "--since", "2026-12-01")
    assert out.startswith("No match in 1 recorded items. The filters")
    server = mcp.Server(root=root, cell="demo")
    text, failed = server.call("recall", {"query": "zebra"})
    assert not failed
    assert _names(text) == ["Old"]
    assert server.call("recall", {"query": "quagga"}) == (
        "No match in 2 recorded items. Nothing is known about this.", False)


def test_the_mcp_tools_empty_answers_keep_its_own_spelling(root):
    ask = {"query": "zebra"}
    server = mcp.Server(root=root, cell="demo")
    assert server.call("recall", ask) == (
        "Nothing has been recorded yet. This is a new factory, not a quiet one.", False)
    _finding(root, "Elsewhere", cell="other")
    assert server.call("recall", ask) == (
        "Nothing recorded for this scope, though 1 items exist elsewhere. "
        "Try scope 'everywhere'.", False)
    _finding(root, "Own", cell="demo")
    assert server.call("recall", ask) == (
        "No match in 1 recorded items. Nothing is known about this.", False)


def test_the_mcp_tool_says_when_only_dropped_inherited_findings_are_left(root, capsys):
    knowledge.record(root, "", "lesson", "Shipped lesson.", observed_at="2026-12-01",
                     root_cause="pending", tags=("inherited",))
    assert cli.main(["--root", str(root), "drop", "--all-inherited"]) == 0
    assert mcp.Server(root=root, cell="demo").call("recall", {"query": "zebra"}) == (
        "Nothing of your own has been recorded yet, and the 1 inherited finding(s) that came "
        "with the starter were dropped.", False)


# -- --diff ------------------------------------------------------------------


def _git(repo, *args):
    done = subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
         "-c", "commit.gpgsign=false", *args], capture_output=True, text=True, check=True)
    return done.stdout.strip()


def _write(repo, rel, text="x\n"):
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


@pytest.fixture
def repo(tmp_path):
    """`main` has moved on since `work` left it. `work` edits, deletes and renames."""
    repo = tmp_path / "work"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    for rel in ("src/edited.py", "src/gone.py", "src/old name é.py", "keep.py"):
        _write(repo, rel, f"{rel}\n" * 5)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "base")
    _git(repo, "checkout", "-qb", "work")
    _write(repo, "src/edited.py", "changed\n")
    _git(repo, "rm", "-q", "src/gone.py")
    _git(repo, "mv", "src/old name é.py", "src/new.py")
    _git(repo, "commit", "-qam", "work")
    _git(repo, "checkout", "-q", "main")
    _write(repo, "later.py")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "main moved on")
    _git(repo, "checkout", "-q", "work")
    return repo


def _diff_graph(root):
    for name, path in [("Edited", "src/edited.py"), ("Gone", "src/gone.py"),
                       ("Before", "src/old name é.py"), ("After", "src/new.py"),
                       ("Kept", "keep.py"), ("Later", "later.py")]:
        _finding(root, name, [path])


@pytest.mark.parametrize("spec", ["main..work", "main...work", "main..HEAD"])
def test_diff_asks_about_what_the_branch_changed_since_it_left(root, repo, capsys, spec):
    _diff_graph(root)
    code, out, err = _recall(root, capsys, "--diff", spec, "--repo", str(repo), "--limit", "20")
    assert (code, err) == (0, "")
    assert sorted(_names(out)) == ["After", "Before", "Edited", "Gone"]


def test_diff_from_a_subfolder_still_gives_paths_from_the_repository_root(root, repo, capsys):
    _diff_graph(root)
    _git(repo, "config", "diff.relative", "true")
    _, out, _ = _recall(root, capsys, "--diff", "main..work", "--repo", str(repo / "src"),
                        "--limit", "20")
    assert "Edited" in _names(out)


def test_diff_and_path_together_are_a_union(root, repo, capsys):
    _diff_graph(root)
    _, out, _ = _recall(root, capsys, "--diff", "main..work", "--repo", str(repo),
                        "--path", "keep.py", "--limit", "20")
    assert sorted(_names(out)) == ["After", "Before", "Edited", "Gone", "Kept"]


def test_a_range_that_changes_no_file_is_a_file_question_with_no_hit(root, repo, capsys):
    _diff_graph(root)
    _, out, _ = _recall(root, capsys, "lesson", "--diff", "work..work", "--repo", str(repo))
    assert out == "No finding about these files: 6 finding(s) of every cell name a path.\n"


@pytest.mark.parametrize("spec", [
    "nosuch..work", "main..nosuch", "main", "..work", "main..", "a..b..c",
    "--output=planted..work", "main..--output=planted",
])
def test_a_bad_range_is_refused_and_git_is_given_no_option(root, repo, capsys, spec):
    _diff_graph(root)
    code, out, err = _recall(root, capsys, f"--diff={spec}", "--repo", str(repo))
    assert (code, out) == (3, "")
    assert err.startswith("watermill: refused: --diff: ")
    assert _git(repo, "status", "--porcelain") == ""


@pytest.mark.parametrize("where", ["plain", "missing"])
def test_a_folder_that_is_no_repository_is_refused(root, tmp_path, capsys, where):
    (tmp_path / "plain").mkdir()
    code, out, err = _recall(root, capsys, "--diff", "main..work",
                             "--repo", str(tmp_path / where))
    assert (code, out) == (3, "")
    assert err.startswith("watermill: refused: --repo: ")


def test_the_repo_argument_wins_over_git_dir_in_the_environment(root, repo, tmp_path,
                                                                monkeypatch, capsys):
    _diff_graph(root)
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "nowhere"))
    code, out, _ = _recall(root, capsys, "--diff", "main..work", "--repo", str(repo))
    assert code == 0 and _names(out)


# -- no words and no files ---------------------------------------------------

NOTHING_ASKED = ("watermill recall: error: there is nothing to search for. Give words, or name "
                 "files with --path (or --diff with --repo).\n")


@pytest.mark.parametrize("argv", [
    (), ("--cell", "demo"), ("--factory-only",), ("--cell", "", "--factory-only"),
    ("--everywhere",), ("",), ("   ",), ("", "--cell", "demo"), ("  ", "--factory-only"),
    ("--json",), ("", "--json"), ("--since", "2026-01-01"), ("--cause", "pending"),
    ("--include-proposed",), ("--limit", "3"), ("--detail", ""),
])
def test_no_words_and_no_files_is_refused_rather_than_answered(root, capsys, argv):
    _finding(root, "About", ["a.py"])
    assert _recall(root, capsys, *argv) == (3, "", NOTHING_ASKED)


def test_a_range_that_changes_no_file_needs_no_words(root, repo, capsys):
    _diff_graph(root)
    assert _recall(root, capsys, "--diff", "work..work", "--repo", str(repo)) == (
        0, "No finding about these files: 6 finding(s) of every cell name a path.\n", "")


@pytest.mark.parametrize("words", [(), ("",)])
def test_a_file_question_needs_no_words(root, capsys, words):
    _finding(root, "About", ["a.py"])
    code, out, err = _recall(root, capsys, *words, "--path", "a.py")
    assert (code, err, _names(out)) == (0, "", ["About"])


def test_words_that_hold_nothing_searchable_are_still_words_that_were_given(root, capsys):
    _finding(root, "About", ["a.py"])
    assert _recall(root, capsys, "???") == (
        0, "No match in 1 recorded items. Nothing is known about this.\n", "")


@pytest.mark.parametrize("argv, start", [
    (("--cell", "demo", "--factory-only"), "watermill: refused: --cell: 'demo' names a project"),
    (("--cell", "nope"), "watermill: refused: --cell: unknown project"),
    (("--path", ""), "watermill: refused: --path: "),
    (("--repo", "."), "watermill: refused: --repo: "),
])
def test_an_earlier_refusal_keeps_its_own_words_when_none_were_given(root, capsys, argv, start):
    code, out, err = _recall(root, capsys, *argv)
    assert (code, out) == (3, "") and err.startswith(start), err
