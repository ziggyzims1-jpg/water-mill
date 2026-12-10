#!/usr/bin/env python3
"""Take a later release of the starter into your own copy.

Run it from the NEW release (a folder you downloaded or cloned), and name your copy:

    python3 water-mill-release/scripts/take_release.py water-mill          # shows what would change
    python3 water-mill-release/scripts/take_release.py --apply water-mill  # changes it

It needs Python 3.8 or newer and git, nothing else, and it never pushes, commits or
stages anything. `docs/START-HERE.md`, section 3.1, is the page that says when and why.

HOW IT KNOWS WHAT YOU CHANGED. Every release lists the SHA-256 of each file it ships
(`releases/<commit>.sha256`, written by the build). Your copy's own `STARTER.md` names the
release it is on, so the list for that release is the BASE: what the files were when the
release was made. Per file, the base (b), your copy (c) and the new release (n) decide:

    c == n            nothing to do
    c == b            you did not touch it: take the release's version (add, update, remove)
    n == b            only you changed it: keep yours
    anything else     you and the release both changed it: a CONFLICT. Your file stays as it
                      is, and the release's version is written beside it as
                      `<file>.release-new`, so you can see both and choose

Nothing here needs a shared git history, so a copy made with "Use this template", a
duplicate and a plain download are served the same way. The base list comes from your
copy's own `releases/` folder or, for a copy made before the lists existed, from the new
release's `releases/` folder (it carries the list of every release sent out before).

WHAT A COPY OWNS and this script never writes: `OWNED_FILES` and `OWNED_FOLDERS` below.
Everything else the release ships is the release's, except where you edited it (above).

FINDINGS (`inherited_findings`, the one place that decides). Your `knowledge/findings.jsonl`
is never edited and no line of it is removed: the lines of the new release's file whose id
your file does not hold are appended after your last line, as part of the same uncommitted
change, and the dry run lists them. An inherited finding the new release no longer ships stays
in your file and is named. Set `APPEND_INHERITED_FINDINGS = False` and the script only prints
what it would have appended.

Exit codes: 0 done (also: a dry run, or nothing to do); 3 a precondition did not hold and
nothing was written; 1 the writing itself failed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

#: False: the findings step prints what it would append and writes nothing.
APPEND_INHERITED_FINDINGS = True

#: A copy's own, never written by this script (paths relative to the copy).
OWNED_FILES = ("projects.yaml", "knowledge/findings.jsonl", "STARTER.md")
OWNED_FOLDERS = ("projects/", "knowledge/agent-runs/", ".beads/", "runs/", ".venv/", ".git/",
                 "releases/")
FINDINGS = "knowledge/findings.jsonl"
RECORD = "STARTER.md"
RELEASES = "releases"
BESIDE = ".release-new"

_COMMIT = re.compile(r"^- base commit: ([0-9a-f]{40})$", re.M)
_DATE = re.compile(r"^- base commit date: (\S+)$", re.M)
_LINE = re.compile(r"^([0-9a-f]{64})  (\S.*)$")


class Refusal(Exception):
    """A precondition did not hold; nothing was written (exit 3)."""


def owned(path: str) -> bool:
    return path in OWNED_FILES or path.startswith(OWNED_FOLDERS)


def decide(base: str | None, ours: str | None, theirs: str | None) -> str:
    """`same`, `take`, `keep` or `conflict` for one file; None means the file is not there."""
    if ours == theirs:
        return "same"
    if ours == base:
        return "take"
    if theirs == base:
        return "keep"
    return "conflict"


# -- reading --------------------------------------------------------------------------

def sha(path: Path) -> str | None:
    if not path.is_file() or path.is_symlink():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_record(root: Path, what: str) -> tuple[str, str]:
    """(commit, date) from the folder's STARTER.md."""
    record = root / RECORD
    if not record.is_file():
        raise Refusal(f"{what} {root} has no {RECORD}: it is not a copy of the starter"
                      if what == "the copy" else f"{what} {root} has no {RECORD}: this is not "
                      "a release of the starter (download it again)")
    text = record.read_text()
    commit, date = _COMMIT.search(text), _DATE.search(text)
    if not commit or not date:
        raise Refusal(f"{record} does not name its base commit and date as a starter build "
                      "record does; it has been edited, or it is not one")
    return commit.group(1), date.group(1)


def read_list(path: Path) -> dict[str, str]:
    """Path -> sha256 from a release list; refuses a line it cannot read or an unsafe path."""
    found: dict[str, str] = {}
    for number, line in enumerate(path.read_text().splitlines(), 1):
        got = _LINE.match(line)
        if not got:
            raise Refusal(f"{path}:{number}: not a '<sha256>  <path>' line")
        rel = got.group(2)
        parts = rel.split("/")
        if rel.startswith("/") or ".." in parts or "" in parts or "\\" in rel:
            raise Refusal(f"{path}:{number}: '{rel}' is not a path inside the folder")
        found[rel] = got.group(1)
    return found


def git(copy: Path, *args: str) -> str:
    try:
        done = subprocess.run(["git", "-C", str(copy), *args], capture_output=True, text=True,
                              check=False)
    except OSError as exc:
        raise Refusal(f"cannot run git: {exc}") from exc
    if done.returncode != 0:
        raise Refusal(f"git {' '.join(args)} failed in {copy}: {done.stderr.strip()}")
    return done.stdout


def check_copy(copy: Path, release: Path) -> None:
    if not copy.is_dir():
        raise Refusal(f"{copy} is not a folder")
    if copy == release:
        raise Refusal("the copy and the release are the same folder: run the script from the "
                      "NEW release and name your own copy")
    top = Path(git(copy, "rev-parse", "--show-toplevel").strip()).resolve()
    if top != copy:
        raise Refusal(f"{copy} is not the top folder of a git repository (that is {top}); "
                      "name the folder that holds your copy's .git")
    dirty = git(copy, "status", "--porcelain", "--untracked-files=all")
    if dirty.strip():
        shown = "\n  ".join(dirty.splitlines()[:15])
        raise Refusal("your copy has changes that are not committed (git status shows them):\n"
                      f"  {shown}\nCommit or set them aside first, so this change stands alone "
                      "and you can undo it.")


# -- the plan -------------------------------------------------------------------------

def plan(copy: Path, release: Path) -> dict:
    """Everything that would change, as data; refuses before any write."""
    old, old_date = read_record(copy, "the copy")
    new, new_date = read_record(release, "the release")
    new_list_file = release / RELEASES / f"{new}.sha256"
    if not new_list_file.is_file():
        raise Refusal(f"{new_list_file} is missing: the release is incomplete (download it again)")
    theirs = read_list(new_list_file)
    for rel, digest in theirs.items():
        if sha(release / rel) != digest:
            raise Refusal(f"{rel} in the release folder does not match the release's own list "
                          f"({new_list_file.name}): it is incomplete or was edited. "
                          "Download the release again.")
    if old_date > new_date:
        raise Refusal(f"this release ({new[:8]}, {new_date[:10]}) is older than the one your "
                      f"copy is on ({old[:8]}, {old_date[:10]}); nothing to take")
    own_list = copy / RELEASES / f"{old}.sha256"
    from_release = release / RELEASES / f"{old}.sha256"
    source = own_list if own_list.is_file() else from_release
    if old != new and not source.is_file():
        raise Refusal(f"nobody can tell which of your files you changed: neither your copy nor "
                      f"this release has the list of files for release {old[:8]}. Nothing was "
                      "written. Ask whoever sent you the starter for a release that carries it.")
    base = read_list(source) if old != new else dict(theirs)
    actions: dict[str, str] = {}
    for rel in sorted(set(base) | set(theirs)):
        if owned(rel):
            continue
        target = copy / rel
        if target.is_symlink() or target.is_dir():
            raise Refusal(f"{rel} is a folder or a link in your copy, and the release ships a "
                          "file there: move it away first")
        outcome = decide(base.get(rel), sha(target), theirs.get(rel))
        if outcome == "same":
            continue
        if outcome == "keep":
            actions[rel] = "keep"
        elif outcome == "take":
            actions[rel] = ("add" if not target.exists() else
                            "remove" if rel not in theirs else "update")
        else:
            actions[rel] = ("conflict-removed" if rel not in theirs else
                            "conflict-deleted" if not target.exists() else "conflict")
            if rel in theirs and (copy / (rel + BESIDE)).exists():
                raise Refusal(f"{rel + BESIDE} already exists in your copy")
    appended, dropped = inherited_findings(copy, release)
    return {"old": old, "old_date": old_date, "new": new, "new_date": new_date,
            "actions": actions, "append": appended, "dropped": dropped}


def _findings(path: Path) -> list[tuple[bytes, dict]]:
    if not path.is_file():
        return []
    out = []
    for raw in path.read_bytes().splitlines():
        try:
            row = json.loads(raw)
        except ValueError:
            continue
        if isinstance(row, dict):
            out.append((raw, row))
    return out


def inherited_findings(copy: Path, release: Path) -> tuple[list[bytes], list[str]]:
    """(lines to append, ids of inherited findings the release no longer ships).

    THE ONE PLACE the findings decision is made. A line of the release's file is appended
    when its id is not in the copy's file at all; nothing in the copy's file is changed,
    reordered or removed; an inherited line the release lacks is only named."""
    mine, theirs = _findings(copy / FINDINGS), _findings(release / FINDINGS)
    have = {row.get("id") for _, row in mine}
    ships = {row.get("id") for _, row in theirs}
    append = [raw for raw, row in theirs if row.get("id") and row["id"] not in have]
    dropped = [row["id"] for _, row in mine
               if "inherited" in (row.get("tags") or []) and row.get("id") not in ships]
    return append, dropped


# -- writing --------------------------------------------------------------------------

def write_findings(copy: Path, append: list[bytes]) -> None:
    if not (APPEND_INHERITED_FINDINGS and append):
        return
    path = copy / FINDINGS
    path.parent.mkdir(parents=True, exist_ok=True)
    head = path.read_bytes() if path.is_file() else b""
    joiner = b"\n" if head and not head.endswith(b"\n") else b""
    with path.open("ab") as out:
        out.write(joiner + b"\n".join(append) + b"\n")


def put(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(src.read_bytes())
    dest.chmod(0o755 if src.stat().st_mode & 0o100 else 0o644)


def apply(copy: Path, release: Path, found: dict) -> None:
    for rel, what in found["actions"].items():
        if what in ("add", "update"):
            put(release / rel, copy / rel)
        elif what == "remove":
            (copy / rel).unlink()
            folder = (copy / rel).parent
            while folder != copy and not any(folder.iterdir()):
                folder.rmdir()
                folder = folder.parent
        elif what in ("conflict", "conflict-deleted"):
            put(release / rel, copy / (rel + BESIDE))
    write_findings(copy, found["append"])
    put(release / RECORD, copy / RECORD)
    shelf = copy / RELEASES
    shelf.mkdir(exist_ok=True)
    wanted = {p.name for p in (release / RELEASES).glob("*.sha256")}
    for old in shelf.glob("*.sha256"):
        if old.name not in wanted:
            old.unlink()
    for name in sorted(wanted):
        put(release / RELEASES / name, shelf / name)


# -- saying it ------------------------------------------------------------------------

def report(found: dict, copy: Path, release: Path, applied: bool) -> str:
    acts = found["actions"]
    by: dict[str, list[str]] = {}
    for rel, what in acts.items():
        by.setdefault(what, []).append(rel)
    tense = "" if applied else "would "
    out = [f"take-release: from {found['old'][:8]} ({found['old_date'][:10]}) to "
           f"{found['new'][:8]} ({found['new_date'][:10]})"
           + ("" if applied else "   [dry run: nothing is written]"),
           f"  your copy: {copy}", f"  the release: {release}", ""]
    if found["old"] == found["new"] and not (set(acts.values()) - {"keep"}) and not found["append"]:
        out.append("Your copy is already on this release. Nothing to do.")
        return "\n".join(out)
    conflicts = [r for w, rs in by.items() if w.startswith("conflict") for r in rs]
    names = (("add", "added"), ("update", "replaced with the release's version"),
             ("remove", "removed (the release no longer ships them)"))
    for key, text in names:
        if by.get(key):
            out.append(f"{len(by[key])} file(s) {tense}be {text}:" if not applied else
                       f"{len(by[key])} file(s) {text}:")
            out += [f"    {r}" for r in by[key]]
    if by.get("keep"):
        out.append(f"{len(by['keep'])} file(s) you changed and the release did not: yours stay "
                   "as they are:")
        out += [f"    {r}" for r in by["keep"]]
    if conflicts:
        out.append(f"{len(conflicts)} CONFLICT(S): you and the release both changed these. "
                   "Your file is left as it is:")
        for what, rs in sorted(by.items()):
            for r in rs if what.startswith("conflict") else []:
                put_it = "would go" if not applied else "was written"
                note = {"conflict": f" (the release's version {put_it} beside it as {r + BESIDE})",
                        "conflict-deleted": f" (you deleted it; the release's version {put_it} "
                                            f"to {r + BESIDE})",
                        "conflict-removed": " (the release removed it; yours stays)"}[what]
                out.append(f"    {r}{note}")
    verb = "appended" if applied else "would be appended"
    if found["append"]:
        ids = [json.loads(raw)["id"] for raw in found["append"]]
        if APPEND_INHERITED_FINDINGS:
            out.append(f"{len(ids)} inherited finding(s) {verb} to {FINDINGS} (your own lines "
                       "are not touched):")
        else:
            out.append(f"{len(ids)} inherited finding(s) in the release that your copy does not "
                       f"have (NOT appended; this script only prints them):")
        out += [f"    {i}" for i in ids]
    if found["dropped"]:
        out.append(f"{len(found['dropped'])} inherited finding(s) your copy has and this release "
                   "no longer ships: they stay in your file, untouched:")
        out += [f"    {i}" for i in found["dropped"]]
    if not (acts or found["append"]):
        out.append("No file differs; only the release record is brought up to date.")
    out.append("Never touched: projects.yaml, projects/, knowledge/agent-runs/, .beads/, runs/. "
               f"{FINDINGS} only ever has lines appended.")
    out.append("")
    if not applied:
        out.append("Nothing was written. To make this change, run the same command with --apply.")
        return "\n".join(out)
    changed_canon = any(r.startswith("canon/") for r, w in acts.items() if w != "keep")
    out += ["Written to your working tree and NOT committed, staged or pushed.",
            "Next, in your copy:",
            "  1. Look at it:      git status    then    git diff"]
    if conflicts:
        out.append(f"  2. Settle each CONFLICT: compare the file with its {BESIDE} copy, keep "
                   f"what you want, then delete the {BESIDE} files "
                   f"(find . -name '*{BESIDE}' -not -path './.git/*').")
    out += ["  3. Check it:        make install    then    make verify   (type gmake on a Mac)"]
    if changed_canon:
        out.append("  4. canon/ changed. For each project listed by ./bin/watermill projects, "
                   "run ./bin/watermill sync <project> --local (or without --local for the "
                   "pull request). This script does not run it.")
    out += ["  5. Keep it:         git add -A    then    git commit",
            "To undo all of it before you commit (your copy was clean when this started):",
            "                      git reset --hard HEAD    then    git clean -fd"]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Take a later release of the starter into your copy. Run it from the new "
                    "release folder. Without --apply it only shows what would change.")
    parser.add_argument("copy", nargs="?", default=".", help="your copy (default: this folder)")
    parser.add_argument("--apply", action="store_true", help="write the change (uncommitted)")
    args = parser.parse_args(argv)
    release = Path(__file__).resolve().parent.parent
    copy = Path(args.copy).resolve()
    try:
        check_copy(copy, release)
        found = plan(copy, release)
        if args.apply:
            try:
                apply(copy, release, found)
            except OSError as exc:
                print(f"take-release: writing failed: {exc}. Your copy may be half changed; "
                      "git status shows what, and `git reset --hard HEAD` then `git clean -fd` "
                      "undoes it.", file=sys.stderr)
                return 1
        print(report(found, copy, release, args.apply))
    except Refusal as exc:
        print(f"take-release: refused, nothing was written: {exc}", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
