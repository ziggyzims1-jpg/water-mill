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
4. one of the eight mill words (bead, cell, gate, fence, crew, canon, handoff,
   finding) is not defined where START-HERE first uses it, or is defined twice.

5. a section of the guide names one agent (Claude Code or Codex) and not the other,
   and does not say why not (water-mill-eak);
6. a Codex line of the guide (a list item that starts `- **Codex`) carries none of
   the labels that say what it rests on, or does not point at `docs/CODEX.md`;
   and no shipped reader doc says anything works, runs or was tried out in Codex;
7. the starter's `AGENTS.md` and `CLAUDE.md` differ anywhere but in a named place:
   Codex reads only the first, so it carries what the second carries. "Carries"
   means every paragraph, in order, is the same once three things are set aside:
   the blocks `bd` writes (`<!-- BEGIN BEADS ... END BEADS -->`), a block between
   `<!-- BEGIN CLAUDE-ONLY -->` and `<!-- END CLAUDE-ONLY -->` (allowed in
   `CLAUDE.md` only) and one between `CODEX-ONLY` markers (`AGENTS.md` only);
8. a shipped reader doc tells the reader to type a `make` target of the factory's
   Makefile and does not say, within `NOTE_WINDOW` lines of the first such command,
   that macOS's make (3.81) is refused, that the reader types `gmake`, and where the
   whole explanation is ("What you need"). Which docs: `reader_docs()`. Left out on
   purpose, because they are history or a protocol amended only by dated amendment:
   `docs/STATUS.md`, `docs/TRIAL.md`, `docs/adr/`, `docs/calibration/`, `HANDOFF*`;
   and the crew's and the skills' own files, which are instructions to an agent, not
   a page a reader types from.

9. the own-copy step is not first: README.md must make the reader's own copy (a
   "Make your own copy" section) before its first-run command, give the three routes
   in the owner's order (the "Use this template" button, only "if the button is
   there"; then duplicating with `git clone --bare` and `git push --mirror`; then a
   plain download), and START-HERE 3.1 must do the same and show the same duplicate
   commands as the README (water-mill-8p2);

10. the starter's `CLAUDE.md` or `AGENTS.md`, in the paragraph that says the copy
   must be a git repository, does not name a route START-HERE 3.1 gives (each
   `*Route N: ...*` heading), or the guide has a route this check has no word for;

Private project names are not checked here. The leak check
(`watermill/leakcheck.py`, run in the gate by `tests/instance/test_leakcheck.py`
on a built starter) owns that matching for every file a newcomer reads,
these two included, and no test keeps its own copy of it.

THE CONVENTION THAT MAKES (4) CHECKABLE. The first use of each mill word in
`START-HERE.md`, in any form (`bead`, `beads`, "Bead", in a code block or not),
is in bold (`**bead**`, `**handoff note**`; a term is a bold span of up to three
words with no punctuation, so a bold lead-in such as "**What a bead needs.**" is
not one), and the sentence that holds it also holds `is`, `are`, `means` or
`called`. A word is defined once: no other term span holds it. `README.md`
uses none of the eight words in its prose (fenced commands are not prose), so
it defines none.

SEAMS. The two guide files and, for (7) and (10), the two instruction files as text;
`build_parser()` for the subcommands; the Makefile's targets;
`watermill.starter.select(ROOT)` for what ships. Each check is a function of
(text, what is real), so a self-test below plants one offending line and shows the
check name it. A rule that cannot fail is not a rule.

NO TEST FUNCTION SKIPS. There is no `skipif`, `importorskip` or `skip` call in
this module; the two places differ by data (`SOURCE` below), not by skipping.
Run with `-rs` to see it: the summary has no "skipped".
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from test_codex_doc import SOURCE_TAGS, TAGS, unsupported_claims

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


# --- both agents, in every section ---------------------------------------------

_CLAUDE = re.compile(r"\bClaude Code\b|`claude`")
_CODEX = re.compile(r"\bCodex\b|`codex`")
ONE_AGENT = re.compile(r"^One agent only:", re.M)


def _sections(text: str) -> list[tuple[int, str, str]]:
    """(first line, heading, body) for the text before the first `## ` heading and for
    each `## ` section after it. A `## ` inside a fence is not a heading."""
    out, inside, start, head, body = [], False, 1, "(top)", []
    for number, line in enumerate(text.splitlines(), start=1):
        if line.strip().startswith("```"):
            inside = not inside
        if not inside and line.startswith("## "):
            out.append((start, head, "\n".join(body)))
            start, head, body = number, line[3:].strip(), []
        else:
            body.append(line)
    out.append((start, head, "\n".join(body)))
    return out


def agent_problems(name: str, text: str) -> list[str]:
    found = []
    for line, head, body in _sections(text):
        claude, codex = bool(_CLAUDE.search(body)), bool(_CODEX.search(body))
        if claude != codex and not ONE_AGENT.search(body):
            named, missing = ("Claude Code", "Codex") if claude else ("Codex", "Claude Code")
            found.append(f"{name}:{line}: section '{head}' names {named} and not {missing}, "
                         "and has no line starting 'One agent only:'")
    return found


#: what a Codex line may rest on, START-HERE section 1 says what each means. Built from
#: `test_codex_doc.TAGS`, the one list of what a statement in docs/CODEX.md may rest on,
#: so the two cannot drift: the guide writes that page's three bracketed tags out in words
#: (`SOURCE_WORDS`, in the order of `SOURCE_TAGS`) and keeps its plain words as they are,
#: but for "none needed", which marks a step that is no agent feature and so is never on
#: a Codex line. "cannot tell" is the guide's own: a fact that could not be found.
SOURCE_WORDS = ("read in Codex's source", r"printed by `codex --help`", "Codex's own account")
assert len(SOURCE_WORDS) == len(SOURCE_TAGS)
CODEX_LABELS = re.compile("|".join(
    SOURCE_WORDS
    + tuple(t for t in TAGS if t not in SOURCE_TAGS and t != "none needed")
    + ("cannot tell",)))


def codex_items(text: str) -> list[tuple[int, str]]:
    """(line number, text) of every list item that starts `- **Codex`, continuation
    lines (indented or blank) included."""
    lines, out, i = text.splitlines(), [], 0
    while i < len(lines):
        if lines[i].startswith("- **Codex"):
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].startswith("  ")):
                j += 1
            out.append((i + 1, "\n".join(lines[i:j])))
            i = j
        else:
            i += 1
    return out


def codex_line_problems(name: str, text: str) -> list[str]:
    found = []
    for number, item in codex_items(text):
        item = " ".join(item.split())      # a label may wrap across lines
        if not CODEX_LABELS.search(item):
            found.append(f"{name}:{number}: a Codex line with no label (what it rests on)")
        if "CODEX.md" not in item:
            found.append(f"{name}:{number}: a Codex line that does not point at docs/CODEX.md")
    return found


# A claim is a claim verb, then "in|with|on|under Codex", in one sentence, with no
# other claim verb and no ";" or "|" between. It is read over wrapped lines, and a
# `code span` is not read. It is not a claim when (1) the sentence carries the label
# "to be tried" ("To be tried: ...", or the label after "(", ":" or "|"); (2) a
# negation, "whether", "if", "is to be" or "who" governs the verb: it stands in the
# same clause just before it, or the words are "runs nothing in" or "not in Codex";
# (3) "run" is a noun ("a first run in Codex"); (4) "run" tells the reader what to do
# (it opens the sentence, or follows "you", "then" or "next"); (5) it is the dated
# record of one run: "run ... once in Codex" in a sentence with an ISO date.
# An excuse no planted line needs is not here: add the line with the word.
# NOT CAUGHT: Codex before the verb ("In Codex it runs", "Codex runs it"), "in the
# Codex app", more than 40 characters between verb and "in", other verbs, and a
# negation about something else just before the verb ("The crew that never fails
# runs in Codex"). FLAGGED THOUGH HONEST: "No role runs in Codex" and "It cannot be
# run in Codex" (write "Nothing runs", "It can not"), "two runs in Codex", and any
# line with "works in Codex", labelled or not (`unsupported_claims` has no excuse).
_VERB = r"(?:works?|worked|runs?|ran|proven|proved|tested|verified)"
_CLAIM = re.compile(
    rf"\b(?P<verb>{_VERB})\b(?P<gap>(?:(?!\b{_VERB}\b)[^;|]){{0,40}}?)"
    r"\b(?:in|with|on|under)\s+[*_]*Codex\b", re.I)
_LABEL = re.compile(r"\bto be tried[*_]*:|[(:|][\s*_]*to be tried\b", re.I)
_NEGATION = re.compile(
    r"\b(?:(?:not(?!\s+only\b)|never|nobody|nothing|neither|whether|if)\b|"
    r"(?:(?:is|are|yet|still) to be|who)$)|n't\b", re.I)
_CLAUSE_BREAK = re.compile(r"[,;:()|]|\b(?:and|but)\b", re.I)
_NEGATED_GAP = re.compile(r"^\s*nothing\b|\bnot\s*$", re.I)
_RUN_NOUN_BEFORE = {"a", "one", "the", "first", "cloud"}
_RUN_ORDER_BEFORE = {"", "you", "then", "next"}
_CODE = re.compile(r"`([^`]*)`")               # a command's name is not a verb here
_SENTENCE_END = re.compile(r"(?<=[.!?])[*_)\"']*\s+")
_NEW_BLOCK = re.compile(r"\s*(?:[-*#>|]|\d+\.\s)")


def blocks(text: str):
    """(first line number, text) of each paragraph, list item, table row or heading,
    its wrapped lines joined."""
    first, held = 0, []
    for number, line in enumerate(text.splitlines() + [""], start=1):
        if held and (not line.strip() or _NEW_BLOCK.match(line)):
            yield first, " ".join(held)
            held = []
        if line.strip():
            first = first if held else number
            held.append(line.strip())


def _span(code: re.Match) -> str:
    return "Codex" if code[1] == "Codex" else "x"


def claims(sentence: str):
    """The claim matches of one sentence that no rule above excuses."""
    if _LABEL.search(sentence):
        return
    for match in _CLAIM.finditer(sentence):
        verb, gap = match["verb"].lower(), match["gap"]
        before = sentence[:match.start()]
        clause = _CLAUSE_BREAK.split(before)[-1].split()
        if _NEGATION.search(" ".join(clause[-5:])) or _NEGATED_GAP.search(gap):
            continue
        words = re.sub(r"[*_`#>\"'\[\],-]", " ", before).lower().split()
        last = words[-1] if words else ""
        if verb == "run" and (last in _RUN_NOUN_BEFORE or last in _RUN_ORDER_BEFORE):
            continue
        if (verb in ("run", "ran") and re.search(r"(?<!at least )\bonce\s*$", gap)
                and re.search(r"\b\d{4}-\d\d-\d\d\b", sentence)):
            continue
        yield match


def works_in_codex_problems(name: str, text: str) -> list[str]:
    """Sentences that claim something works, runs or was tried out in Codex:
    `test_codex_doc.unsupported_claims` (its rule, run over the reader docs too) and
    the wider rule above."""
    found = [f"{name}: {c}" for c in unsupported_claims(text)]
    for number, block in blocks(text):
        for sentence in _SENTENCE_END.split(_CODE.sub(_span, block)):
            for match in claims(sentence):
                found.append(f"{name}:{number}: says something works or runs in Codex: "
                             f"{sentence[max(0, match.start() - 30):match.end() + 10]}")
    return found


# --- AGENTS.md carries what CLAUDE.md carries ------------------------------------

_BD_BLOCK = re.compile(r"<!-- BEGIN BEADS .*?<!-- END BEADS [^>]*-->", re.S)


def _only(kind: str) -> re.Pattern[str]:
    return re.compile(rf"<!-- BEGIN {kind}-ONLY -->.*?<!-- END {kind}-ONLY -->", re.S)


def paragraphs(text: str, own_only: str) -> list[str]:
    """The paragraphs a file carries in common: `bd`'s blocks and the file's own named
    place are set aside."""
    text = _BD_BLOCK.sub("", _only(own_only).sub("", text))
    return [" ".join(p.split()) for p in re.split(r"\n\s*\n", text) if p.strip()]


def pair_problems(claude: str, agents: str) -> list[str]:
    found = []
    if "CODEX-ONLY" in claude:
        found.append("CLAUDE.md holds a CODEX-ONLY block: that place belongs to AGENTS.md")
    if "CLAUDE-ONLY" in agents:
        found.append("AGENTS.md holds a CLAUDE-ONLY block: that place belongs to CLAUDE.md")
    for kind, text, name in (("CLAUDE", claude, "CLAUDE.md"), ("CODEX", agents, "AGENTS.md")):
        if text.count(f"<!-- BEGIN {kind}-ONLY -->") != text.count(f"<!-- END {kind}-ONLY -->"):
            found.append(f"{name}: a {kind}-ONLY marker is not closed")
    a, b = paragraphs(claude, "CLAUDE"), paragraphs(agents, "CODEX")
    for i in range(max(len(a), len(b))):
        mine = a[i] if i < len(a) else "(nothing)"
        theirs = b[i] if i < len(b) else "(nothing)"
        if mine != theirs:
            found.append(f"paragraph {i + 1} differs. CLAUDE.md: {mine[:70]!r}; "
                         f"AGENTS.md: {theirs[:70]!r}")
            break
    return found


# --- the Mac note, once, at the first make command -----------------------------------

NOTE_WINDOW = 15
EXEMPT_DOCS = {"docs/STATUS.md", "docs/TRIAL.md"}


def first_make_command(text: str, targets: set[str]) -> int | None:
    """The first line that quotes a factory `make` (or `gmake`) target, or None."""
    rx = re.compile(r"(?<![\w/.-])g?make\s+([a-z][a-z-]*)")
    hits = [n for n, quoted, _f in _quoted(text) for target in rx.findall(quoted)
            if target in targets]
    return min(hits) if hits else None


def mac_note_problems(name: str, text: str, targets: set[str]) -> list[str]:
    line = first_make_command(text, targets)
    if line is None:
        return []
    lines = text.splitlines()
    near = "\n".join(lines[max(0, line - 1 - NOTE_WINDOW): line + NOTE_WINDOW])
    missing = [what for what, rx in (("3.81", r"3\.81"), ("gmake", r"\bgmake\b"),
                                     ('"What you need"', r"What you need")) if not re.search(rx, near)]
    if not missing:
        return []
    return [f"{name}:{line}: the first make command has no Mac note within {NOTE_WINDOW} "
            f"lines (missing: {', '.join(missing)})"]


def reader_docs() -> dict[str, Path]:
    """Label -> path of every shipped doc a reader types commands from. In this repository
    both the root file and the overlay's own version (`starter/files/`) are read; in a
    built starter, the root file only."""
    names = ["README.md", "CLAUDE.md", "AGENTS.md", "STARTER.md", "canon/README.md",
             "canon/workshop/CLAUDE.md", "knowledge/README.md"]
    bases = [("", ROOT)] + ([("starter/files/", OVERLAY)] if SOURCE else [])
    out = {}
    for prefix, base in bases:
        found = names + sorted(p.relative_to(base).as_posix() for p in (base / "docs").glob("*.md"))
        for rel in found:
            if rel not in EXEMPT_DOCS and (base / rel).is_file():
                out[prefix + rel] = base / rel
    return out


# --- the own-copy step (water-mill-8p2) ----------------------------------------

BUTTON = "Use this template"
DUPLICATE = "git clone --bare"
CONDITIONAL = re.compile(r"only if you were given access[^.]*and the button is there")


def fenced_blocks(text: str) -> list[str]:
    """Every ``` fenced block of `text`, fence lines excluded, as one string each."""
    blocks, current = [], None
    for line in text.splitlines():
        if line.strip().startswith("```"):
            if current is None:
                current = []
            else:
                blocks.append("\n".join(current))
                current = None
        elif current is not None:
            current.append(line)
    return blocks


def duplicate_commands(text: str) -> str:
    """The fenced block that duplicates the repository ('' when there is none)."""
    return next((b for b in fenced_blocks(text) if DUPLICATE in b), "")


def own_copy_problems(name: str, text: str, section: str, before: str) -> list[str]:
    """The own-copy step is in `text`, comes before `before`, and its routes are in
    the owner's order with the button promised to nobody."""
    found = []
    heading = text.find(section)
    first = text.find(before)
    if heading < 0:
        return [f"{name}: no '{section}'"]
    if first < 0:
        return [f"{name}: no '{before}' to be before"]
    if heading > first:
        return [f"{name}: '{section}' comes after '{before}'"]
    step = text[heading:first]  # the own-copy step alone: a match elsewhere proves nothing
    at = [step.find(s) for s in (BUTTON, DUPLICATE, "download")]
    if min(at) < 0:
        found.append(f"{name}: a route is missing after '{section}' (button, duplicate, download)")
    elif at != sorted(at):
        found.append(f"{name}: the routes are not in the order button, duplicate, download")
    if not CONDITIONAL.search(" ".join(step.split())):
        found.append(f"{name}: the button is not made conditional ('only if you were given access and the button is there')")
    if "--mirror" not in step:
        found.append(f"{name}: the duplicate commands lack 'git push --mirror'")
    return found


#: The word an instruction file carries for a route, found in the guide's route heading.
ROUTE_WORDS = (BUTTON, "duplicat", "plain download")


def agent_route_problems(name: str, text: str, guide: str) -> list[str]:
    """`text` (an instruction file) names every route to a copy that the guide gives."""
    routes = re.findall(r"^\*Route \d+: (.+?)\*", guide, re.M)
    if not routes:
        return ["docs/START-HERE.md: no '*Route N: ...*' heading to compare with"]
    paragraph = next((p for p in (" ".join(p.split()) for p in text.split("\n\n"))
                      if "must be a git repository" in p), "")
    found = []
    for route in routes:
        word = next((w for w in ROUTE_WORDS if w in route), None)
        if word is None:
            found.append(f"{name}: the guide's route {route!r} is new to this check (ROUTE_WORDS)")
        elif word not in paragraph:
            found.append(f"{name}: does not name the guide's route {route!r}")
    return found


# --- taking a later release --------------------------------------------------

RELEASE_SCRIPT = "scripts/take_release.py"


def release_commands(text: str) -> str:
    """The fenced block that runs the release script ('' when there is none)."""
    return next((b for b in fenced_blocks(text) if RELEASE_SCRIPT in b), "")


def release_problems(name: str, text: str) -> list[str]:
    """The guide gives the way to take a later release as commands that stop by themselves
    when the download fails, says how to write the change and what stays the person's, and
    no longer says the way is not worked out."""
    found = []
    block = release_commands(text)
    lines = [ln for ln in block.splitlines() if ln.strip()]
    if not block:
        return [f"{name}: no fenced block runs {RELEASE_SCRIPT}"]
    if not (len(lines) == 2 and lines[0].rstrip().endswith("&&")):
        found.append(f"{name}: the download and the script are not chained with && "
                     "(the script must not run when the download failed)")
    flat = " ".join(text.split())
    for needle in ("--apply", ".release-new", "projects.yaml", "knowledge/",
                   "uncommitted", "LATER release's folder", "from <yours> to <the later one>"):
        if needle not in flat:
            found.append(f"{name}: does not mention '{needle}'")
    if "not worked out" in flat:
        found.append(f"{name}: still says taking a later release is not worked out")
    return found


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


def test_every_mill_word_is_defined_once_where_first_used():
    problems = definition_problems("docs/START-HERE.md", _read("docs/START-HERE.md"))
    assert not problems, "\n" + "\n".join(problems)


def test_the_readme_uses_no_mill_word():
    problems = undefined_in_readme("README.md", _read("README.md"))
    assert not problems, "\n" + "\n".join(problems)


def test_every_section_of_the_guide_names_both_agents_or_says_why_not():
    problems = [p for rel in GUIDES for p in agent_problems(rel, _read(rel))]
    assert not problems, "\n" + "\n".join(problems)


def test_every_codex_line_of_the_guide_is_labelled_and_points_at_the_codex_doc():
    guide = _read("docs/START-HERE.md")
    assert codex_items(guide), "the guide has no Codex line: the check would pass on nothing"
    problems = [p for rel in GUIDES for p in codex_line_problems(rel, _read(rel))]
    assert not problems, "\n" + "\n".join(problems)


def test_no_shipped_reader_doc_says_anything_works_in_codex():
    docs = reader_docs()
    assert len(docs) >= 8, sorted(docs)
    problems = [p for label, path in docs.items()
                for p in works_in_codex_problems(label, path.read_text())]
    assert not problems, "\n" + "\n".join(problems)


def test_the_starter_agents_file_carries_what_the_claude_file_carries():
    base = OVERLAY if SOURCE else ROOT
    claude, agents = (base / "CLAUDE.md").read_text(), (base / "AGENTS.md").read_text()
    assert len(paragraphs(claude, "CLAUDE")) > 5, "too little in common to compare"
    problems = pair_problems(claude, agents)
    assert not problems, "\n" + "\n".join(problems)


def test_every_reader_doc_with_a_make_command_has_the_mac_note_at_the_first():
    targets = make_targets((ROOT / "Makefile").read_text())
    docs = reader_docs()
    with_command = [label for label, path in docs.items()
                    if first_make_command(path.read_text(), targets) is not None]
    assert len(with_command) >= 6, with_command   # the check would pass on nothing
    problems = [p for label, path in docs.items()
                for p in mac_note_problems(label, path.read_text(), targets)]
    assert not problems, "\n" + "\n".join(problems)


# --- each check can fail: plant one offending line ---------------------------

SUBS = {"projects", "add", "validate", "doctor"}
TARGETS = {"install", "verify"}
FENCE = "```bash\n{}\n```\n"


def test_the_readme_makes_the_own_copy_before_the_first_run_command():
    readme = _read("README.md")
    assert not own_copy_problems("README.md", readme, "## Make your own copy", "scripts/init.sh --example")
    assert readme.index("## Make your own copy") < readme.index("## The first run")


def test_start_here_gives_the_routes_in_order_in_section_3_1():
    guide = _read("docs/START-HERE.md")
    assert not own_copy_problems("docs/START-HERE.md", guide, "**3.1 Get the starter.**",
                                 "**3.2 Install and check.**")


def test_the_readme_and_the_guide_show_the_same_duplicate_commands():
    readme, guide = (duplicate_commands(_read(rel)) for rel in GUIDES)
    assert readme and readme == guide, f"README:\n{readme}\n\nSTART-HERE:\n{guide}"
    assert readme.splitlines()[:2] == [
        "git clone --bare <starter-url> water-mill-original.git",
        "git -C water-mill-original.git push --mirror <your-copy>"]


def test_the_instruction_files_name_every_route_the_guide_gives():
    base = OVERLAY if SOURCE else ROOT
    guide = _read("docs/START-HERE.md")
    problems = [p for name in ("CLAUDE.md", "AGENTS.md")
                for p in agent_route_problems(name, (base / name).read_text(), guide)]
    assert not problems, "\n" + "\n".join(problems)


def test_planted_route_the_instruction_file_does_not_name_is_named():
    guide = ('*Route 1: "Use this template".* a\n*Route 2: duplicate the repository.* b\n'
             "*Route 3: a plain download.* c\n")
    good = ('It must be a git repository. "Use this template", duplicating, or a plain\n'
            "download.\n")
    assert agent_route_problems("C", good, guide) == []
    assert agent_route_problems("C", good.replace("duplicating, ", "") + "\nduplicating\n",
                                guide) == ["C: does not name the guide's route 'duplicate the repository.'"]
    assert agent_route_problems("C", good, guide + "*Route 4: a fork.* d\n") == [
        "C: the guide's route 'a fork.' is new to this check (ROUTE_WORDS)"]
    assert agent_route_problems("C", good, "no headings\n") == [
        "docs/START-HERE.md: no '*Route N: ...*' heading to compare with"]


def test_both_guides_give_the_commands_for_taking_a_later_release_and_they_match():
    texts = {rel: _read(rel) for rel in GUIDES}
    problems = [p for rel, text in texts.items() for p in release_problems(rel, text)]
    assert not problems, "\n" + "\n".join(problems)
    readme, guide = (release_commands(t) for t in texts.values())
    assert readme == guide, f"README:\n{readme}\n\nSTART-HERE:\n{guide}"


def test_planted_release_faults_are_named():
    good = ("run\n```bash\ngit clone <starter-url> water-mill-release &&\n"
            "python3 water-mill-release/scripts/take_release.py water-mill\n```\n"
            "--apply .release-new projects.yaml knowledge/ uncommitted\n"
            "the script in the LATER release's folder, from <yours> to <the later one>\n")
    assert release_problems("R", good) == []
    unchained = good.replace(" &&", "")
    assert release_problems("R", unchained) == [
        "R: the download and the script are not chained with && "
        "(the script must not run when the download failed)"]
    assert release_problems("R", good + "It is not worked out yet.\n") == [
        "R: still says taking a later release is not worked out"]
    assert release_problems("R", good.replace(".release-new", "")) == [
        "R: does not mention '.release-new'"]
    assert release_problems("R", "nothing\n") == [f"R: no fenced block runs {RELEASE_SCRIPT}"]
    assert release_problems("R", good.replace("LATER release's folder", "release")) == [
        "R: does not mention 'LATER release's folder'"]


def test_planted_own_copy_faults_are_named():
    good = ("## Make your own copy\nUse this template, only if you were given access and the "
            "button is there\ngit clone --bare x\ngit push --mirror y\nA plain download\n"
            "## The first run\nrun\n")
    args = ("R", good, "## Make your own copy", "## The first run")
    assert own_copy_problems(*args) == []
    assert own_copy_problems("R", "## The first run\nrun\n" + good.split("## The first run")[0],
                             "## Make your own copy", "## The first run") == [
        "R: '## Make your own copy' comes after '## The first run'"]
    swapped = good.replace("Use this template", "download").replace("A plain download", "Use this template")
    assert own_copy_problems("R", swapped, "## Make your own copy", "## The first run") == [
        "R: the routes are not in the order button, duplicate, download"]
    promised = good.replace("and the button is there", "always")
    assert own_copy_problems("R", promised, "## Make your own copy", "## The first run") == [
        "R: the button is not made conditional ('only if you were given access and the button is there')"]
    assert own_copy_problems("R", "nothing\n", "## Make your own copy", "## The first run") == [
        "R: no '## Make your own copy'"]
    # The routes, the condition and --mirror count only inside the step, not after it.
    hollow = "## Make your own copy\nmake a copy\n## The first run\n" + good.split("\n", 1)[1]
    assert own_copy_problems("R", hollow, "## Make your own copy", "## The first run") == [
        "R: a route is missing after '## Make your own copy' (button, duplicate, download)",
        "R: the button is not made conditional ('only if you were given access and the button is there')",
        "R: the duplicate commands lack 'git push --mirror'"]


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


SECTIONS = "intro\n\n## 1. One\nClaude Code and Codex.\n\n## 2. Two\n{}\n"
ONLY_CLAUDE = ("G:6: section '2. Two' names Claude Code and not Codex, and has no line "
               "starting 'One agent only:'")


def test_planted_section_naming_one_agent_is_named():
    assert agent_problems("G", SECTIONS.format("nothing about either")) == []
    assert agent_problems("G", SECTIONS.format("Use Claude Code and `codex`.")) == []
    assert agent_problems("G", SECTIONS.format("Use Claude Code here.")) == [ONLY_CLAUDE]
    assert agent_problems("G", SECTIONS.format("Codex only.")) == [
        "G:6: section '2. Two' names Codex and not Claude Code, and has no line starting "
        "'One agent only:'"]
    assert agent_problems("G", SECTIONS.format("Codex.\nOne agent only: no equivalent.")) == []
    fenced = SECTIONS.format("```text\n## Claude Code\n```")   # a heading inside a fence
    assert agent_problems("G", fenced) == [ONLY_CLAUDE]


def test_planted_codex_line_without_a_label_or_the_pointer_is_named():
    good = "- **Codex:** do it (to be tried; `docs/CODEX.md`, row T4).\n"
    assert codex_line_problems("G", good) == []
    assert codex_line_problems("G", "- **Codex:** do it. `docs/CODEX.md`.\n") == [
        "G:1: a Codex line with no label (what it rests on)"]
    assert codex_line_problems("G", "- **Codex:** do it, to be tried.\n") == [
        "G:1: a Codex line that does not point at docs/CODEX.md"]
    wrapped = "- **Codex:** reads it\n  (read in Codex's source;\n  `docs/CODEX.md`).\n\nnext\n"
    assert codex_line_problems("G", "- **Codex:** do it (to be\n  tried; `docs/CODEX.md`).\n") == []
    assert codex_line_problems("G", wrapped) == []
    after = "- **Codex:** do it.\n\nto be tried, see CODEX.md\n"   # outside the item
    assert len(codex_line_problems("G", after)) == 2
    assert codex_line_problems("G", "- **Claude Code:** anything.\n") == []


def test_planted_works_in_codex_wording_is_named():
    assert works_in_codex_problems("G", "It is to be tried in Codex.\n") == []
    assert works_in_codex_problems("G", "This works in Codex.\n")
    assert works_in_codex_problems("G", "That worked well with Codex today.\n")
    assert works_in_codex_problems("G", "The source says it loads.\n\nOther.")  # untagged
    assert works_in_codex_problems("G", "The source says it loads [S1].\n") == []


@pytest.mark.parametrize("claim", [
    "The crew runs in Codex.",
    "The crew ran in Codex.",
    "All four roles run in Codex.",
    "The crew works on Codex.",
    "All four roles work with Codex.",
    "The skill can be run in Codex.",
    "It is proven in Codex.",
    "It was proved with Codex.",
    "It was tested with Codex.",
    "This is verified on Codex.",
    "The hook is tested under Codex.",
    "The crew\nruns in Codex.",                        # wrapped over two lines
    "- The hook was tested\n  in Codex.",              # wrapped list item
    "The roles that run in Codex are four.",
    "It is proven to run in Codex.",
    "This is not a drill: it runs in Codex.",           # an unrelated "not"
    "It is not slow and runs in Codex.",
    "It is not slow but runs in Codex.",
    "Nobody doubts that the whole crew of four roles runs in Codex.",
    "No doubt it runs in Codex.",
    "Anyone who tries can see it runs in Codex.",
    "It not only runs in Codex.",
    "The crew has been run through the four roles once in Codex.",   # no date
    "Tested in Codex: all of it.",
    "Runs in Codex: all four roles.",
    "Every bead ran at least once in Codex since 2026-12-09.",
    "With no setup it runs in Codex.",
    "It is known to be tested in Codex.",
    "The crew runs in Codex; the hooks are to be tried.",   # a label for something else
    "Open `Codex` and see: the crew runs in Codex with `make`.",
    "The crew runs in `Codex`.",
    "The crew runs in **Codex**.",
])
def test_planted_claim_about_codex_is_named(claim):
    assert works_in_codex_problems("G", claim + "\n")


@pytest.mark.parametrize("honest", [
    "Nobody has run them in Codex.",
    "Nothing here has been run in Codex.",
    "Those steps are proved in git only, not run in Codex.",
    "It has not been tested with Codex.",
    "It isn't verified on Codex.",
    "The check itself runs nothing in Codex.",
    "The rest is still unrun in Codex.",
    "Whether it runs in Codex is to be tried.",
    "If it ran in Codex, say so.",
    "A run in Codex.",
    "## 7. The checklist: a first run in Codex",
    "- **One run in Codex.** The definitions are for Claude Code.",
    "The run in Codex showed three things.",
    "It has never run in Codex.",
    "Neither route has been run in Codex.",
    "It was tested in git, not in Codex.",
    "It is to be tested in Codex.",
    "Both are to be tested in Codex.",
    "It has yet to be tested in Codex.",
    "The hook is still to be run in Codex.",
    "To be tried: runs in Codex.",
    "**To be tried**: runs in Codex.",
    "- **To be tried:** the crew runs in Codex.",
    "The crew runs in Codex (to be\ntried; `docs/CODEX.md`, row T4).",
    "The crew runs in Codex: to be tried.",
    "| T4 | The crew runs in Codex | to be tried |",
    "Next, run it in Codex.",
    "1. Run it in Codex.",
    "Open the folder and then run it in Codex.",
    "Run it in Codex and write down the result.",
    "So you run the crew's roles in Codex yourself.",
    "One practice bead has been run through the four roles once in Codex, by the\n"
    "owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3).",
    "Nobody here\nhas run it in Codex.",
    "Ask Codex to run `git stash`.",
    "It is a guide for who works with Codex.",
    "Do not run the engine (`watermill run`) with Codex.",
    "**Do hooks run.** In Codex, open the hooks view.",
    "No variable saying 'this is a Codex cloud run' was found, in Codex's source.",
])
def test_planted_honest_line_about_codex_is_not_named(honest):
    assert works_in_codex_problems("G", honest + "\n") == []


CL = "# T\n\nSame one.\n\nSame two.\n"


def test_planted_drift_between_the_instruction_files_is_named():
    both = CL + "\n<!-- BEGIN BEADS A v:1 -->\nbd text\n<!-- END BEADS A -->\n"
    assert pair_problems(CL, both) == []                       # bd's blocks are set aside
    claude = CL + "\n<!-- BEGIN CLAUDE-ONLY -->\nA hook.\n<!-- END CLAUDE-ONLY -->\n"
    agents = CL + "\n<!-- BEGIN CODEX-ONLY -->\nA status.\n<!-- END CODEX-ONLY -->\n"
    assert pair_problems(claude, agents) == []                 # each kind has its place
    assert pair_problems(CL, CL.replace("Same two.", "Same 2.")) == [
        "paragraph 3 differs. CLAUDE.md: 'Same two.'; AGENTS.md: 'Same 2.'"]
    assert pair_problems(CL, CL + "\nAn extra.\n") == [
        "paragraph 4 differs. CLAUDE.md: '(nothing)'; AGENTS.md: 'An extra.'"]
    assert pair_problems(CL + "\nAn extra.\n", CL)
    assert pair_problems(CL, CL.replace("# T", "# U"))
    other = "<!-- BEGIN CODEX-ONLY -->\nx\n<!-- END CODEX-ONLY -->\n"   # the other file's place
    assert pair_problems(claude + other, agents)
    assert pair_problems(claude, agents + other.replace("CODEX", "CLAUDE"))
    assert pair_problems(CL + "<!-- BEGIN CLAUDE-ONLY -->\nx\n", CL)     # left open
    assert pair_problems(CL, CL.replace("Same one.", "Same\none.")) == []   # wrapping is not drift


MAC = "On a Mac, macOS's own make (3.81) is refused: type `gmake` (see \"What you need\").\n"


def test_planted_make_command_without_the_mac_note_is_named():
    t = {"install", "verify"}
    assert mac_note_problems("D", "no commands here, only make sure\n", t) == []
    assert mac_note_problems("D", "run `make ship-it`\n", t) == []          # not a factory target
    assert mac_note_problems("D", "intro\n\nrun `make verify`\n", t) == [
        "D:3: the first make command has no Mac note within 15 lines "
        "(missing: 3.81, gmake, \"What you need\")"]
    assert mac_note_problems("D", MAC + "\n```bash\nmake install\n```\n", t) == []
    assert mac_note_problems("D", "```bash\nmake install\n```\n\n" + MAC, t) == []
    assert mac_note_problems("D", "type gmake (3.81)\n\n`make verify`\n", t) == [
        "D:3: the first make command has no Mac note within 15 lines "
        "(missing: \"What you need\")"]
    assert mac_note_problems("D", MAC + "\n" * 30 + "`make verify`\n", t)   # the note is too far
    assert mac_note_problems("D", "x\n`gmake verify`\n", t)               # gmake counts too
