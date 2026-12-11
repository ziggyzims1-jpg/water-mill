"""`watermill sync` offers the session-start hook, opt-in and off by default.

A project's cloud session starts without `bd` or the factory unless its settings carry the
factory's SessionStart hook. The hook is the one command of canon/settings.session-start.json;
a registry entry `session_start_hook: true` is the opt-in.

Seams, all public: `sync.make_plan` / `sync.sync_project` (what a pull request would carry),
`watermill sync <project> --dry-run` (the CLI, what the person reads), `Registry.load` (the
opt-in key), and the hook's own `command` string run as Claude Code runs it, in bash, against
a temp factory holding the real scripts/session-start.sh.
"""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest
from test_sync import CONTRACT, MANAGED, git, make_factory, make_project, run_sync

from watermill import sync
from watermill.cli import main
from watermill.errors import RegistryError
from watermill.registry import Registry

REPO = Path(__file__).resolve().parent.parent
CANON_FILE = REPO / "canon" / sync.SESSION_START_SETTINGS
OFFER = json.loads(CANON_FILE.read_text())
OWN = {"matcher": "", "hooks": [{"type": "command", "command": "echo mine"}]}


@pytest.fixture(autouse=True)
def _identity(monkeypatch):
    for k, v in {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                 "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}.items():
        monkeypatch.setenv(k, v)


def factory_with_offer(tmp_path, offer=True):
    root = make_factory(tmp_path, MANAGED)
    if offer:
        shutil.copy(CANON_FILE, root / "canon" / sync.SESSION_START_SETTINGS)
    return root


def settings_of(out_dir):
    return json.loads((out_dir / ".claude/settings.json").read_text())


def planned(root, app, **kw):
    return sync.make_plan(root, sync.fs_reader(app), "project", **kw)


# -- off by default: nothing changes for a project that did not ask -------------


def test_a_project_that_did_not_opt_in_gets_the_bytes_it_got_before_the_file_existed(tmp_path):
    with_file = factory_with_offer(tmp_path / "a")
    without = factory_with_offer(tmp_path / "b", offer=False)
    app, _ = make_project(tmp_path / "p", {".claude/settings.json": json.dumps({"env": {"A": "1"}})})
    new, old = planned(with_file, app), planned(without, app)
    assert [(c.rel, c.status, c.content) for c in new.changes] == \
        [(c.rel, c.status, c.content) for c in old.changes]
    assert new.digest() == old.digest() and new.notes == [] and new.exempt == old.exempt
    assert b"SessionStart" not in b"".join(c.content or b"" for c in new.changes)


def test_the_real_factory_offers_nothing_to_a_project_that_did_not_ask(tmp_path):
    app, _ = make_project(tmp_path)
    plan = planned(REPO, app)
    assert b"SessionStart" not in b"".join(c.content or b"" for c in plan.changes)
    assert plan.notes == []


def test_the_dry_run_of_a_project_that_did_not_opt_in_is_unchanged(tmp_path, capsys):
    outs = []
    for sub, offer in (("a", True), ("b", False)):
        root = factory_with_offer(tmp_path / sub, offer)
        app, _ = make_project(tmp_path / sub / "p")
        (root / "projects.yaml").write_text(
            f"version: 1\nprojects:\n  - name: app\n    path: {app}\n")
        (app / "watermill.yaml").write_text(CONTRACT)
        git(app, "add", "-A")
        git(app, "commit", "-q", "-m", "c")
        git(app, "push", "-q", "origin", "main")
        assert main(["--root", str(root), "sync", "app", "--dry-run"]) == 0
        outs.append(capsys.readouterr().out.replace(str(tmp_path / sub), "X"))
    assert outs[0] == outs[1] and "SessionStart" not in outs[0] and "note" not in outs[0]


# -- the opt-in ---------------------------------------------------------------


def test_an_opted_in_project_gets_the_hook_and_it_is_recorded_for_removal(tmp_path):
    root = factory_with_offer(tmp_path)
    app, remote = make_project(tmp_path)
    out, pr = run_sync(root, app, session_start=True)
    branch = pr.calls[0][1]
    settings = json.loads(sync.git_reader(remote, branch)(".claude/settings.json"))
    assert settings["hooks"]["SessionStart"] == OFFER["hooks"]["SessionStart"]
    assert settings["hooks"]["PreToolUse"] == MANAGED["hooks"]["PreToolUse"]  # the guard stays
    manifest = json.loads(sync.git_reader(remote, branch)(sync.MANIFEST_REL))
    assert manifest["settings"]["hooks"]["SessionStart"] == OFFER["hooks"]["SessionStart"]


def test_an_opted_in_project_is_then_up_to_date_and_opting_out_removes_only_our_entry(tmp_path):
    root = factory_with_offer(tmp_path)
    app, _ = make_project(tmp_path, {".claude/settings.json": json.dumps(
        {"hooks": {"PostToolUse": [{"matcher": "X", "hooks": []}]}})})
    plan = planned(root, app, session_start=True)
    sync.apply_plan(app, plan)
    assert planned(root, app, session_start=True).clean
    back = planned(root, app)  # the registry key was taken out
    sync.apply_plan(app, back)
    hooks = settings_of(app)["hooks"]
    assert "SessionStart" not in hooks and hooks["PostToolUse"][0]["matcher"] == "X"


@pytest.mark.parametrize("opted_in", [True, False])
def test_a_project_with_a_session_start_hook_of_its_own_is_left_alone_and_told_so(tmp_path, opted_in):
    root = factory_with_offer(tmp_path)
    app, _ = make_project(tmp_path, {".claude/settings.json": json.dumps(
        {"hooks": {"SessionStart": [OWN]}})})
    plan = planned(root, app, session_start=opted_in)
    sync.apply_plan(app, plan)
    assert settings_of(app)["hooks"]["SessionStart"] == [OWN]
    assert (len(plan.notes) == 1) is opted_in
    if opted_in:
        assert "SessionStart hook of its own" in plan.notes[0]
        out, _ = run_sync(root, app, dry_run=True, session_start=True)
        assert any("note" in line and "SessionStart hook of its own" in line for line in out.lines)


def test_the_cli_dry_run_says_so_for_a_project_with_its_own_hook(tmp_path, capsys):
    root = factory_with_offer(tmp_path)
    app, _ = make_project(tmp_path, {".claude/settings.json": json.dumps(
        {"hooks": {"SessionStart": [OWN]}}), "watermill.yaml": CONTRACT})
    (root / "projects.yaml").write_text(
        f"version: 1\nprojects:\n  - name: app\n    path: {app}\n    session_start_hook: true\n")
    assert main(["--root", str(root), "sync", "app", "--dry-run"]) == 0
    assert "SessionStart hook of its own" in capsys.readouterr().out


def test_validate_reports_no_drift_for_an_opted_in_project_that_was_synced(tmp_path):
    root = factory_with_offer(tmp_path)
    app, _ = make_project(tmp_path)
    sync.apply_plan(app, planned(root, app, session_start=True))
    assert sync.check(root, app, "app", session_start=True).clean
    assert not sync.check(root, app, "app").clean  # the registry no longer asks: it differs


def test_the_cli_local_sync_installs_it_and_drift_then_reports_the_project_clean(tmp_path, capsys):
    # The registry's opt-in must reach `sync --local` and the drift check alike, or a project
    # synced as asked would be reported as differing from canon.
    root = factory_with_offer(tmp_path)
    app, _ = make_project(tmp_path)
    git(app, "remote", "remove", "origin")  # --local is for a project with no remote
    (root / "projects.yaml").write_text(
        f"version: 1\nprojects:\n  - name: app\n    path: {app}\n    session_start_hook: true\n")
    assert main(["--root", str(root), "sync", "app", "--local"]) == 0
    assert settings_of(app)["hooks"]["SessionStart"] == OFFER["hooks"]["SessionStart"]
    capsys.readouterr()
    assert main(["--root", str(root), "drift"]) == 0
    assert "app DIFFERS" not in capsys.readouterr().out


# -- the registry key ---------------------------------------------------------


def _registry(tmp_path, line):
    (tmp_path / "projects.yaml").write_text(
        f"version: 1\nprojects:\n  - name: a\n    path: a\n{line}")
    return Registry.load(tmp_path)


def test_the_key_defaults_to_off_and_takes_a_boolean(tmp_path):
    assert _registry(tmp_path, "").projects[0].session_start_hook is False
    assert _registry(tmp_path, "    session_start_hook: true\n").projects[0].session_start_hook


@pytest.mark.parametrize("value", ["yes please", "1", "[true]"])
def test_a_key_that_is_not_a_boolean_is_refused(tmp_path, value):
    with pytest.raises(RegistryError, match="session_start_hook"):
        _registry(tmp_path, f"    session_start_hook: {value}\n")


def test_an_unknown_key_is_still_refused(tmp_path):
    with pytest.raises(RegistryError, match="session_start_hok"):
        _registry(tmp_path, "    session_start_hok: true\n")


# -- the hook command, run as Claude Code runs it ------------------------------

COMMAND = OFFER["hooks"]["SessionStart"][0]["hooks"][0]["command"]
BD_OBJECT = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "ctx"}}


def _exe(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/bin/sh\n{body}\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def _factory(folder: Path, *, setup=True, launcher=True, bin_=True, session=True):
    """A factory folder holding the real session-start.sh, a stand-in setup, a bin/watermill."""
    scripts = folder / "scripts"
    scripts.mkdir(parents=True)
    if session:
        for name in ("session-start.sh", "session_start_merge.py"):
            shutil.copy(REPO / "scripts" / name, scripts / name)
    if setup:
        _exe(scripts / "cloud-setup.sh", "echo 'canon drift: checked 1, all match canon' >&2")
    if bin_:
        _exe(folder / "bin" / "watermill", "exit 0")


def _run(tmp_path, root, command=COMMAND, **extra_env):
    standin = tmp_path / "standin"
    _exe(standin / "bd", 'printf "%s" "$BD_OUT"')
    bare = tmp_path / "bare-python"  # a python3 without PyYAML, as CI's
    for exe in ("python", "python3"):
        _exe(bare / exe, f'exec "{sys.executable}" -S "$@"')
    project = root / "app"
    project.mkdir(exist_ok=True)
    env = {**os.environ, "PATH": f"{bare}{os.pathsep}{standin}{os.pathsep}{os.environ['PATH']}",
           "BD_OUT": json.dumps(BD_OBJECT), "CLAUDE_PROJECT_DIR": str(project)}
    for k in ("PYTHONPATH", "PYTHONHOME", "CLAUDE_CODE_REMOTE", "CLOUD_SETUP_ROOT"):
        env.pop(k, None)
    env.update(extra_env)
    return subprocess.run(["bash", "-c", command], capture_output=True, text=True, env=env,
                          cwd=project, timeout=60)


def test_the_command_does_nothing_and_exits_0_when_the_factory_is_not_there(tmp_path):
    root = tmp_path / "home"
    _factory(root / "water-mill", session=False)  # no session-start.sh: not this factory
    _factory(root / "other", bin_=False)          # no bin/watermill: not a factory either
    (root / "plain").mkdir()
    proc = _run(tmp_path, root)
    assert (proc.returncode, proc.stdout, proc.stderr) == (0, "", "")


def test_the_command_runs_setup_then_bd_prime_as_one_json_object(tmp_path):
    root = tmp_path / "home"
    _factory(root / "water-mill")
    proc = _run(tmp_path, root)
    assert proc.returncode == 0
    obj = json.loads(proc.stdout)  # the whole of stdout
    assert obj["hookSpecificOutput"]["additionalContext"].startswith("ctx")
    assert "all match canon" in obj["hookSpecificOutput"]["additionalContext"]  # setup ran first


def test_the_folder_named_water_mill_is_tried_first_then_any_folder_by_its_files(tmp_path):
    root = tmp_path / "home"
    _factory(root / "aaa-first-by-name")
    _exe(root / "aaa-first-by-name" / "scripts" / "cloud-setup.sh", "echo 'canon drift: from aaa' >&2")
    _factory(root / "water-mill")
    assert "all match canon" in _run(tmp_path, root).stdout  # water-mill, not aaa
    shutil.rmtree(root / "water-mill")
    assert "from aaa" in _run(tmp_path, root).stdout  # no water-mill: found by its files


def test_cloud_setup_root_is_where_the_command_looks_when_it_is_set(tmp_path):
    root = tmp_path / "home"  # the project's own parent holds no factory
    root.mkdir()
    elsewhere = tmp_path / "elsewhere"
    _factory(elsewhere / "water-mill")
    assert _run(tmp_path, root).stdout == ""
    proc = _run(tmp_path, root, CLOUD_SETUP_ROOT=str(elsewhere))
    assert "all match canon" in json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]


def test_the_command_never_fails_a_session_start(tmp_path):
    root = tmp_path / "home"
    _factory(root / "water-mill")
    _exe(root / "water-mill" / "scripts" / "session-start.sh", "echo boom >&2; exit 7")
    assert _run(tmp_path, root).returncode == 0


def test_the_guard_that_ends_the_command_without_a_factory_is_what_keeps_it_quiet(tmp_path):
    # Mutation: with the guard removed the command runs `bash /scripts/session-start.sh`,
    # which does not exist, and fails; the guarded command exits 0.
    root = tmp_path / "home"
    root.mkdir()
    unguarded = COMMAND.replace('[ -n "$f" ] || exit 0; ', "").replace("; exit 0", "")
    assert unguarded != COMMAND
    assert _run(tmp_path, root).returncode == 0
    assert _run(tmp_path, root, unguarded).returncode != 0


def test_the_command_is_a_single_hook_entry_for_the_event():
    groups = OFFER["hooks"]["SessionStart"]
    assert len(groups) == 1 and len(groups[0]["hooks"]) == 1
    assert groups[0]["hooks"][0]["timeout"] == 600
