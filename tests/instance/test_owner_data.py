"""Tests that assert on this repository's own data, not on the method.

They read the owner's registry, the owner's workshop copy of the crew rules,
the owner's trial archive and the owner's own settings permissions, none of
which the starter ships (watermill/starter.py, starter/manifest.txt), so they
live here, where the starter build leaves them out. Moved unchanged from
tests/test_bolter.py, tests/test_sync.py, tests/test_trial.py and
tests/test_git_guardrail.py (water-mill-r3j.1); only the path to the
repository root changed, since this folder is one level deeper.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from watermill import sync, trial
from watermill.registry import Registry

REPO_ROOT = Path(__file__).resolve().parents[2]
AGENTS = REPO_ROOT / "canon" / "common" / ".claude" / "agents"


# -- from tests/test_bolter.py

def test_the_auto_mill_limits_read_the_same_in_every_copy():
    """Owner rule 2026-10-14: depth 1, at most 2 per parent, never fence/security/schema/CI,
    P3 in the same repo. Each copy of the rule must carry every limit, or the copies drift."""
    copies = [AGENTS / "sluice.md", AGENTS / "tailrace.md",
              REPO_ROOT / "canon" / "workshop" / "CLAUDE.md", REPO_ROOT / "CLAUDE.md"]
    limits = [r"depth 1", r"at most 2 per parent", r"fence, security code, (the )?schema or ci",
              r"\bp3\b", r"same repo"]
    for path in copies:
        text = re.sub(r"[*`\s]+", " ", path.read_text()).lower()
        for limit in limits:
            assert re.search(limit, text), (path.name, limit)


# -- from tests/test_sync.py

def test_hillel_is_registered_without_an_exemption():
    reg = Registry.load(REPO_ROOT)
    assert reg.get("hillel-programming").sync_exempt == {}
    assert all(p.sync_exempt == {} for p in reg.projects)


# -- from tests/test_trial.py

def test_the_cancelled_first_batch_is_archived_not_live():
    repo = REPO_ROOT
    archive = repo / trial.TRIAL_DIR / "archive" / "2026-10-14-cancelled.jsonl"
    rows = [json.loads(line) for line in archive.read_text().splitlines()]
    assert [r["type"] for r in rows].count("enroll") == 8
    assert rows[-1]["type"] == "cancelled" and "crew" in rows[-1]["reason"]
    # A closing line is dated after what it closes.
    assert rows[-1]["at"] >= max(r.get("enrolled_at", "") for r in rows)
    # The live ledger may hold a later batch (so do not assert it is absent),
    # but never the cancelled one: not its seed, not its closing line.
    live = trial.read_ledger(repo)
    assert trial.master_seed(live) != 20261013
    assert not any(r.get("type") == "cancelled" for r in live)


# -- from tests/test_git_guardrail.py (asserts the owner's own permissions entries)

def test_water_mill_itself_is_in_sync_with_the_guardrail():
    """The committed .claude of this repo is exactly what sync would write."""
    drift = sync.check(REPO_ROOT, REPO_ROOT, "water-mill", "project")
    assert drift.clean, drift.differing
    settings = json.loads((REPO_ROOT / ".claude" / "settings.json").read_text())
    assert any("block-dangerous-git" in h["command"]
               for g in settings["hooks"]["PreToolUse"] for h in g["hooks"])
    # the repo's own entries survive the merge
    assert settings["hooks"]["SessionStart"]
    assert settings["permissions"]["allow"]
