"""The pure parts of `scripts/take_release.py`, the script that takes a later release of
the starter into a copy. The commands as a person runs them, against three kinds of copy,
are in tests/instance/test_take_release.py (it needs a source repository); these ship.

SEAMS. `decide` (the three-way rule per file), `owned` (what a copy owns), `read_list` (the
file list a release carries) and `inherited_findings` (the one place that decides what is
added to a copy's findings), imported from the script by path. Expected values are written
out, never computed the way the script does.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("take_release", ROOT / "scripts" / "take_release.py")
take = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(take)  # type: ignore[union-attr]


@pytest.mark.parametrize("base, ours, theirs, expected", [
    ("a", "a", "a", "same"),            # nobody touched it
    ("a", "a", "b", "take"),            # only the release changed it
    ("a", "b", "a", "keep"),            # only you changed it
    ("a", "b", "c", "conflict"),        # both changed it, differently
    ("a", "b", "b", "same"),            # both changed it to the same thing
    ("a", "a", None, "take"),           # the release removed it, you did not touch it
    ("a", "b", None, "conflict"),       # the release removed it, you edited it
    ("a", None, "a", "keep"),           # you deleted it, the release did not change it
    ("a", None, "b", "conflict"),       # you deleted it, the release changed it
    (None, None, "b", "take"),          # a new file in the release
    (None, "b", "b", "same"),           # you already made the same file
    (None, "b", "c", "conflict"),       # you made a file the release now ships, differently
])
def test_the_three_way_rule(base, ours, theirs, expected):
    assert take.decide(base, ours, theirs) == expected


@pytest.mark.parametrize("path, is_owned", [
    ("projects.yaml", True), ("projects/mine.yaml", True), ("knowledge/findings.jsonl", True),
    ("knowledge/agent-runs/x.jsonl", True), (".beads/issues.jsonl", True), ("runs/a/b.log", True),
    (".venv/bin/python", True), (".git/config", True), ("STARTER.md", True),
    ("releases/abc.sha256", True),
    ("knowledge/README.md", False), ("projectsx.yaml", False), ("docs/projects.yaml", False),
    ("Makefile", False), ("scripts/take_release.py", False),
])
def test_what_a_copy_owns(path, is_owned):
    assert take.owned(path) is is_owned


def test_a_file_list_is_read_and_a_bad_line_or_path_is_refused(tmp_path):
    digest = "a" * 64
    good = tmp_path / "good.sha256"
    good.write_text(f"{digest}  docs/a b.md\n{digest}  Makefile\n")
    assert take.read_list(good) == {"docs/a b.md": digest, "Makefile": digest}
    for bad in (f"{digest} one-space.md\n", "nothex  x.md\n", f"{digest}  ../x.md\n",
                f"{digest}  /abs.md\n", f"{digest}  a//b.md\n"):
        path = tmp_path / "bad.sha256"
        path.write_text(bad)
        with pytest.raises(take.Refusal):
            take.read_list(path)


def lines(*rows) -> bytes:
    return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()


def test_findings_only_append_what_the_copy_lacks_and_name_what_was_dropped(tmp_path):
    copy, release = tmp_path / "copy", tmp_path / "release"
    for folder in (copy, release):
        (folder / "knowledge").mkdir(parents=True)
    mine = {"id": "f-own", "tags": ["mine"]}
    kept = {"id": "f-kept", "tags": ["inherited"]}
    gone = {"id": "f-gone", "tags": ["inherited"]}
    new = {"id": "f-new", "tags": ["inherited"]}
    (copy / take.FINDINGS).write_bytes(lines(mine, kept, gone))
    (release / take.FINDINGS).write_bytes(lines(kept, new))
    append, dropped = take.inherited_findings(copy, release)
    assert append == [lines(new).rstrip(b"\n")]
    assert dropped == ["f-gone"]  # an inherited line the release lacks; your own never is


def test_findings_with_no_copy_file_get_the_releases_lines(tmp_path):
    copy, release = tmp_path / "copy", tmp_path / "release"
    (release / "knowledge").mkdir(parents=True)
    row = {"id": "f-new", "tags": ["inherited"]}
    (release / take.FINDINGS).write_bytes(lines(row))
    assert take.inherited_findings(copy, release) == ([lines(row).rstrip(b"\n")], [])


def test_appending_can_be_switched_to_print_only(tmp_path, monkeypatch):
    (tmp_path / "knowledge").mkdir()
    path = tmp_path / take.FINDINGS
    path.write_bytes(lines({"id": "f-own"}))
    row = lines({"id": "f-new"}).rstrip(b"\n")
    monkeypatch.setattr(take, "APPEND_INHERITED_FINDINGS", False)
    take.write_findings(tmp_path, [row])
    assert path.read_bytes() == lines({"id": "f-own"})
    monkeypatch.setattr(take, "APPEND_INHERITED_FINDINGS", True)
    take.write_findings(tmp_path, [row])
    assert path.read_bytes() == lines({"id": "f-own"}) + row + b"\n"
