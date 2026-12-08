"""What a newcomer reads must not name the owner's projects (water-mill-r3j.3).

The owner wants other people to run their own projects on Water Mill. The docs
and help text they read first must not assume a project they do not have. This
test greps those files, and the `--help` text of every subcommand, for the
owner's project names and fails naming the file (or command) and the line.

The seams are the files themselves and `watermill.cli.build_parser()`, the one
place every subcommand's help text comes from.

It lives in `tests/instance/` because it reads `starter/private-words.txt`, and
the `starter/` folder is never part of a built starter (water-mill-r3j.1).
"""

from __future__ import annotations

from pathlib import Path

from watermill import leakcheck

ROOT = Path(__file__).resolve().parent.parent.parent

# The owner's project names: this repository's registered projects and
# `starter/private-words.txt`, and the tokens exempt from them,
# `starter/allowed-tokens.txt`, all read and matched by the scanner
# (`watermill/leakcheck.py`). This test keeps no list or matcher of its own.
PATTERNS = leakcheck.forbidden(ROOT)
ALLOWED_TOKENS = leakcheck.allowed_tokens(ROOT)

# The files of THIS repository a newcomer reads, named by water-mill-r3j.3. (The
# leak check's `leakcheck.NEWCOMER` is wider and applies to the BUILT starter, whose
# README and CLAUDE.md are the overlay's, not these.)
FILES = (
    "README.md",
    "docs/AI.md",
    "docs/PUBLISH.md",
    "docs/KNOWLEDGE.md",
    "docs/ONBOARDING.md",
    "docs/OBSERVABILITY.md",
    "docs/CALIBRATION.md",
    "scripts/cloud-setup.sh",
    *sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs" / "adr").glob("*.md")),
)


def hits(name: str, text: str) -> list[str]:
    """`name:line: text` for every line that names a private project, except allowed tokens."""
    numbered = {number: line for number, line, _ in
                leakcheck.name_hits(text, PATTERNS, ALLOWED_TOKENS)}
    return [f"{name}:{number}: {line.strip()}" for number, line in numbered.items()]


def test_the_names_are_read_and_not_empty():
    # An emptied or truncated file must not let every check below pass.
    known = {"zimmy", "hillel", "claudiverse", "cheme", "zim-dashboard", "ziggyzims"}
    assert known <= {w.lower() for w in leakcheck.private_words(ROOT)}
    assert any(p.label.startswith("registered project") for p in PATTERNS)


def test_a_planted_line_is_named_by_file_and_line():
    text = "fine\nrun it on Hillel-Programming\n"
    assert hits("docs/X.md", text) == ["docs/X.md:2: run it on Hillel-Programming"]


def test_exactly_the_two_env_var_names_are_allowed_and_only_as_whole_tokens():
    assert leakcheck.allowed_tokens(ROOT) == {"ZIMMY_URL", "ZIMMY_API_KEY"}
    assert hits("x", "export ZIMMY_URL=https://example.invalid\nexport ZIMMY_API_KEY=k\n") == []
    assert hits("x", "ZIMMY_PI_KEY") == ["x:1: ZIMMY_PI_KEY"]
    assert hits("x", "ZIMMY_URL and the Zimmy app") == ["x:1: ZIMMY_URL and the Zimmy app"]
    # The allowance is the whole token, never a piece of a longer name.
    assert hits("x", "ZIMMY_URLS") == ["x:1: ZIMMY_URLS"]
    assert hits("x", "MY_ZIMMY_URL") == ["x:1: MY_ZIMMY_URL"]
    assert hits("x", "ZIMMY_API_KEY_OLD") == ["x:1: ZIMMY_API_KEY_OLD"]


def test_the_ordinary_word_scheme_is_not_a_hit_but_the_project_name_is():
    assert hits("x", "a scheme for naming") == []
    assert hits("x", "cheme-solver") == ["x:1: cheme-solver"]


def test_the_help_walk_reaches_every_subcommand():
    texts = leakcheck.help_texts()
    assert "watermill --help" in texts
    assert "watermill publish --help" in texts
    assert "watermill sync --help" in texts
    assert len(texts) > 25


def test_no_newcomer_file_names_a_private_project():
    found = []
    for name in FILES:
        found += hits(name, (ROOT / name).read_text(encoding="utf-8"))
    assert not found, "private project names in files a newcomer reads:\n" + "\n".join(found)


def test_no_help_text_names_a_private_project():
    found = []
    for name, text in leakcheck.help_texts().items():
        found += hits(name, text)
    assert not found, "private project names in --help text:\n" + "\n".join(found)
