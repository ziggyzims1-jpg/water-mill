"""`make doctor` in a built starter, on a machine whose only agent command is `codex`.

The Makefile's `doctor` target passes `--agent $(AGENT)` (`claude` unless
`make doctor AGENT=codex` is typed), so a person with no `claude` command is not
refused on the tooling check for lack of it. Doctor only LOOKS for the command
on PATH (`shutil.which`); nothing here runs Codex, and a pass proves only that
the check looked.

Seam: `make doctor`, the command a person types, in a built starter with the
practice project registered; the line `doctor` prints for its tooling check is
what is read. The PATH is a CI runner's (no bd, claude, codex): a stand-in `codex`
(an empty executable) is added by name where a test wants one, and a stand-in `bd`,
because the tooling check also looks for the queue's command. The make is the one
the gate runs (`gate_make`), never `gmake` by assumption: CI has `make`.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
from gate_make import gate_make
from runner_path import AGENTS_AND_BD, hide

from watermill import starter

REPO_ROOT = Path(__file__).resolve().parents[2]
DROP = ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "WATERMILL_MAKE", "AGENT")


def _stand_in(folder: Path, name: str) -> Path:
    folder.mkdir(parents=True)
    (folder / name).write_text("")           # an empty executable: found, never run
    (folder / name).chmod(0o755)
    return folder


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    base = tmp_path_factory.mktemp("doctor")
    root = base / "water-mill"
    starter.build(REPO_ROOT, root)
    (root / ".venv").mkdir()
    for entry in (REPO_ROOT / ".venv").iterdir():
        (root / ".venv" / entry.name).symlink_to(entry)
    path = hide(os.environ["PATH"], AGENTS_AND_BD, tmp_path_factory.mktemp("runner-path"))
    env = {k: v for k, v in os.environ.items() if k not in DROP and not k.startswith("GIT_")}
    home = base / "home"
    home.mkdir()
    env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), PATH=path)
    made = subprocess.run(["bash", str(root / "scripts/make-example.sh"), str(base / "example")],
                          cwd=root, env=env, capture_output=True, text=True)
    assert made.returncode == 0, made.stdout + made.stderr
    added = subprocess.run([str(root / ".venv/bin/python"), "bin/watermill", "add", "example",
                            "../example", "--no-sync"], cwd=root, env=env,
                           capture_output=True, text=True)
    assert added.returncode == 0, added.stdout + added.stderr
    return {"root": root, "env": env, "path": path, "make": gate_make(),
            "codex": _stand_in(base / "codex-bin", "codex"),
            "claude": _stand_in(base / "claude-bin", "claude"),
            "bd": _stand_in(base / "bd-bin", "bd")}


def make_doctor(world, *args: str, on_path: tuple[Path, ...] = ()):
    # The tooling check also looks for the queue's own command (bd): present, never run.
    env = dict(world["env"], PATH=os.pathsep.join(
        [*map(str, on_path), str(world["bd"]), world["path"]]))
    return subprocess.run([world["make"], "doctor", *args], cwd=world["root"], env=env,
                          capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)


def tooling(done) -> str:
    lines = [line for line in (done.stdout + done.stderr).splitlines() if "tooling" in line]
    assert len(lines) == 1, done.stdout + done.stderr
    return lines[0]


def test_agent_codex_with_only_a_stand_in_codex_passes_the_tooling_check(world):
    done = make_doctor(world, "AGENT=codex", on_path=(world["codex"],))
    assert "--agent codex" in done.stdout
    assert "[    ok] tooling" in tooling(done), done.stdout + done.stderr
    assert "REFUSE" not in tooling(done)


def test_plain_make_doctor_still_looks_for_claude_and_refuses_without_it(world):
    done = make_doctor(world, on_path=(world["codex"],))
    assert "[REFUSE] tooling" in tooling(done) and "missing: claude" in tooling(done)
    assert done.returncode != 0


def test_plain_make_doctor_with_claude_passes_the_tooling_check(world):
    done = make_doctor(world, on_path=(world["claude"],))
    assert "[    ok] tooling" in tooling(done), done.stdout + done.stderr


def test_agent_codex_without_codex_refuses_naming_codex(world):
    done = make_doctor(world, "AGENT=codex", on_path=(world["claude"],))
    assert "missing: codex" in tooling(done)
    assert done.returncode != 0


def test_a_shell_variable_named_agent_does_not_change_what_doctor_looks_for(world):
    world_env = dict(world["env"], AGENT="codex")
    done = make_doctor(dict(world, env=world_env), on_path=(world["codex"],))
    assert "missing: claude" in tooling(done)
    assert done.returncode != 0
