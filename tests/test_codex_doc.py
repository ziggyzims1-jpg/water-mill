"""`docs/CODEX.md`: what keeps the doc honest, in this repository and in a built starter.

This file ships in the starter, so every check here reads only files the starter
also has: the doc, the crew definitions, and the root `AGENTS.md` and
`CLAUDE.md`. Checks that read `starter/` or this
repository's private data live in `tests/instance/test_codex_starter_files.py`, which
also builds a starter and runs this file inside it.

Seams: the files read as text. Each rule is a pure helper (`shared_run`,
`untagged_rows`, `unsupported_claims`) tested on planted text, so a rule that
cannot fail would show up, then applied to the real files. That every command
the doc quotes is a real `watermill` subcommand or `make` target is checked in
`tests/test_starter_guide.py`, which keeps the one list of docs for that check.
"""

from __future__ import annotations

import re
from pathlib import Path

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


# What may stand in a T-row's last column. Five kinds of evidence, each a tag:
# [S1].. is Codex's source code, read; [help] is what `codex --help` and `codex exec
# --help` printed on a real install (observed); [answer] is Codex's own account of its
# documentation, whose pages were not opened by us (the weakest); [repo] is what a session
# of the factory checked in the practice project's repository after the one real run
# (2026-12-09); [report] is the report Codex wrote about that run, Codex's own account,
# written in the doc as "the report says". Beside them three plain
# words: "to be tried" (nobody ran it), "no equivalent found" (the source showed none), and
# "none needed", only for a row whose step is not a Claude Code or Codex feature at all
# (NONE_NEEDED_ROWS). No other bracketed tag is allowed (`unknown_tags`).
SOURCE_TAGS = (r"\[S\d+\]", r"\[help\]", r"\[answer\]")
RUN_TAGS = (r"\[repo\]", r"\[report\]")    # only the one run, 2026-12-09; the guides' Codex lines
# rest on the three above (`tests/test_starter_guide.py` builds its labels from SOURCE_TAGS)
TAGS = SOURCE_TAGS + ("to be tried", "no equivalent found", "none needed")
TAG_OK = re.compile("|".join(TAGS + RUN_TAGS))
ANY_TAG = re.compile("|".join(SOURCE_TAGS))   # "the source says" needs a source tag, not a run tag
NONE_NEEDED_ROWS = {"T16", "T17"}
BRACKET_TAG = re.compile(r"\[([A-Za-z]+\d*)\](?!\()")   # a word in square brackets, as a tag is written;
# not a markdown link's text (`[word](url)`)
CHECKBOX = "[x]"                                    # a ticked markdown checkbox, not a tag


def untagged_rows(text: str) -> list[str]:
    """Role-table rows (`| T<n> |`) whose last column carries no source tag."""
    bad = []
    for line in text.splitlines():
        if (re.match(r"\|\s*T\d+\s*\|", line)
                and not TAG_OK.search(line.rstrip("| ").rsplit("|", 1)[-1])):
            bad.append(line[:60])
    return bad


def unknown_tags(text: str) -> list[str]:
    """Bracketed tags in the doc that are not one of the five kinds (`[search]`, say)."""
    return [m.group(0) for m in BRACKET_TAG.finditer(text)
            if m.group(0) != CHECKBOX
            and not re.fullmatch("|".join(SOURCE_TAGS + RUN_TAGS), m.group(0))]


NO_RUN_SEEN = re.compile(r"a\s+Codex\s+run\s+of\s+anything(?!\s+but\b)")


def stale_no_run_claim(text: str) -> list[str]:
    """\"a Codex run of anything\" not qualified by \"but ...\": the claim the first run made false,
    whatever punctuation or line break follows it."""
    return [m.group(0) for m in NO_RUN_SEEN.finditer(text)]

ANSWER_DEFINITION = re.compile(r"^\|\s*answer\s*\|(.*)$", re.M)
NOT_OPENED = re.compile(r"not opened by us", re.I)


def answer_cited_without_caveat(text: str) -> list[str]:
    """Paragraphs that name Codex's own answer but carry neither the `[answer]` tag nor
    'not opened by us'. The answer is a summary of pages nobody here read; where it is
    named, the reader must be told what kind of evidence it is, in the same paragraph
    (the tag is defined, with 'not opened by us', in section 8)."""
    bad = []
    for para in re.split(r"\n\s*\n", text):
        if (re.search(r"\bown\s+answer\b", para, re.I)
                and "[answer]" not in para and not NOT_OPENED.search(para)):
            bad.append(para.strip()[:80])
    return bad


def unsupported_claims(text: str) -> list[str]:
    """Lines that say something works in Codex, or "the source says" with no tag."""
    bad = []
    for line in text.splitlines():
        if re.search(r"\bworks?\s+(fine\s+|well\s+)?in\s+Codex\b", line, re.I):
            bad.append(line.strip()[:80])
    # a sentence with "the source says" must carry a [S..] tag within its paragraph
    for para in re.split(r"\n\s*\n", text):
        if re.search(r"the source says", para, re.I) and not ANY_TAG.search(para):
            bad.append(para.strip()[:80])
    return bad


def test_shared_run_finds_a_planted_copy_and_ignores_a_short_quote():
    role = " ".join(f"w{i}" for i in range(60))
    copied = "intro " + " ".join(f"w{i}" for i in range(10, 45)) + " outro"
    assert shared_run(copied, role) is not None
    short = "the step called " + " ".join(f"w{i}" for i in range(10, 20)) + " is quoted"
    assert shared_run(short, role) is None


def test_stale_no_run_claim_catches_the_old_sentence_in_any_punctuation_and_spares_the_qualified_one():
    for stale in ("What nobody here has seen: a Codex run of anything.",
                  "a Codex run of anything, no bead", "a Codex\nrun of anything"):
        assert stale_no_run_claim(stale), stale
    assert stale_no_run_claim("a Codex run of anything but\nthat one practice bead") == []

def test_untagged_rows_names_a_row_without_a_tag():
    table = "| T1 | a | b | c | [S2] |\n| T2 | a | b | c | |\n| T3 | a | b | c | to be tried |\n"
    assert untagged_rows(table) == ["| T2 | a | b | c | |"]


def test_the_five_kinds_of_tag_are_accepted_and_no_other_bracketed_tag_is():
    ok = ("| T1 | a | b | c | [S2] |\n| T2 | a | b | c | [help] |\n"
          "| T3 | a | b | c | [answer]; to be tried |\n"
          "| T4 | a | b | c | [repo] [report] |\n")
    assert untagged_rows(ok) == [] and unknown_tags(ok) == []
    for stale in ("[search]", "[S]", "[docs]", "[Answer]", "[Report]", "[run]"):
        row = f"| T4 | a | b | c | [S2] {stale} |"
        assert unknown_tags(row) == [stale], stale
    # a mixed row is not rescued by one good tag: the row passes the column check,
    # and the stray tag is still named
    mixed = "| T5 | a | b | c | [S2] [docs] |"
    assert untagged_rows(mixed) == [] and unknown_tags(mixed) == ["[docs]"]
    # a row whose only tag is unknown fails both
    assert untagged_rows("| T6 | a | b | c | [docs] |") == ["| T6 | a | b | c | [docs] |"]
    # a ticked checkbox and a one-word link text are not tags
    assert unknown_tags("- [x] done\nsee [Hooks](https://example.org/hooks)") == []
    # but a word in brackets that is not followed by a link still is
    assert unknown_tags("see [Hooks] here") == ["[Hooks]"]


def test_the_answer_may_not_be_cited_without_saying_what_kind_of_evidence_it_is():
    assert answer_cited_without_caveat("Codex's own answer says hooks run.")
    # the words may be split by the doc's line wrapping
    assert answer_cited_without_caveat("Codex's own\nanswer says hooks run.")
    assert not answer_cited_without_caveat(
        "Codex's own answer, citing pages that were not opened by us, says it.")
    assert not answer_cited_without_caveat("Codex's own answer says it [answer].")
    assert not answer_cited_without_caveat("Nothing here about it.")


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


def test_every_codex_row_has_a_source_tag_and_nothing_claims_it_works():
    text = DOC.read_text()
    rows = [line for line in text.splitlines() if re.match(r"\|\s*T\d+\s*\|", line)]
    assert len(rows) == 17, "rows T1 to T17 are the answer's table; none may go missing"
    assert untagged_rows(text) == []
    none_needed = {line.split("|")[1].strip() for line in rows
                   if "none needed" in line.rstrip("| ").rsplit("|", 1)[-1]}
    assert none_needed <= NONE_NEEDED_ROWS, sorted(none_needed - NONE_NEEDED_ROWS)
    assert unsupported_claims(text) == []


def test_the_first_paragraph_says_one_run_and_the_rest_unrun_and_the_opening_names_the_kinds_of_evidence():
    text = DOC.read_text()
    first = " ".join(text.split("\n\n", 2)[1].lower().split())
    assert "has run once in codex" in first   # the one run, 2026-12-09
    assert "the only codex run" in first
    assert "unrun" in first                   # everything but that run
    opening = " ".join(text.lower().split("## 1.")[0].split())
    assert "source code" in opening
    assert "codex --help" in opening          # what a real install printed
    assert "not opened by us" in opening      # Codex's own answer, the weakest kind
    assert "`[repo]` means" in opening and "`[report]` means" in opening
    assert "not checked by us" in opening     # the report is Codex's account of itself


def test_the_run_is_defined_by_its_two_sources_and_nothing_says_no_codex_run_was_seen():
    text = DOC.read_text()
    for tag in ("repo", "report"):
        assert re.search(rf"^\|\s*{tag}\s*\|", text, re.M), f"section 8 must define `{tag}`"
        assert f"[{tag}]" in text, f"the doc never uses the {tag} tag"
    report_row = re.search(r"^\|\s*report\s*\|(.*)$", text, re.M).group(1)
    assert "not checked by us" in report_row
    assert stale_no_run_claim(text) == []    # the sentence the first run made false


def test_every_tag_in_the_doc_is_one_of_the_five_kinds_and_the_answer_is_always_caveated():
    text = DOC.read_text()
    assert unknown_tags(text) == []
    assert answer_cited_without_caveat(text) == []
    row = ANSWER_DEFINITION.search(text)
    assert row, "section 8 must define the [answer] tag in a row that starts `| answer |`"
    assert NOT_OPENED.search(row.group(1)), "the definition must say the pages were not opened by us"
    for tag in ("help", "answer"):
        assert f"[{tag}]" in text, f"the doc never uses the {tag} tag"


def test_the_root_agents_file_fits_codexs_budget():
    """Codex loads the root `AGENTS.md` as project instructions and stops at its budget.

    True in this repository and in a built starter, with no condition. The starter's
    pair (`AGENTS.md` plus `CLAUDE.md`) is checked in `tests/instance/`.
    """
    size = len((ROOT / "AGENTS.md").read_bytes())
    assert 0 < size < BUDGET_BYTES, size
