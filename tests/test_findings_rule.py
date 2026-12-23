"""The findings rule is stated once and every place that repeats it agrees.

The rule is one sentence in the `mill` skill's "Findings" section. Each crew file's
"Findings" section, the instruction files and the two docs repeat it verbatim, and the
crew files' sections are identical. Changing the sentence in one file alone fails here,
naming the file. The old text (tailrace commits the findings itself, a findings pull
request per landed bead) must be gone from every crew file.

Seams: the text of the canon skill, the four canon crew files and the docs (what an agent
or reader is told), as pure functions of (name, text) with a planted offender each, as
`test_mill_skill.py` does. `starter/files/*` is read only where it exists (this repository),
so this module also runs in a built starter, where those files are the root ones.
"""

from __future__ import annotations

import re
import shlex
from pathlib import Path

from watermill import cli

ROOT = Path(__file__).resolve().parent.parent
CANON = ROOT / "canon" / "common" / ".claude"
SKILL = CANON / "skills" / "mill" / "SKILL.md"
AGENTS = CANON / "agents"
CREW = ("millstone", "bolter", "sluice", "tailrace")
SOURCE = (ROOT / "starter" / "manifest.txt").is_file()

PROPOSING = "**Proposing a supersede.**"
WHO = "Millstone, bolter and sluice may propose one; tailrace may not"
TAILRACE_PARAGRAPH = (f"{PROPOSING} {WHO}, and `remember` refuses it. Name a finding that landing "
                      "showed to be out of date in your handoff and report.\n\n")


#: The one sentence, as the skill's "Findings" section opens with it.
def rule_of(skill_text: str) -> str:
    m = re.search(r"^## Findings\n\n(.+)\n", skill_text, re.M)
    assert m, "the skill has no Findings section"
    return m.group(1)


def section(text: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def crew_problems(name: str, text: str, rule: str, reference: str) -> list[str]:
    body = section(text, "Findings")
    found = []
    if rule not in body:
        found.append(f"{name}: its Findings section does not hold the skill's rule sentence")
    if name.startswith("tailrace"):
        # Tailrace may not propose a supersede, so it carries its own last paragraph; everything
        # before that paragraph is held to the same reference as the other three.
        reference = reference.split(PROPOSING)[0] + TAILRACE_PARAGRAPH
    if body != reference:
        found.append(f"{name}: its Findings section differs from the other crew files'")
    if "`mill` skill" not in body:
        found.append(f"{name}: its Findings section does not point at the skill")
    if "--by <your role>" not in body:
        found.append(f"{name}: its Findings section does not tell the agent to say who it is")
    for stale in ("is committed by tailrace", "commit and push the graph", "findings must reach water-mill main"):
        if stale in text:
            found.append(f"{name}: still says {stale!r}")
    return found


def doc_problems(label: str, text: str, rule: str) -> list[str]:
    flat = " ".join(text.split())
    return [] if " ".join(rule.split()) in flat else [f"{label}: does not repeat the rule sentence"]


def places() -> dict[str, Path]:
    files = {"CLAUDE.md": ROOT / "CLAUDE.md", "docs/KNOWLEDGE.md": ROOT / "docs" / "KNOWLEDGE.md",
             "docs/AI.md": ROOT / "docs" / "AI.md"}
    if SOURCE:
        files["starter/files/CLAUDE.md"] = ROOT / "starter" / "files" / "CLAUDE.md"
        files["starter/files/AGENTS.md"] = ROOT / "starter" / "files" / "AGENTS.md"
    else:
        files["AGENTS.md"] = ROOT / "AGENTS.md"
    return {k: v for k, v in files.items() if v.is_file()}


def test_every_crew_file_states_the_skills_rule_in_an_identical_section():
    rule = rule_of(SKILL.read_text())
    reference = section((AGENTS / "millstone.md").read_text(), "Findings")
    assert reference
    for name in CREW:
        assert crew_problems(name, (AGENTS / f"{name}.md").read_text(), rule, reference) == [], name


def test_the_instruction_files_and_docs_repeat_the_rule():
    rule = rule_of(SKILL.read_text())
    got = places()
    assert {"CLAUDE.md", "docs/KNOWLEDGE.md", "docs/AI.md"} <= set(got)
    for label, path in got.items():
        assert doc_problems(label, path.read_text(), rule) == [], label


def test_the_skill_says_who_merges_and_what_the_report_lists():
    text = " ".join(SKILL.read_text().split())
    assert "**Who merges.** Only a person" in text and "leave it open" in text
    assert "not tailrace, not you, not a master session" in text
    assert "you merge it" not in text and "the master merges it" not in text
    assert "watermill findings-pr" in text and "every finding recorded this session in full" in text
    assert "tailrace may not" in text and "on the findings branch (`$FW`) only" in text
    assert '"Yes I agree to idea 3"' in text and "the master's choice, not the owner's" in text


# -- planted offenders: the check names the file when one is changed alone ------------------

def test_planted_change_to_the_skill_alone_is_named_in_every_other_place():
    skill = SKILL.read_text().replace("one findings pull request", "one findings pull request per bead", 1)
    rule = rule_of(skill)
    reference = section((AGENTS / "millstone.md").read_text(), "Findings")
    for name in CREW:
        assert any("rule sentence" in p for p in
                   crew_problems(name, (AGENTS / f"{name}.md").read_text(), rule, reference)), name
    for label, path in places().items():
        assert doc_problems(label, path.read_text(), rule) != [], label


def test_planted_change_to_one_crew_file_alone_is_named():
    rule = rule_of(SKILL.read_text())
    reference = section((AGENTS / "sluice.md").read_text(), "Findings")
    text = (AGENTS / "sluice.md").read_text().replace("appended lines only", "any lines", 1)
    problems = crew_problems("sluice.md", text, rule, reference)
    assert "sluice.md: its Findings section does not hold the skill's rule sentence" in problems
    assert "sluice.md: its Findings section differs from the other crew files'" in problems


def test_planted_old_text_in_a_crew_file_is_named():
    rule = rule_of(SKILL.read_text())
    reference = section((AGENTS / "tailrace.md").read_text(), "Findings")
    text = (AGENTS / "tailrace.md").read_text() + "\n`knowledge/findings.jsonl` is committed by tailrace.\n"
    assert crew_problems("tailrace.md", text, rule, reference) == [
        "tailrace.md: still says 'is committed by tailrace'"]


def test_no_crew_file_tells_an_agent_to_merge_or_commit_the_findings():
    for name in CREW:
        text = " ".join((AGENTS / f"{name}.md").read_text().split())
        assert "only a person merges it, no agent ever does" in text, name
        assert "merge with `-f merge_method=squash -f sha=<head sha>`, no branch delete" not in text, name
        assert "git -C $WM push origin main" not in text, name


# -- proposing a supersede, and naming no model ----------------------------------------------

def proposal_command(crew_text: str) -> str:
    body = section(crew_text, "Findings")
    m = re.search(r"`(\$WM/[^`]*--supersedes[^`]*)`", body)
    assert m, "the Findings section gives no supersede command"
    return m.group(1)


def proposal_problems(name: str, text: str) -> list[str]:
    body = section(text, "Findings")
    facts = [WHO, "never run `confirm` or `annotate-finding`"]
    if name.startswith("tailrace"):
        facts.append(TAILRACE_PARAGRAPH)
    else:
        facts += ["never on main", "only when the owner merges the findings pull request",
                  "is removed, with its supersede line if it has one, and re-recorded, not superseded",
                  "starter/inherited-findings.txt"]
    found = [f"{name}: does not say {fact!r}" for fact in facts if fact not in body]
    if name.startswith("tailrace") and "--supersedes" in text:
        found.append(f"{name}: gives tailrace a supersede command")
    for stale in ("one line its report quotes", "run record line", "run-record line",
                  "record, in your report", "`supersede` or `annotate-finding`"):
        if stale in text:
            found.append(f"{name}: still says {stale!r}")
    return found


def test_every_crew_file_says_who_may_propose_a_supersede_and_pastes_no_record_line():
    for name in CREW:
        assert proposal_problems(name, (AGENTS / f"{name}.md").read_text()) == [], name


def test_the_supersede_command_the_crew_is_given_parses_whole():
    for name in ("millstone", "bolter", "sluice"):
        assert proposal_command((AGENTS / f"{name}.md").read_text())
    command = proposal_command((AGENTS / "millstone.md").read_text())
    filled = command.replace("<your role>", "millstone").replace("<old id>", "f-old")
    words = shlex.split(filled.replace("<bead id>", "a-bead"))
    args = cli.build_parser().parse_args(words[words.index("remember"):])
    assert (args.by, args.cause, args.supersedes) == ("millstone", "pending", "f-old")
    assert args.why and args.tag and args.path and args.task


def test_planted_supersede_command_or_other_paragraph_in_tailrace_is_named():
    rule = rule_of(SKILL.read_text())
    reference = section((AGENTS / "millstone.md").read_text(), "Findings")
    text = (AGENTS / "tailrace.md").read_text()
    offered = text.replace(PROPOSING, f"{PROPOSING} `remember --supersedes <old id>`.", 1)
    assert "tailrace.md: gives tailrace a supersede command" in proposal_problems("tailrace.md", offered)
    for changed in (offered, text.replace("a cause only a person may judge", "a cause", 1)):
        assert crew_problems("tailrace.md", changed, rule, reference) == [
            "tailrace.md: its Findings section differs from the other crew files'"]


def test_planted_loss_of_the_limit_or_a_pasted_record_line_is_named():
    text = (AGENTS / "bolter.md").read_text()
    assert proposal_problems("bolter.md", text.replace("tailrace may not", "tailrace too", 1)) == [
        f"bolter.md: does not say {WHO!r}"]
    assert proposal_problems("bolter.md", text + "\nReport the run record line.\n") == [
        "bolter.md: still says 'run record line'"]
