"""The SessionStart hook is one command whose stdout is one JSON object (water-mill-qdh).

Claude Code never shows the stderr of a hook that exits 0, so the canon-drift
report cloud-setup.sh prints there reached nobody. `scripts/session-start.sh`
runs the setup once, runs `bd prime --hook-json`, and prints bd prime's object
with the `canon drift:` and `session setup:` lines appended to
hookSpecificOutput.additionalContext (and a systemMessage only when a project
DIFFERS, the report did NOT RUN or bd was NOT INSTALLED).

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
from test_canon_drift import add_crew, build_world, drift_one

from watermill import sync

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


def test_a_session_setup_line_reaches_the_context_and_the_warning(tmp_path):
    # cloud-setup.sh's failed bd install (tests/test_bd_install_command.py drives
    # the real one through this hook); a `session setup:` line without a warning
    # mark is context only.
    not_installed = ("session setup: bd NOT INSTALLED (npm is not installed); bd prime and the crew"
                     " need it; install it by hand: env -u CI npm install -g x")
    other = "session setup: nothing to warn about"
    fac, env = make_factory(tmp_path, setup_printing(not_installed, other, SUMMARY_OK))
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == BD_CONTEXT + "\n\n" + "\n".join([not_installed, other, SUMMARY_OK])
    assert obj["systemMessage"] == "At session start:\n" + not_installed


def test_a_setup_that_fails_after_only_a_session_setup_line_is_still_not_run(tmp_path):
    # Only a `canon drift:` line shows the report was reached.
    line = "session setup: bd NOT INSTALLED (x)"
    fac, env = make_factory(tmp_path, setup_printing(line, rc=3))
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == (BD_CONTEXT + "\n\n" + line + "\ncanon drift: NOT RUN"
                            " (session setup cloud-setup.sh exited 3 before its report)")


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


def test_a_setup_that_fails_before_its_report_is_reported_as_not_run(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing("cloud-setup: boom", rc=3))
    obj = one_object(run_wrapper(fac, env))
    assert context(obj) == BD_CONTEXT + "\n\ncanon drift: NOT RUN (session setup cloud-setup.sh exited 3 before its report)"
    assert "NOT RUN" in obj["systemMessage"]


def test_a_setup_that_exits_0_without_a_report_adds_nothing(tmp_path):
    # cloud-setup.sh off the cloud: exit 0, nothing printed, nothing to say.
    fac, env = make_factory(tmp_path, "exit 0")
    proc = run_wrapper(fac, env)
    assert proc.returncode == 0 and proc.stdout == env["BD_OUT"]


def test_a_setup_file_that_is_not_there_is_reported_as_not_run(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS))
    obj = one_object(run_wrapper(fac, env, "--setup", "no-such-setup.sh"))
    assert context(obj) == (BD_CONTEXT + "\n\ncanon drift: NOT RUN (no session setup at "
                            + str(fac / "scripts" / "no-such-setup.sh") + ")")
    assert "NOT RUN" in obj["systemMessage"]


@pytest.mark.parametrize("args", [("--setup",), ("--setup=sync-factory.sh",), ("--setup", "a.sh", "b")])
def test_arguments_it_does_not_understand_are_reported_not_ignored(tmp_path, args):
    fac, env = make_factory(tmp_path, setup_printing(SUMMARY_OK))
    obj = one_object(run_wrapper(fac, env, *args))
    lines = context(obj).splitlines()
    assert lines[-2] == SUMMARY_OK  # the default setup still ran
    assert lines[-1].startswith("canon drift: NOT RUN as asked (session-start.sh takes no arguments")
    assert "NOT RUN as asked" in obj["systemMessage"]


def test_a_merge_that_hangs_is_bounded_and_prints_bd_primes_output(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS))
    (fac / "scripts" / "session_start_merge.py").write_text("import time\ntime.sleep(60)\n")
    env["SESSION_START_MERGE_TIMEOUT"] = "1"
    start = time.monotonic()
    proc = run_wrapper(fac, env)
    assert time.monotonic() - start < 20
    assert proc.returncode == 0 and proc.stdout == env["BD_OUT"]


def test_the_setup_gets_no_stdin_and_bd_prime_gets_the_hooks(tmp_path):
    # The old command gave bd prime the hook's stdin; a setup that read it would
    # take it from bd prime (or hang on a pipe that never closes).
    fac, env = make_factory(tmp_path, "cat >/dev/null\n" + setup_printing(SUMMARY_OK),
                            bd_body='read -r line; printf \'{"hookSpecificOutput": '
                                    '{"hookEventName": "SessionStart", "additionalContext": "%s"}}\' "$line"')
    proc = subprocess.run(["bash", str(fac / "scripts" / "session-start.sh")], input="stdin-of-hook\n",
                          capture_output=True, text=True, env=env, cwd=fac, timeout=60)
    assert context(one_object(proc)) == "stdin-of-hook\n\n" + SUMMARY_OK


def test_the_merge_runs_under_the_venv_python_before_the_one_on_path(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS))
    _sh(fac / ".venv" / "bin" / "python", f'exec "{sys.executable}" -S "$@"')
    for exe in ("python", "python3"):  # what PATH offers cannot run it
        _sh(tmp_path / "bare-python" / exe, "exit 1")
    assert context(one_object(run_wrapper(fac, env))) == BD_CONTEXT + "\n\n" + DIFFERS


def test_an_unusable_tmpdir_falls_back_to_tmp_and_still_merges(tmp_path):
    fac, env = make_factory(tmp_path, setup_printing(DIFFERS))
    env["TMPDIR"] = str(tmp_path / "no-such-dir")
    assert context(one_object(run_wrapper(fac, env))) == BD_CONTEXT + "\n\n" + DIFFERS


def test_with_no_scratch_space_it_runs_the_old_command(tmp_path):
    fac, env = make_factory(tmp_path, 'echo "setup stdout"\n' + setup_printing(DIFFERS))
    tools = tmp_path / "tools"  # everything the wrapper uses but mktemp
    tools.mkdir()
    for exe in ("bash", "cat", "grep", "rm", "dirname", "timeout", "basename"):
        found = shutil.which(exe)
        if found:
            (tools / exe).symlink_to(found)
    env["PATH"] = os.pathsep.join([str(tmp_path / "bare-python"), str(tmp_path / "standin"), str(tools)])
    proc = run_wrapper(fac, env)
    assert proc.returncode == 0 and proc.stdout == env["BD_OUT"]  # bd prime's, byte for byte
    assert DIFFERS in proc.stderr and "setup stdout" in proc.stderr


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
    out = subprocess.run(["git", "ls-files", "-s", "scripts/session-start.sh"], cwd=REPO,
                         capture_output=True, text=True).stdout.split()
    assert out and out[0] == "100755"


def hook_env(world, **extra):
    """build_world's environment with a stand-in bd (bd prime prints BD_OUT) after
    the dependency-less python3 on PATH."""
    standin = world["bare"].parent / "standin"
    _sh(standin / "bd", 'if [ "$1" = prime ]; then printf "%s" "$BD_OUT"; fi')
    return {**world["env"], "PATH": os.pathsep.join([str(world["bare"]), str(standin), os.environ["PATH"]]),
            "BD_OUT": json.dumps(BD_OBJECT), **extra}


def run_real_hook(world, **extra):
    """The SessionStart command string of .claude/settings.json, as the hook runs it."""
    env = hook_env(world, **{"CLAUDE_PROJECT_DIR": str(world["wm"]), "CLAUDE_CODE_REMOTE": "true", **extra})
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


def test_a_never_synced_projects_short_line_reaches_the_context_and_the_warning(tmp_path):
    w = build_world(tmp_path, absent=())
    add_crew(w, "abc")
    sync.apply_plan(w["wm"], sync.make_plan(w["wm"], sync.fs_reader(w["wm"]), "project"))
    shutil.rmtree(w["parent"] / "app" / ".claude")
    obj = one_object(run_real_hook(w))
    line = ("canon drift: app DIFFERS from canon: 4 files missing (first three: "
            ".claude/agents/a.md, .claude/agents/b.md, .claude/agents/c.md) (watermill sync app)")
    assert line in context(obj).splitlines()
    assert line in obj["systemMessage"].splitlines()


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
    env = hook_env(w)
    proc = subprocess.run(["bash", str(w["wm"] / "scripts" / "session-start.sh"),
                           "--setup", "sync-factory.sh"],
                          capture_output=True, text=True, env=env, cwd=w["parent"], timeout=120)
    obj = one_object(proc)
    assert DIFFERS in context(obj).splitlines()
    assert DIFFERS in obj["systemMessage"]


def test_the_real_hook_command_turns_cloud_setups_not_run_into_the_warning(tmp_path):
    # cloud-setup.sh's own NOT RUN wording, not a stand-in string: a rewording
    # there that the merge no longer recognises turns this red.
    w = build_world(tmp_path)
    (w["wm"] / "bin" / "watermill").unlink()
    obj = one_object(run_real_hook(w))
    line = f"canon drift: NOT RUN (no {w['wm']}/bin/watermill)"
    assert context(obj) == BD_CONTEXT + "\n\n" + line
    assert line in obj["systemMessage"]
