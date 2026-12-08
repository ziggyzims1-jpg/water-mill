"""The canon names no project of the factory's owner (water-mill-r3j.2).

`canon/common/` and `canon/project/` are what every synced repository, and the starter
copy of this factory, receive. A line in them that names a registered project, or a
word the owner lists as private, is a leak, so the gate fails on it.

The same files, and the tracked files under `scripts/`, also hold no bead id of this
factory (`water-mill-` plus a suffix) and no finding id (`f-YYYYMMDD-...`): a newcomer
cannot resolve either. A bead id is caught two ways. Every id in `.beads/issues.jsonl`,
when the checkout has one, is matched literally (a dotted child of a listed id too).
A shape rule works without that file (the starter ships no `.beads/`): the factory's
name, then a three-character suffix, or a four- to seven-character one holding a
digit, or either with `.N` parts, standing alone. The name in prose or a path
(`../water-mill`, `water-mill itself`, a `sync/water-mill-<digest>` branch, whose digest
is eight characters, `water-mill-owned`) does not match. What the shape rule misses is
written at `BEAD_SUFFIX`.

Seam: `offenders(root)`, a pure scan of a checkout's canon against its registry and its
`starter/private-words.txt`. The real checkout must have none; planted trees must have
exactly the planted ones, so the check cannot pass by finding nothing.

The registry-driven half is true of anybody's factory and ships in the starter. The
cases that need the private-word list live in `tests/instance/test_private_words.py`:
the `starter/` folder is never part of a built starter (water-mill-r3j.1).
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from watermill import leakcheck
from watermill.leakcheck import (
    BEAD_SHAPE,
    BEAD_SUFFIX,
    BEADS,
    id_patterns,
    known_bead_ids,
)

ROOT = Path(__file__).resolve().parent.parent
SCOPE = ("canon/common", "canon/project")
PRIVATE_WORDS = leakcheck.PRIVATE_WORDS


def offenders(root: Path) -> list[str]:
    patterns = leakcheck.forbidden(root)
    allowed = leakcheck.allowed_tokens(root)
    hits: list[str] = []
    for scope in SCOPE:
        for path in sorted((root / scope).rglob("*")):
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue  # a binary file names nobody
            for number, _, label in leakcheck.name_hits(text, patterns, allowed):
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


def test_a_registered_name_is_caught_in_any_spelling(tmp_path):
    for i, spelling in enumerate(("hillel-programming", "Hillel-Programming",
                                  "Hillel Programming", "HILLEL_PROGRAMMING")):
        root = _tree(tmp_path / str(i), REGISTRY, None, f"see {spelling}.")
        assert offenders(root) == [
            "canon/common/.claude/agents/a.md:2: registered project 'hillel-programming'"]


def test_a_registered_name_is_a_word_start_with_an_open_end(tmp_path):
    # water-mill-r3j.4: a word start, so `happen` is not `app`; the end is open, so a
    # plural or a longer form of the name (`apps`, `application`) still names it.
    registry = "version: 1\nprojects:\n  - name: app\n    path: ../app\n"
    assert offenders(_tree(tmp_path / "a", registry, None, "it will happen, unhappily")) == []
    root = _tree(tmp_path / "b", registry, None, "the application, and two apps")
    assert offenders(root) == ["canon/common/.claude/agents/a.md:2: registered project 'app'"]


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

ID_CANON_SCOPE = ("canon/common", "canon/project")  # every file on disk
ID_GIT_SCOPE = "scripts"  # only what git tracks: a stray local file is not shipped
# The bead and finding id patterns, and the literal list, are the scanner's
# (`watermill/leakcheck.py`); BEAD_SUFFIX documents what the shape rule misses.


def id_offenders(root: Path, tracked: list[str] | None = None) -> list[str]:
    """`tracked` replaces the git listing of `ID_GIT_SCOPE`. One hit per line and label."""
    files: list[Path] = []
    for scope in ID_CANON_SCOPE:
        files += [p for p in sorted((root / scope).rglob("*")) if p.is_file()]
    if tracked is None:
        out = subprocess.run(["git", "ls-files", ID_GIT_SCOPE], cwd=root, check=True,
                             capture_output=True, text=True).stdout
        tracked = out.splitlines()
    files += [root / name for name in tracked]
    patterns = id_patterns(root)
    hits: list[str] = []
    for path in files:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, 1):
            for label in dict.fromkeys(lab for lab, pattern in patterns if pattern.search(line)):
                hits.append(f"{path.relative_to(root)}:{number}: {label}")
    return hits


def _id_tree(tmp: Path, canon_line: str, beads: list[str] | None = None) -> Path:
    (tmp / "canon/common").mkdir(parents=True)
    (tmp / "canon/project").mkdir(parents=True)
    (tmp / "canon/common/a.md").write_text(f"fine\n{canon_line}\n")
    if beads is not None:
        (tmp / ".beads").mkdir()
        (tmp / BEADS).write_text("".join(json.dumps({"id": i}) + "\n" for i in beads))
    return tmp


def test_canon_and_scripts_hold_no_bead_id_and_no_finding_id():
    assert id_offenders(ROOT) == []


def test_this_factory_lists_its_bead_ids():
    # The literal list is what catches an all-letter id the shape rule cannot; if the
    # file moved, the scan would quietly fall back to the shape rule alone.
    if (ROOT / ".beads").is_dir():
        assert len(known_bead_ids(ROOT)) > 0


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


def test_without_a_beads_file_the_shape_rule_catches_longer_ids(tmp_path):
    for i, line in enumerate(("see water-mill-a1b2.", "water-mill-7k2m9q3 here",
                              "(water-mill-abcd.1)", "water-mill-r3j.12, done")):
        root = _id_tree(tmp_path / str(i), line)
        assert id_offenders(root, []) == ["canon/common/a.md:2: bead id"], line


def test_a_listed_id_is_caught_literally_whatever_its_shape(tmp_path):
    # All letters and five long: the shape rule misses it, the list does not; an unlisted
    # child of a listed id is caught through its parent.
    for i, line in enumerate(("see water-mill-abcde.", "water-mill-abcde.7 too")):
        root = _id_tree(tmp_path / str(i), line, beads=["water-mill-abcde", "water-mill-r3j"])
        assert id_offenders(root, []) == ["canon/common/a.md:2: bead id"], line
    root = _id_tree(tmp_path / "shape-only", "see water-mill-abcde.")
    assert id_offenders(root, []) == []


def test_an_id_in_a_url_path_is_caught(tmp_path):
    root = _id_tree(tmp_path, "https://example.invalid/issues/water-mill-qdh")
    assert id_offenders(root, []) == ["canon/common/a.md:2: bead id"]


def test_the_factory_name_in_prose_or_a_path_is_not_an_id(tmp_path):
    root = _id_tree(tmp_path,
                    "`$REPO/../water-mill` and water-mill itself, water-mill's canon,\n"
                    "water-mill-owned, water-mill-based, water-mill-12345678, my-project-jam.7,\n"
                    "and an f-prefix like f-2026 or Calf-20261201-x",
                    beads=["water-mill-r3j"])
    assert id_offenders(root, []) == []


def test_which_part_of_the_pattern_rejects_a_sync_branch_and_a_longer_name():
    from watermill.sync import Plan

    body = re.compile(r"water-mill-" + BEAD_SUFFIX)
    # A sync branch: its digest is eight characters, the suffix's width stops at seven,
    # and AFTER refuses the eighth. Without AFTER it would match its first seven.
    branch = f"branch sync/water-mill-{Plan().digest()}"
    assert len(Plan().digest()) == 8
    assert body.search(branch) and not BEAD_SHAPE.search(branch)
    # `../water-mill` has no `-suffix` at all: even the bare name pattern misses it.
    assert not body.search("cd $REPO/../water-mill && ls ../water-mill/")
    # BEFORE refuses a longer name ending in the factory's; nothing else does.
    for longer in ("old-water-mill-4t3", "x_water-mill-4t3", "awater-mill-4t3"):
        assert body.search(longer) and not BEAD_SHAPE.search(longer), longer
    # A three-letter word after the name is a hit (the width's known cost, see BEAD_SUFFIX).
    assert BEAD_SHAPE.search("water-mill-dev")
