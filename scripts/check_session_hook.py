#!/usr/bin/env python3
"""Refuse a second SessionStart hook, in one sentence that says what to type.

`make guard` runs this first. Plain `bd init`, typed in the factory, adds a second
SessionStart hook (`bd prime --hook-json`) to .claude/settings.json, rewrites CLAUDE.md
and AGENTS.md, writes .codex/, .cursor/, .agents/skills/beads/ and .beads/hooks/, points
git's core.hooksPath at .beads/hooks, then commits the files. The factory's own hook
already runs `bd prime`, and the tests in tests/test_session_start_hook.py that guard
the hook's shape fail on a second one on purpose (two hooks for one event may run in
parallel), so the gate stays strict. This only turns those five failures into one
sentence, ahead of them.

BLOCK is the way back that brought a built starter to a green gate after plain
`bd init` and its commit. It keeps `.beads/`, the task list itself. It stops by itself
on a failure (`set -eu`), applies only while the latest commit is bd's own (on a later
commit of the person's, `HEAD~1` would throw away their own changes to those three
files), and removes core.hooksPath only when it points at bd's folder. docs/START-HERE.md
carries the same block; tests/test_check_session_hook.py holds the two together and runs
the guide's text with plain bash. Where git had no name and email, bd stages its files and
commits none; the guide has a second block for that, which commits them first.

Usage: check_session_hook.py [settings.json]   (default .claude/settings.json)
Exit 0: fine, or nothing to read. Exit 1: a second hook, with the sentence on stdout.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

#: The condition the block checks, in the words the guide uses too.
CONDITION = "the latest commit is bd's own (its subject starts with `bd init:`)"
FLAGS = "bd init --prefix water-mill --skip-hooks --skip-agents"
BLOCK = r"""set -eu
cd "$(git rev-parse --show-toplevel)"
case "$(git log -1 --format=%s)" in
  'bd init:'*) ;;
  *) echo "stopped, nothing changed: the latest commit is not bd's own" \
       "(its subject does not start with 'bd init:')"
     exit 1 ;;
esac
git checkout HEAD~1 -- .claude/settings.json CLAUDE.md AGENTS.md
git rm -rq .beads/hooks .codex .cursor .agents/skills/beads
hooks="$(git config --local --default '' --get core.hooksPath)"
case "$hooks" in
  '') ;;
  .beads/hooks | "$PWD/.beads/hooks") git config --local --unset core.hooksPath ;;
  *) echo "left alone: core.hooksPath is $hooks, which is not bd's .beads/hooks" ;;
esac
git commit -m 'undo plain bd init'
"""


def sentence() -> str:
    return (
        "guard: plain `bd init` added a second SessionStart hook, which the gate refuses "
        "because the factory's own hook already runs `bd prime`; the commands below undo it "
        f"and keep your task list in .beads/, and they apply only if {CONDITION}, "
        "which they check first (run them in `bash`; if bd could not commit, START-HERE.md, "
        "section 7, says what to do first); in the factory type "
        f"`{FLAGS}` instead."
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
    print(BLOCK, end="")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
