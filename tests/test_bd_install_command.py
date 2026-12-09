"""One command installs bd, in every place it is given or run (water-mill-skb).

The source is the "Install bd" step's `run:` text in .github/workflows/verify.yml,
the command GitHub's runner proved. Three other places quote or run it, and each
test here fails when one of them says something else:

* the fix line scripts/init.sh prints when bd is missing (run for real through
  its own check, with a PATH that has no bd);
* scripts/cloud-setup.sh's own install, run with a stand-in npm that records its
  arguments and environment, and that leaves no binary when `CI` is set exactly as
  bd's postinstall does, or leaves none at all;
* the sentence of the starter's docs/START-HERE.md (tests/instance/test_bd_install_command_docs.py,
  which needs the source tree's starter/ and so does not ship).

A failed install must reach the session: cloud-setup.sh prints a `session setup:`
line, scripts/session-start.sh carries it into the context and the owner's
warning (the old wording went to stderr, which a hook that exits 0 never shows).

Nothing here touches the network or the real bd.

SEAMS: the workflow's step text; scripts/cloud-setup.sh as a process (stderr,
exit code, the arguments and CI state its npm saw); scripts/init.sh's refusal
text; scripts/session-start.sh's stdout object.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from runner_path import hide  # noqa: E402
from test_cloud_setup import _build_world, _run  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
WORKFLOW = REPO / ".github/workflows/verify.yml"
CLOUD_SETUP = REPO / "scripts/cloud-setup.sh"
INIT = REPO / "scripts/init.sh"
PIN = re.findall(r"^BD_VERSION=([0-9][0-9.]*)\s*$", CLOUD_SETUP.read_text(), re.M)[0]


def workflow_command() -> str:
    """The workflow's install command, with `$version` still in it."""
    steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["verify"]["steps"]
    (step,) = [s for s in steps if s.get("name") == "Install bd"]
    (line,) = [ln.strip() for ln in step["run"].splitlines() if "npm install" in ln]
    assert line.endswith('"@beads/bd@$version"'), line
    return line


def command_for(pin: str) -> str:
    return workflow_command().replace("$version", pin)


def test_init_sh_prints_the_workflows_command_when_bd_is_missing():
    # The fix line is one add_problem string; its command, with the shell's own
    # escaping of the quotes and the pin's placeholder undone, is the workflow's.
    text = INIT.read_text()
    (line,) = [ln for ln in text.splitlines() if "bd is not installed" in ln]
    unescaped = line.replace('\\"', '"').replace("${pin:-<pinned version>}", "$version")
    assert workflow_command() in unescaped
    assert "bd --version" in line and "bd binary not found" in line


def test_cloud_setup_runs_the_workflows_command(tmp_path):
    w = _build_world(tmp_path, repos=())
    log = tmp_path / "npm.log"
    standin = tmp_path / "npmbin"
    standin.mkdir()
    (standin / "npm").write_text(
        '#!/bin/sh\necho "$* CI=${CI-unset}" >> "$NPM_LOG"\n'
        'printf \'#!/bin/sh\\necho "bd version %s (stand-in)"\\n\' "$BD_PIN" > "$BD_DIR/bd"\n'
        'chmod +x "$BD_DIR/bd"\n')
    (standin / "npm").chmod(0o755)
    bd_dir = tmp_path / "bdbin"
    bd_dir.mkdir()
    env = {**w["env"], "PATH": os.pathsep.join([str(standin), str(bd_dir),
                                                hide(w["env"]["PATH"], ("bd",), tmp_path / "shadow")]),
           "NPM_LOG": str(log), "BD_DIR": str(bd_dir), "BD_PIN": PIN, "CI": "true"}
    done = _run(w, extra_env=env)
    assert done.returncode == 0, done.stderr
    expected = command_for(PIN).removeprefix("env -u CI npm ")
    assert log.read_text().strip() == expected.replace('"', "") + " CI=unset"
    assert "bd install failed" not in done.stderr and "session setup:" not in done.stderr


def _failing_world(tmp_path, npm_body):
    w = _build_world(tmp_path, repos=())
    standin = tmp_path / "npmbin"
    standin.mkdir()
    (standin / "npm").write_text("#!/bin/sh\n" + npm_body)
    (standin / "npm").chmod(0o755)
    env = {**w["env"], "PATH": os.pathsep.join([str(standin), hide(w["env"]["PATH"], ("bd",), tmp_path / "shadow")])}
    return _run(w, extra_env=env)


def test_npm_that_exits_0_and_leaves_no_binary_is_named_with_the_cause(tmp_path):
    done = _failing_world(tmp_path, "echo added 1 package\nexit 0\n")
    assert done.returncode == 0, done.stderr   # the session still starts
    assert "cloud-setup: bd install failed: npm exited 0 but bd does not run" in done.stderr
    assert "session setup: bd NOT INSTALLED (" in done.stderr
    assert command_for(PIN).replace("$version", PIN) in done.stderr


def test_npm_that_fails_reports_its_last_line(tmp_path):
    done = _failing_world(tmp_path, "echo 'npm error code E404' >&2\nexit 1\n")
    assert done.returncode == 0
    assert "bd install failed: npm install exited non-zero: npm error code E404" in done.stderr


def test_a_bd_that_runs_but_is_not_the_pin_is_used_and_said(tmp_path):
    body = ('printf \'#!/bin/sh\\necho "bd version 0.0.1"\\n\' > "$(dirname "$0")/bd"\n'
            'chmod +x "$(dirname "$0")/bd"\n')
    done = _failing_world(tmp_path, body)
    assert "installed bd 0.0.1, pin is " + PIN in done.stderr
    assert "NOT INSTALLED" not in done.stderr


def test_a_missing_npm_is_the_cause(tmp_path):
    w = _build_world(tmp_path, repos=())
    safe = hide(w["env"]["PATH"], ("bd", "npm", "node"), tmp_path / "shadow")
    done = _run(w, extra_env={"PATH": safe})
    assert "bd install failed: npm is not installed" in done.stderr


def test_the_cause_reaches_the_session_through_the_hook(tmp_path):
    fac = tmp_path / "fac"
    (fac / "scripts").mkdir(parents=True)
    for name in ("session-start.sh", "session_start_merge.py"):
        shutil.copy(REPO / "scripts" / name, fac / "scripts" / name)
    line = f"session setup: bd NOT INSTALLED (npm exited 0 but bd does not run); {command_for(PIN)}"
    setup = fac / "scripts" / "cloud-setup.sh"
    setup.write_text(f"#!/bin/sh\necho 'cloud-setup: bd install failed: x' >&2\necho '{line}' >&2\nexit 0\n")
    # No bd on PATH at all: bd prime fails, as it does in the session that matters.
    env = {**os.environ, "PATH": hide(os.environ["PATH"], ("bd",), tmp_path / "shadow"),
           "CLAUDE_PROJECT_DIR": str(fac)}
    done = subprocess.run(["bash", str(fac / "scripts" / "session-start.sh")], env=env,
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0
    obj = json.loads(done.stdout)
    assert line in obj["hookSpecificOutput"]["additionalContext"]
    assert line in obj["systemMessage"]
    assert "cloud-setup: bd install failed" not in done.stdout
