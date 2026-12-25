"""Plain `bd init` in the factory when git has no name and email, with the REAL bd.

bd then stages its files and commits none, so the block that undoes plain `bd init`
refuses. The guide's way back for that is a second block, run first; this runs both as the
built starter's guide gives them. The guards of that block are planted one by one in
tests/test_check_session_hook.py, without bd. The whole starter gate after the way back was
run by hand, so this carries no second one.

In a folder with no commit at all there is nothing to go back to, and the guide says to
start again from the download: here only that both blocks stop and change nothing.
"""

from __future__ import annotations

import os
import subprocess

import pytest
from gate_make import gate_make
from runner_path import AGENTS_AND_BD, hide
from test_check_session_hook import UNCOMMITTED_LEAD_IN, guide_block
from test_init_script import DROP, HAVE_BD, build, example_bd, lend_venv, out

#: A file of the person's in a folder bd also writes to: `bd init` stages it with its own.
OWN = ".codex/mine.toml"

needs_bd = pytest.mark.skipif(not HAVE_BD, reason="needs the real bd")


def no_identity_env(base, home):
    """A first-run PATH plus a folder holding only bd, an empty home, and no identity for git."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and k not in (*DROP, "EMAIL")}
    env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), GIT_CONFIG_NOSYSTEM="1",
               BD_DOLT_AUTO_PUSH="false", BD_DISABLE_METRICS="1")
    env["PATH"] = os.pathsep.join([*map(str, example_bd(base)[1]),
                                   hide(os.environ["PATH"], AGENTS_AND_BD, base / "hidden")])
    home.mkdir()
    # Without this git may make up an address from the host name, and bd would commit.
    (home / ".gitconfig").write_text("[user]\n\tuseConfigOnly = true\n")
    return env


def factory(base, *, first_commit: bool):
    """A built starter in git with no name and email, then plain `bd init`."""
    root, home = build(base), base / "home"
    lend_venv(root)
    env = no_identity_env(base, home)

    def sh(*argv, timeout=300):
        return subprocess.run(list(argv), cwd=root, env=env, capture_output=True, text=True, timeout=timeout)

    steps = [["init", "-q", "-b", "main"], ["add", "-A"]]
    if first_commit:
        steps.append(["-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "initial"])
    for args in steps:
        done = sh("git", *args)
        assert done.returncode == 0, out(done)
    (root / OWN).parent.mkdir()
    (root / OWN).write_text("mine = 1\n")
    init = sh("bd", "init", "--prefix", "water-mill")
    assert init.returncode == 0, out(init)
    text = (root / "docs/START-HERE.md").read_text()
    return root, sh, init, guide_block(text, UNCOMMITTED_LEAD_IN), guide_block(text)


@needs_bd
def test_the_guides_two_blocks_bring_back_a_factory_where_bd_could_not_commit(tmp_path_factory):
    root, sh, init, commit_block, undo_block = factory(
        tmp_path_factory.mktemp("bd-no-identity"), first_commit=True)

    def subjects():
        return sh("git", "log", "--format=%s").stdout.splitlines()

    assert "failed to commit beads files" in init.stdout + init.stderr
    assert subjects() == ["initial"]
    guard = sh(gate_make(), "guard")
    assert guard.returncode != 0 and "START-HERE.md, section 7" in guard.stdout, out(guard)
    assert sh("bash", "-c", undo_block).returncode == 1  # the latest commit is not bd's
    own_staged = sh("bash", "-c", commit_block)
    assert own_staged.returncode == 1 and own_staged.stdout == (
        f"stopped, nothing changed: also staged, and not written by bd init: {OWN}\n"), out(own_staged)
    assert sh("git", "rm", "-q", "--cached", OWN).returncode == 0
    unnamed = sh("bash", "-c", commit_block)  # still no name: git refuses the commit
    assert "tell me who you are" in unnamed.stderr and subjects() == ["initial"], out(unnamed)

    for args in (["user.name", "t"], ["user.email", "t@example.invalid"]):
        assert sh("git", "config", *args).returncode == 0
    for block in (commit_block, undo_block):
        done = sh("bash", "-c", block)
        assert done.returncode == 0, out(done)

    guard = sh(gate_make(), "guard")
    assert guard.returncode == 0 and "guard: ok" in guard.stdout, out(guard)
    python = str(root / ".venv/bin/python")
    hook_tests = sh(python, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_session_start_hook.py")
    assert hook_tests.returncode == 0, hook_tests.stdout[-2000:]
    validate = sh(python, "bin/watermill", "validate")
    assert validate.returncode == 0 and "water-mill: synced files match canon" in validate.stdout, out(validate)
    listed = sh("bd", "list")
    assert listed.returncode == 0, out(listed)
    assert (root / ".beads/config.yaml").is_file() and not (root / ".beads/hooks").exists()
    assert sh("git", "config", "--local", "--get", "core.hooksPath").returncode == 1
    assert sh("git", "status", "--short", "-uall").stdout == f"?? {OWN}\n"  # still there, not committed


@needs_bd
def test_with_no_commit_at_all_both_blocks_stop_and_change_nothing(tmp_path_factory):
    _, sh, init, commit_block, undo_block = factory(
        tmp_path_factory.mktemp("bd-no-commit"), first_commit=False)
    assert "failed to commit beads files" in init.stdout + init.stderr
    before = sh("git", "status", "--short").stdout
    first = sh("bash", "-c", commit_block)
    assert first.returncode == 1 and first.stdout.startswith(
        "stopped, nothing changed: this folder has no commit yet"), out(first)
    assert sh("bash", "-c", undo_block).returncode != 0
    assert sh("git", "status", "--short").stdout == before
    assert sh("git", "rev-parse", "-q", "--verify", "HEAD").returncode != 0
