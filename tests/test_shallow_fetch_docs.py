"""The pages that tell a reader to fetch history into a shallow clone.

`git fetch --depth=N` sets a clone's history to N commits: in a complete clone it
cuts the history and makes the clone shallow. `--deepen=N` only adds. No page may
tell a reader to fetch with `--depth`, the two copies of the pasted paragraph must
give the same sentence, and the command each page gives is run here as written,
on a depth-1 clone and on a complete clone of a stand-in repository.

Runs in this repository and in a built starter, where the starter's guide is
docs/START-HERE.md.
"""

from __future__ import annotations

import os
import re
import shlex
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
#: In this repository the starter's guide lives in the overlay; a built starter has it in docs/.
GUIDE = "starter/files/docs/START-HERE.md"
if not (ROOT / GUIDE).is_file():
    GUIDE = "docs/START-HERE.md"

#: How many times each page gives the command.
PAGES = {"docs/AI.md": 2, "docs/ONBOARDING.md": 1, GUIDE: 1}

#: Where instructions live. Handoffs and findings are history and are not read.
INSTRUCTIONS = ("*.md", "docs/**/*", "canon/**/*", "scripts/**/*", "starter/**/*",
                ".claude/**/*", ".agents/**/*")

_DEPTH_FETCH = re.compile(r"\bfetch\b(?:(?!\b(?:git|clone)\b)[^`;&|]){0,80}--depth\b")
_COMMAND = r"git (?:-C \S+ )?fetch --(?:{flag})=50 origin main"
_HISTORY_COMMAND = re.compile(_COMMAND.format(flag="depth|deepen"))
_DEEPEN_COMMAND = re.compile(_COMMAND.format(flag="deepen"))
#: What the pages must not give; run below to show that the checks see the harm.
_DEPTH_OFFENDER = "git fetch --depth=50 origin main"
_SENTENCE = re.compile(r"A cell that gates against its base needs .*?first\.(?= |$)")


def _flat(text: str) -> str:
    """One line per paragraph, quote marks dropped, so a wrapped command is still one."""
    lines = [line.strip().removeprefix(">").strip() for line in text.splitlines()]
    return "\n".join(" ".join(p.split()) for p in "\n".join(lines).split("\n\n"))


def depth_fetches(text: str) -> list[str]:
    return [m.group(0) for line in _flat(text).splitlines() for m in _DEPTH_FETCH.finditer(line)]


def pasted_sentence(text: str) -> str:
    found = _SENTENCE.findall(_flat(text))
    assert len(found) == 1, f"expected the pasted shallow-clone sentence once, got {found}"
    return found[0]


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8", errors="ignore")


def test_no_page_tells_a_reader_to_fetch_with_depth():
    files = sorted({p for pattern in INSTRUCTIONS for p in ROOT.glob(pattern)
                    if p.is_file() and "__pycache__" not in p.parts})
    assert {ROOT / rel for rel in PAGES} <= set(files)
    bad = [f"{p.relative_to(ROOT)}: {hit}" for p in files
           for hit in depth_fetches(p.read_text(encoding="utf-8", errors="ignore"))]
    assert bad == []


@pytest.mark.parametrize("offender", [
    "Run `git fetch --depth=50 origin main` in that cell.",
    "> its base needs `git fetch\n> --depth=50 origin main` in the cell first.",
    "```bash\ngit -C ../my-project fetch --depth 50 origin main\n```",
    "git fetch origin main --depth=50",
])
def test_planted_depth_fetch_is_named(offender):
    assert depth_fetches(offender)


@pytest.mark.parametrize("honest", [
    "`git clone --depth 1 <url>` leaves no parent commit.",
    "`git fetch --deepen=50 origin main` only adds history.",
    "```bash\ngit fetch origin\ngit clone --depth 1 <url>\n```",
    "Fetch first.\n\n`git clone --depth 1 <url>`",
])
def test_planted_honest_line_is_not_named(honest):
    assert depth_fetches(honest) == []


@pytest.mark.parametrize("page", sorted(PAGES))
def test_each_page_gives_the_deepening_fetch(page):
    assert len(_DEEPEN_COMMAND.findall(_flat(_read(page)))) == PAGES[page]


def test_the_two_pasted_paragraphs_give_the_same_sentence():
    assert pasted_sentence(_read("docs/AI.md")) == pasted_sentence(_read(GUIDE))


def test_planted_drift_in_the_pasted_sentence_is_seen():
    one = "> A cell that gates against\n> its base needs `x` in the cell first. Before\n"
    assert pasted_sentence(one) == "A cell that gates against its base needs `x` in the cell first."
    assert pasted_sentence(one) != pasted_sentence(one.replace("`x`", "`y`"))


GIT_ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, env=GIT_ENV, check=True,
                          capture_output=True, text=True).stdout.strip()


def _commit(repo: Path, count: int) -> None:
    for number in range(count):
        _git(repo, "commit", "-q", "--allow-empty", "-m", str(number))


def _new_origin(repo: Path) -> Path:
    """80 commits, more than the 50 a fetch asks for."""
    repo.mkdir(parents=True)
    _git(repo, "init", "-q", "-b", "main")
    _commit(repo, 80)
    return repo


@pytest.fixture(scope="module")
def origin(tmp_path_factory) -> Path:
    return _new_origin(tmp_path_factory.mktemp("stand-in") / "origin")


def _clone(origin: Path, base: Path, start: str) -> Path:
    """`start` is "depth-1" or "complete"."""
    (base / "factory").mkdir(parents=True)
    shallow = ["--depth", "1"] if start == "depth-1" else []
    # a plain path ignores --depth, so file://
    _git(base, "clone", "-q", *shallow, origin.as_uri(), str(base / "my-project"))
    return base / "my-project"


def _run(command: str, clone: Path) -> tuple[int, str]:
    """Run it as a page writes it; the commits HEAD then reaches, and git's word on shallow."""
    argv = shlex.split(command)
    # `-C ../my-project` in a command means: run it beside the clone, not inside it.
    _git(clone.parent / "factory" if "-C" in argv else clone, *argv[1:])
    return (int(_git(clone, "rev-list", "--count", "HEAD")),
            _git(clone, "rev-parse", "--is-shallow-repository"))


def _has_parent(clone: Path) -> bool:
    """The parent of HEAD is what a gate that compares against its base needs."""
    return len(_git(clone, "rev-list", "--parents", "-1", "HEAD").split()) > 1


def _page_commands() -> list[str]:
    """Each distinct history-fetching command the pages give, as they write it."""
    found = sorted({c for page in PAGES for c in _HISTORY_COMMAND.findall(_flat(_read(page)))})
    assert found
    return found


def test_the_command_each_page_gives_leaves_a_complete_clone_whole(origin, tmp_path):
    for number, command in enumerate(_page_commands()):
        clone = _clone(origin, tmp_path / str(number), "complete")
        assert _run(command, clone) == (80, "false"), command
        assert _run(command, clone) == (80, "false"), f"second run: {command}"


def test_the_command_each_page_gives_adds_up_to_50_commits_a_run(origin, tmp_path):
    for number, command in enumerate(_page_commands()):
        clone = _clone(origin, tmp_path / str(number), "depth-1")
        assert not _has_parent(clone)
        assert _run(command, clone) == (51, "true"), command
        assert _has_parent(clone), command
        assert _run(command, clone) == (80, "false"), f"second run: {command}"


def test_the_command_each_page_gives_works_after_main_has_moved_on(tmp_path):
    for number, command in enumerate(_page_commands()):
        base = tmp_path / str(number)
        origin = _new_origin(base / "origin")
        clone = _clone(origin, base, "depth-1")
        _commit(origin, 60)
        _run(command, clone)
        assert _has_parent(clone), command
        _git(clone, "merge-base", "HEAD", "origin/main")


def test_planted_depth_fetch_cuts_a_complete_clone(origin, tmp_path):
    clone = _clone(origin, tmp_path, "complete")
    assert _run(_DEPTH_OFFENDER, clone) == (50, "true")


def test_planted_depth_fetch_does_not_help_after_main_has_moved_on(tmp_path):
    origin = _new_origin(tmp_path / "origin")
    clone = _clone(origin, tmp_path, "depth-1")
    _commit(origin, 60)
    _run(_DEPTH_OFFENDER, clone)
    assert not _has_parent(clone)
