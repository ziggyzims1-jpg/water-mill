"""The findings the starter ships (water-mill-r3j.10): selection, strip, label, refusals.

Seams, one line each:
- `starter.build` through `watermill starter build` (CLI, exit code and stderr) on a small
  source repository: every refusal, each with the id named and nothing written.
- the built starter's own `knowledge/findings.jsonl`, read as a file: what a newcomer gets.
- `leakcheck.finding_line_leaks` on that file's lines: the leak rules as shipped.
- `inherited.owner_list` against the tracked handoff that lists what ships.

These need `starter/` and a git checkout, which a built starter does not have, so they live
in tests/instance/. The shipped behaviour of `recall`, `review` and `drop` is in
tests/test_inherited.py and runs in a starter too. Counts are never hard-coded: the tracked
list is the source of truth.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

import pytest

from watermill import inherited, knowledge, leakcheck, recall, review, starter
from watermill.cli import main

REPO_ROOT = Path(__file__).resolve().parents[2]
GRAPH = REPO_ROOT / knowledge.KNOWLEDGE_FILENAME
HANDOFF = REPO_ROOT / "HANDOFF-mill" / "r3j-10-inherited-findings.md"
LISTED = [i for _, i, _, _ in leakcheck.inherited_list(REPO_ROOT)]


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    dest = tmp_path_factory.mktemp("inh") / "out"
    before = hashlib.sha256(GRAPH.read_bytes()).hexdigest()
    starter.build(REPO_ROOT, dest)
    assert hashlib.sha256(GRAPH.read_bytes()).hexdigest() == before  # never edited
    return dest


def shipped_lines(built: Path) -> list[dict]:
    text = (built / "knowledge/findings.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


# -- the real build -------------------------------------------------------------------------

def test_the_list_is_not_empty_and_each_line_has_a_topic_and_a_reason():
    assert LISTED
    assert all(topic in leakcheck.TOPICS and why
               for _, _, topic, why in leakcheck.inherited_list(REPO_ROOT))


def test_every_shipped_finding_is_on_the_tracked_list_and_the_counts_agree(built):
    lines = shipped_lines(built)
    assert [row["id"] for row in lines] == sorted(LISTED)
    assert len(lines) == len(LISTED)


def test_every_shipped_line_is_a_finding_line_of_the_factory_wide_cell_and_labelled(built):
    for row in shipped_lines(built):
        assert row["kind_of_line"] == knowledge.FINDING, row["id"]
        assert row["cell"] == "", row["id"]
        assert knowledge.INHERITED in row["tags"], row["id"]
        assert row["observed_at"], row["id"]


def test_none_shipped_is_superseded_or_anything_but_an_active_finding_in_the_source(built):
    source = {r.id: r for r in knowledge.read(REPO_ROOT, include_superseded=True)}
    for row in shipped_lines(built):
        assert source[row["id"]].status == knowledge.ACTIVE, row["id"]
        assert source[row["id"]].superseded_by == "", row["id"]


def test_every_shipped_line_passes_the_leak_rules_as_the_file_holds_it(built):
    src = leakcheck.source(REPO_ROOT)
    for row in shipped_lines(built):
        assert leakcheck.finding_line_leaks(row, src) == [], row["id"]


def test_the_strip_leaves_nothing_that_points_back_and_keeps_the_text_and_the_date(built):
    source = {r.id: r for r in knowledge.read(REPO_ROOT, include_superseded=True)}
    for row in shipped_lines(built):
        was = source[row["id"]]
        assert row["refs"] == {} and row["source_run"] == "" and row["source_task"] == ""
        assert row["author"] == knowledge.HUMAN
        assert row["root_cause"] == "" and row["destination"] == ""
        assert (row["text"], row["detail"], row["observed_at"], row["kind"]) == (
            was.text, was.detail, was.observed_at, was.kind), row["id"]
        assert row["tags"][-1] == knowledge.INHERITED
        assert row["tags"][:-1] == [t for t in was.tags if t != knowledge.INHERITED]


def test_the_shipped_graph_reads_back_as_active_judged_findings(built):
    records = knowledge.read(built, include_superseded=True)
    assert [r.id for r in records] == sorted(LISTED)
    assert {r.status for r in records} == {knowledge.ACTIVE}
    assert all(r.inherited for r in records)
    graph = recall.build(built)
    assert {n.provenance for n in graph.nodes} == {recall.JUDGED}


def test_two_builds_write_the_same_bytes_whatever_order_the_list_is_in(tmp_path):
    root = make_source(tmp_path, [finding("f-20261001-aaaaaa"), finding("f-20261002-bbbbbb")],
                       ["f-20261001-aaaaaa", "f-20261002-bbbbbb"])
    assert build(root, tmp_path / "one") == 0
    (root / leakcheck.INHERITED_LIST).write_text(
        "\n".join(reversed(listing(["f-20261001-aaaaaa", "f-20261002-bbbbbb"]))) + "\n")
    assert build(root, tmp_path / "two") == 0
    one = (tmp_path / "one/knowledge/findings.jsonl").read_bytes()
    assert one == (tmp_path / "two/knowledge/findings.jsonl").read_bytes()
    assert [json.loads(x)["id"] for x in one.decode().splitlines()] == [
        "f-20261001-aaaaaa", "f-20261002-bbbbbb"]  # by finding id, oldest first


def test_the_real_graph_file_still_reads_in_the_existing_line_format():
    """`knowledge.read` on this repository's own file: one record per finding line, none of
    them inherited, annotations and supersessions folded as before."""
    rows = [json.loads(x) for x in GRAPH.read_text(encoding="utf-8").splitlines() if x.strip()]
    findings = [r for r in rows if r.get("kind_of_line") == knowledge.FINDING]
    records = knowledge.read(REPO_ROOT, include_superseded=True)
    assert len(records) == len(findings) and findings
    assert not [r for r in records if r.inherited]
    assert {r.status for r in records} <= {knowledge.ACTIVE, knowledge.SUPERSEDED,
                                            knowledge.PROPOSED, knowledge.REJECTED}


def test_the_owner_reads_exactly_what_the_tracked_list_ships():
    source = {r.id: r.text for r in knowledge.read(REPO_ROOT, include_superseded=True)}
    rows = []
    for line in HANDOFF.read_text(encoding="utf-8").splitlines():
        stop = line.rfind(" [f-")
        if line[:1].isdigit() and stop > 0 and line.endswith("]"):
            number, _, text = line[:stop].partition(". ")
            fid = line[stop + 2:-1].split(",")[0]
            rows.append((fid, text))
    assert sorted(i for i, _ in rows) == sorted(LISTED)
    assert all(text == source[fid] for fid, text in rows)
    assert inherited.owner_list(REPO_ROOT).strip() == HANDOFF.read_text(encoding="utf-8").strip()


# -- the built starter, run -----------------------------------------------------------------

def run(built: Path, *args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k != "WATERMILL_ROOT"}
    env["PATH"] = f"{Path(sys.executable).parent}{os.pathsep}{env.get('PATH', '')}"
    return subprocess.run([str(built / "bin/watermill"), *args], cwd=built, env=env,
                          capture_output=True, text=True, timeout=60)


def test_recall_in_a_built_starter_shows_the_label(built):
    done = run(built, "recall", "merge conflict")
    assert done.returncode == 0, done.stderr
    assert "from the author's factory, observed 20" in done.stdout


def test_review_check_in_a_built_starter_exits_0_on_day_one_and_a_year_on(built, monkeypatch,
                                                                        capsys):
    assert run(built, "review", "--check").returncode == 0
    assert run(built, "review", "--lag").returncode == 0  # the graph ships as a file
    listing = run(built, "review")
    assert f"## Inherited -- {len(LISTED)} finding(s)" in listing.stdout
    for delta in (timedelta(days=0), timedelta(days=366)):
        monkeypatch.setattr(knowledge, "today", lambda delta=delta: knowledge.date.today() + delta)
        state = review.sweep(built)
        assert review.check_line(state)[1] == 0
        assert state.findings == 0 and not state.stale and not state.unstructured
    assert capsys.readouterr().out == ""


# -- the refusals, on a small source repository ---------------------------------------------

def finding(fid: str, **over) -> dict:
    row = {"kind_of_line": "finding", "id": fid, "cell": "", "kind": "lesson",
           "text": "Fetch the branch before pushing.", "detail": "", "observed_at": "2026-10-01",
           "recorded_at": "2026-10-01T10:00:00+00:00", "author": "human", "root_cause": "none",
           "destination": "", "tags": ["git"], "refs": {}, "source_run": "", "source_task": ""}
    return {**row, **over}


def listing(ids: list[str]) -> list[str]:
    return [f"{i}  Git and landing: it helps" for i in ids]


def git(cwd: Path, *args: str) -> None:
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    subprocess.run(["git", "-C", str(cwd), *args], env=env, check=True, capture_output=True)


def make_source(tmp: Path, rows: list[dict], ids: list[str], list_text: str | None = None) -> Path:
    root = tmp / "src"
    files = {
        starter.MANIFEST: "a.md\n",
        "a.md": "a\n",
        "LICENSE": "Copyright 2026 Zed Quux\n",
        "projects.yaml": "version: 1\nprojects:\n  - name: acme-widgets\n    path: ../acme-widgets\n",
        knowledge.KNOWLEDGE_FILENAME: "".join(json.dumps(r) + "\n" for r in rows),
    }
    if list_text is not None or ids is not None:
        files[leakcheck.INHERITED_LIST] = (
            list_text if list_text is not None else "\n".join(listing(ids)) + "\n")
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")
    return root


def build(root: Path, dest: Path) -> int:
    return main(["--root", str(root), "starter", "build", str(dest)])


def refused(tmp_path, capsys, rows, ids=None, list_text=None, expect=()):
    root = make_source(tmp_path, rows, ids if ids is not None else [r["id"] for r in rows],
                       list_text)
    assert build(root, tmp_path / "out") == 3
    err = capsys.readouterr().err
    for word in expect:
        assert word in err, err
    assert not (tmp_path / "out").exists()  # nothing written
    return err


def test_a_clean_listed_finding_builds_with_the_strip_applied(tmp_path):
    row = finding("f-20261001-aaaaaa", refs={"tasks": ["acme-widgets-1"]}, source_run="r1",
                  source_task="t1", author="agent", root_cause="weak-scope", destination="gate")
    knowledge_root = make_source(tmp_path, [row, {"kind_of_line": "promote",
                                                  "id": "f-20261001-aaaaaa"}],
                                 ["f-20261001-aaaaaa"])
    assert build(knowledge_root, tmp_path / "out") == 0
    [out] = [json.loads(x) for x in (tmp_path / "out/knowledge/findings.jsonl").read_text()
             .splitlines()]
    assert out["refs"] == {} and out["source_run"] == "" and out["author"] == "human"
    assert out["root_cause"] == "" and out["destination"] == ""
    assert out["tags"] == ["git", "inherited"]


def test_a_listed_id_whose_text_names_a_registered_project_is_refused(tmp_path, capsys):
    row = finding("f-20261001-aaaaaa", text="The acme-widgets gate failed on a flaky test.")
    refused(tmp_path, capsys, [row], expect=("f-20261001-aaaaaa", "acme-widgets"))


def test_a_listed_id_whose_detail_or_tag_holds_a_leak_is_refused(tmp_path, capsys):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa", detail="mail zed" + "@" + "corp.org")],
            expect=("f-20261001-aaaaaa", "email"))


def test_a_name_in_a_ref_that_the_strip_removes_does_not_refuse(tmp_path):
    root = make_source(tmp_path, [finding("f-20261001-aaaaaa",
                                          refs={"cells": ["acme-widgets"]})],
                       ["f-20261001-aaaaaa"])
    assert build(root, tmp_path / "out") == 0


def test_a_bead_or_finding_id_of_this_factory_in_the_text_is_refused(tmp_path, capsys):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa", text="See water-mill-abc for it.")],
            expect=("f-20261001-aaaaaa", "bead or finding id"))
    refused(tmp_path / "x", capsys, [finding("f-20261001-aaaaaa",
                                             text="Same as f-20261002-bbbbbb.")],
            expect=("f-20261001-aaaaaa", "bead or finding id"))


def test_the_owners_name_in_a_finding_is_refused(tmp_path, capsys):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa", text="Zed Quux prefers squash.")],
            expect=("f-20261001-aaaaaa", "owner"))


def test_an_unknown_id_is_refused(tmp_path, capsys):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa")],
            ids=["f-20261001-aaaaaa", "f-20261001-cccccc"], expect=("f-20261001-cccccc",))


def test_an_id_that_is_not_factory_wide_is_refused(tmp_path, capsys):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa", cell="acme-widgets")],
            expect=("f-20261001-aaaaaa", "not factory-wide"))


def test_a_superseded_id_is_refused(tmp_path, capsys):
    rows = [finding("f-20261001-aaaaaa"), finding("f-20261002-bbbbbb"),
            {"kind_of_line": "supersede", "id": "f-20261001-aaaaaa", "by": "f-20261002-bbbbbb"}]
    # "superseded by <the new id>": the supersede branch's own message, which the
    # not-active branch after it would also refuse with, only without the new id.
    refused(tmp_path, capsys, rows, ids=["f-20261001-aaaaaa"],
            expect=("f-20261001-aaaaaa is superseded by f-20261002-bbbbbb",))


def test_a_line_over_the_atomic_append_bound_as_shipped_is_refused(tmp_path, capsys):
    long = "Fetch the branch before pushing. " * (knowledge.MAX_LINE_BYTES // 30)
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa", detail=long)],
            expect=("f-20261001-aaaaaa", str(knowledge.MAX_LINE_BYTES)))


def test_an_agent_proposal_nobody_promoted_is_refused(tmp_path, capsys):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa", author="agent")],
            expect=("f-20261001-aaaaaa", "proposed"))


def test_an_id_that_is_already_labelled_inherited_is_refused(tmp_path, capsys):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa", tags=["git", "inherited"])],
            expect=("f-20261001-aaaaaa", "already tagged"))


def test_a_duplicate_list_line_is_refused(tmp_path, capsys):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa")],
            list_text="\n".join(listing(["f-20261001-aaaaaa"] * 2)) + "\n",
            expect=("listed twice",))


@pytest.mark.parametrize("line, why", [
    ("f-20261001-aaaaaa", "no reason"),
    ("f-20261001-aaaaaa  Git and landing it helps", "<Topic>"),
    ("f-20261001-aaaaaa  Cooking: it helps", "<Topic>"),
    ("not-an-id  Git and landing: it helps", "not a finding id"),
])
def test_a_malformed_list_line_is_refused(tmp_path, capsys, line, why):
    refused(tmp_path, capsys, [finding("f-20261001-aaaaaa")], list_text=line + "\n",
            expect=(why,))


def test_a_missing_list_is_refused_and_an_empty_one_ships_an_empty_graph(tmp_path, capsys):
    root = make_source(tmp_path / "a", [finding("f-20261001-aaaaaa")], None, list_text=None)
    assert build(root, tmp_path / "a/out") == 3
    assert "no starter/inherited-findings.txt" in capsys.readouterr().err
    empty = make_source(tmp_path / "b", [finding("f-20261001-aaaaaa")], [])
    assert build(empty, tmp_path / "b/out") == 0
    assert (tmp_path / "b/out/knowledge/findings.jsonl").read_bytes() == b""


def test_a_manifest_or_overlay_line_cannot_supply_the_graph(tmp_path, capsys):
    root = make_source(tmp_path, [finding("f-20261001-aaaaaa")], ["f-20261001-aaaaaa"])
    (root / "starter/files/knowledge").mkdir(parents=True)
    (root / "starter/files/knowledge/findings.jsonl").write_text("")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "overlay")
    assert build(root, tmp_path / "out") == 3
    assert "written by the build" in capsys.readouterr().err
