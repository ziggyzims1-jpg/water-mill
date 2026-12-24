"""The crew's recall step: by file first, then by words, and one meaning of `CELL`.

Seam: the text of the four canon crew files and their rendered copies (what an agent is
told), and the command line's own parser on the commands that text holds.
"""
from __future__ import annotations

import re
import shlex
from pathlib import Path

import pytest

from watermill import cli

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = (ROOT / "canon" / "common" / ".claude" / "agents", ROOT / ".claude" / "agents")
CREW = ("millstone", "bolter", "sluice", "tailrace")
#: The roles whose step asks the graph before the work, and how each asks by file.
BY_FILE = {"millstone": "--path", "bolter": "--diff", "sluice": "--diff"}
CELL = re.compile(r"`CELL` is .*?leave `--cell` out\.")


def _text(folder: Path, role: str) -> str:
    return (folder / f"{role}.md").read_text()


def _step(folder: Path, role: str) -> str:
    """The one line of `role`'s file that is its recall step."""
    (line,) = [x for x in _text(folder, role).splitlines() if "**Recall before you " in x]
    return line


def test_cell_is_the_registry_name_in_the_same_words_in_all_four():
    said = [CELL.findall(_text(folder, role)) for folder in FOLDERS for role in CREW]
    assert all(len(found) == 1 for found in said), said
    (sentence,) = {found[0] for found in said}
    for part in ("`$WM/projects.yaml`", "whose `path` is `$REPO`", "`$WM/bin/watermill projects`",
                 "`''` for water-mill itself, where you add `--factory-only` to every `recall`"):
        assert part in sentence


def test_no_crew_file_calls_cell_the_directory_name():
    assert [(folder, role) for folder in FOLDERS for role in CREW
            if "directory name" in _text(folder, role)] == []


@pytest.mark.parametrize("folder", FOLDERS, ids=["canon", "rendered"])
@pytest.mark.parametrize("role, flag", BY_FILE.items())
def test_the_step_asks_by_file_before_it_asks_by_words(folder, role, flag):
    step = _step(folder, role)
    by_file, by_words = step.index(f"watermill recall {flag} "), step.index('watermill recall "<')
    assert by_file < by_words
    assert "Only if that returns nothing or fails" in step[by_file:by_words]


@pytest.mark.parametrize("role", BY_FILE)
def test_every_recall_command_in_the_step_is_one_the_command_line_takes(role):
    commands = re.findall(r"`\$WM/bin/watermill recall ([^`]+)`", _step(FOLDERS[0], role))
    assert len(commands) == 2
    for command in commands:
        args = cli.build_parser().parse_args(["recall", *shlex.split(command)])
        assert args.cell == "$CELL"
        # the same command as water-mill itself runs it: a blank cell and the flag
        own = cli.build_parser().parse_args(["recall", *shlex.split(command), "--factory-only"])
        assert own.factory_only
        if args.diff:
            assert args.repo == "$REPO" and ".." in args.diff
