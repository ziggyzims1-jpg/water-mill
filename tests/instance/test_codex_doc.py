"""`docs/CODEX.md` and the starter's `AGENTS.md`: what keeps them honest.

The doc is a first draft for an agent nobody has run here, so its rules are
about honesty and drift, not about Codex:

- it never copies the crew's role instructions (two copies drift apart);
- every `watermill` subcommand and `make` target it quotes exists;
- every table row about Codex carries a source tag or says "to be tried" or
  "no equivalent found", and no line claims that something works in Codex;
- neither file names a bead of this repository, a private project, an email
  address or a home path;
- the starter's `AGENTS.md` keeps the two `bd` blocks exactly as the root file
  has them, and sits well inside Codex's 32,768-byte budget.

Seams: the files themselves, read as text. Each rule is a small pure function
(`shared_run`, `quoted_commands`, `untagged_rows`, `leaks`, `bd_blocks`) tested
on planted text, so a rule that cannot fail would show up here, and then applied
to the real files. This file lives in tests/instance/ because it reads
`starter/files/` and `projects.yaml`, which a built starter does not have.
Not yet here, because it needs the builder's overlay (the starter's own
`CLAUDE.md`): the check that `AGENTS.md` and `CLAUDE.md` together fit the
byte budget. It is added when the builder has merged.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

from watermill.cli import build_parser

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs/CODEX.md"
AGENTS = ROOT / "starter/files/AGENTS.md"
ROOT_AGENTS = ROOT / "AGENTS.md"
CREW = sorted((ROOT / ".claude/agents").glob("*.md"))
SHIPPED_BY_THIS_BEAD = [DOC, AGENTS]

RUN_WORDS = 25            # a copied run this long is a copy, not a quote
BUDGET_BYTES = 32768      # `project_doc_max_bytes` in Codex's source (see the doc)


# -- pure rules ---------------------------------------------------------------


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
    parser = build_parser()
    for action in parser._actions:
        if getattr(action, "choices", None) and hasattr(action, "_name_parser_map"):
            return set(action.choices)
    raise AssertionError("no subcommands found in the parser")


def real_make_targets() -> set[str]:
    return set(re.findall(r"^([a-z][a-z-]*):", (ROOT / "Makefile").read_text(), re.M))


TAG_OK = re.compile(r"\[S\d+\]|\[search\]|to be tried|no equivalent found|none needed")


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


BEAD_ID = re.compile(r"water-mill-[a-z0-9.]+")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
HOME = re.compile(r"(?:/Users/|/home/|[A-Za-z]:[\\/]Users[\\/])[A-Za-z0-9._-]+")


def private_words() -> list[str]:
    found = ["zimmy", "hillel", "claudiverse", "cheme", "zim-dashboard", "ziggyzims"]
    listed = ROOT / "starter/private-words.txt"
    if listed.is_file():
        found += [w.strip() for w in listed.read_text().splitlines()
                  if w.strip() and not w.startswith("#")]
    registry = yaml.safe_load((ROOT / "projects.yaml").read_text())
    found += [p["name"] for p in registry.get("projects", [])]
    return sorted(set(found))


def leaks(text: str, extra_words: list[str] | None = None) -> list[str]:
    """Bead ids, emails, home paths, and private words (at the start of a word)."""
    out = [m.group(0) for rx in (BEAD_ID, EMAIL, HOME) for m in rx.finditer(text)]
    for w in (extra_words if extra_words is not None else private_words()):
        out += re.findall(rf"(?<![A-Za-z0-9]){re.escape(w)}", text, re.I)
    return out


def bd_blocks(text: str) -> list[str]:
    return re.findall(r"<!-- BEGIN BEADS .*?<!-- END BEADS [^>]*-->", text, re.S)


# -- the rules fail on planted text -------------------------------------------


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


def test_leaks_finds_each_kind():
    text = "see water-mill-abc.1, mail a@b.example.org, /home/someone/x, and Zimmy"
    kinds = leaks(text, extra_words=["zimmy"])
    assert any(k.startswith("water-mill-abc") for k in kinds)
    assert any("@" in k for k in kinds)
    assert any(k.startswith("/home/someone") for k in kinds)
    assert any(k.lower() == "zimmy" for k in kinds)
    assert leaks("a scheme or a Water Mill", extra_words=["cheme"]) == []


def test_bd_blocks_extracts_the_marked_blocks():
    t = "x\n<!-- BEGIN BEADS A v:1 -->\nbody\n<!-- END BEADS A -->\ny\n"
    assert bd_blocks(t) == ["<!-- BEGIN BEADS A v:1 -->\nbody\n<!-- END BEADS A -->"]


# -- the rules hold on the real files ----------------------------------------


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
    assert unsupported_claims(text) == []


def test_the_first_paragraph_says_unrun_and_names_the_source_kind():
    first = DOC.read_text().split("\n\n", 2)[1].lower()
    assert "only ever run in claude code" in first
    assert "unrun" in first
    assert "source code" in DOC.read_text().lower().split("## 1.")[0]


def test_the_two_files_hold_no_bead_id_private_name_email_or_home_path():
    for path in SHIPPED_BY_THIS_BEAD:
        assert leaks(path.read_text()) == [], path.name


def test_the_starter_agents_file_keeps_the_bd_blocks_exactly():
    mine = bd_blocks(AGENTS.read_text())
    root = bd_blocks(ROOT_AGENTS.read_text())
    assert len(mine) == 2 and mine == root


def test_the_starter_agents_file_points_at_the_doc_and_stays_small():
    text = AGENTS.read_text()
    assert "docs/CODEX.md" in text and "CLAUDE.md" in text
    assert text.index("docs/CODEX.md") < text.index("BEGIN BEADS")
    assert len(text.encode()) < BUDGET_BYTES // 2
