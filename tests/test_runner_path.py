"""tests/runner_path.py's command line gives a python3 that has no PyYAML, as CI's runner has."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runner_path import RUNNER_LACKS, hide  # noqa: E402

HERE = Path(__file__).resolve().parent


def runner_path(where: Path, path: str | None = None) -> str:
    env = {**os.environ, "PATH": os.environ["PATH"] if path is None else path}
    done = subprocess.run([sys.executable, str(HERE / "runner_path.py"), str(where)],
                          capture_output=True, text=True, check=True, env=env)
    return done.stdout.strip()


def test_the_runner_path_python3_cannot_import_yaml_but_runs(tmp_path):
    env = {**os.environ, "PATH": runner_path(tmp_path / "shadow")}
    ok = subprocess.run(["python3", "-c", "print(6 * 7)"], capture_output=True, text=True, env=env)
    assert ok.returncode == 0 and ok.stdout.strip() == "42"
    bad = subprocess.run(["python3", "-c", "import yaml"], capture_output=True, text=True, env=env)
    assert bad.returncode != 0 and "No module named 'yaml'" in bad.stderr


def test_a_script_started_by_its_shebang_takes_that_python3(tmp_path):
    # what bin/watermill does: `#!/usr/bin/env python3` as its first line
    script = tmp_path / "tool"
    script.write_text("#!/usr/bin/env python3\nimport yaml\n")
    script.chmod(0o755)
    env = {**os.environ, "PATH": runner_path(tmp_path / "shadow")}
    done = subprocess.run([str(script)], capture_output=True, text=True, env=env)
    assert done.returncode != 0 and "yaml" in done.stderr


def test_the_same_folder_twice_still_gives_a_python3_that_runs(tmp_path):
    # the recipe run again in a shell that already has its PATH: the shim must not run itself
    first = runner_path(tmp_path / "shadow")
    again = runner_path(tmp_path / "shadow", path=first)
    ok = subprocess.run(["python3", "-c", "print(6 * 7)"], capture_output=True, text=True,
                        env={**os.environ, "PATH": again}, timeout=30)
    assert ok.returncode == 0 and ok.stdout.strip() == "42"


def test_the_library_hide_adds_no_python3_of_its_own(tmp_path):
    # tests that build a child PATH with hide() need the container's python3 as it is
    probe = ["python3", "-c", "import sys; print(sys.flags.no_site)"]
    before = subprocess.run(probe, capture_output=True, text=True).stdout
    path = hide(os.environ["PATH"], RUNNER_LACKS, tmp_path / "shadow")
    after = subprocess.run(probe, capture_output=True, text=True,
                           env={**os.environ, "PATH": path}).stdout
    assert before == after  # whatever python3 this run has, hide() leaves it as it is
