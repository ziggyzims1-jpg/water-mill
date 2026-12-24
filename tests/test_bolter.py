"""The bolter role (water-mill-fwm.4): the crew is canon's agents, and every reader of roles knows it."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

from watermill import agentcompare, crewlog, recorded, sessionlog

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / "canon" / "common" / ".claude" / "agents"


def canon_agents() -> set[str]:
    return {p.stem for p in AGENTS.glob("*.md")}


def test_the_crew_is_exactly_the_agents_canon_ships():
    assert set(recorded.CREW_ROLES) == canon_agents()
    assert recorded.CREW_ROLES == ("millstone", "bolter", "sluice", "tailrace")  # pipeline order


def test_every_role_reader_shares_the_one_crew_list():
    assert sessionlog.CREW_ROLES == agentcompare.CREW_ROLES == recorded.CREW_ROLES
    assert set(recorded.CREW_ROLES) <= set(recorded.ROLES)


def test_a_bolter_transcript_is_a_crew_run():
    assert sessionlog._role("bolter") == "bolter"
    assert sessionlog._role("Bolter-3") == "bolter"
    rec = recorded.build(None, role="bolter", project="demo", bead="demo-abc", pr=3)
    assert rec["agent_kind"] == "mill-crew" and rec["detail"]["crew_key"] == "crew:demo-abc"
    assert rec["detail"]["role"] == "bolter"


def test_crew_bolter_is_a_comparison_group():
    mine = {"agent_kind": "mill-crew", "detail": {"role": "bolter"}}
    other = {"agent_kind": "mill-crew", "detail": {"role": "sluice"}}
    assert agentcompare._matches("crew:bolter", mine)
    assert not agentcompare._matches("crew:bolter", other)


def test_a_handoff_counts_its_bolter_rounds(tmp_path):
    text = ("# Handoff -- demo-abc\n\n## Millstone (2026-10-14)\n\nx\n\n"
            "## Bolter (2026-10-14)\n\nBlocking: none\n\n"
            "## Sluice (2026-10-14)\n\n**Verdict: approve.** nothing pushed.\n")
    assert crewlog._bolter_rounds(text) == 1
    # a Bolter section is not a Sluice round, and does not leak into the Sluice text
    rounds, sluice = crewlog._sluice_text(text)
    assert rounds == 1 and "Blocking" not in sluice


def test_the_bolter_cannot_push_and_sluice_is_the_only_pusher():
    bolter = (AGENTS / "bolter.md").read_text()
    assert "report-only" in bolter.lower()
    assert not re.search(r"^\s*\d+[a-z]?\.\s.*git push origin <branch>", bolter, re.M)
    assert "--role bolter" in bolter and "--tag bolter" in bolter
    assert "mattpocock-skills 1.2.3" in bolter and "MIT" in bolter
    sluice = (AGENTS / "sluice.md").read_text()
    assert "sole pusher" in sluice and "auto-mill" in sluice and "Red before green" in sluice
    assert "Red before green" in (AGENTS / "millstone.md").read_text()
    assert "auto-mill" in (AGENTS / "tailrace.md").read_text()


def test_no_crew_file_hardcodes_the_handoff_directory_for_every_repo():
    """water-mill keeps handoffs in HANDOFF-mill/, so the path is defined once, as $HANDOFFS."""
    for p in AGENTS.glob("*.md"):
        text = p.read_text()
        assert "`$HANDOFFS` is where the repo keeps" in text, p.name
        assert "HANDOFF-mill/" in text, p.name
        for line in text.splitlines():
            if "brain/handoffs/mill" in line:
                assert "`$HANDOFFS` is where the repo keeps" in line, (p.name, line[:80])


def test_a_handoff_record_carries_its_bolter_rounds(tmp_path):
    """Through the record seam, not the helper: a re-review adds a second Bolter round."""
    note = tmp_path / "abc.md"
    note.write_text("# Handoff -- demo-abc\n\n## Millstone (2026-10-14)\n\nPR #7\n\n"
                    "## Bolter (2026-10-14)\n\nBlocking: none\n\n"
                    "## Sluice (2026-10-14)\n\n**Verdict: do_not_merge.**\n\n"
                    "## Bolter (2026-10-15)\n\nBlocking: none\n\n"
                    "## Sluice (2026-10-15)\n\n**Verdict: approve.**\n")
    rec = crewlog.parse_record(note, "demo", {}, {})
    assert rec["detail"]["bolter_rounds"] == 2
    assert rec["detail"]["sluice_rounds"] == 2


def test_the_auto_mill_limits_read_the_same_in_every_copy():
    """Owner rule 2026-10-14: depth 1, at most 2 per parent, never fence/security/schema/CI,
    P3 in the same repo. Each copy of the rule must carry every limit, or the copies drift."""
    copies = [AGENTS / "sluice.md", AGENTS / "tailrace.md",
              ROOT / "canon" / "workshop" / "CLAUDE.md", ROOT / "CLAUDE.md"]
    # The starter's own copies of the rule, in this repository only (a built starter
    # has no `starter/`: there the two lines above already read those copies).
    overlay = ROOT / "starter" / "files"
    copies += [p for p in (overlay / "canon" / "workshop" / "CLAUDE.md", overlay / "CLAUDE.md")
               if (ROOT / "starter" / "manifest.txt").is_file()]
    limits = [r"depth 1", r"at most 2 per parent", r"fence, security code, (the )?schema or ci",
              r"\bp3\b", r"same repo"]
    for path in copies:
        text = re.sub(r"[*`\s]+", " ", path.read_text()).lower()
        for limit in limits:
            assert re.search(limit, text), (path.relative_to(ROOT).as_posix(), limit)


AUTO_MILL_COPIES = ("canon/common/.claude/agents/sluice.md", "canon/common/.claude/agents/tailrace.md",
                    "canon/workshop/CLAUDE.md", "CLAUDE.md",
                    "starter/files/canon/workshop/CLAUDE.md", "starter/files/CLAUDE.md")


@pytest.mark.parametrize("broken", AUTO_MILL_COPIES)
def test_a_copy_that_lost_an_auto_mill_limit_is_named_by_its_path(tmp_path, monkeypatch, broken):
    """Several copies are called CLAUDE.md, so the base name does not say which one is wrong."""
    whole = ("Depth 1, at most 2 per parent, never fence, security code, schema or CI; "
             "filed P3 in the same repo.\n")
    for name in (*AUTO_MILL_COPIES, "starter/manifest.txt"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(whole)
    # planted files, never the real copies: point the check above at them
    monkeypatch.setattr(sys.modules[__name__], "ROOT", tmp_path)
    monkeypatch.setattr(sys.modules[__name__], "AGENTS", tmp_path / "canon/common/.claude/agents")
    test_the_auto_mill_limits_read_the_same_in_every_copy()
    (tmp_path / broken).write_text(whole.replace(" in the same repo", ""))
    with pytest.raises(AssertionError) as failure:
        test_the_auto_mill_limits_read_the_same_in_every_copy()
    assert str(failure.value).splitlines()[0] == str((broken, "same repo"))


# -- no step of the crew discards working-tree changes -------------------------

# `git`, with any leading options (`-C <dir>`, `--no-pager`) before the subcommand
_GIT = r"""git(?:\s+-[^\s`]+(?:\s+(?:"[^"]*"|'[^']*'|[^\s`-][^\s`]*))?)*\s+"""
# The flag that forces: `--force`, or an `f` in a bundle (`-f`, `-qf`, `-fb<branch>`) with only flags
# that take no value before it (after `-b`, `-c` or `-t` the `f` belongs to a value).
_FORCE = r"(?:--force(?![-\w])|-[dlmpq]*f)"
# A command that discards working-tree changes (checkout only with `--`, `.` or forced).
# Not caught: a checkout of a path without `--`. A single name (`git checkout src/app.py`) reads like
# a branch name; the forms that could be told apart (`git checkout HEAD src/app.py`, `src/`, a glob)
# are not looked for either. Nor are `checkout -p`, `--ours`/`--theirs` with a bare path, and
# abbreviated long options.
DISCARD = re.compile(
    rf"\b(?:{_GIT}(?:stash\b|clean\b|restore\b"
    r"|checkout\b[^`;&|\n]*?\s(?:--|\.)(?=[\s`'\"),;:]|$)"
    rf"|checkout\b[^`;&|\n]*?\s{_FORCE}"
    rf"|switch\b[^`;&|\n]*?\s(?:{_FORCE}|--discard-changes(?![-\w])))"
    rf"|(?:{_GIT})?reset\b[^`;&|\n]*?\s--hard\b)")
# A mention is excused only when a forbidding word stands directly before it on the line
# ("if not" is a condition, not a prohibition).
FORBIDDEN = re.compile(r"\b(?:never|no|(?<!\bif )not|denies|refuses|forbids)(?:\s+(?:use|run))?[\s*`]*$",
                       re.I)
# tailrace takes main's copy of the bead file to resolve a merge: both sides are committed.
BEAD_FILE_RESOLUTION = re.compile(r"checkout origin/main -- \.beads/issues\.jsonl(?=[`;]|$)")


def discard_instructions(canon: Path) -> list[str]:
    """`file:line: text` for every discard command a crew file or skill gives as an instruction."""
    found = []
    for kind in ("agents", "skills"):
        for path in sorted(p for p in canon.glob(f"*/.claude/{kind}/**/*") if p.is_file()):
            for number, line in enumerate(path.read_text().splitlines(), 1):
                scanned = BEAD_FILE_RESOLUTION.sub("", line)
                if any(not FORBIDDEN.search(scanned[:m.start()]) for m in DISCARD.finditer(scanned)):
                    found.append(f"{path.relative_to(canon).as_posix()}:{number}: {line[:120]}")
    return found


def test_no_crew_file_or_skill_tells_an_agent_to_discard_working_tree_changes():
    assert discard_instructions(ROOT / "canon") == []


PLANT_IN = ("common/.claude/agents/millstone.md", "common/.claude/skills/tdd/SKILL.md")


def planted(tmp_path, where, line):
    path = tmp_path / where
    path.parent.mkdir(parents=True)
    path.write_text(f"# planted\n\n{line}\n")
    return discard_instructions(tmp_path)


@pytest.mark.parametrize("where", PLANT_IN)
@pytest.mark.parametrize("line", [
    "Then `git checkout -- <files>` on the code files only.",
    'git -C "$WT" checkout -q -- .',
    "Undo it with git checkout .",
    "Run `git checkout HEAD -- src/app.py`.",
    "Then `git restore src/app.py`.",
    'git -C "$WT" reset --hard origin/main',
    "Use `reset --hard` to start over.",
    "Then `git clean -fd`.",
    "Set it aside with `git stash push`.",
    "git -c core.quotepath=off stash",
    "Run `git --no-pager checkout -- src/app.py`.",
    "Run `git --git-dir /r/.git --work-tree=/r restore src/app.py`.",
    "Is the tree clean? If not `git restore src/app.py`.",
    # an unrelated "never" on the same line excuses nothing
    "Never push to main, then `git checkout -- <files>`.",
    "**Never use `git stash`**; use `git diff > f` / `git checkout -- f` / `git apply f`.",
    "Never `git stash`: `git restore f` instead.",
    "Do this whether or not it is clean: `git reset --hard`.",
    # the one excused resolution excuses neither another ref, another file nor its neighbour
    "`git checkout origin/main -- src/app.py`",
    "`git checkout origin/main -- .beads/issues.jsonl src/app.py`",
    "`git checkout origin/main -- .beads/issues.jsonl`; `git checkout -- .`",
    # the forced forms
    "Then `git checkout -f main`.",
    "Then `git checkout --force main`.",
    'git -C "$WT" checkout -qf origin/main',
    "Take it with `git checkout -fq main`.",
    "Or run git checkout -f.",
    "Start over with `git checkout -fbwm-x main`.",
    "Move with `git switch -f main`.",
    "Move with `git switch --force main`.",
    'git -C "$WT" switch -qf main',
    "Then `git switch --discard-changes main`.",
])
def test_a_discard_given_as_an_instruction_is_flagged(tmp_path, where, line):
    assert planted(tmp_path, where, line) == [f"{where}:3: {line}"]


@pytest.mark.parametrize("where", PLANT_IN)
@pytest.mark.parametrize("line", [
    "**Never use `git stash`** for mutation tests.",
    "no `git checkout -- <path>`, no `git checkout .`, no `git restore`, no `git clean`",
    "Do not run `git reset --hard` here.",
    "the guardrail hook denies `reset --hard`",
    "The permission system refuses `git checkout -- <files>`.",
    "The owner forbids `git clean`.",
    'take main\'s side: `git -C "$WT" checkout origin/main -- .beads/issues.jsonl`, then commit',
    'git -C "$WT" checkout <branch> || git -C "$WT" checkout -b <branch> origin/<branch>',
    'git -C "$WT" reset --keep origin/<branch>',
    "The stash stack is shared, so restore nothing and keep the tree clean.",
    "Never `git checkout -f` here.",
    "no `git checkout --force`, no `git checkout -qf`",
    "Do not run `git switch -f` here.",
    "The owner forbids `git switch --force`.",
    "The permission system refuses `git switch --discard-changes`.",
    # near misses: an `f` in a branch name or another word, and another command's --force
    'git -C "$WT" checkout -b fix-f origin/main',
    "git checkout -bfix origin/main",
    "git switch -cfix origin/main",
    "git switch --force-create wm-f origin/main",
    'git -C "$REPO" worktree remove --force "$WT"',
])
def test_a_line_that_forbids_or_explains_a_discard_passes(tmp_path, where, line):
    assert planted(tmp_path, where, line) == []
