"""`run` takes recall from the contract unless a flag says otherwise.

The precedence is the whole feature: a project that has proven the seam keeps
the tool on without anyone remembering a flag, and a person can still switch
it either way for one run.
"""
from watermill import cli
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
    assert cli.main(["--root", str(tmp_path), "annotate-finding", "--batch", str(batch)]) == 1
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
    """
    import subprocess
    import sys
    from pathlib import Path

    factory = Path(cli.__file__).resolve().parent.parent
    cell = tmp_path / "cell"
    cell.mkdir()
    usage = factory / "runs" / "recall.jsonl"
    before = usage.read_bytes() if usage.exists() else None

    done = subprocess.run(
        [sys.executable, str(factory / "bin" / "watermill"), "recall", "gate", "--everywhere"],
        cwd=cell, capture_output=True, text=True, timeout=60,
    )

    assert done.returncode == 0, done.stderr
    assert "  [" in done.stdout, "a hit line carries its kind in brackets"
    assert list(cell.iterdir()) == []
    assert (usage.read_bytes() if usage.exists() else None) == before
