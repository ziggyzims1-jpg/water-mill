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

import argparse
import re
from pathlib import Path

from watermill.cli import build_parser

ROOT = Path(__file__).resolve().parent.parent.parent

# The owner's project names, matched case-insensitively. The master copy is
# `starter/private-words.txt`, one word per line, blank lines ignored (the same
# reading as tests/test_canon_names.py). This test keeps no list of its own.
WORDS_FILE = ROOT / "starter" / "private-words.txt"


def private_words() -> tuple[str, ...]:
    lines = WORDS_FILE.read_text(encoding="utf-8").splitlines()
    return tuple(line.strip() for line in lines if line.strip())


PRIVATE_WORDS = private_words()

# Exact tokens that stay because the owner's cron depends on them. The
# environment variable names are the only allowance: a token, not a line and
# not a file.
ALLOWED_TOKENS = ("ZIMMY_URL", "ZIMMY_API_KEY")

# The files a newcomer reads, named by water-mill-r3j.3.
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

# An allowed token is taken out only where it stands whole, so ZIMMY_URLS,
# MY_ZIMMY_URL and ZIMMY_API_KEY_OLD are still hits.
_ALLOWED = re.compile(
    "(?<![A-Za-z0-9_])(?:" + "|".join(re.escape(t) for t in ALLOWED_TOKENS) + ")(?![A-Za-z0-9_])"
)

# A word counts at the start of a word, so "cheme-solver" is a hit and the
# ordinary word "scheme" is not.
_WORDS = re.compile(
    "(?<![A-Za-z])(?:" + "|".join(re.escape(w) for w in PRIVATE_WORDS) + ")", re.IGNORECASE
)


def hits(name: str, text: str) -> list[str]:
    """`name:line: text` for every line that holds a private word, once the
    allowed tokens are taken out of it."""
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        if _WORDS.search(_ALLOWED.sub("", line)):
            found.append(f"{name}:{number}: {line.strip()}")
    return found


def help_texts() -> dict[str, str]:
    """`watermill [<sub>...] --help` -> its text, for the parser and every subcommand."""
    texts: dict[str, str] = {}

    def walk(parser: argparse.ArgumentParser, name: str) -> None:
        texts[f"{name} --help"] = parser.format_help()
        for action in parser._actions:  # argparse offers no public way to list them
            if isinstance(action, argparse._SubParsersAction):
                for sub_name, sub in action.choices.items():
                    walk(sub, f"{name} {sub_name}")

    walk(build_parser(), "watermill")
    return texts


def test_the_word_list_is_read_and_not_empty():
    # An emptied or truncated file must not let every check below pass.
    known = {"zimmy", "hillel", "claudiverse", "cheme", "zim-dashboard", "ziggyzims"}
    assert known <= {w.lower() for w in PRIVATE_WORDS}


def test_a_planted_line_is_named_by_file_and_line():
    text = "fine\nrun it on Hillel-Programming\n"
    assert hits("docs/X.md", text) == ["docs/X.md:2: run it on Hillel-Programming"]


def test_only_the_two_env_var_names_are_allowed():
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
    texts = help_texts()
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
    for name, text in help_texts().items():
        found += hits(name, text)
    assert not found, "private project names in --help text:\n" + "\n".join(found)
