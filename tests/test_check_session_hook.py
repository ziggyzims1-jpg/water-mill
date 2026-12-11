"""`make guard` refuses a second SessionStart hook in one sentence (scripts/check_session_hook.py).

Plain `bd init` in the factory adds one (`bd prime --hook-json`). The five tests in
test_session_start_hook.py that guard the hook's shape stay strict on purpose; this
only says, ahead of them, what happened and what to type. Seams: the script as a
command (exit code, stdout) and `make guard` (the real Makefile, in a folder that
holds only what the guard reads). The commands it prints are brought to a green gate
in a built starter by tests/instance/test_init_script.py, with the real bd.

Each guard has its own planted case, and the same case with that guard removed goes
through: a guard no case needs is not a guard.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from gate_make import gate_make

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "check_session_hook.py"

ONE = {"hooks": {"SessionStart": [{"matcher": "", "hooks": [{"type": "command", "command": "x"}]}]}}
# the shape plain `bd init` 1.3.4 left, measured in a built starter
TWO = {"hooks": {"SessionStart": ONE["hooks"]["SessionStart"] + [
    {"matcher": "", "hooks": [{"type": "command", "command": "bd prime --hook-json"}]}]}}


def settings(tmp_path: Path, data) -> Path:
    path = tmp_path / "settings.json"
    path.write_text(data if isinstance(data, str) else json.dumps(data))
    return path


def run(script: Path, *args: str):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)


def test_one_session_start_hook_passes_silently(tmp_path):
    done = run(SCRIPT, str(settings(tmp_path, ONE)))
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


def test_a_second_hook_is_refused_in_one_sentence_that_names_what_to_type(tmp_path):
    done = run(SCRIPT, str(settings(tmp_path, TWO)))
    assert done.returncode == 1 and done.stderr == ""
    sentence, *commands = done.stdout.splitlines()
    assert sentence.startswith("guard: plain `bd init` added a second SessionStart hook")
    assert "`bd init --prefix water-mill --skip-hooks --skip-agents`" in sentence
    assert sentence.count(". ") == 0 and sentence.endswith(".")  # one sentence
    assert [c.strip() for c in commands] == [
        "git config --unset core.hooksPath",
        "git checkout HEAD~1 -- .claude/settings.json CLAUDE.md AGENTS.md",
        "git rm -rq .beads/hooks .codex .cursor .agents/skills/beads",
        "git commit -m 'undo plain bd init'",
    ]


def test_nothing_to_read_is_not_this_guards_to_report(tmp_path):
    for data in ("{not json", {}, {"hooks": {}}, {"hooks": {"SessionStart": "x"}}):
        assert run(SCRIPT, str(settings(tmp_path, data))).returncode == 0, data
    assert run(SCRIPT, str(tmp_path / "absent.json")).returncode == 0


def guard_folder(tmp_path: Path, data, makefile: str | None = None) -> Path:
    """What `make guard` reads: the Makefile, tests/, a .venv, the script and the settings."""
    root = tmp_path / "factory"
    (root / "tests").mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / ".claude").mkdir()
    (root / ".venv").symlink_to(REPO / ".venv")
    shutil.copy(SCRIPT, root / "scripts" / SCRIPT.name)
    (root / "Makefile").write_text(makefile if makefile is not None else (REPO / "Makefile").read_text())
    (root / ".claude" / "settings.json").write_text(json.dumps(data))
    return root


def guard(root: Path):
    return subprocess.run([gate_make(), "guard"], cwd=root, capture_output=True, text=True)


def test_make_guard_stops_on_a_second_hook_and_passes_on_one(tmp_path):
    red = guard(guard_folder(tmp_path / "two", TWO))
    assert red.returncode != 0 and "guard: plain `bd init` added a second SessionStart hook" in red.stdout
    assert "guard: ok" not in red.stdout
    green = guard(guard_folder(tmp_path / "one", ONE))
    assert green.returncode == 0 and "guard: ok" in green.stdout


def test_the_same_case_goes_through_when_the_guard_line_is_removed(tmp_path):
    makefile = (REPO / "Makefile").read_text()
    kept = [ln for ln in makefile.splitlines(True) if "check_session_hook.py" not in ln]
    assert len(kept) == len(makefile.splitlines(True)) - 1
    done = guard(guard_folder(tmp_path, TWO, "".join(kept)))
    assert done.returncode == 0 and "guard: ok" in done.stdout
