"""Checks on `docs/CODEX.md` and the starter's `AGENTS.md` that need this repository's own data.

The checks that should also hold in a built starter are in `tests/test_codex_doc.py`
(which ships). This file reads `starter/files/` and `projects.yaml`, which a built
starter does not have, and proves the shipped checks pass inside a built starter.

Seams: `leaks` and `bd_blocks` (pure, tested on planted text), the overlay files,
and `watermill.starter.build` followed by the shipped test file run in the build.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
from test_codex_doc import BUDGET_BYTES

from watermill import starter
from watermill.leakcheck import forbidden  # the leak scanner's own name source

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/CODEX.md"
AGENTS = ROOT / "starter/files/AGENTS.md"
CLAUDE = ROOT / "starter/files/CLAUDE.md"
ROOT_AGENTS = ROOT / "AGENTS.md"

BEAD_ID = re.compile(r"water-mill-[a-z0-9.]+")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
HOME = re.compile(r"(?:/" + "Users/|/" + "home/|[A-Za-z]:[\\/]Users[\\/])[A-Za-z0-9._-]+")


def leaks(text: str, root: Path = ROOT) -> list[str]:
    """Bead ids, emails, home paths, and what `forbidden(root)` names: the registered
    projects and the words in `starter/private-words.txt` (at the start of a word)."""
    out = [m.group(0) for rx in (BEAD_ID, EMAIL, HOME) for m in rx.finditer(text)]
    for p in forbidden(root):
        out += [f"{p.label}: {m.group(0)}" for m in p.rx.finditer(text)]
    return out


def bd_blocks(text: str) -> list[str]:
    return re.findall(r"<!-- BEGIN BEADS .*?<!-- END BEADS [^>]*-->", text, re.S)


def test_leaks_finds_each_kind(tmp_path):
    (tmp_path / "starter").mkdir()
    (tmp_path / "starter/private-words.txt").write_text("zimmy\ncheme\n")
    (tmp_path / "projects.yaml").write_text("version: 1\nprojects: []\n")
    text = "see water-mill-abc.1, mail a@b.example.org, " + "/" + "home/someone/x, and Zimmy"
    kinds = leaks(text, tmp_path)
    assert any(k.startswith("water-mill-abc") for k in kinds)
    assert any("@" in k for k in kinds)
    assert any(k.startswith("/" + "home/someone") for k in kinds)
    assert any(k.endswith(": Zimmy") for k in kinds)
    assert leaks("a scheme or a Water Mill", tmp_path) == []


def test_bd_blocks_extracts_the_marked_blocks():
    t = "x\n<!-- BEGIN BEADS A v:1 -->\nbody\n<!-- END BEADS A -->\ny\n"
    assert bd_blocks(t) == ["<!-- BEGIN BEADS A v:1 -->\nbody\n<!-- END BEADS A -->"]


def test_the_two_files_hold_no_bead_id_private_name_email_or_home_path():
    for path in (DOC, AGENTS):
        assert leaks(path.read_text()) == [], path.name


def test_the_starter_agents_file_keeps_the_bd_blocks_exactly():
    mine = bd_blocks(AGENTS.read_text())
    root = bd_blocks(ROOT_AGENTS.read_text())
    assert len(mine) == 2 and mine == root


def test_the_starter_agents_file_points_at_the_doc_and_fits_with_the_starter_claude_md():
    text = AGENTS.read_text()
    assert "docs/CODEX.md" in text and "CLAUDE.md" in text
    assert text.index("docs/CODEX.md") < text.index("BEGIN BEADS")
    assert len(AGENTS.read_bytes()) + len(CLAUDE.read_bytes()) < BUDGET_BYTES


def test_the_doc_states_the_measured_sizes():
    doc = DOC.read_text()
    assert f"{len(AGENTS.read_bytes()):,}" in doc and f"{len(CLAUDE.read_bytes()):,}" in doc
    assert f"{len(AGENTS.read_bytes()) + len(CLAUDE.read_bytes()):,} of 32,768" in doc


# -- a built starter ------------------------------------------------------------


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    dest = tmp_path_factory.mktemp("codex-starter") / "out"
    starter.build(ROOT, dest)
    return dest


def test_a_built_starter_carries_the_doc_and_the_overlay_agents_file(built):
    assert (built / "docs/CODEX.md").read_bytes() == DOC.read_bytes()
    assert (built / "AGENTS.md").read_bytes() == AGENTS.read_bytes()
    assert (built / "tests/test_codex_doc.py").is_file()
    for rel in ("docs/CODEX.md", "AGENTS.md"):
        assert leaks((built / rel).read_text()) == [], rel


def test_a_built_starter_ships_no_codex_folder_and_no_bd_skill_and_the_doc_says_why(built):
    assert not (built / ".codex").exists()
    assert not (built / ".agents/skills/beads").exists()
    doc = (built / "docs/CODEX.md").read_text()
    assert "bd init" in doc and "bd setup codex" in doc and "1.3.4" in doc
    assert ".codex/hooks.json" in doc and ".agents/skills/beads/SKILL.md" in doc


def test_a_built_starter_ships_the_eleven_canon_skills_in_agents_identical_to_claude(built):
    canon = ROOT / "canon/common/.claude/skills"
    names = {p.name for p in canon.iterdir() if p.is_dir()}
    assert len(names) == 11
    agents, claude = built / ".agents/skills", built / ".claude/skills"
    assert {p.name for p in agents.iterdir() if p.is_dir()} == names
    assert (agents / "MATTPOCOCK-SKILLS-LICENSE").is_file()
    files = {p.relative_to(agents).as_posix() for p in agents.rglob("*") if p.is_file()}
    assert files == {p.relative_to(claude).as_posix() for p in claude.rglob("*") if p.is_file()}
    for rel in files:
        assert (agents / rel).read_bytes() == (claude / rel).read_bytes(), rel


def test_the_shipped_codex_doc_tests_pass_inside_a_built_starter(built):
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_codex_doc.py", "-q", "-p", "no:cacheprovider"],
        cwd=built, capture_output=True, text=True, timeout=300,
        env={**os.environ, "PYTHONPATH": str(built)})
    assert result.returncode == 0, result.stdout[-1500:] + result.stderr[-500:]
    assert "passed" in result.stdout
