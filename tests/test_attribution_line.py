"""No synced file tells an agent to print a fixed "Generated with <a harness>" line.

The crew files are the same for every harness, so a fixed sentence naming one harness is
false in a run of another. Millstone's step 7 used to end every pull request body with
"Generated with Claude Code", and a practice project's pull request carried it, copied from
the step, whatever agent ran it. The step now asks for the attribution line the agent's own
harness gives, if any.

Seams: the text of every text file under `canon/` and its rendered copies in `.claude/` and
`.agents/` (what an agent is told; any suffix, binary files skipped), as a pure function of
(name, text) with a planted offender; and millstone's step 7 (the one place the instruction
lives), read as text.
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


def fixed_attribution_lines(name: str, text: str) -> list[str]:
    found = []
    for n, line in enumerate(text.splitlines(), 1):
        if FIXED_LINE.search(line):
            found.append(f"{name}:{n}: a fixed 'generated with' line")
        if ROBOT in line:
            found.append(f"{name}:{n}: a fixed robot-emoji attribution line")
    return found


def text_files(*roots: Path):
    """Every file under the roots whatever its suffix, as (path, text); a file holding a NUL
    byte is binary and skipped, so a new kind of instruction file cannot escape the scan."""
    for root in roots:
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            data = path.read_bytes()
            if b"\0" in data:
                continue
            yield path, data.decode("utf-8", errors="replace")


def test_a_planted_fixed_line_is_found():
    planted = "end the body with: `" + ROBOT + " Generated with [Claude Code](https://x)`\n"
    assert len(fixed_attribution_lines("planted", planted)) == 2
    assert fixed_attribution_lines("planted", "end the body with the attribution line your harness asks for\n") == []


def test_no_canon_file_or_rendered_copy_prints_a_fixed_attribution_line():
    found = []
    scanned = 0
    for path, text in text_files(CANON, *[r for r in RENDERED if r.is_dir()]):
        scanned += 1
        found += fixed_attribution_lines(str(path.relative_to(ROOT)), text)
    assert scanned > 0
    assert found == []


def test_a_file_of_any_suffix_is_scanned_and_a_binary_one_skipped(tmp_path):
    (tmp_path / "agent.toml").write_text("note = 'Generated with Some Harness'\n")
    (tmp_path / "LICENSE").write_text("no attribution here\n")
    (tmp_path / "logo.png").write_bytes(b"\x89PNG\0Generated with x")
    scanned = {path.name: text for path, text in text_files(tmp_path)}
    assert sorted(scanned) == ["LICENSE", "agent.toml"]
    assert fixed_attribution_lines("agent.toml", scanned["agent.toml"]) != []


def test_millstone_step_7_asks_for_the_harnesss_own_line_and_names_none():
    text = MILLSTONE.read_text()
    step = next(line for line in text.splitlines() if line.startswith("7. `cd \"$WT\" && gh pr create"))
    assert "attribution line your own harness" in step
    assert "if it gives none, add none" in step
    assert "Claude Code" not in step
