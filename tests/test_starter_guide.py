"""The newcomer's guide says only what is true (water-mill-r3j.6).

Two files are read by someone who has never seen this repository: the starter's
`README.md` and `docs/START-HERE.md`. In this repository they live in the
overlay, `starter/files/`; in a built starter they are the root `README.md` and
`docs/START-HERE.md`. This test runs in both places, reads them where they are,
and fails, naming file and line, when:

1. a quoted `watermill`, `./bin/watermill` or `bin/watermill` names no real
   subcommand of `watermill.cli.build_parser()`;
2. a quoted `make <target>` names no target of the factory's Makefile.
   "Quoted" for (1) and (2) is a fenced code block or an inline code span. Both
   run over `COMMAND_DOCS`: the two guides and `docs/CODEX.md`, the one list of
   docs whose commands are checked (the check `tests/test_codex_doc.py` had for
   its own page was folded in here). The limit of (2): inside a fence, after a
   `cd` to a folder not named `water-mill` (or `cd -` back), a `make` line runs
   in another project, whose Makefile this test cannot see, so it is not
   checked. Every other `make` line, inline ones included, is checked against
   the factory's Makefile, so a factory command never passes unchecked;
3. a `scripts/<name>` path quoted anywhere in either file is not a file the
   starter ships: checked against the builder's own decision
   (`watermill.starter.select`) here, and against the disk in a built starter;
4. a word of `starter/private-words.txt` appears at the start of a word (the
   matching of `tests/instance/test_newcomer_docs.py`: "scheme" is not
   "cheme"). `starter/` does not ship, so in a built starter there is no list
   and the check has nothing to compare with; it still runs, and passes;
5. one of the eight mill words (bead, cell, gate, fence, crew, canon, handoff,
   finding) is not defined where START-HERE first uses it, or is defined twice.

THE CONVENTION THAT MAKES (5) CHECKABLE. The first use of each mill word in
`START-HERE.md`, in any form (`bead`, `beads`, "Bead", in a code block or not),
is in bold (`**bead**`, `**handoff note**`; a term is a bold span of up to three
words with no punctuation, so a bold lead-in such as "**What a bead needs.**" is
not one), and the sentence that holds it also holds `is`, `are`, `means` or
`called`. A word is defined once: no other term span holds it. `README.md` uses none of the eight words in its prose (fenced commands are not
prose), so it defines none.

SEAMS. The two guide files as text; `build_parser()` for the subcommands; the
Makefile's targets; `watermill.starter.select(ROOT)` for what ships. Each check
is a function of (text, what is real), so a self-test below plants one offending
line and shows the check name it. A rule that cannot fail is not a rule.

NO TEST FUNCTION SKIPS. There is no `skipif`, `importorskip` or `skip` call in
this module; the two places differ by data (`SOURCE` below), not by skipping.
Run with `-rs` to see it: the summary has no "skipped".
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OVERLAY = ROOT / "starter" / "files"
GUIDES = ("README.md", "docs/START-HERE.md")
#: Every doc whose quoted commands must be real. CODEX.md is not in the overlay:
#: in this repository it is read at the root, like every doc the starter copies as is.
COMMAND_DOCS = GUIDES + ("docs/CODEX.md",)

#: True in this repository (the builder's manifest is here), False in a built starter.
SOURCE = (ROOT / "starter" / "manifest.txt").is_file()

MILL_WORDS = ("bead", "cell", "gate", "fence", "crew", "canon", "handoff", "finding")
CUES = re.compile(r"\b(?:is|are|means|called)\b")


# --- reading the files -------------------------------------------------------

def fenced_lines(text: str) -> list[tuple[int, str]]:
    """(line number, line) for every line inside a ``` fence, fence lines excluded."""
    out, inside = [], False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip().startswith("```"):
            inside = not inside
        elif inside:
            out.append((number, line))
    return out


def subcommands() -> set[str]:
    import argparse

    from watermill.cli import build_parser

    for action in build_parser()._actions:  # argparse offers no public way to list them
        if isinstance(action, argparse._SubParsersAction):
            return set(action.choices)
    raise AssertionError("watermill has no subcommands")


def make_targets(makefile: str) -> set[str]:
    return set(re.findall(r"^([A-Za-z_-]+):", makefile, re.MULTILINE))


def private_words() -> list[str]:
    """The word list, or [] in a built starter, which does not ship `starter/`."""
    path = ROOT / "starter" / "private-words.txt"
    if not path.is_file():
        return []
    words = [w.strip() for w in path.read_text().splitlines()]
    return [w for w in words if w and not w.startswith("#")]


def shipped_scripts() -> set[str]:
    """The `scripts/` files the starter holds: the builder's decision here, the disk there."""
    if SOURCE:
        from watermill.starter import select

        return {p for p in select(ROOT) if p.startswith("scripts/")}
    return {p.relative_to(ROOT).as_posix() for p in (ROOT / "scripts").rglob("*") if p.is_file()}


# --- the checks: (name, text, what is real) -> problems ----------------------

_WATERMILL = re.compile(r"(?<![\w/.-])(?:\./)?(?:bin/)?watermill\s+([a-z][a-z-]*)")
_MAKE = re.compile(r"(?<![\w/.-])make\s+([a-z][a-z-]*)")
_CD = re.compile(r"^\s*(?:\$\s+)?cd\s+(\S+)")
_INLINE = re.compile(r"`([^`\n]+)`")


def _quoted(text: str) -> list[tuple[int, str, bool]]:
    """(line number, quoted text, in the factory) for every fenced line and every
    inline code span. A fenced line after `cd <folder not named water-mill>` in the
    same fence is not in the factory; `cd -` or `cd .../water-mill` comes back."""
    out, inside, factory = [], False, True
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip().startswith("```"):
            inside, factory = not inside, True
            continue
        if inside:
            cd = _CD.match(line)
            if cd:
                target = cd.group(1).rstrip("/")
                factory = target == "-" or target.rsplit("/", 1)[-1] == "water-mill"
            out.append((number, line, factory))
        else:
            out.extend((number, span, True) for span in _INLINE.findall(line))
    return out


def command_problems(name: str, text: str, subs: set[str], targets: set[str]) -> list[str]:
    found = []
    for number, quoted, factory in _quoted(text):
        for sub in _WATERMILL.findall(quoted):
            if sub not in subs:
                found.append(f"{name}:{number}: no such subcommand '{sub}': {quoted.strip()}")
        for target in _MAKE.findall(quoted) if factory else []:
            if target not in targets:
                found.append(f"{name}:{number}: no such make target '{target}': {quoted.strip()}")
    return found


def quoted_command_count(text: str) -> int:
    """How many watermill and make commands the check above reads in `text`."""
    return sum(len(_WATERMILL.findall(q)) + len(_MAKE.findall(q)) for _, q, _f in _quoted(text))


_SCRIPT = re.compile(r"(?<![\w./-])scripts/[\w.-]+")


def script_problems(name: str, text: str, shipped: set[str]) -> list[str]:
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        for path in _SCRIPT.findall(line):
            if path not in shipped:
                found.append(f"{name}:{number}: '{path}' is not shipped by the starter")
    return found


def word_problems(name: str, text: str, words: list[str]) -> list[str]:
    if not words:  # a built starter ships no list; an empty pattern would match every line
        return []
    rx = re.compile("(?<![A-Za-z])(?:" + "|".join(re.escape(w) for w in words) + ")", re.I)
    return [f"{name}:{n}: {line.strip()}"
            for n, line in enumerate(text.splitlines(), start=1) if rx.search(line)]


def _term(word: str) -> re.Pattern[str]:
    return re.compile(rf"\b{word}(?:s|es)?\b", re.I)


def _is_term(span: str) -> bool:
    """A bold span that names a thing (up to three words, no punctuation), as opposed
    to bold used for a lead-in such as "**What a bead needs.**"."""
    return len(span.split()) <= 3 and not re.search(r"[.:?!`]", span)


def _line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def definition_problems(name: str, text: str) -> list[str]:
    found = []
    for word in MILL_WORDS:
        first = _term(word).search(text)
        if first is None:
            found.append(f"{name}: '{word}' is never used, so never defined")
            continue
        bold = [m for m in re.finditer(r"\*\*([^*\n]+)\*\*", text)
                if _is_term(m.group(1)) and _term(word).search(m.group(1))]
        where = f"{name}:{_line_of(text, first.start())}"
        if not bold or not (bold[0].start() <= first.start() < bold[0].end()):
            found.append(f"{where}: first use of '{word}' is not the bold definition")
            continue
        start = max(text.rfind(". ", 0, first.start()), text.rfind("\n\n", 0, first.start()))
        ends = [i for i in (text.find(". ", first.end()), text.find("\n\n", first.end())) if i != -1]
        sentence = text[start + 1: min(ends) if ends else len(text)]
        if not CUES.search(sentence):
            found.append(f"{where}: the sentence with '{word}' does not say what it is")
        if len(bold) > 1:
            found.append(f"{name}:{_line_of(text, bold[1].start())}: '{word}' is defined twice")
    return found


def _without_fences(text: str) -> str:
    """The text with every fenced block blanked line by line, so line numbers hold."""
    out, inside = [], False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            inside = not inside
            out.append("")
        else:
            out.append("" if inside else line)
    return "\n".join(out)


def undefined_in_readme(name: str, text: str) -> list[str]:
    text = _without_fences(text)  # a command such as `doctor --gate` is not prose
    return [f"{name}:{_line_of(text, m.start())}: README uses the mill word '{w}'"
            for w in MILL_WORDS if (m := _term(w).search(text))]


# --- the real files ----------------------------------------------------------

def _read(rel: str) -> str:
    base = OVERLAY if SOURCE and rel in GUIDES else ROOT
    return (base / rel).read_text()


def test_every_quoted_command_is_real():
    targets = make_targets((ROOT / "Makefile").read_text())
    subs = subcommands()
    for rel in COMMAND_DOCS:  # a doc whose commands the check cannot see would pass on nothing
        assert quoted_command_count(_read(rel)) > 0, f"{rel}: no quoted command found"
    problems = [p for rel in COMMAND_DOCS for p in command_problems(rel, _read(rel), subs, targets)]
    assert not problems, "\n" + "\n".join(problems)


def test_every_quoted_script_is_shipped():
    shipped = shipped_scripts()
    assert shipped, "no scripts found: the check would pass on nothing"
    problems = [p for rel in GUIDES for p in script_problems(rel, _read(rel), shipped)]
    assert not problems, "\n" + "\n".join(problems)


def test_the_guides_name_no_private_project():
    words = private_words()
    if SOURCE:  # where the list exists it must have been read
        assert {"zimmy", "hillel"} <= {w.lower() for w in words}, "the word list was read empty"
    problems = [p for rel in GUIDES for p in word_problems(rel, _read(rel), words)]
    assert not problems, "\n" + "\n".join(problems)


def test_every_mill_word_is_defined_once_where_first_used():
    problems = definition_problems("docs/START-HERE.md", _read("docs/START-HERE.md"))
    assert not problems, "\n" + "\n".join(problems)


def test_the_readme_uses_no_mill_word():
    problems = undefined_in_readme("README.md", _read("README.md"))
    assert not problems, "\n" + "\n".join(problems)


# --- each check can fail: plant one offending line ---------------------------

SUBS = {"projects", "add", "validate", "doctor"}
TARGETS = {"install", "verify"}
FENCE = "```bash\n{}\n```\n"


def test_planted_unknown_subcommand_is_named():
    text = "intro\n" + FENCE.format("./bin/watermill frobnicate x")
    assert command_problems("G.md", text, SUBS, TARGETS) == [
        "G.md:3: no such subcommand 'frobnicate': ./bin/watermill frobnicate x"]
    for prefix in ("watermill ", "bin/watermill ", "$ ./bin/watermill ", "$ watermill "):
        assert command_problems("G", FENCE.format(prefix + "nope"), SUBS, TARGETS), prefix
    assert command_problems("G", FENCE.format("./bin/watermill doctor --gate"), SUBS, TARGETS) == []


def test_an_inline_command_is_checked_and_plain_prose_is_not():
    assert command_problems("G", "run `watermill frobnicate` now\n", SUBS, TARGETS) == [
        "G:1: no such subcommand 'frobnicate': watermill frobnicate"]
    assert command_problems("G", "run `make ship-it`\n", SUBS, TARGETS) == [
        "G:1: no such make target 'ship-it': make ship-it"]
    assert command_problems("G", "then make sure watermill works\n", SUBS, TARGETS) == []
    assert command_problems("G", "the branch `watermill/<date>`\n", SUBS, TARGETS) == []


def test_planted_unknown_make_target_is_named():
    problems = command_problems("G", FENCE.format("make verify\nmake ship-it"), SUBS, TARGETS)
    assert problems == ["G:3: no such make target 'ship-it': make ship-it"]
    assert command_problems("G", FENCE.format("true && make ship-it"), SUBS, TARGETS)


def test_a_make_line_after_cd_out_of_the_factory_is_not_checked_until_cd_back():
    away = FENCE.format("cd ../example\nmake test\ncd ../water-mill\nmake ship-it")
    assert command_problems("G", away, SUBS, TARGETS) == [
        "G:5: no such make target 'ship-it': make ship-it"]
    back = FENCE.format("cd ../example\nmake test\ncd -\nmake ship-it")
    assert command_problems("G", back, SUBS, TARGETS) == [
        "G:5: no such make target 'ship-it': make ship-it"]
    into = FENCE.format("cd water-mill\nmake ship-it")  # cloning into the factory, then in it
    assert command_problems("G", into, SUBS, TARGETS) == [
        "G:3: no such make target 'ship-it': make ship-it"]
    fresh = FENCE.format("cd ../example") + FENCE.format("make ship-it")  # a new fence starts home
    assert command_problems("G", fresh, SUBS, TARGETS) == [
        "G:5: no such make target 'ship-it': make ship-it"]
    # a watermill command is checked wherever it runs
    assert command_problems("G", FENCE.format("cd ../example\nwatermill nope"), SUBS, TARGETS)


def test_planted_unshipped_script_is_named():
    text = "ok scripts/a.sh and\nnot `scripts/b.sh`\n"
    assert script_problems("G", text, {"scripts/a.sh"}) == [
        "G:2: 'scripts/b.sh' is not shipped by the starter"]
    assert script_problems("G", "cd scripts/\n", set()) == []  # a folder is not a script path


def test_planted_private_word_is_named_and_scheme_is_not():
    assert word_problems("G", "fine\nsee Hillel-Programming\n", ["hillel"]) == [
        "G:2: see Hillel-Programming"]
    assert word_problems("G", "a scheme\n", ["cheme"]) == []
    assert word_problems("G", "any line at all\n", []) == []


GOOD = ("A task is called a **bead**. The **cell** is a project. The **gate** is a command. "
        "The **fence** is a list. The **crew** is four agents. **Canon** is a folder. "
        "A **handoff note** is a file. A **finding** is a sentence.\n")


def test_planted_definition_faults_are_named():
    assert definition_problems("S", GOOD) == []
    unbold = GOOD.replace("**bead**", "bead")
    assert definition_problems("S", unbold) == ["S:1: first use of 'bead' is not the bold definition"]
    early = "We use beads here.\n\n" + GOOD
    assert definition_problems("S", early) == ["S:1: first use of 'bead' is not the bold definition"]
    no_say = GOOD.replace("The **gate** is a command.", "The **gate** command.")
    assert definition_problems("S", no_say) == ["S:1: the sentence with 'gate' does not say what it is"]
    twice = GOOD + "Again the **fence** is a list.\n"
    assert definition_problems("S", twice) == ["S:2: 'fence' is defined twice"]
    never = GOOD.replace("A **finding** is a sentence.", "")
    assert definition_problems("S", never) == ["S: 'finding' is never used, so never defined"]


def test_planted_mill_word_in_the_readme_is_named():
    assert undefined_in_readme("R", "line\nRun the gate.\n") == ["R:2: README uses the mill word 'gate'"]
    assert undefined_in_readme("R", "Run the checks.\n") == []
    assert undefined_in_readme("R", "```bash\ndoctor --gate\n```\nfine\n") == []
    assert undefined_in_readme("R", "```bash\nx\n```\nthe gate\n") == [
        "R:4: README uses the mill word 'gate'"]
