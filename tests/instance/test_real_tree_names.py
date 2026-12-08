"""The name and id checks that read THIS checkout's registry and beads (water-mill-r3j.4).

`tests/test_canon_names.py` and `tests/test_make_example.py` ship in the starter, where
the registry and `.beads/` are the newcomer's own: `watermill add example ../example`
makes `example` a forbidden name (and the canon and the practice project both say it),
and `bd init --skip-hooks --skip-agents` makes a queue with no ids yet. So the tests
that decide what is forbidden from the real `projects.yaml` or the real `.beads/` live
here, where the registry is the owner's, and the shipped files keep only what runs on
planted trees. The last test does what a newcomer does to a built starter and runs the
two shipped files inside it.

Seams: `offenders` and `id_offenders` of tests/test_canon_names.py, `_offenders` and
`_run_script` of tests/test_make_example.py, and `starter.build` followed by a pytest
subprocess in the build.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest
from test_canon_names import id_offenders, offenders
from test_make_example import SCRIPT, _offenders, _run_script

from watermill import starter
from watermill.leakcheck import forbidden, known_bead_ids
from watermill.registry import Registry

ROOT = Path(__file__).resolve().parents[2]


def test_the_real_canon_names_no_registered_project_and_no_private_word():
    # Moved from tests/test_canon_names.py.
    assert offenders(ROOT) == []


def test_canon_and_scripts_hold_no_bead_id_and_no_finding_id():
    # Moved from tests/test_canon_names.py.
    assert id_offenders(ROOT) == []


def test_this_factory_lists_its_bead_ids():
    # Moved from tests/test_canon_names.py. The literal list is what catches an
    # all-letter id the shape rule cannot; if the file moved, the scan would quietly
    # fall back to the shape rule alone.
    if (ROOT / ".beads").is_dir():
        assert len(known_bead_ids(ROOT)) > 0


@pytest.fixture(scope="module")
def example(tmp_path_factory) -> Path:
    dest = tmp_path_factory.mktemp("plain") / "example"
    done = _run_script(dest)
    assert done.returncode == 0, done.stderr
    return dest


def test_the_example_names_no_registered_project_and_no_private_word(example):
    # Moved from tests/test_make_example.py: this factory's registered projects and its
    # private word list, in the script and in what it writes.
    patterns = forbidden(ROOT)
    if Registry.load(ROOT).projects:
        assert patterns, "a registry with projects gave no names to look for"
    assert SCRIPT.is_file()
    assert _offenders(example, patterns) == []


SHIPPED = ("tests/test_canon_names.py", "tests/test_make_example.py")


def newcomer_runs_the_shipped_name_tests(source: Path, tmp: Path) -> subprocess.CompletedProcess:
    """Build a starter from `source`, do what the guide has a newcomer do (a git
    checkout, two projects registered, `bd init` leaving an empty queue), then run the
    two shipped name test files inside the build with this interpreter."""
    built = tmp / "starter"
    starter.build(source, built)
    git = ["git", "-c", "user.name=t", "-c", "user.email=ci@example.invalid"]
    subprocess.run([*git, "init", "-q"], cwd=built, check=True)
    subprocess.run([*git, "add", "-A"], cwd=built, check=True)
    for name in ("example", "my-project"):
        (tmp / name).mkdir()
    # What `watermill add <name> ../<name>` writes (cli.cmd_add), written directly.
    (built / "projects.yaml").write_text(
        "version: 1\nprojects:\n"
        "  - name: example\n    path: ../example\n"
        "  - name: my-project\n    path: ../my-project\n", encoding="utf-8")
    (built / ".beads").mkdir()
    (built / ".beads/issues.jsonl").write_text("", encoding="utf-8")
    assert [p.name for p in Registry.load(built).projects] == ["example", "my-project"]
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *SHIPPED],
        cwd=built, capture_output=True, text=True, timeout=600,
        env={**os.environ, "PYTHONPATH": str(built), "PYTHONDONTWRITEBYTECODE": "1"})


def test_a_newcomers_registrations_and_empty_queue_leave_the_shipped_name_tests_green(
        tmp_path):
    done = newcomer_runs_the_shipped_name_tests(ROOT, tmp_path)
    assert done.returncode == 0, done.stdout[-3000:] + done.stderr[-500:]
    assert " passed" in done.stdout
