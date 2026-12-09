"""The workflow's "Install bd" step: one pin, and a step that proves itself.

CI installs bd at the version `BD_VERSION` holds in scripts/cloud-setup.sh, read
by a `sed` line in .github/workflows/verify.yml. These tests take that step's
own `run:` text out of the workflow and run it with bash, as GitHub does
(`shell: bash` is `bash --noprofile --norc -eo pipefail`):

* its version line, against the real scripts/cloud-setup.sh, gives the pin this
  file parses on its own, and follows a changed pin, so the two cannot drift;
* the whole step, with `CI=true` as on the runner, a stand-in `npm` that, like
  bd's postinstall, leaves no binary when `CI` is set, and a stand-in `bd`
  (never the real ones, so it runs the same on the runner, which installs the
  real bd, and on a machine without it), fails at the step, naming the cause, when the installed bd does not run or
  reports another version, and passes only when it reports the pin.

SEAM: the step's text as the workflow holds it; what is observed is its exit
code, its output and the arguments npm received.
"""

from __future__ import annotations

import os
import re
import stat
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runner_path import hide  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
WORKFLOW = REPO / ".github/workflows/verify.yml"
CLOUD_SETUP = REPO / "scripts/cloud-setup.sh"
BASH = ["bash", "--noprofile", "--norc", "-eo", "pipefail"]


def pin(text: str) -> str:
    found = re.findall(r"^BD_VERSION=([0-9][0-9.]*)\s*$", text, re.M)
    assert len(found) == 1, found
    return found[0]


def install_step() -> dict:
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["verify"]["steps"]
    (step,) = [s for s in steps if s.get("name") == "Install bd"]
    return step


def version_line() -> str:
    (line,) = [ln for ln in install_step()["run"].splitlines() if ln.strip().startswith("version=")]
    return line


def read_version(cwd: Path) -> subprocess.CompletedProcess:
    script = version_line() + '\nprintf "%s" "$version"\n'
    return subprocess.run([*BASH, "-c", script], cwd=cwd, capture_output=True, text=True,
                          timeout=30)


def test_the_step_runs_in_bash_before_the_gate_and_does_not_repeat_the_pin():
    step = install_step()
    assert step.get("shell") == "bash"
    assert pin(CLOUD_SETUP.read_text()) not in step["run"]
    names = [s.get("name") for s in yaml.safe_load(WORKFLOW.read_text())["jobs"]["verify"]["steps"]]
    assert names.index("Install bd") < names.index("make verify")


def test_the_workflow_reads_the_same_pin_as_cloud_setup():
    done = read_version(REPO)
    assert done.returncode == 0, done.stderr
    assert done.stdout == pin(CLOUD_SETUP.read_text())


def test_the_workflow_follows_a_changed_pin(tmp_path):
    (tmp_path / "scripts").mkdir()
    moved = re.sub(r"^BD_VERSION=.*$", "BD_VERSION=9.8.70", CLOUD_SETUP.read_text(), flags=re.M)
    (tmp_path / "scripts/cloud-setup.sh").write_text(moved)
    done = read_version(tmp_path)
    assert done.returncode == 0, done.stderr
    assert done.stdout == "9.8.70"


NPM = r'''#!/bin/sh
if [ "$1" = --version ]; then echo 12.2.3; exit 0; fi
echo "$*" >> "$NPM_LOG"
# bd's own postinstall: no binary download when CI is set, and npm still exits 0.
if [ -n "${CI+set}" ]; then echo "Skipping binary download in CI environment"; exit 0; fi
case "$BD_STANDIN" in
  none) ;;
  broken) printf '#!/bin/sh\necho "Error: bd binary not found" >&2\nexit 1\n' > "$STANDIN_BIN/bd" ;;
  *) printf '#!/bin/sh\necho "%s"\n' "$BD_STANDIN" > "$STANDIN_BIN/bd" ;;
esac
[ -f "$STANDIN_BIN/bd" ] && chmod +x "$STANDIN_BIN/bd"
exit 0
'''


def run_step(tmp_path: Path, bd_prints: str, pinned: str = "1.3.4") -> tuple[subprocess.CompletedProcess, str]:
    work = tmp_path / "checkout"
    (work / "scripts").mkdir(parents=True)
    (work / "scripts/cloud-setup.sh").write_text(f"#!/bin/bash\nBD_VERSION={pinned}\n")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    for name, body in (("npm", NPM), ("node", "#!/bin/sh\necho v22.0.0\n")):
        (bin_dir / name).write_text(body)
        (bin_dir / name).chmod((bin_dir / name).stat().st_mode | stat.S_IXUSR)
    path = hide(os.environ["PATH"], ("bd", "npm", "node"), tmp_path / "shadow")
    log = tmp_path / "npm.log"
    # As on GitHub's runner, which sets CI=true for every step.
    env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{path}", "NPM_LOG": str(log),
           "STANDIN_BIN": str(bin_dir), "BD_STANDIN": bd_prints, "CI": "true"}
    script = tmp_path / "step.sh"
    script.write_text(install_step()["run"])
    done = subprocess.run([*BASH, str(script)], cwd=work, env=env, capture_output=True,
                          text=True, timeout=60)
    return done, log.read_text() if log.exists() else ""


def test_the_step_passes_when_bd_reports_the_pin_and_lets_bd_install_its_binary(tmp_path):
    done, npm_args = run_step(tmp_path, "bd version 1.3.4 (7ef2fd05e)")
    assert done.returncode == 0, done.stdout + done.stderr
    assert npm_args.split() == ["install", "-g", "--allow-scripts=@beads/bd", "@beads/bd@1.3.4"]
    assert "npm 12.2.3" in done.stdout and "bd version 1.3.4 (7ef2fd05e)" in done.stdout


@pytest.mark.parametrize("bd_prints, says", [
    ("none", "bd --version failed"),
    ("broken", "bd --version failed"),
    ("bd version 1.3.3 (x)", "expected bd version 1.3.4"),
    ("bd version 1.3.40 (x)", "expected bd version 1.3.4"),
])
def test_the_step_fails_at_the_install_naming_why(tmp_path, bd_prints, says):
    done, _ = run_step(tmp_path, bd_prints)
    assert done.returncode != 0, done.stdout
    assert "::error::" in done.stdout and says in done.stdout, done.stdout + done.stderr


def test_the_step_refuses_a_cloud_setup_without_one_pin(tmp_path):
    done, npm_args = run_step(tmp_path, "bd version 1.3.4 (x)", pinned="1.3.4\nBD_VERSION=1.3.5")
    assert done.returncode != 0
    assert "expected one BD_VERSION" in done.stdout
    assert npm_args == ""

