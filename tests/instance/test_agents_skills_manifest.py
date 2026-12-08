"""The starter ships the eleven skills under `.agents/skills/` and never bd's own `beads/` there.

Lives in `tests/instance/` because it reads `starter/manifest.txt`, which a starter does not carry.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SKILLS = ROOT / "canon" / "common" / ".claude" / "skills"


def test_the_starter_manifest_ships_every_canon_skill_in_agents_and_never_beads():
    lines = [ln.strip() for ln in (ROOT / "starter" / "manifest.txt").read_text().splitlines()
             if ln.strip() and not ln.startswith("#")]
    names = sorted(p.name for p in SKILLS.iterdir() if p.is_dir())
    agents = {ln for ln in lines if ln.startswith(".agents/")}
    assert agents == {f".agents/skills/{n}/**" for n in names} | {
        ".agents/skills/MATTPOCOCK-SKILLS-LICENSE"}
