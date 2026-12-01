"""The SessionStart hook is one command whose stdout is one JSON object (water-mill-qdh).

Claude Code never shows the stderr of a hook that exits 0, so the canon-drift
report cloud-setup.sh prints there reached nobody. `scripts/session-start.sh`
runs the setup once, runs `bd prime --hook-json`, and prints bd prime's object
with the `canon drift:` lines appended to hookSpecificOutput.additionalContext
(and a systemMessage only when a project DIFFERS or the report did NOT RUN).

Everything here runs the real wrapper and reads what it printed. The setup and
`bd` are stand-ins where the case needs to control them, and the real
cloud-setup.sh / sync-factory.sh / `watermill drift` against a temp factory
where the case is the whole chain. Nothing needs the real `bd`, so none of it is
skipped in CI, and the python3 first on PATH has no dependencies (CI's), because
the merge must run on the standard library alone.

Seams: scripts/session-start.sh as a process (stdout, exit code, stderr), the
SessionStart command string of .claude/settings.json run as the hook runs it.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest
from test_canon_drift import build_world, drift_one

REPO = Path(__file__).resolve().parent.parent
BD_CONTEXT = "# Beads Workflow Context\n\n> Run `bd prime` after compaction\né✓ \"quoted\" \\ back"
BD_OBJECT = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": BD_CONTEXT}}
SUMMARY_OK = "canon drift: checked 3, all match canon"
DIFFERS = "canon drift: app DIFFERS from canon: .claude/agents/crew.md (watermill sync app)"
NOT_RUN = "canon drift: NOT RUN (no /x/bin/watermill)"
ABSENT = "canon drift: checked 2, all match canon; not checked (no checkout): gone"


def _sh(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/bin/sh\n{body}\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def make_factory(tmp_path, setup_body="", bd_body=None):
    """A copy of the wrapper beside a stand-in setup and a stand-in bd."""
    fac = tmp_path / "fac"
    (fac / "scripts").mkdir(parents=True)
    for name in ("session-start.sh", "session_start_merge.py"):
        shutil.copy(REPO / "scripts" / name, fac / "scripts" / name)
    _sh(fac / "scripts" / "cloud-setup.sh", setup_body)
    standin = tmp_path / "standin"
    _sh(standin / "bd", bd_body if bd_body is not None else 'printf "%s" "$BD_OUT"; exit "${BD_RC:-0}"')
    bare = tmp_path / "bare-python"  # a python3 without the project's packages
    for exe in ("python", "python3"):
        _sh(bare / exe, f'exec "{sys.executable}" -S "$@"')
    env = {**os.environ, "PATH": f"{bare}{os.pathsep}{standin}{os.pathsep}{os.environ['PATH']}",
           "BD_OUT": json.dumps(BD_OBJECT)}
    for k in ("PYTHONPATH", "PYTHONHOME", "CLAUDE_CODE_REMOTE"):
        env.pop(k, None)
    return fac, env


def setup_printing(*lines, rc=0):
    body = "".join(f"echo {json.dumps(line)} >&2\n" for line in lines)
    return body + f"exit {rc}"


def run_wrapper(fac, env, *args, timeout=60):
    return subprocess.run(["bash", str(fac / "scripts" / "session-start.sh"), *args],
                          capture_output=True, text=True, env=env, cwd=fac, timeout=timeout)


def one_object(proc):
    assert proc.returncode == 0, proc.stderr
    obj = json.loads(proc.stdout)  # the WHOLE of stdout is one JSON value
    assert isinstance(obj, dict)
    return obj


def context(obj):
    return obj["hookSpecificOutput"]["additionalContext"]


# -- the contract -------------------------------------------------------------


def test_the_drift_lines_are_appended_to_bd_primes_context_and_the_rest_is_untouched(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing("cloud-setup: noise", SUMMARY_OK))
    proc = run_wrapper(fac, env)
    obj = one_object(proc)
    assert context(obj) == BD_CONTEXT + "\n\n" + SUMMARY_OK
    assert obj["hookSpecificOutput"]["hookEventName"] == "SessionStart"
    assert "systemMessage" not in obj  # nothing differs: no warning
    assert set(obj) == {"hookSpecificOutput"}
    assert "cloud-setup: noise" in proc.stderr  # the setup's own lines stay on stderr


def test_a_drifted_project_sets_the_warning_the_owner_is_shown(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS, "canon drift: checked 3, 1 differ"))
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == BD_CONTEXT + "\n\n" + DIFFERS + "\ncanon drift: checked 3, 1 differ"
    assert DIFFERS in obj["systemMessage"]


def test_a_report_that_did_not_run_sets_the_warning(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(NOT_RUN))
    obj = one_object(run_wrapper(fac, env))
    assert NOT_RUN in context(obj)
    assert NOT_RUN in obj["systemMessage"]


def test_an_absent_checkout_alone_is_context_not_a_warning(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(ABSENT))
    obj = one_object(run_wrapper(fac, env))
    assert ABSENT in context(obj)
    assert "systemMessage" not in obj


def test_other_keys_and_an_existing_system_message_survive(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS))
    env["BD_OUT"] = json.dumps({**BD_OBJECT, "systemMessage": "bd says hi", "extra": [1, 2]})
    obj = one_object(run_wrapper(fac, env))
    assert obj["extra"] == [1, 2]
    assert obj["systemMessage"].startswith("bd says hi\n")
    assert DIFFERS in obj["systemMessage"]
    assert context(obj).startswith(BD_CONTEXT + "\n\n")


# -- degrading to what the old command did, never to less ---------------------------


def test_without_drift_lines_bd_primes_stdout_is_printed_byte_for_byte(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing("cloud-setup: not a cloud session"))
    raw = json.dumps(BD_OBJECT, indent=1) + "\n\n"
    env["BD_OUT"] = raw
    proc = run_wrapper(fac, env)
    assert proc.returncode == 0 and proc.stdout == raw


def test_without_drift_lines_non_json_from_bd_is_still_passed_through(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing())
    env["BD_OUT"] = "plain text, not json"
    assert run_wrapper(fac, env).stdout == "plain text, not json"


def test_bd_prime_failing_with_no_output_still_yields_one_object_with_the_lines(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS))
    env.update(BD_OUT="", BD_RC="1")
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == DIFFERS
    assert DIFFERS in obj["systemMessage"]


def test_bd_prime_printing_text_makes_the_text_the_context(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(SUMMARY_OK))
    env.update(BD_OUT="warming up...\nbd: no database\n", BD_RC="1")
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == "warming up...\nbd: no database\n\n" + SUMMARY_OK


@pytest.mark.parametrize("printed", ["[1, 2]", '{"hookSpecificOutput": "x"}',
                                     '{"hookSpecificOutput": {"additionalContext": 5}}'])
def test_a_json_value_of_the_wrong_shape_is_kept_as_text_and_the_lines_still_arrive(tmp_path, printed):
    fac, env = make_factory(tmp_path, setup_printing(SUMMARY_OK))
    env["BD_OUT"] = printed
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == printed + "\n\n" + SUMMARY_OK


def test_bd_missing_from_path_still_yields_one_object_with_the_lines(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS))
    tools = tmp_path / "tools"  # only what the wrapper needs: no bd at all
    tools.mkdir()
    for exe in ("bash", "cat", "grep", "mktemp", "rm", "dirname", "timeout", "env"):
        found = shutil.which(exe)
        if found:
            (tools / exe).symlink_to(found)
    shutil.copy(tmp_path / "bare-python" / "python3", tools / "python3")
    env["PATH"] = str(tools)
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == DIFFERS


def test_a_failing_setup_does_not_stop_bd_prime_or_the_lines_it_printed_first(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS, rc=7))
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == BD_CONTEXT + "\n\n" + DIFFERS


def test_a_setup_that_hangs_is_bounded_and_reported_as_not_run(tmp_path):
    fac, env = make_factory(tmp_path, "sleep 60")
    env["SESSION_START_SETUP_TIMEOUT"] = "1"
    start = time.monotonic()
    obj = one_object(run_wrapper(fac, env))
    assert time.monotonic() - start < 20
    assert context(obj).startswith(BD_CONTEXT + "\n\ncanon drift: NOT RUN")
    assert "NOT RUN" in obj["systemMessage"]


def test_a_bd_prime_that_hangs_is_bounded_and_the_lines_still_arrive(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS), bd_body="sleep 60")
    env["SESSION_START_PRIME_TIMEOUT"] = "1"
    start = time.monotonic()
    obj = one_object(run_wrapper(fac, env))
    assert time.monotonic() - start < 20
    assert context(obj) == DIFFERS


def test_a_merge_that_cannot_run_prints_bd_primes_output_unchanged(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS))
    (fac / "scripts" / "session_start_merge.py").write_text("raise SystemExit(1)\n")
    proc = run_wrapper(fac, env)
    assert proc.returncode == 0 and proc.stdout == env["BD_OUT"]


def test_bytes_that_are_not_utf8_fall_back_to_bd_primes_output(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS),
                            bd_body="printf '\\377\\376 not utf-8'")
    proc = subprocess.run(["bash", str(fac / "scripts" / "session-start.sh")], capture_output=True,
                          env=env, cwd=fac, timeout=60)
    assert proc.returncode == 0 and proc.stdout == b"\xff\xfe not utf-8"


def test_the_setups_stdout_never_reaches_the_hooks_stdout(tmp_path):
    fac, env = make_factory(tmp_path, 'echo "stdout noise"\n' + setup_printing(SUMMARY_OK))
    proc = run_wrapper(fac, env)
    assert "stdout noise" not in proc.stdout and "stdout noise" in proc.stderr
    one_object(proc)


# -- the real files -------------------------------------------------------------


def hook_command() -> str:
    settings = json.loads((REPO / ".claude" / "settings.json").read_text())
    groups = settings["hooks"]["SessionStart"]
    assert len(groups) == 1 and len(groups[0]["hooks"]) == 1
    entry = groups[0]["hooks"][0]
    assert entry["type"] == "command" and entry["timeout"] == 600
    return entry["command"]


def test_the_wrapper_is_executable_in_git_and_named_by_the_hook():
    assert "scripts/session-start.sh" in hook_command()
    mode = subprocess.run(["git", "ls-files", "-s", "scripts/session-start.sh"], cwd=REPO,
                          capture_output=True, text=True).stdout.split()[0]
    if mode:  # empty when the file is not yet staged; the verify gate sees it staged
        assert mode == "100755"


def run_real_hook(world, **extra):
    """The SessionStart command string of .claude/settings.json, as the hook runs it."""
    wm = world["wm"]
    standin = world["env"]["PATH"].split(os.pathsep)[0].replace("bare-python", "standin")
    _sh(Path(standin) / "bd", 'if [ "$1" = prime ]; then printf "%s" "$BD_OUT"; fi')
    env = {**world["env"], "PATH": f"{world['bare']}{os.pathsep}{standin}{os.pathsep}{os.environ['PATH']}",
           "CLAUDE_PROJECT_DIR": str(wm), "CLAUDE_CODE_REMOTE": "true",
           "BD_OUT": json.dumps(BD_OBJECT), **extra}
    return subprocess.run(["bash", "-c", hook_command()], capture_output=True, text=True,
                          env=env, cwd=world["parent"], timeout=300)


def test_the_real_hook_command_puts_a_real_drift_line_into_the_context(tmp_path):
    w = build_world(tmp_path)
    drift_one(w)
    obj = one_object(run_real_hook(w))
    ctx = context(obj)
    assert ctx.startswith(BD_CONTEXT + "\n\n")
    assert DIFFERS in ctx.splitlines()
    assert "canon drift: checked 2, 1 differ; not checked (no checkout): gone" in ctx
    assert DIFFERS in obj["systemMessage"]


def test_the_real_hook_command_with_every_copy_matching_has_no_warning(tmp_path):
    w = build_world(tmp_path, absent=())
    obj = one_object(run_real_hook(w))
    assert context(obj) == BD_CONTEXT + "\n\ncanon drift: checked 2, all match canon"
    assert "systemMessage" not in obj


def test_the_real_hook_command_off_the_cloud_prints_bd_primes_object_alone(tmp_path):
    w = build_world(tmp_path)
    drift_one(w)
    proc = run_real_hook(w, CLAUDE_CODE_REMOTE="")  # cloud-setup.sh does nothing here
    assert proc.returncode == 0 and json.loads(proc.stdout) == BD_OBJECT


def test_the_laptop_form_runs_sync_factory_through_the_same_wrapper(tmp_path):
    w = build_world(tmp_path)
    drift_one(w)
    standin = Path(w["env"]["PATH"].split(os.pathsep)[0].replace("bare-python", "standin"))
    _sh(standin / "bd", 'printf "%s" "$BD_OUT"')
    env = {**w["env"], "PATH": f"{w['bare']}{os.pathsep}{standin}{os.pathsep}{os.environ['PATH']}",
           "BD_OUT": json.dumps(BD_OBJECT)}
    proc = subprocess.run(["bash", str(w["wm"] / "scripts" / "session-start.sh"),
                           "--setup", "sync-factory.sh"],
                          capture_output=True, text=True, env=env, cwd=w["parent"], timeout=120)
    obj = one_object(proc)
    assert DIFFERS in context(obj).splitlines()
    assert DIFFERS in obj["systemMessage"]
