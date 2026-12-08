"""The canon names no project of the factory's owner (water-mill-r3j.2).

`canon/common/` and `canon/project/` are what every synced repository, and the starter
copy of this factory, receive. A line in them that names a registered project, or a
word the owner lists as private, is a leak, so the gate fails on it.

The same files, and the tracked files under `scripts/`, also hold no bead id of this
factory (`water-mill-` plus a suffix) and no finding id (`f-YYYYMMDD-...`): a newcomer
cannot resolve either. The bead pattern is the factory's name, a three-character
suffix (`1oi`, `qdh`, `r3j`) and optional `.N` parts, standing alone: the name in prose
or a path (`../water-mill`, `water-mill itself`, `sync/water-mill-<digest>`, a longer
word) does not match.

Seam: `offenders(root)`, a pure scan of a checkout's canon against its registry and its
`starter/private-words.txt`. The real checkout must have none; planted trees must have
exactly the planted ones, so the check cannot pass by finding nothing.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from watermill.registry import Registry

ROOT = Path(__file__).resolve().parent.parent
SCOPE = ("canon/common", "canon/project")
PRIVATE_WORDS = "starter/private-words.txt"


def _name_pattern(name: str) -> re.Pattern[str]:
    """`hillel-programming` also matches `Hillel Programming` and `hillel_programming`,
    but only as whole words, so a project called `app` does not match `happen`."""
    tokens = [t for t in re.split(r"[-_\s]+", name.strip()) if t]
    body = r"[-_\s]+".join(re.escape(t) for t in tokens)
    return re.compile(rf"(?<![A-Za-z0-9]){body}(?![A-Za-z0-9])", re.IGNORECASE)


def forbidden(root: Path) -> list[tuple[str, re.Pattern[str]]]:
    found: list[tuple[str, re.Pattern[str]]] = []
    registry = root / "projects.yaml"
    if registry.is_file():
        for project in Registry.load(root).projects:
            labels = {}
            for label in (project.name, project.path.name):
                if label.strip():
                    labels.setdefault(label.strip().lower(), label.strip())
            for label in labels.values():
                found.append((f"registered project {label!r}", _name_pattern(label)))
    words = root / PRIVATE_WORDS
    if words.is_file():
        for word in words.read_text(encoding="utf-8").splitlines():
            if word.strip():
                # A word start, end open: `cheme` catches `cheme-solver` and `Chemes`,
                # never `scheme`.
                found.append((f"private word {word.strip()!r}",
                              re.compile(rf"(?<![A-Za-z0-9]){re.escape(word.strip())}",
                                         re.IGNORECASE)))
    return found


def offenders(root: Path) -> list[str]:
    patterns = forbidden(root)
    hits: list[str] = []
    for scope in SCOPE:
        for path in sorted((root / scope).rglob("*")):
            if not path.is_file():
                continue
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except UnicodeDecodeError:
                continue  # a binary file names nobody
            for number, line in enumerate(lines, 1):
                for label, pattern in patterns:
                    if pattern.search(line):
                        hits.append(f"{path.relative_to(root)}:{number}: {label}")
    return hits


def _tree(tmp: Path, registry: str, words: str | None, canon_line: str) -> Path:
    (tmp / "canon/common/.claude/agents").mkdir(parents=True)
    (tmp / "canon/project").mkdir(parents=True)
    (tmp / "canon/common/.claude/agents/a.md").write_text(f"fine\n{canon_line}\n")
    (tmp / "canon/project/b.txt").write_text("fine\n")
    (tmp / "projects.yaml").write_text(registry)
    if words is not None:
        (tmp / "starter").mkdir()
        (tmp / PRIVATE_WORDS).write_text(words)
    return tmp


REGISTRY = "version: 1\nprojects:\n  - name: hillel-programming\n    path: ../Hillel-Programming\n"


def test_the_real_canon_names_no_registered_project_and_no_private_word():
    assert offenders(ROOT) == []


def test_this_factory_keeps_its_private_word_list():
    # The starter ships an empty registry and need not carry the list; the owner's
    # factory registers projects and must.
    if Registry.load(ROOT).projects:
        assert (ROOT / PRIVATE_WORDS).is_file()


def test_a_registered_name_is_caught_in_any_spelling(tmp_path):
    for i, spelling in enumerate(("hillel-programming", "Hillel-Programming",
                                  "Hillel Programming", "HILLEL_PROGRAMMING")):
        root = _tree(tmp_path / str(i), REGISTRY, None, f"see {spelling}.")
        assert offenders(root) == [
            "canon/common/.claude/agents/a.md:2: registered project 'hillel-programming'"]


def test_a_registered_name_is_whole_word_only(tmp_path):
    root = _tree(tmp_path, "version: 1\nprojects:\n  - name: app\n    path: ../app\n",
                 None, "it will happen, and the application too")
    assert offenders(root) == []


def test_a_private_word_is_caught_inside_a_longer_word(tmp_path):
    root = _tree(tmp_path, "version: 1\nprojects: []\n", "zimmy\n", "a Zimmy-life thing")
    assert offenders(root) == ["canon/common/.claude/agents/a.md:2: private word 'zimmy'"]


def test_a_private_word_must_start_a_word(tmp_path):
    root = _tree(tmp_path, "version: 1\nprojects: []\n", "cheme\n",
                 "the URL scheme, and schemes")
    assert offenders(root) == []


def test_a_name_in_a_canon_project_file_is_caught(tmp_path):
    root = _tree(tmp_path, REGISTRY, None, "fine")
    (root / "canon/project/b.txt").write_text("fine\nrun in Hillel-Programming\n")
    assert offenders(root) == ["canon/project/b.txt:2: registered project 'hillel-programming'"]


def test_an_empty_registry_and_no_word_list_pass(tmp_path):
    root = _tree(tmp_path, "version: 1\nprojects: []\n", None, "zimmy-life-tracker is fine here")
    assert offenders(root) == []


def test_the_scope_is_canon_common_and_project_only(tmp_path):
    root = _tree(tmp_path, REGISTRY, None, "fine")
    (root / "canon/workshop").mkdir()
    (root / "canon/workshop/CLAUDE.md").write_text("hillel-programming\n")
    (root / "canon/README.md").write_text("hillel-programming\n")
    assert offenders(root) == []


# --- ids: no bead id and no finding id in canon or scripts -------------------

ID_SCOPE = ("canon/common", "canon/project", "scripts")
ID_PATTERNS = (
    ("bead id", re.compile(r"(?<![A-Za-z0-9/_-])water-mill-[0-9a-z]{3}(?:\.[0-9]+)*(?![A-Za-z0-9-])")),
    ("finding id", re.compile(r"(?<![A-Za-z0-9])f-20[0-9]{6}-")),
)


def id_offenders(root: Path, tracked: list[str] | None = None) -> list[str]:
    """Canon is every file on disk under its two folders; `scripts/` is only what git
    tracks (a stray local file is not shipped). `tracked` replaces the git listing."""
    files: list[Path] = []
    for scope in ID_SCOPE[:2]:
        files += [p for p in sorted((root / scope).rglob("*")) if p.is_file()]
    if tracked is None:
        out = subprocess.run(["git", "ls-files", "scripts"], cwd=root, check=True,
                             capture_output=True, text=True).stdout
        tracked = out.splitlines()
    files += [root / name for name in tracked]
    hits: list[str] = []
    for path in files:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, 1):
            for label, pattern in ID_PATTERNS:
                if pattern.search(line):
                    hits.append(f"{path.relative_to(root)}:{number}: {label}")
    return hits


def test_canon_and_scripts_hold_no_bead_id_and_no_finding_id():
    assert id_offenders(ROOT) == []


def test_a_bead_id_and_a_finding_id_are_caught_with_file_and_line(tmp_path):
    (tmp_path / "canon/common").mkdir(parents=True)
    (tmp_path / "canon/project").mkdir(parents=True)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "canon/common/a.md").write_text("fine\nrule (water-mill-441; why)\n")
    (tmp_path / "canon/project/b.md").write_text("see f-20260925-aa9b36\n")
    (tmp_path / "scripts/c.sh").write_text("# a\n# a\n# Canon drift (water-mill-1oi).\n"
                                           "# bead water-mill-fwm.6, done\n")
    assert id_offenders(tmp_path, ["scripts/c.sh"]) == [
        "canon/common/a.md:2: bead id", "canon/project/b.md:1: finding id",
        "scripts/c.sh:3: bead id", "scripts/c.sh:4: bead id"]


def test_the_factory_name_in_prose_or_a_path_is_not_an_id(tmp_path):
    (tmp_path / "canon/common").mkdir(parents=True)
    (tmp_path / "canon/project").mkdir(parents=True)
    (tmp_path / "canon/common/a.md").write_text(
        "`$REPO/../water-mill` and water-mill itself, water-mill's canon,\n"
        "branch sync/water-mill-3f9a0c1d22 and water-mill-owned, water-mill-12345,\n"
        "my-project-jam.7, and an f-prefix like f-2026 or Calf-20261201-x\n")
    assert id_offenders(tmp_path, []) == []
