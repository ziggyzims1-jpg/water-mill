"""tests/ci_skips_fail.py: a skip fails under CI and stays a skip elsewhere.

SEAM. A child `pytest` run on a throwaway test file, with and without `CI` in its
environment: what an operator sees (exit code, summary, the named test), not the
hook's internals. The child loads the plugin with `-p`.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

TESTS = Path(__file__).resolve().parent

SAMPLE = '''
import pytest

@pytest.mark.skipif(True, reason="needs real bd")
def test_marked():
    pass

def test_inside():
    pytest.skip("needs real bd and git")

@pytest.mark.xfail(reason="known")
def test_expected_failure():
    assert False

def test_fine():
    pass
'''


MODULE_SKIP = '''
import pytest

pytest.importorskip("no_such_module_for_ci_skips_fail")

def test_never_collected():
    pass
'''


def _run(tmp_path, *files, **env):
    (tmp_path / "test_sample.py").write_text(SAMPLE)
    (tmp_path / "test_module_skip.py").write_text(MODULE_SKIP)
    base = {k: v for k, v in os.environ.items() if k not in ("CI", "PYTHONPATH")}
    base["PYTHONPATH"] = str(TESTS)
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-p", "ci_skips_fail", "-p", "no:cacheprovider", "-q", *(files or ("test_sample.py",))],
        cwd=tmp_path, env={**base, **env}, capture_output=True, text=True, timeout=120,
    )


def test_a_skip_is_a_failure_under_ci_and_names_the_test_and_the_reason(tmp_path):
    done = _run(tmp_path, CI="true")
    assert done.returncode == 1, done.stdout
    assert "ERROR test_sample.py::test_marked" in done.stdout  # a mark skips in setup
    assert "FAILED test_sample.py::test_inside" in done.stdout
    assert "skipped in CI" in done.stdout and "needs real bd and git" in done.stdout
    assert "1 failed, 1 passed, 1 xfailed, 1 error" in done.stdout  # xfail and pass untouched


def test_a_skip_stays_a_skip_without_ci(tmp_path):
    done = _run(tmp_path)
    assert done.returncode == 0, done.stdout
    assert "1 passed, 2 skipped, 1 xfailed" in done.stdout


def test_ci_set_to_false_or_zero_is_not_ci(tmp_path):
    for value in ("false", "FALSE", "0", "no", "No", ""):
        done = _run(tmp_path, CI=value)
        assert done.returncode == 0, (value, done.stdout)


def test_a_module_skipped_at_collection_fails_under_ci(tmp_path):
    done = _run(tmp_path, "test_module_skip.py", CI="true")
    assert done.returncode != 0, done.stdout
    assert "ERROR test_module_skip.py" in done.stdout
    assert "skipped in CI" in done.stdout and "no_such_module_for_ci_skips_fail" in done.stdout


def test_a_module_skipped_at_collection_stays_skipped_without_ci(tmp_path):
    done = _run(tmp_path, "test_sample.py", "test_module_skip.py")
    assert done.returncode == 0, done.stdout
    assert "1 passed, 3 skipped, 1 xfailed" in done.stdout
