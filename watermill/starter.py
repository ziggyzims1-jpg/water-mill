"""Build the starter: a clean copy of this factory for somebody else's projects.

`watermill starter build <dir>` writes into an empty `<dir>` exactly five
things, and nothing else:

1. Every **tracked** file (``git ls-files``) matched by a line of
   ``starter/manifest.txt``, copied from the working tree as is. The manifest
   is an allow-list: a file nobody listed is not shipped, so a new file in this
   repository stays out of the starter until somebody lists it. Untracked
   files (``.venv/``, ``runs/``, junk) can never match.
2. Every tracked file under ``starter/files/`` (the overlay), copied to the
   same path relative to that folder. An overlay file wins over a manifest
   match for the same path.
3. ``STARTER.md``: the base commit, that commit's committer date, whether any
   shipped file differed from it, how to rebuild and which release a copy is on.
4. ``knowledge/findings.jsonl``: the findings of `starter/inherited-findings.txt`, each as
   shipped (`inherited.ship`: factory-wide, not superseded, stripped of what points back
   here, tagged `inherited`, every one passing the leak rules in full). The build refuses,
   naming the id and writing nothing, if any listed id does not qualify. No manifest or
   overlay line may supply this path.
5. ``releases/<base commit>.sha256``: the SHA-256 of every other file the build wrote except
   `STARTER.md`, the findings and the files under ``releases/``, in the `sha256sum` format.
   It is how a copy later tells which files its person edited (`scripts/take_release.py`).
   The overlay ships the lists of the releases sent out before (``starter/files/releases/``),
   so a copy on any of them can take this one: `starter/released-commits.txt` names those
   commits, ``watermill starter release-list <commit>`` writes a commit's list from that
   commit's own tree (`write_release_list`), and the build refuses, writing nothing, while a
   named commit has no list there. It also refuses an overlay or manifest file at the path of
   its own list.

The output depends only on the tracked tree and the working tree, never on
the clock or on ``<dir>``, so the same input gives the same bytes.

Manifest syntax: one pattern per line; blank lines and lines starting with
``#`` are ignored. A pattern is matched against the whole repository-relative
path, ``/``-separated:

- ``**`` matches anything, across directories (``docs/adr/**`` is everything
  below ``docs/adr/``), and ``**/`` also matches no directory at all
  (``**/x.md`` matches ``x.md``);
- ``*`` matches any run of characters except ``/`` (``tests/*.py`` is not
  ``tests/fixtures/x.py``);
- ``?`` matches one character except ``/``;
- every other character is literal. A bare directory name matches nothing:
  write ``dir/**``. There is no negation: say what ships, not what does not.

Refusals (exit 3, nothing written): ``<dir>`` exists and is not empty, or sits
directly under the filesystem root (``/out``: an empty variable in ``$X/out``); there is
no manifest (inside a built starter, which does not ship ``starter/``); a
manifest line matches no tracked file (a stale line must not rot silently); a
line starts with ``!``; a shipped path is a symlink or a submodule, or is
missing from the working tree.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import stat
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from .errors import WatermillError
from .knowledge import KNOWLEDGE_FILENAME

MANIFEST = "starter/manifest.txt"
OVERLAY = "starter/files"
RECORD = "STARTER.md"
FINDINGS = KNOWLEDGE_FILENAME
RELEASES = "releases"
#: The commits a release was built from and sent out, one per line: data, not memory.
RELEASED = "starter/released-commits.txt"
#: What the build writes itself: nothing in the manifest or the overlay may supply either.
GENERATED = (RECORD, FINDINGS)

_PLAIN_FILE_MODES = {"100644", "100755"}


class StarterRefusal(WatermillError):
    """A precondition for building the starter did not hold; nothing was written."""

    exit_code = 3


@dataclass(frozen=True)
class Built:
    dest: Path
    files: int  # shipped files, STARTER.md included
    base: str
    modified: tuple[str, ...]  # shipped paths that differ from the base commit


def pattern_regex(pattern: str) -> re.Pattern[str]:
    """The manifest glob as an anchored regular expression (module docstring)."""
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("".join(out) + r"\Z")


def read_manifest(text: str) -> list[tuple[int, str]]:
    """(line number, pattern) for every pattern line."""
    lines = []
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("!"):
            raise StarterRefusal(
                f"{MANIFEST}:{number}: '{line}': the manifest has no negation; "
                "list what ships instead")
        lines.append((number, line))
    return lines


def _git(root: Path, *args: str) -> str:
    try:
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              text=True, check=False)
    except OSError as exc:
        raise StarterRefusal(f"cannot run git: {exc}") from exc
    if done.returncode != 0:
        raise StarterRefusal(f"git {' '.join(args)} failed in {root}: {done.stderr.strip()}")
    return done.stdout


def _tracked(root: Path) -> dict[str, str]:
    """Tracked path -> git mode, from the index."""
    modes = {}
    for entry in _git(root, "ls-files", "-s", "-z").split("\0"):
        if entry:
            meta, path = entry.split("\t", 1)
            modes[path] = meta.split()[0]
    return modes


def select(root: Path) -> dict[str, str]:
    """Destination path -> source path (both repository-relative), or refuse."""
    manifest = root / MANIFEST
    if not manifest.is_file():
        raise StarterRefusal(
            f"no {MANIFEST} in {root}. This looks like a built starter, which does not "
            "ship starter/: rebuild from the Water Mill source repository (see STARTER.md)")
    tracked = _tracked(root)
    chosen: dict[str, str] = {}
    stale = []
    for number, pattern in read_manifest(manifest.read_text()):
        rx = pattern_regex(pattern)
        hits = [p for p in tracked if rx.match(p)]
        if not hits:
            stale.append(f"{MANIFEST}:{number}: '{pattern}'")
        chosen.update((p, p) for p in hits)
    if stale:
        raise StarterRefusal("manifest lines that match no tracked file (fix or remove "
                             "them):\n  " + "\n  ".join(stale))
    prefix = OVERLAY + "/"
    for path in tracked:
        if path.startswith(prefix):
            chosen[path.removeprefix(prefix)] = path
    for generated in GENERATED:
        if generated in chosen:
            raise StarterRefusal(
                f"{generated} is written by the build; do not ship one ({chosen[generated]})")
    for src in chosen.values():
        if tracked[src] not in _PLAIN_FILE_MODES:
            raise StarterRefusal(f"{src} is not a plain file in git (mode {tracked[src]}): "
                                 "the starter ships no symlinks or submodules")
        on_disk = root / src
        if on_disk.is_symlink() or not on_disk.is_file():
            raise StarterRefusal(f"{src} is tracked but is not a plain file in the working tree")
    return dict(sorted(chosen.items()))


def _check_dest(dest: Path) -> None:
    if dest.parent == dest.parent.parent:
        # `/starter-out` is what `$EMPTY/starter-out` becomes: never meant, so refused.
        raise StarterRefusal(f"{dest} sits directly under the filesystem root; "
                             "build the starter one level deeper or more")
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        raise StarterRefusal(f"{dest} exists and is not an empty directory; "
                             "the starter is built into an empty or missing one")


def release_list_path(base: str) -> str:
    return f"{RELEASES}/{base}.sha256"


def generated(root: Path) -> tuple[str, ...]:
    """Every path the build writes itself for the tree at `root`: the record, the findings and
    this commit's file list (not the older lists the overlay ships under `releases/`)."""
    return (*GENERATED, release_list_path(_git(Path(root), "rev-parse", "HEAD").strip()))


def release_list(root: Path, chosen: dict[str, str]) -> str:
    """The `sha256sum`-format list of what the build copies, minus what the build itself
    writes: `releases/` (other lists) is left out, so a list never names a list."""
    lines = [f"{hashlib.sha256((root / src).read_bytes()).hexdigest()}  {dest}"
             for dest, src in chosen.items() if not dest.startswith(RELEASES + "/")]
    return "\n".join(lines) + "\n"


def released_commits(root: Path) -> list[str]:
    """The full commits `RELEASED` names (the first word of each line that is not a comment);
    none when the file is not there (a scratch source)."""
    path = Path(root) / RELEASED
    if not path.is_file():
        return []
    out = []
    for number, raw in enumerate(path.read_text().splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        commit = line.split()[0]
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise StarterRefusal(f"{RELEASED}:{number}: '{commit}' is not a full commit id")
        out.append(commit)
    return out


def missing_release_lists(root: Path) -> list[str]:
    """The overlay list paths (`starter/files/releases/<commit>.sha256`) of the released commits
    that have none, the commit the tree is built from excepted (the build writes that one)."""
    root = Path(root)
    head = _git(root, "rev-parse", "HEAD").strip()
    return [f"{OVERLAY}/{release_list_path(c)}" for c in released_commits(root)
            if c != head and not (root / OVERLAY / release_list_path(c)).is_file()]


def list_for_commit(root: Path, commit: str, scratch: Path) -> tuple[str, str]:
    """(full commit, its release list) regenerated from that commit's own tracked tree.

    The build is deterministic, so the list a build of `commit` writes is a function of that
    commit: check it out into `scratch` (a worktree, removed afterwards) and list what `select`
    chooses there. A release built from a modified tree shipped other bytes; this cannot know."""
    try:
        full = _git(Path(root), "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}").strip()
    except StarterRefusal:
        raise StarterRefusal(f"'{commit}' is not a commit of the repository at {root}") from None
    tree = Path(scratch) / "tree"
    _git(Path(root), "worktree", "add", "--detach", str(tree), full)
    try:
        return full, release_list(tree, select(tree))
    finally:
        _git(Path(root), "worktree", "remove", "--force", str(tree))


def write_release_list(root: Path, commit: str) -> Path:
    """Write the list for `commit` to the overlay, where every later release ships it."""
    root = Path(root).resolve()
    with tempfile.TemporaryDirectory() as scratch:
        full, text = list_for_commit(root, commit, Path(scratch))
    out = root / OVERLAY / release_list_path(full)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    return out


def record_text(base: str, date: str, modified: bool, files: int) -> str:
    return (
        "# Starter build record\n\n"
        "This tree was written by `watermill starter build` from the Water Mill\n"
        "source repository. Change the source and rebuild; do not edit a built\n"
        "starter in place of it.\n\n"
        f"- base commit: {base}\n"
        f"- base commit date: {date}\n"
        f"- built from a modified tree: {'yes' if modified else 'no'}\n"
        f"- files: {files} (this one included)\n"
        f"- file list: {release_list_path(base)}\n\n"
        "## Which release is this copy on\n\n"
        f"The release built from commit {base[:8]}, made on {date[:10]}. To take a later\n"
        "release into your own copy, see `docs/START-HERE.md`, section 3.1, which says what to\n"
        "run and what it never touches.\n\n"
        "## Rebuild\n\n"
        "In a checkout of the source repository at the base commit:\n\n"
        "```bash\n"
        "bin/watermill starter build <an empty or missing directory>\n"
        "```\n\n"
        f"What ships is `{MANIFEST}` (an allow-list of tracked files) plus the\n"
        f"overlay in `{OVERLAY}/` plus the findings listed in\n"
        "`starter/inherited-findings.txt`; all three live in the source repository only.\n"
    )


def build(root: Path, dest: Path) -> Built:
    """Write the starter into `dest`. Every refusal is raised before any write."""
    root, dest = Path(root).resolve(), Path(dest).resolve()
    _check_dest(dest)
    chosen = select(root)
    from . import inherited  # leakcheck imports this module, so not at the top

    findings = inherited.ship(root)
    base = _git(root, "rev-parse", "HEAD").strip()
    # Formatted here, in UTC, from the timestamp: git's own ISO form follows the
    # committer's zone and differs between git versions, and the record must not.
    stamp = int(_git(root, "show", "-s", "--format=%ct", "HEAD").strip())
    date = datetime.fromtimestamp(stamp, UTC).isoformat()
    changed = set(_git(root, "diff", "--name-only", "-z", "HEAD").split("\0"))
    missing = missing_release_lists(root)
    if missing:
        raise StarterRefusal(
            f"{RELEASED} names releases whose file list is not in {OVERLAY}/{RELEASES}/, so a "
            "copy on one of them could not take this release in full: " + ", ".join(missing)
            + ". Write each with: bin/watermill starter release-list <commit>, and commit it")
    own_list = release_list_path(base)
    if own_list in chosen:
        raise StarterRefusal(f"{own_list} is written by the build; do not ship one "
                             f"({chosen[own_list]})")
    sources = set(chosen.values()) | {MANIFEST}
    modified = tuple(sorted(sources & changed))

    dest.mkdir(parents=True, exist_ok=True)
    for target, src in chosen.items():
        out = dest / target
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / src, out)
        executable = os.stat(root / src).st_mode & stat.S_IXUSR
        out.chmod(0o755 if executable else 0o644)
    graph = dest / FINDINGS
    graph.parent.mkdir(parents=True, exist_ok=True)
    graph.write_bytes(inherited.render(findings).encode("utf-8"))
    graph.chmod(0o644)
    listing = dest / own_list
    listing.parent.mkdir(parents=True, exist_ok=True)
    listing.write_text(release_list(root, chosen))
    listing.chmod(0o644)
    total = len(chosen) + len(GENERATED) + 1  # + the list just written
    record = dest / RECORD
    record.write_text(record_text(base, date, bool(modified), total))
    record.chmod(0o644)
    return Built(dest=dest, files=total, base=base, modified=modified)
