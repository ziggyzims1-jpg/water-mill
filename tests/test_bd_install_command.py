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


def _setup_with_npm(tmp_path, npm_body, extra_path=(), extra_env=None, script=None):
    """cloud-setup.sh in a temp world with a stand-in npm and no bd on PATH."""
    w = _build_world(tmp_path, repos=())
    standin = tmp_path / "npmbin"
    standin.mkdir()
    (standin / "npm").write_text("#!/bin/sh\n" + npm_body)
    (standin / "npm").chmod(0o755)
    path = os.pathsep.join([str(standin), *map(str, extra_path),
                            hide(w["env"]["PATH"], ("bd",), tmp_path / "shadow")])
    return w, {**w["env"], "PATH": path, **(extra_env or {})}


def test_cloud_setup_runs_the_workflows_command(tmp_path):
    log = tmp_path / "npm.log"
    bd_dir = tmp_path / "bdbin"
    bd_dir.mkdir()
    body = ('echo "$* CI=${CI-unset}" >> "$NPM_LOG"\n'
            'printf \'#!/bin/sh\\necho "bd version %s (stand-in)"\\n\' "$BD_PIN" > "$BD_DIR/bd"\n'
            'chmod +x "$BD_DIR/bd"\n')
    w, env = _setup_with_npm(tmp_path, body, extra_path=(bd_dir,),
                             extra_env={"NPM_LOG": str(log), "BD_DIR": str(bd_dir),
                                        "BD_PIN": PIN, "CI": "true"})
    done = _run(w, extra_env=env)
    assert done.returncode == 0, done.stderr
    expected = command_for(PIN).removeprefix("env -u CI npm ")
    assert log.read_text().strip() == expected.replace('"', "") + " CI=unset"
    assert "bd install failed" not in done.stderr and "session setup:" not in done.stderr


def _failing_setup(tmp_path, npm_body):
    w, env = _setup_with_npm(tmp_path, npm_body)
    return _run(w, extra_env=env)


def test_npm_that_exits_0_and_leaves_no_binary_is_named_with_the_cause(tmp_path):
    done = _failing_setup(tmp_path, "echo added 1 package\nexit 0\n")
    assert done.returncode == 0, done.stderr   # the session still starts
    assert "cloud-setup: bd install failed: npm exited 0 but bd does not run" in done.stderr
    assert "session setup: bd NOT INSTALLED (" in done.stderr
    assert command_for(PIN) in done.stderr


def test_npm_that_fails_reports_its_last_line(tmp_path):
    done = _failing_setup(tmp_path, "echo 'npm error code E404' >&2\nexit 1\n")
    assert done.returncode == 0
    assert "bd install failed: npm install exited non-zero: npm error code E404" in done.stderr


def test_npm_that_fails_saying_nothing_is_still_named_and_the_setup_exits_0(tmp_path):
    # An empty output once made the cause's own pipeline fail under errexit:
    # exit 1 and no cause at all.
    done = _failing_setup(tmp_path, "exit 1\n")
    assert done.returncode == 0, done.stderr
    assert "bd install failed: npm install exited non-zero: no output" in done.stderr
    assert "session setup: bd NOT INSTALLED (npm install exited non-zero: no output)" in done.stderr


def test_a_failed_install_still_runs_the_steps_that_need_no_bd(tmp_path):
    # The beads databases need bd and are skipped, said once; make install and
    # the canon-drift report do not, so they still run (the temp world has no
    # bin/watermill, so the report says NOT RUN: reached, not silent).
    w, env = _setup_with_npm(tmp_path, "exit 0\n")
    venv_py = w["parent"] / "water-mill" / ".venv" / "bin" / "python"
    venv_py.unlink()
    done = _run(w, extra_env=env)
    assert done.returncode == 0, done.stderr
    assert "no bd: beads databases not built" in done.stderr
    assert (w["tmp"] / "make.calls").read_text().split() == ["-C", str(w["parent"] / "water-mill"), "install"]
    assert "canon drift: NOT RUN (no " in done.stderr
    assert done.stderr.rstrip().splitlines()[-1].startswith("cloud-setup: done")


def test_a_bd_that_runs_but_is_not_the_pin_is_used_and_said(tmp_path):
    body = ('printf \'#!/bin/sh\\necho "bd version 0.0.1"\\n\' > "$(dirname "$0")/bd"\n'
            'chmod +x "$(dirname "$0")/bd"\n')
    done = _failing_setup(tmp_path, body)
    assert "installed bd 0.0.1, pin is " + PIN in done.stderr
    assert "NOT INSTALLED" not in done.stderr


def test_a_missing_npm_is_the_cause(tmp_path):
    w = _build_world(tmp_path, repos=())
    safe = hide(w["env"]["PATH"], ("bd", "npm", "node"), tmp_path / "shadow")
    done = _run(w, extra_env={"PATH": safe})
    assert "bd install failed: npm is not installed" in done.stderr


def test_the_cause_reaches_the_session_through_the_real_hook(tmp_path):
    # The real cloud-setup.sh, run by the real session-start.sh as the hook runs
    # it (no --force: CLAUDE_CODE_REMOTE=true), with an npm that leaves no binary
    # and no bd anywhere, so bd prime fails too, as in the session that matters.
    w, env = _setup_with_npm(tmp_path, "echo added 1 package\nexit 0\n",
                             extra_env={"CLAUDE_CODE_REMOTE": "true"})
    scripts = w["parent"] / "water-mill" / "scripts"
    for name in ("session-start.sh", "session_start_merge.py"):
        shutil.copy(REPO / "scripts" / name, scripts / name)
    # The world's .venv python is an empty stub; the hook runs its merge with it.
    venv_py = w["parent"] / "water-mill" / ".venv" / "bin" / "python"
    venv_py.write_text(f'#!/bin/sh\nexec "{sys.executable}" -S "$@"\n')
    done = subprocess.run(["bash", str(scripts / "session-start.sh")], env=env, cwd=w["tmp"],
                          capture_output=True, text=True, timeout=300)
    assert done.returncode == 0
    assert done.stdout, done.stderr
    obj = json.loads(done.stdout)
    ctx = obj["hookSpecificOutput"]["additionalContext"]
    (line,) = [ln for ln in ctx.splitlines() if ln.startswith("session setup:")]
    assert line.startswith("session setup: bd NOT INSTALLED (npm exited 0 but bd does not run")
    assert line.endswith(command_for(PIN))
    assert obj["systemMessage"].startswith("At session start:\n")
    assert line in obj["systemMessage"]
    # The drift report still ran after the failed install, and reached both too.
    assert "canon drift: NOT RUN (no " in ctx and "canon drift: NOT RUN (no " in obj["systemMessage"]
    assert "cloud-setup: bd install failed" not in done.stdout
