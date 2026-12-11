#!/usr/bin/env python3
"""Refuse a second SessionStart hook, in one sentence that says what to type.

`make guard` runs this first. Plain `bd init`, typed in the factory, adds a second
SessionStart hook (`bd prime --hook-json`) to .claude/settings.json, rewrites CLAUDE.md
and AGENTS.md and writes .codex/, .cursor/, .agents/skills/beads/ and .beads/hooks/,
then commits them. The factory's own hook already runs `bd prime`, and the tests in
tests/test_session_start_hook.py that guard the hook's shape fail on a second one on
purpose (two hooks for one event may run in parallel), so the gate stays strict. This
only turns those five failures into one sentence, ahead of them.

The commands are the ones that brought a built starter back to a green gate after
plain `bd init` and its commit (HEAD~1 is the commit before bd's). They keep `.beads/`,
the task list itself. docs/START-HERE.md carries the same lines; a test compares them.

Usage: check_session_hook.py [settings.json]   (default .claude/settings.json)
Exit 0: fine, or nothing to read. Exit 1: a second hook, with the sentence on stdout.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

UNDO = (
    "git config --unset core.hooksPath",
    "git checkout HEAD~1 -- .claude/settings.json CLAUDE.md AGENTS.md",
    "git rm -rq .beads/hooks .codex .cursor .agents/skills/beads",
    "git commit -m 'undo plain bd init'",
)
FLAGS = "bd init --prefix water-mill --skip-hooks --skip-agents"


def sentence() -> str:
    return (
        "guard: plain `bd init` added a second SessionStart hook, which the gate refuses "
        "because the factory's own hook already runs `bd prime`; if bd's commit is the "
        "latest one, undo it with the commands below (your task list in .beads/ stays), "
        f"and in the factory type `{FLAGS}` instead."
    )


def main(argv: list[str]) -> int:
    path = Path(argv[1] if len(argv) > 1 else ".claude/settings.json")
    try:
        groups = json.loads(path.read_text())["hooks"]["SessionStart"]
    except (OSError, ValueError, KeyError, TypeError):
        return 0  # nothing to read: the tests of the hook's shape say what is wrong
    if not isinstance(groups, list) or len(groups) < 2:
        return 0
    print(sentence())
    for line in UNDO:
        print(f"  {line}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
