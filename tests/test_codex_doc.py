"""`docs/CODEX.md`: what keeps the doc honest, in this repository and in a built starter.

This file ships in the starter, so every check here reads only files the starter
also has: the doc, the crew definitions, the Makefile, the CLI parser, and the
root `AGENTS.md` and `CLAUDE.md`. Checks that read `starter/` or this
repository's private data live in `tests/instance/test_codex_starter_files.py`, which
also builds a starter and runs this file inside it.

Seams: the files read as text. Each rule is a pure helper (`shared_run`,
`quoted_commands`, `untagged_rows`, `unsupported_claims`) tested on planted text,
so a rule that cannot fail would show up, then applied to the real files.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from watermill.cli import build_parser

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "docs/CODEX.md"
CREW = sorted((ROOT / ".claude/agents").glob("*.md"))

RUN_WORDS = 25            # a copied run this long is a copy, not a quote
BUDGET_BYTES = 32768      # `project_doc_max_bytes` in Codex's source (see the doc)


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def shared_run(a: str, b: str, n: int = RUN_WORDS) -> str | None:
    """The first run of `n` consecutive words that `a` and `b` share, or None."""
    wa, wb = words(a), words(b)
    seen = {" ".join(wb[i:i + n]) for i in range(len(wb) - n + 1)}
    for i in range(len(wa) - n + 1):
        run = " ".join(wa[i:i + n])
        if run in seen:
            return run
    return None


def code_spans(text: str) -> list[str]:
    """Fenced blocks and inline code, the places a command is quoted."""
    fenced = re.findall(r"```[^\n]*\n(.*?)```", text, re.S)
    stripped = re.sub(r"```.*?```", "", text, flags=re.S)
    return fenced + re.findall(r"`([^`\n]+)`", stripped)


def quoted_commands(text: str) -> tuple[set[str], set[str]]:
    """(watermill subcommands, make targets) quoted in code spans."""
    subs, targets = set(), set()
    for span in code_spans(text):
        for m in re.finditer(r"(?<![\w-])(?:bin/)?watermill\s+([a-z][a-z-]*)", span):
            subs.add(m.group(1))
        for m in re.finditer(r"(?<![\w-])make\s+([a-z][a-z-]*)", span):
            targets.add(m.group(1))
    return subs, targets


def real_subcommands() -> set[str]:
    # argparse has no public way to list a parser's subcommands; `_actions` and
    # `_SubParsersAction` are the documented-in-practice route, and a change there
    # fails this loudly rather than returning an empty set.
    parser = build_parser()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            return set(action.choices)
    raise AssertionError("no subcommands found in the parser")


def real_make_targets() -> set[str]:
    return set(re.findall(r"^([a-z][a-z-]*):", (ROOT / "Makefile").read_text(), re.M))


# What may stand in a T-row's last column. The source tags of the answer the doc is
# drawn from ([S1].. and [search]), and three plain words: "to be tried" (nobody ran
# it), "no equivalent found" (the source showed none), and "none needed", only for a
# row whose step is not a Claude Code or Codex feature at all (NONE_NEEDED_ROWS).
TAGS = (r"\[S\d+\]", r"\[search\]", "to be tried", "no equivalent found", "none needed")
TAG_OK = re.compile("|".join(TAGS))
NONE_NEEDED_ROWS = {"T16", "T17"}


def untagged_rows(text: str) -> list[str]:
    """Role-table rows (`| T<n> |`) whose last column carries no source tag."""
    bad = []
    for line in text.splitlines():
        if (re.match(r"\|\s*T\d+\s*\|", line)
                and not TAG_OK.search(line.rstrip("| ").rsplit("|", 1)[-1])):
            bad.append(line[:60])
    return bad


def unsupported_claims(text: str) -> list[str]:
    """Lines that say something works in Codex, or "the source says" with no tag."""
    bad = []
    for line in text.splitlines():
        if re.search(r"\bworks?\s+(fine\s+|well\s+)?in\s+Codex\b", line, re.I):
            bad.append(line.strip()[:80])
    # a sentence with "the source says" must carry a [S..] tag within its paragraph
    for para in re.split(r"\n\s*\n", text):
        if re.search(r"the source says", para, re.I) and not re.search(r"\[S\d+\]|\[search\]", para):
            bad.append(para.strip()[:80])
    return bad


def test_shared_run_finds_a_planted_copy_and_ignores_a_short_quote():
    role = " ".join(f"w{i}" for i in range(60))
    copied = "intro " + " ".join(f"w{i}" for i in range(10, 45)) + " outro"
    assert shared_run(copied, role) is not None
    short = "the step called " + " ".join(f"w{i}" for i in range(10, 20)) + " is quoted"
    assert shared_run(short, role) is None


def test_quoted_commands_sees_a_made_up_subcommand_and_target():
    subs, targets = quoted_commands("run `bin/watermill frobnicate x` then `make nonsense`")
    assert "frobnicate" in subs and "frobnicate" not in real_subcommands()
    assert "nonsense" in targets and "nonsense" not in real_make_targets()
    subs, targets = quoted_commands("```\nbin/watermill validate x\nmake verify\n```")
    assert subs == {"validate"} and targets == {"verify"}


def test_untagged_rows_names_a_row_without_a_tag():
    table = "| T1 | a | b | c | [S2] |\n| T2 | a | b | c | |\n| T3 | a | b | c | to be tried |\n"
    assert untagged_rows(table) == ["| T2 | a | b | c | |"]


def test_unsupported_claims_flags_works_in_codex_and_an_untagged_source_says():
    assert unsupported_claims("This works in Codex.")
    assert unsupported_claims("The source says it loads.\n\nOther text.")
    assert not unsupported_claims("The source says it loads [S1].")
    assert not unsupported_claims("Nothing has been seen to work, so it is to be tried.")


def test_the_doc_does_not_copy_the_role_instructions():
    doc = DOC.read_text()
    assert CREW, "no crew definitions found"
    for role in CREW:
        run = shared_run(doc, role.read_text())
        assert run is None, f"{role.name}: {RUN_WORDS} words copied: {run!r}"


def test_every_quoted_command_exists():
    subs, targets = quoted_commands(DOC.read_text())
    assert subs, "the doc quotes no watermill subcommand: the check would be empty"
    assert targets, "the doc quotes no make target: the check would be empty"
    assert subs <= real_subcommands(), sorted(subs - real_subcommands())
    assert targets <= real_make_targets(), sorted(targets - real_make_targets())


def test_every_codex_row_has_a_source_tag_and_nothing_claims_it_works():
    text = DOC.read_text()
    rows = [line for line in text.splitlines() if re.match(r"\|\s*T\d+\s*\|", line)]
    assert len(rows) == 17, "rows T1 to T17 are the answer's table; none may go missing"
    assert untagged_rows(text) == []
    none_needed = {line.split("|")[1].strip() for line in rows
                   if "none needed" in line.rstrip("| ").rsplit("|", 1)[-1]}
    assert none_needed <= NONE_NEEDED_ROWS, sorted(none_needed - NONE_NEEDED_ROWS)
    assert unsupported_claims(text) == []


def test_the_first_paragraph_says_unrun_and_names_the_source_kind():
    text = DOC.read_text()
    first = text.split("\n\n", 2)[1].lower()
    assert "only ever run in claude code" in first
    assert "unrun" in first
    assert "source code" in text.lower().split("## 1.")[0]


def test_the_root_agents_file_fits_codexs_budget():
    """Codex loads the root `AGENTS.md` as project instructions and stops at its budget.

    True in this repository and in a built starter, with no condition. The starter's
    pair (`AGENTS.md` plus `CLAUDE.md`) is checked in `tests/instance/`.
    """
    size = len((ROOT / "AGENTS.md").read_bytes())
    assert 0 < size < BUDGET_BYTES, size
