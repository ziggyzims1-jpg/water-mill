"""The starter's START-HERE quotes the workflow's bd install command (water-mill-skb).

Reads `starter/files/` of the source tree, which a built starter does not have, so
it lives here and does not ship; its companion tests/test_bd_install_command.py
pins the other places. SEAM: START-HERE's text against the workflow's step text.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from test_bd_install_command import PIN, command_for  # noqa: E402

START_HERE = ROOT / "starter/files/docs/START-HERE.md"


def test_start_here_gives_the_workflows_command_with_the_pin():
    text = START_HERE.read_text()
    assert command_for(PIN) in text
    assert f"bd version {PIN}" in text
    assert "bd binary not found" in text
