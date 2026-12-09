"""No synced file tells an agent to print a fixed "Generated with <a harness>" line.

The crew files are the same for every harness, so a fixed sentence naming one harness is
false in a run of another: the first real Codex run (2026-12-09, practice project) wrote a
pull request that ended with "Generated with Claude Code", copied from millstone's step 7.
The step now asks for the attribution line the agent's own harness gives, if any.

Seams: the text of everything under `canon/` and its rendered copies in `.claude/` and
`.agents/` (what an agent is told), as a pure function of (name, text) with a planted
offender; and millstone's step 7 (the one place the instruction lives), read as text.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CANON = ROOT / "canon"
RENDERED = [ROOT / ".claude" / "agents", ROOT / ".claude" / "skills", ROOT / ".agents" / "skills"]
MILLSTONE = CANON / "common" / ".claude" / "agents" / "millstone.md"

FIXED_LINE = re.compile(r"generated\s+with\b", re.I)
ROBOT = "\U0001F916"


def problems(name: str, text: str) -> list[str]:
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        if FIXED_LINE.search(line):
            found.append(f"{name}:{n}: a fixed 'generated with' line")
        if ROBOT in line:
            found.append(f"{name}:{n}: a fixed robot-emoji attribution line")
    return found


def files(*roots: Path):
    for root in roots:
        for path in sorted(root.rglob("*")):
            if path.is_file() and path.suffix in {".md", ".yaml", ".yml", ".sh", ".py", ".json"}:
                yield path


def test_a_planted_fixed_line_is_found():
    planted = "end the body with: `" + ROBOT + " Generated with [Claude Code](https://x)`\n"
    assert len(problems("planted", planted)) == 2
    assert problems("planted", "end the body with the attribution line your harness asks for\n") == []


def test_no_canon_file_or_rendered_copy_prints_a_fixed_attribution_line():
    found = []
    for path in files(CANON, *[r for r in RENDERED if r.is_dir()]):
        found += problems(str(path.relative_to(ROOT)), path.read_text(errors="replace"))
    assert found == []


def test_millstone_step_7_asks_for_the_harnesss_own_line_and_names_none():
    text = MILLSTONE.read_text()
    step = next(line for line in text.splitlines() if line.startswith("7. `cd \"$WT\" && gh pr create"))
    assert "attribution line your own harness" in step
    assert "if it gives none, add none" in step
    assert "Claude Code" not in step
