"""The `mill` skill is the one place the crew order is stated (water-mill-9cb).

Before it, the order was a sentence in `CLAUDE.md`, prose in two docs and a line a person
typed into every prompt. Now the skill holds one line, `Crew order: a, b, c, d.`, and every
other statement of the order is compared with it. Changing the order in one place only
fails here, naming the file.

Seams (and why there):
  1. The text of the skill, the four crew files, the instruction files and the docs: what an
     agent or a reader is told. Each check is a pure function of (name, text), with a planted
     offender below, so a rule that cannot fail is not a rule.
  2. `watermill.recorded.CREW_ROLES`, the code's own list, compared with the skill's line.
  3. `watermill.cli.build_parser()`, for the name `mill` not being a subcommand.
Not tested: that a session given only the sentence runs the agents in order. That needs a live
session; the bead's walk does it by hand and says so.

This module runs in this repository and in a built starter: the source-only copies (the
starter's overlay) are read when `starter/manifest.txt` exists, as `test_bolter.py` does.
No test function skips.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml
from test_starter_guide import subcommands

from watermill import recorded

ROOT = Path(__file__).resolve().parent.parent
CANON = ROOT / "canon" / "common" / ".claude"
SKILL = CANON / "skills" / "mill" / "SKILL.md"
AGENTS = CANON / "agents"
SOURCE = (ROOT / "starter" / "manifest.txt").is_file()
OVERLAY = ROOT / "starter" / "files"

CREW = ("millstone", "bolter", "sluice", "tailrace")
ORDER_LINE = re.compile(r"^Crew order: ([a-z]+(?:, [a-z]+)*)\.(?: You are step (\d) of (\d)\.)?", re.M)


def names_in_order(text: str) -> tuple[str, ...]:
    """The crew names in `text`, each once, by first appearance."""
    seen: list[str] = []
    for m in re.finditer(r"\b(" + "|".join(CREW) + r")\b", text, re.I):
        name = m.group(1).lower()
        if name not in seen:
            seen.append(name)
    return tuple(seen)


def skill_order(text: str) -> tuple[str, ...]:
    m = ORDER_LINE.search(text)
    assert m, "the skill has no `Crew order:` line"
    return tuple(m.group(1).split(", "))


def crew_file_problems(name: str, text: str, order: tuple[str, ...]) -> list[str]:
    m = ORDER_LINE.search(text)
    if not m:
        return [f"{name}: no `Crew order:` line"]
    found = []
    if tuple(m.group(1).split(", ")) != order:
        found.append(f"{name}: says the order is {m.group(1)}, the skill says {', '.join(order)}")
    me = name.removesuffix(".md")
    if m.group(2) is None or me not in order or int(m.group(2)) != order.index(me) + 1 \
            or int(m.group(3)) != len(order):
        found.append(f"{name}: its step number does not match its place in the skill's order")
    if "`mill` skill" not in text or ".claude/skills/mill/SKILL.md" not in text:
        found.append(f"{name}: does not point at the mill skill")
    return found


#: (label, regex whose group 1 is the span that states the order, in the file's own words)
STATEMENTS = {
    "CLAUDE.md": r"The crew is (.*?)\. Sluice files",
    "AGENTS.md": r"The crew is (.*?)\. Sluice files",
    "docs/AI.md": r"take one bead to a landed change, \*\*in this order\*\*:(.*?)\(ADR-0001",
    "canon/workshop/CLAUDE.md": r"full crew \((.*?)\) right after",
    "docs/START-HERE.md": r"\*\*crew\*\* is four agent roles.*?in this order:(.*?)\. You start each role",
    "CONTEXT.md": r"\*\*Crew\*\*: The four agents .*? in order: (.*?)\. Their master",
    "docs/OBSERVABILITY.md": r"dispatched from Claude Code sessions \((.*?) through the Agent tool\)",
}


def statement_problems(label: str, text: str, order: tuple[str, ...]) -> list[str]:
    m = re.search(STATEMENTS[label.removeprefix("starter/files/")], " ".join(text.split()), re.S)
    if not m:
        return [f"{label}: the sentence that states the crew order was not found"]
    got = names_in_order(m.group(1))
    if got != order:
        return [f"{label}: states the order {', '.join(got)}; the skill says {', '.join(order)}"]
    return []


def typed_order_problems(label: str, text: str) -> list[str]:
    """A reader doc must not tell its reader to type the order: no fenced block names two
    crew agents, and no sentence asks for the agents 'in this order'."""
    found = []
    inside, block = False, []
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip().startswith("```"):
            if inside and len(names_in_order("\n".join(block))) > 1:
                found.append(f"{label}:{number}: a fenced block names more than one crew agent")
            inside, block = not inside, []
        elif inside:
            block.append(line)
    flat = " ".join(text.split())
    # The guide's own statement of the order (checked against the skill above) is not a prompt.
    own = re.search(STATEMENTS["docs/START-HERE.md"], flat, re.S)
    if own:
        flat = flat[:own.start()] + flat[own.end():]
    for m in re.finditer(r"[^.]*\bin this order\b[^.]*\.", flat):
        if len(names_in_order(m.group(0))) > 1:
            found.append(f"{label}: a sentence names the agents 'in this order': {m.group(0)[:70]}")
    return found


def real_statements() -> dict[str, Path]:
    # This repository's own AGENTS.md is bd's file and carries no crew sentence; the starter's
    # (the overlay here, the root there) is the one that carries CLAUDE.md's text.
    files = {"CLAUDE.md": ROOT / "CLAUDE.md",
             "docs/AI.md": ROOT / "docs" / "AI.md",
             "canon/workshop/CLAUDE.md": ROOT / "canon" / "workshop" / "CLAUDE.md",
             "CONTEXT.md": ROOT / "CONTEXT.md",
             "docs/OBSERVABILITY.md": ROOT / "docs" / "OBSERVABILITY.md"}
    files["docs/START-HERE.md"] = (OVERLAY if SOURCE else ROOT) / "docs" / "START-HERE.md"
    if SOURCE:
        files["starter/files/CLAUDE.md"] = OVERLAY / "CLAUDE.md"
        files["starter/files/AGENTS.md"] = OVERLAY / "AGENTS.md"
        files["starter/files/canon/workshop/CLAUDE.md"] = OVERLAY / "canon" / "workshop" / "CLAUDE.md"
    else:
        files["AGENTS.md"] = ROOT / "AGENTS.md"
    return {k: v for k, v in files.items() if v.is_file()}


def reader_guides() -> dict[str, Path]:
    base = OVERLAY if SOURCE else ROOT
    return {rel: base / rel for rel in ("README.md", "docs/START-HERE.md")}


# -- the real files -------------------------------------------------------------------------

def test_the_skill_front_matter_parses_as_yaml_and_names_the_skill():
    m = re.match(r"---\n(.*?)\n---\n", SKILL.read_text(), re.S)
    assert m, "no front matter"
    fm = yaml.safe_load(m.group(1))
    assert isinstance(fm, dict) and set(fm) <= {"name", "description"}
    assert fm["name"] == "mill"
    assert "run bead" in fm["description"] and len(fm["description"]) > 40


def test_the_skills_order_is_the_codes_crew_roles():
    assert skill_order(SKILL.read_text()) == CREW == recorded.CREW_ROLES


def test_the_name_mill_clashes_with_no_agent_and_no_command():
    assert "mill" not in subcommands() | {p.stem for p in AGENTS.glob("*.md")}


def test_every_crew_file_states_the_skills_order_and_its_own_place_in_it():
    order = skill_order(SKILL.read_text())
    for path in sorted(AGENTS.glob("*.md")):
        assert crew_file_problems(path.name, path.read_text(), order) == []


def test_every_statement_of_the_order_in_the_repository_agrees_with_the_skill():
    order = skill_order(SKILL.read_text())
    statements = real_statements()
    assert {"CLAUDE.md", "docs/AI.md", "docs/START-HERE.md", "docs/OBSERVABILITY.md"} <= set(statements)
    for label, path in statements.items():
        assert statement_problems(label, path.read_text(), order) == [], label


def test_no_guide_tells_the_reader_to_type_the_order():
    for label, path in reader_guides().items():
        assert typed_order_problems(label, path.read_text()) == [], label


def test_the_guide_tells_the_reader_the_one_sentence():
    text = " ".join((reader_guides()["docs/START-HERE.md"]).read_text().split())
    assert "run bead <bead-id> through the mill" in text


# -- planted offenders: each check names the file when the order moves in one place ---------

def test_planted_swap_in_the_skill_alone_is_named_in_every_other_place():
    skill = SKILL.read_text().replace("millstone, bolter, sluice, tailrace.",
                                      "millstone, sluice, bolter, tailrace.", 1)
    order = skill_order(skill)
    assert order == ("millstone", "sluice", "bolter", "tailrace")
    for path in sorted(AGENTS.glob("*.md")):
        assert any("skill says" in p for p in crew_file_problems(path.name, path.read_text(), order)), path
    for label, path in real_statements().items():
        assert any("skill says" in p for p in statement_problems(label, path.read_text(), order)), label


def test_planted_swap_in_one_crew_file_alone_is_named():
    order = CREW
    text = (AGENTS / "sluice.md").read_text().replace(
        "Crew order: millstone, bolter, sluice, tailrace.", "Crew order: bolter, millstone, sluice, tailrace.")
    assert crew_file_problems("sluice.md", text, order) == [
        "sluice.md: says the order is bolter, millstone, sluice, tailrace, the skill says "
        "millstone, bolter, sluice, tailrace"]


def test_planted_wrong_step_number_or_missing_pointer_is_named():
    order = CREW
    good = (AGENTS / "bolter.md").read_text()
    assert crew_file_problems("bolter.md", good.replace("step 2 of 4", "step 3 of 4"), order) == [
        "bolter.md: its step number does not match its place in the skill's order"]
    assert crew_file_problems("bolter.md", good.replace("`mill` skill", "skill"), order) == [
        "bolter.md: does not point at the mill skill"]


def test_planted_sentence_in_the_instruction_file_is_named():
    order = CREW
    text = (ROOT / "CLAUDE.md").read_text().replace("The crew is millstone, then bolter",
                                                    "The crew is bolter, then millstone")
    assert statement_problems("CLAUDE.md", text, order) == [
        "CLAUDE.md: states the order bolter, millstone, sluice, tailrace; the skill says "
        "millstone, bolter, sluice, tailrace"]
    assert statement_problems("CLAUDE.md", "nothing here", order) == [
        "CLAUDE.md: the sentence that states the crew order was not found"]


def test_planted_typed_order_is_named():
    block = "```text\nTake it through the crew in this order: millstone, then bolter.\n```\n"
    assert typed_order_problems("g.md", block)[0].startswith("g.md:3: a fenced block names more than one")
    prose = "Ask for them one after another, in this order: millstone, then bolter, then sluice.\n"
    assert typed_order_problems("g.md", prose)[0].startswith("g.md: a sentence names the agents 'in this order'")
    assert typed_order_problems("g.md", "```text\nFollow millstone.md.\n```\n") == []
