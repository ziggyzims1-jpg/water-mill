"""`run` takes recall from the contract unless a flag says otherwise.

The precedence is the whole feature: a project that has proven the seam keeps
the tool on without anyone remembering a flag, and a person can still switch
it either way for one run.
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from watermill import cli, knowledge
from watermill.contract import Contract

MINIMAL = {
    "version": 1,
    "name": "demo",
    "commands": {"gate": "make verify"},
    "git": {"base_branch": "main"},
}


def _contract(recall: bool | None):
    raw = dict(MINIMAL)
    if recall is not None:
        raw["knowledge"] = {"recall": recall}
    return Contract.parse(raw)


def test_no_flag_takes_the_contract_value():
    assert cli._resolve_recall(None, _contract(True)) is True
    assert cli._resolve_recall(None, _contract(False)) is False
    assert cli._resolve_recall(None, _contract(None)) is False


def test_recall_flag_wins_over_a_contract_that_says_off():
    assert cli._resolve_recall(True, _contract(False)) is True


def test_no_recall_flag_wins_over_a_contract_that_says_on():
    assert cli._resolve_recall(False, _contract(True)) is False


def test_the_parser_leaves_recall_unset_when_no_flag_is_given():
    parser = cli.build_parser()
    assert parser.parse_args(["run", "demo", "--max-spend", "1"]).recall is None
    assert parser.parse_args(["run", "demo", "--max-spend", "1", "--recall"]).recall is True
    assert parser.parse_args(["run", "demo", "--max-spend", "1", "--no-recall"]).recall is False


def test_annotate_finding_cli_batch_is_all_or_nothing(tmp_path, capsys):
    import json

    from watermill import knowledge

    knowledge.record(tmp_path, cell="", kind="lesson", text="one",
                     root_cause="none", tags=("t",))
    fid = knowledge.read(tmp_path)[0].id
    path = tmp_path / knowledge.KNOWLEDGE_FILENAME
    size = path.stat().st_size

    batch = tmp_path / "batch.jsonl"
    batch.write_text(json.dumps({"id": fid, "cause": "gate-hole"}) + "\n"
                     + json.dumps({"id": "f-nope", "tags": ["x"]}) + "\n")
    assert cli.main(["--root", str(tmp_path), "annotate-finding", "--batch", str(batch)]) == 3
    assert path.stat().st_size == size, "a bad row refuses the whole batch"

    batch.write_text(json.dumps({"id": fid, "cause": "gate-hole", "tags": ["x"]}) + "\n")
    assert cli.main(["--root", str(tmp_path), "annotate-finding", "--batch", str(batch),
                     "--json"]) == 0
    assert json.loads(capsys.readouterr().out.splitlines()[-1])[0]["id"] == fid
    assert knowledge.get(tmp_path, fid).root_cause == "gate-hole"

    assert cli.main(["--root", str(tmp_path), "annotate-finding", fid,
                     "--destination", "gate"]) == 0
    assert knowledge.get(tmp_path, fid).destination == "gate"
    assert cli.main(["--root", str(tmp_path), "annotate-finding", fid]) == 2


def test_annotate_finding_batch_checks_the_line_cap_before_writing(tmp_path):
    """An oversized row late in a batch must not leave the earlier rows written."""
    import json

    from watermill import knowledge

    knowledge.record(tmp_path, cell="", kind="lesson", text="one",
                     root_cause="pending", tags=("t",))
    fid = knowledge.read(tmp_path)[0].id
    path = tmp_path / knowledge.KNOWLEDGE_FILENAME
    size = path.stat().st_size
    batch = tmp_path / "batch.jsonl"
    batch.write_text(json.dumps({"id": fid, "cause": "weak-scope"}) + "\n"
                     + json.dumps({"id": fid, "tags": [f"{i}" + "x" * 50 for i in range(100)]})
                     + "\n")
    assert cli.main(["--root", str(tmp_path), "annotate-finding", "--batch", str(batch)]) == 2
    assert path.stat().st_size == size
    assert cli.main(["--root", str(tmp_path), "annotate-finding", fid,
                     "--cause", "pending"]) == 0


def test_recall_from_a_cell_checkout_reads_the_factory_graph_and_writes_nothing(tmp_path):
    """A cloud crew session runs `$WM/bin/watermill recall` with a cell as cwd.

    The graph is the one in the checkout the script lives in, not the one in
    the cwd, and the CLI read leaves no usage line behind (only the MCP tool
    writes `runs/recall.jsonl`) and no file in the cell. That is the whole
    reason recall-only is safe to attach read-only (docs/AI.md section 8).
    Built on a temporary water-mill beside a temporary cell, so the real
    checkout's `runs/` and graph are never involved.
    """
    repo = Path(cli.__file__).resolve().parent.parent
    wm = tmp_path / "water-mill"
    shutil.copytree(repo / "watermill", wm / "watermill",
                    ignore=shutil.ignore_patterns("__pycache__"))
    (wm / "bin").mkdir()
    (wm / "projects.yaml").write_text("version: 1\nprojects:\n  - name: cell\n    path: ../cell\n")
    shutil.copy(repo / "bin" / "watermill", wm / "bin" / "watermill")
    seeded = knowledge.record(wm, "cell", "lesson",
                              "A sluice gate opens from the cell side only.",
                              root_cause="pending", tags=("recall",))
    graph = (wm / knowledge.KNOWLEDGE_FILENAME).read_bytes()
    cell = tmp_path / "cell"
    cell.mkdir()

    done = subprocess.run(
        [sys.executable, str(wm / "bin" / "watermill"), "recall", "sluice gate",
         "--cell", "cell"],
        cwd=cell, capture_output=True, text=True, timeout=60,
    )

    assert done.returncode == 0, done.stderr
    assert seeded["id"] in done.stdout
    assert list(cell.iterdir()) == []
    assert not (wm / "runs").exists()
    assert (wm / knowledge.KNOWLEDGE_FILENAME).read_bytes() == graph


# -- recall --cell: a name the registry does not hold is refused (water-mill-6be) --------------


@pytest.fixture
def factory(tmp_path):
    """Two registered cells (one disabled, neither checked out) and one finding each."""
    (tmp_path / "projects.yaml").write_text(
        "version: 1\nprojects:\n"
        "  - name: demo\n    path: ../no-checkout\n"
        "  - name: parked\n    path: ../parked\n    enabled: false\n")
    ids = {
        cell: knowledge.record(tmp_path, cell, "lesson", f"Sluice gate lesson of {cell or 'all'}.",
                               root_cause="pending", tags=("t",))["id"]
        for cell in ("", "demo", "parked")
    }
    return tmp_path, ids


def _recall(root, capsys, *argv):
    code = cli.main(["--root", str(root), "recall", *argv])
    got = capsys.readouterr()
    return code, got.out, got.err


@pytest.mark.parametrize("name", ["nosuch", "Demo", "demo ", "  "])
@pytest.mark.parametrize("extra", [(), ("--json",)])
def test_recall_refuses_a_cell_the_registry_does_not_hold(factory, capsys, name, extra):
    root, ids = factory
    code, out, err = _recall(root, capsys, "sluice gate", "--cell", name, *extra)
    assert code == 3
    assert out == ""
    assert f"unknown project {name!r}. Registered: demo, parked" in err
    assert "leave --cell out, pass --cell '', or use --everywhere" in err
    assert not any(i in err for i in ids.values())


@pytest.mark.parametrize("name", ["demo", "parked"])
def test_recall_in_a_registered_cell_keeps_the_factory_findings(factory, capsys, name):
    root, ids = factory
    code, out, _ = _recall(root, capsys, "sluice gate", "--cell", name)
    assert code == 0
    assert {c for c, i in ids.items() if i in out} == {"", name}


@pytest.mark.parametrize("argv", [("--cell", ""), (), ("--cell", "nosuch", "--everywhere")])
def test_recall_that_filters_on_no_cell_answers_from_every_cell(factory, capsys, argv):
    root, ids = factory
    code, out, _ = _recall(root, capsys, "sluice gate", *argv)
    assert code == 0
    assert all(i in out for i in ids.values())


@pytest.mark.parametrize("argv", [("--detail", "f-nope"), ("--usage",)])
def test_recall_does_not_check_a_cell_it_does_not_filter_on(factory, capsys, argv):
    root, _ = factory
    assert _recall(root, capsys, "--cell", "nosuch", *argv)[0] == 0


def test_recall_with_an_empty_registry_refuses_every_cell_name(factory, capsys):
    root, _ = factory
    (root / "projects.yaml").write_text("version: 1\nprojects: []\n")
    code, out, err = _recall(root, capsys, "sluice gate", "--cell", "demo")
    assert (code, out) == (3, "")
    assert "Registered: none registered" in err


@pytest.mark.parametrize("registry", [None, "projects: nope\n"])
def test_only_recall_with_a_cell_needs_a_usable_registry(factory, capsys, registry):
    root, ids = factory
    path = root / "projects.yaml"
    path.unlink() if registry is None else path.write_text(registry)
    code, out, _ = _recall(root, capsys, "sluice gate")
    assert code == 0 and ids["demo"] in out
    code, out, err = _recall(root, capsys, "sluice gate", "--cell", "demo")
    assert (code, out) == (2, "")
    assert "projects.yaml" in err or "registry" in err
