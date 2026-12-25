"""Canon drift, reported where nobody has to remember to look (water-mill-1oi).

Three things are pinned here, all by running the real thing and reading what it
printed and how it exited:

  * `watermill drift`, the quiet report: one line per drifted project naming the
    `watermill sync <name>` that fixes it, and one summary line saying how many
    checkouts were checked and which were not, so a check that did not run cannot
    look like a clean one;
  * `watermill validate`, which now names a registered project whose checkout is
    absent instead of saying nothing, with its exit code unchanged;
  * `scripts/cloud-setup.sh` and `scripts/sync-factory.sh`, which print that
    report at session start without ever failing, hanging, or writing a byte to
    the stdout that `bd prime --hook-json` shares.

The factory is a temp copy of the real package, bin and scripts beside a
temp canon, so no test reads or touches a sibling checkout of the machine.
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

from watermill import sync
from watermill.cli import main

REPO = Path(__file__).resolve().parent.parent
AGENT = "---\nname: x\n---\n\nbody\n"


def contract(name: str) -> str:
    return f"version: 1\nname: {name}\ncommands:\n  gate: make verify\ngit:\n  base_branch: main\n"


def _projects_yaml(names_and_paths, vendored) -> str:
    out = "version: 1\nprojects:\n"
    for name, path in names_and_paths:
        out += f"  - name: {name}\n    path: {path}\n"
        if name in vendored:
            out += f"    contract: projects/{name}.yaml\n"
    return out


def build_world(tmp_path, present=("app",), absent=("gone",)):
    """<parent>/water-mill (real code, temp canon) beside the checkouts in `present`.

    `absent` projects are registered with a vendored contract and no checkout.
    """
    parent = tmp_path / "parent"
    wm = parent / "water-mill"
    shutil.copytree(REPO / "watermill", wm / "watermill",
                    ignore=shutil.ignore_patterns("__pycache__"))
    (wm / "bin").mkdir()
    shutil.copy(REPO / "bin" / "watermill", wm / "bin" / "watermill")
    shutil.copytree(REPO / "scripts", wm / "scripts")
    agents = wm / "canon/common/.claude/agents"
    agents.mkdir(parents=True)
    (agents / "crew.md").write_text(AGENT)
    (wm / "projects").mkdir()
    entries = []
    for name in present:
        app = parent / name
        (app / ".claude/agents").mkdir(parents=True)
        (app / "watermill.yaml").write_text(contract(name))
        entries.append((name, f"../{name}"))
    for name in absent:
        (wm / "projects" / f"{name}.yaml").write_text(contract(name))
        entries.append((name, f"../{name}"))
    (wm / "projects.yaml").write_text(_projects_yaml(entries, absent))
    # tracked in the real factory; `review` refuses without it
    (wm / "knowledge").mkdir()
    (wm / "knowledge" / "findings.jsonl").write_bytes(b"")
    for target in [wm, *(parent / n for n in present)]:
        sync.apply_plan(target, sync.make_plan(wm, sync.fs_reader(target), "project"))
    # The venv `make install` populates, which has the dependencies (and exists,
    # so cloud-setup.sh never runs make)...
    for exe in ("python", "python3"):
        _sh(wm / ".venv" / "bin" / exe, f'exec "{sys.executable}" "$@"')
    # ...and first on PATH a python3 that lacks them, like CI's interpreter
    # outside .venv or any machine whose system python never got PyYAML. A
    # script that runs the report with it instead of .venv's says NOT RUN at
    # every session start: CI went red on exactly that (water-mill-1oi review).
    bare = tmp_path / "bare-python"
    for exe in ("python", "python3"):
        _sh(bare / exe, f'exec "{sys.executable}" -S "$@"')
    home = tmp_path / "home"
    home.mkdir()
    env = {**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config"),
           "PATH": f"{bare}{os.pathsep}{os.environ['PATH']}"}
    for k in ("CLAUDE_CODE_REMOTE", "CLAUDE_ENV_FILE", "BD_DOLT_AUTO_PUSH", "BEADS_DIR",
              "PYTHONPATH", "PYTHONHOME"):
        env.pop(k, None)
    return {"parent": parent, "wm": wm, "env": env, "bare": bare}


def _sh(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"#!/bin/sh\n{body}\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


def add_crew(world, names):
    """More crew files in the temp canon, so a list can be longer than three."""
    for name in names:
        (world["wm"] / f"canon/common/.claude/agents/{name}.md").write_text(AGENT)


def drift_one(world, name="app"):
    (world["parent"] / name / ".claude/agents/crew.md").write_text("edited here\n")


def run_drift(world):
    return subprocess.run(
        [sys.executable, str(world["wm"] / "bin" / "watermill"), "drift"],
        capture_output=True, text=True, env=world["env"], timeout=60)


def run_sync_factory(world, **env):
    return subprocess.run(
        ["bash", str(world["wm"] / "scripts" / "sync-factory.sh"), str(world["wm"])],
        capture_output=True, text=True, env={**world["env"], **env}, timeout=60)


def run_cloud_setup(world, **env):
    return subprocess.run(
        ["bash", str(world["wm"] / "scripts" / "cloud-setup.sh"), "--force"],
        capture_output=True, text=True, cwd=world["parent"],
        env={**world["env"], **env}, timeout=300)


# -- the quiet report --------------------------------------------------------


def test_every_checkout_matching_prints_one_summary_line_with_the_count(tmp_path):
    w = build_world(tmp_path, present=("app", "other"), absent=())
    proc = run_drift(w)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.splitlines() == ["canon drift: checked 3, all match canon"]


def test_a_drifted_sibling_gets_a_line_naming_the_sync_that_fixes_it(tmp_path):
    w = build_world(tmp_path, present=("app", "drifty"), absent=())
    drift_one(w, "drifty")
    proc = run_drift(w)
    assert proc.returncode == 0, proc.stderr  # a warning, never a gate
    assert proc.stdout.splitlines() == [
        "canon drift: drifty DIFFERS from canon: .claude/agents/crew.md (watermill sync drifty)",
        "canon drift: checked 3, 1 differ",
    ]


def test_an_absent_checkout_is_counted_and_named_not_skipped(tmp_path):
    w = build_world(tmp_path)  # app present, gone absent
    proc = run_drift(w)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.splitlines() == [
        "canon drift: checked 2, all match canon; not checked (no checkout): gone"]


def test_a_missing_copy_counts_as_drift(tmp_path):
    w = build_world(tmp_path, absent=())
    (w["parent"] / "app/.claude/agents/crew.md").unlink()
    proc = run_drift(w)
    assert "app DIFFERS from canon: .claude/agents/crew.md (missing) (watermill sync app)" in proc.stdout


def missing_drift_line(tmp_path, missing, edited=(), hook=False):
    """The quiet report's line for an app holding eight crew files, after it loses
    `missing` of them and `edited` are changed; with `hook`, its own settings.json
    also names a script that is not there."""
    w = build_world(tmp_path, absent=())
    add_crew(w, "abcdefg")
    for target in (w["wm"], w["parent"] / "app"):
        sync.apply_plan(target, sync.make_plan(w["wm"], sync.fs_reader(target), "project"))
    app = w["parent"] / "app"
    for name in missing:
        (app / f".claude/agents/{name}.md").unlink()
    for name in edited:
        (app / f".claude/agents/{name}.md").write_text("edited here\n")
    if hook:
        (app / ".claude/settings.json").write_text(json.dumps({"hooks": {"Stop": [{"hooks": [
            {"type": "command", "command": "$CLAUDE_PROJECT_DIR/gone.sh"}]}]}}))
    proc = run_drift(w)
    assert proc.returncode == 0, proc.stderr
    (line,) = [x for x in proc.stdout.splitlines() if "DIFFERS" in x]
    return line


SHORT = ("canon drift: app DIFFERS from canon: 4 files missing (first three: "
         ".claude/agents/a.md, .claude/agents/b.md, .claude/agents/c.md)")


def test_the_quiet_report_gives_four_missing_files_as_a_count_and_three_names(tmp_path):
    assert missing_drift_line(tmp_path, "abcd") == SHORT + " (watermill sync app)"


def test_the_quiet_report_names_three_missing_files_in_full(tmp_path):
    assert missing_drift_line(tmp_path, "abc") == (
        "canon drift: app DIFFERS from canon: .claude/agents/a.md (missing), "
        ".claude/agents/b.md (missing), .claude/agents/c.md (missing) (watermill sync app)")


def test_the_quiet_report_keeps_the_full_list_when_one_file_is_edited(tmp_path):
    assert missing_drift_line(tmp_path, "abc", edited="d") == (
        "canon drift: app DIFFERS from canon: .claude/agents/a.md (missing), "
        ".claude/agents/b.md (missing), .claude/agents/c.md (missing), "
        ".claude/agents/d.md (watermill sync app)")


def test_the_short_form_keeps_a_missing_hook_file_in_full(tmp_path):
    assert missing_drift_line(tmp_path, "abcd", hook=True) == (
        SHORT + ", settings hook points at a missing file: gone.sh (watermill sync app)")


# -- validate names what it could not check ------------------------------------


def test_validate_names_a_registered_project_whose_checkout_is_absent(tmp_path, capsys):
    w = build_world(tmp_path)
    code = main(["--root", str(w["wm"]), "validate"])
    out = capsys.readouterr().out
    assert code == 0
    assert f"gone: NOT CHECKED against canon (no checkout at {w['parent'] / 'gone'})" in out
    assert "app: synced files match canon" in out


def test_the_not_checked_line_does_not_change_the_exit_code(tmp_path, capsys):
    w = build_world(tmp_path)
    assert main(["--root", str(w["wm"]), "validate"]) == 0
    drift_one(w)
    assert main(["--root", str(w["wm"]), "validate"]) == 1
    assert "NOT CHECKED against canon (no checkout at" in capsys.readouterr().out


# -- the interpreter the scripts launch it with -----------------------------------


def test_the_python3_first_on_path_cannot_run_the_report(tmp_path):
    """The premise of every script test below: only .venv's interpreter can run it,
    so a script that does not launch the report with .venv's gets NOT RUN there."""
    w = build_world(tmp_path)
    bare = subprocess.run(
        [str(w["wm"] / "bin" / "watermill"), "drift"],
        capture_output=True, text=True, env=w["env"], timeout=60)
    assert bare.returncode != 0 and "No module named 'yaml'" in bare.stderr, bare
    venv = subprocess.run(
        [str(w["wm"] / "bin" / "watermill"), "drift"], capture_output=True, text=True,
        env={**w["env"], "PATH": f"{w['wm'] / '.venv' / 'bin'}{os.pathsep}{w['env']['PATH']}"},
        timeout=60)
    assert venv.returncode == 0 and venv.stdout.startswith("canon drift: checked"), venv


def test_sync_factory_runs_the_lag_report_with_the_venv_interpreter(tmp_path):
    w = build_world(tmp_path)
    proc = run_sync_factory(w)
    assert proc.returncode == 0
    assert proc.stdout == ""
    # what `review --lag` prints in this world (app has no handoff folder); a lag report
    # launched with the bare python3 fails, and lag() then says NOT RUN instead
    assert "Checkout not found, so not checked: gone" in proc.stderr, proc.stderr
    assert "No handoff folder brain/handoffs/mill, so not checked: app" in proc.stderr, proc.stderr


def test_sync_factory_says_why_the_lag_report_refused(tmp_path):
    """A refusal is an answer: dropping it would read as "nothing lagging"."""
    w = build_world(tmp_path)
    (w["wm"] / "knowledge" / "findings.jsonl").unlink()
    proc = run_sync_factory(w)
    assert proc.returncode == 0
    assert proc.stdout == ""
    assert f"refused: no findings file at {w['wm'] / 'knowledge' / 'findings.jsonl'}" in proc.stderr
    assert "canon drift: checked 2" in proc.stderr  # and the drift report still runs


# -- sync-factory.sh -----------------------------------------------------------


def test_sync_factory_prints_the_drift_line_on_stderr_and_nothing_on_stdout(tmp_path):
    w = build_world(tmp_path)
    drift_one(w)
    proc = run_sync_factory(w)
    assert proc.returncode == 0
    assert proc.stdout == ""
    assert "canon drift: app DIFFERS from canon: .claude/agents/crew.md (watermill sync app)" in proc.stderr
    assert "canon drift: checked 2, 1 differ; not checked (no checkout): gone" in proc.stderr


def test_sync_factory_with_every_copy_matching_prints_the_one_summary_line(tmp_path):
    w = build_world(tmp_path, absent=())
    proc = run_sync_factory(w)
    assert proc.returncode == 0
    assert proc.stdout == ""
    # `review --lag` may add its own lines; the drift report is exactly one
    assert [ln for ln in proc.stderr.splitlines() if ln.startswith("canon drift")] == [
        "canon drift: checked 2, all match canon"]


@pytest.mark.parametrize("how", ["fails", "missing", "garbage"])
def test_sync_factory_survives_a_broken_watermill(tmp_path, how):
    w = build_world(tmp_path)
    cli = w["wm"] / "bin" / "watermill"
    if how == "missing":
        cli.unlink()
    elif how == "fails":
        cli.write_text("#!/bin/sh\necho oops\nexit 7\n")
    else:
        cli.write_text("#!/bin/sh\nprintf 'half a line'\nexit 0\n")
    proc = run_sync_factory(w)
    assert proc.returncode == 0
    assert proc.stdout == ""
    # a report that could not run says so: silence would read as "nothing to report"
    said = [ln for ln in proc.stderr.splitlines() if ln.startswith("canon drift")]
    assert len(said) == 1 and said[0].startswith("canon drift: NOT RUN"), proc.stderr
    lag = [ln for ln in proc.stderr.splitlines() if ln.startswith("lag report")]
    assert lag == ([f"lag report: NOT RUN (watermill review --lag exited 7); run {cli} "
                    "review --lag by hand"] if how == "fails" else []), proc.stderr


def test_a_failing_report_still_shows_what_it_printed_before_it_failed(tmp_path):
    w = build_world(tmp_path)
    cli = w["wm"] / "bin" / "watermill"
    cli.write_text("#!/bin/sh\necho 'canon drift: app DIFFERS from canon: x (watermill sync app)'\nexit 1\n")
    proc = run_sync_factory(w)
    assert proc.returncode == 0
    assert proc.stdout == ""
    assert [ln for ln in proc.stderr.splitlines() if ln.startswith("canon drift")] == [
        "canon drift: app DIFFERS from canon: x (watermill sync app)",
        f"canon drift: NOT RUN to the end (watermill drift exited 1); run {cli} drift by hand",
    ]


def test_sync_factory_stays_inside_its_watchdog_when_the_report_hangs(tmp_path):
    w = build_world(tmp_path)
    cli = w["wm"] / "bin" / "watermill"
    cli.write_text("#!/bin/sh\nsleep 60\n")
    cli.chmod(0o755)
    started = time.monotonic()
    proc = run_sync_factory(w, SYNC_FACTORY_TIMEOUT="2")
    assert proc.returncode == 0
    assert proc.stdout == ""
    assert time.monotonic() - started < 15
    assert [ln for ln in proc.stderr.splitlines() if ln.startswith("canon drift")] == [
        "canon drift: NOT RUN (no report within sync-factory's 2s)"]


# -- cloud-setup.sh ----------------------------------------------------------------

needs_bd = pytest.mark.skipif(shutil.which("bd") is None, reason="needs real bd")


@needs_bd
def test_cloud_setup_names_a_drifted_sibling_on_stderr_and_nothing_on_stdout(tmp_path):
    w = build_world(tmp_path)
    drift_one(w)
    proc = run_cloud_setup(w)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == ""
    assert "canon drift: app DIFFERS from canon: .claude/agents/crew.md (watermill sync app)" in proc.stderr
    assert proc.stderr.rstrip().splitlines()[-2:][0].startswith("canon drift: ")


@needs_bd
def test_cloud_setup_with_every_copy_matching_prints_the_one_summary_line(tmp_path):
    w = build_world(tmp_path, absent=())
    proc = run_cloud_setup(w)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == ""
    assert [ln for ln in proc.stderr.splitlines() if ln.startswith("canon drift")] == [
        "canon drift: checked 2, all match canon"]


@needs_bd
@pytest.mark.parametrize("how", ["fails", "missing"])
def test_cloud_setup_never_fails_because_of_a_broken_watermill(tmp_path, how):
    w = build_world(tmp_path)
    cli = w["wm"] / "bin" / "watermill"
    if how == "missing":
        cli.unlink()
    else:
        cli.write_text("#!/bin/sh\nexit 7\n")
    proc = run_cloud_setup(w)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == ""
    said = [ln for ln in proc.stderr.splitlines() if ln.startswith("canon drift")]
    assert len(said) == 1 and said[0].startswith("canon drift: NOT RUN"), proc.stderr


@needs_bd
def test_cloud_setup_bounds_a_hanging_report_and_says_it_did_not_run(tmp_path):
    w = build_world(tmp_path)
    cli = w["wm"] / "bin" / "watermill"
    cli.write_text("#!/bin/sh\nsleep 120\n")
    cli.chmod(0o755)
    started = time.monotonic()
    proc = run_cloud_setup(w, CLOUD_SETUP_DRIFT_TIMEOUT="2")
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == ""
    assert time.monotonic() - started < 60
    said = [ln for ln in proc.stderr.splitlines() if ln.startswith("canon drift")]
    assert said == [
        f"canon drift: NOT RUN to the end (watermill drift exited 124); run {cli} drift by hand"]
