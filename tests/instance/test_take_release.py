"""Taking a later release of the starter into a copy (`scripts/take_release.py`).

These tests live in tests/instance/ because they build two starters from two different
commits of a repository shaped like this one, and the starter does not ship that.

THE FIXTURE. `factory` copies this checkout's tracked files into a scratch git repository
(the starter's source), makes commit A, builds starter A from it, changes the source and
makes commit B (a later date), builds starter B. The change between A and B plants one case
of every kind the script must tell apart:

  edited by the release only      docs/CALIBRATION.md, docs/ONBOARDING.md, canon/README.md
  added by the release            docs/RELEASE-TEST.md, scripts/release-test.sh (executable)
  removed by the release          docs/OLD-NOTE-2.md, docs/OLD-NOTE.md
  edited by the release AND the copy      docs/OBSERVABILITY.md (a conflict)
  an owned path the release changes       projects.yaml (the overlay's comment)
  inherited findings              B ships one that A did not, and drops one that A shipped

and `plant` adds the copy's own work, committed: an edit the release does not touch
(docs/CONTRACT.md), an edit to a file the release removes (OLD-NOTE.md), a deleted file the
release edits (docs/ONBOARDING.md), edits to the owned paths (projects.yaml, projects/,
knowledge/agent-runs/, .beads/, its own findings) and a file in runs/.

THE THREE KINDS OF COPY. `template`: a fresh repository (no shared ancestor with the
starter's), the release a plain unpacked tree. `mirror`: made with the README's duplicate
commands (`git clone --bare`, `git push --mirror`), so it shares history with the starter
repository, the release a clone of that repository after its next commit. `download`: a
plain tree turned into a repository with the commands of START-HERE 3.1.

SEAMS. The script as a command, run exactly as the docs print it (`python3 <release>/scripts/
take_release.py [--apply] <copy>`): its exit code, its output, and the folder and git state
afterwards, compared with snapshots taken before. Nothing asserts on what the script says
about itself without the disk agreeing. The pure pieces (`decide`, `owned`) are in
tests/test_take_release_rules.py, which also ships.

COST. The module builds two starters and one scratch copy per test (about 45 s in all). It
does NOT run a copy's full `make verify`: that is the release maker's step (docs/RELEASING.md).
`test_a_copy_that_took_a_release_is_sound` runs the copy's guard, lint, `watermill validate`
and the few of its tests named in SOUND_TESTS (a few seconds).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import textwrap
from pathlib import Path
from types import SimpleNamespace

import pytest
from gate_make import gate_make
from runner_path import hide

from watermill import starter

REPO_ROOT = Path(__file__).resolve().parents[2]
KINDS = ("template", "mirror", "download")
OWN_FINDING = {"author": "human", "id": "f-20260101-own001", "kind": "lesson",
               "kind_of_line": "finding", "observed_at": "2026-01-01", "tags": ["mine"],
               "text": "A lesson of my own factory."}


#: The environment every command here runs in: no global git config, as on a CI runner.
HERMETIC = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "PYTHONDONTWRITEBYTECODE": "1"}


def git(cwd: Path, *args: str, date: str = "2026-12-01T00:00:00+00:00") -> str:
    env = {**HERMETIC, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date, "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_CONFIG_GLOBAL": os.devnull}
    done = subprocess.run(["git", "-C", str(cwd), *args], env=env, capture_output=True, text=True)
    assert done.returncode == 0, f"git {args}: {done.stderr}"
    return done.stdout


def snap(root: Path) -> dict[str, tuple[bytes, int]]:
    """Every file below root except git's and the environment's: bytes and mode."""
    out = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if path.is_file() and not rel.startswith((".git/", ".venv/")):
            out[rel] = (path.read_bytes(), path.stat().st_mode & 0o777)
    return out


def append(root: Path, rel: str, text: str) -> None:
    with (root / rel).open("a") as handle:
        handle.write(text)


def write(root: Path, rel: str, text: str, mode: int = 0o644) -> None:
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text(text)
    (root / rel).chmod(mode)


def listed_ids(root: Path) -> list[str]:
    lines = (root / "starter/inherited-findings.txt").read_text().splitlines()
    return [ln.split()[0] for ln in lines if ln.startswith("f-")]


def drop_listed(root: Path, finding: str) -> None:
    path = root / "starter/inherited-findings.txt"
    keep = [ln for ln in path.read_text().splitlines() if not ln.startswith(finding)]
    path.write_text("\n".join(keep) + "\n")


@pytest.fixture(scope="module")
def factory(tmp_path_factory) -> SimpleNamespace:
    work = tmp_path_factory.mktemp("take-release")
    src = work / "factory"
    files = subprocess.run(["git", "-C", str(REPO_ROOT), "ls-files", "-z"], capture_output=True,
                           text=True, check=True).stdout.split("\0")
    for rel in filter(None, files):
        original = REPO_ROOT / rel
        if original.is_file() and not original.is_symlink():
            (src / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(original, src / rel)
    git(src, "init", "-q", "-b", "main")
    git(src, "add", "-A")
    git(src, "commit", "-q", "-m", "base")
    ids = listed_ids(src)
    new_finding, dropped_finding = ids[-1], ids[0]
    # release A
    append(src, "starter/manifest.txt", "docs/OLD-NOTE.md\ndocs/OLD-NOTE-2.md\n")
    write(src, "docs/OLD-NOTE.md", "an old note\n")
    write(src, "docs/OLD-NOTE-2.md", "another old note\n")
    drop_listed(src, new_finding)
    git(src, "add", "-A")
    git(src, "commit", "-q", "-m", "release A", date="2026-12-05T00:00:00+00:00")
    a = SimpleNamespace(commit=git(src, "rev-parse", "HEAD").strip(), tree=work / "starter-a")
    starter.build(src, a.tree)
    # release B
    manifest = (src / "starter/manifest.txt").read_text()
    manifest = manifest.replace("docs/OLD-NOTE.md\ndocs/OLD-NOTE-2.md\n", "docs/RELEASE-TEST.md\n")
    (src / "starter/manifest.txt").write_text(manifest)
    (src / "docs/OLD-NOTE.md").unlink()
    (src / "docs/OLD-NOTE-2.md").unlink()
    write(src, "docs/RELEASE-TEST.md", "a page only release B has\n")
    write(src, "scripts/release-test.sh", "#!/bin/sh\necho release test\n", 0o755)
    for rel in ("docs/OBSERVABILITY.md", "docs/CALIBRATION.md", "docs/ONBOARDING.md",
                "canon/README.md"):
        append(src, rel, "\nA line only release B has.\n")
    append(src, "starter/files/projects.yaml", "# a comment only release B has\n")
    (src / "starter/inherited-findings.txt").write_text(
        "\n".join(ln for ln in (REPO_ROOT / "starter/inherited-findings.txt").read_text()
                  .splitlines() if not ln.startswith(dropped_finding)) + "\n")
    git(src, "add", "-A")
    git(src, "commit", "-q", "-m", "release B", date="2026-12-09T00:00:00+00:00")
    b = SimpleNamespace(commit=git(src, "rev-parse", "HEAD").strip(), tree=work / "starter-b")
    starter.build(src, b.tree)
    return SimpleNamespace(work=work, src=src, a=a, b=b, new_finding=new_finding,
                           dropped_finding=dropped_finding)


def plant(copy: Path) -> None:
    """The copy's own work, committed: what a person would have done in their first weeks."""
    append(copy, "docs/CONTRACT.md", "\nMy own note.\n")
    append(copy, "docs/OBSERVABILITY.md", "\nMy own panel.\n")
    append(copy, "docs/OLD-NOTE.md", "\nI kept using this note.\n")
    (copy / "docs/ONBOARDING.md").unlink()
    append(copy, "projects.yaml", "# my project is registered here\n")
    write(copy, "projects/mine.yaml", "name: mine\n")
    write(copy, "knowledge/agent-runs/mine.jsonl", '{"run": 1}\n')
    write(copy, ".beads/issues.jsonl", '{"id": "mine-1"}\n')
    append(copy, "knowledge/findings.jsonl", json.dumps(OWN_FINDING, sort_keys=True) + "\n")
    write(copy, "runs/night.log", "ignored output\n")
    git(copy, "add", "-A")
    git(copy, "commit", "-q", "-m", "my work", date="2026-12-07T00:00:00+00:00")


def make_copy(kind: str, fx: SimpleNamespace, name: str) -> SimpleNamespace:
    """A copy of release A made the way `kind` says, with the person's work in it, and the
    folder the later release is in."""
    base = fx.work / name
    copy, release = base / "water-mill", base / "release"
    if kind in ("template", "download"):
        # A fresh history with no commit shared with the starter's: what "Use this template"
        # makes, and what START-HERE 3.1's `git init` makes of a plain download. The script
        # never reads history, so the two are the same to it; they differ here only in name.
        shutil.copytree(fx.a.tree, copy)
        shutil.copytree(fx.b.tree, release)
        git(copy, "init", "-q", "-b", "main")
    else:
        origin = base / "starter-repo"
        shutil.copytree(fx.a.tree, origin)
        git(origin, "init", "-q", "-b", "main")
        git(origin, "add", "-A")
        git(origin, "commit", "-q", "-m", "release A", date="2026-12-05T00:00:00+00:00")
        # the README's duplicate commands, with local repositories for GitHub
        git(base, "clone", "-q", "--bare", str(origin), str(base / "original.git"))
        git(base, "init", "-q", "--bare", "-b", "main", str(base / "mine.git"))
        git(base / "original.git", "push", "-q", "--mirror", str(base / "mine.git"))
        git(base, "clone", "-q", str(base / "mine.git"), str(copy))
        for entry in origin.iterdir():  # the starter repository's next release, one commit
            if entry.name != ".git":
                shutil.rmtree(entry) if entry.is_dir() else entry.unlink()
        shutil.copytree(fx.b.tree, origin, dirs_exist_ok=True)
        # copytree keeps the built files' times, and the inode is often reused, so release B's
        # STARTER.md can match A's index entry in size, second and inode: git (without
        # nanosecond stat checks) would then keep A's. Forget the index so every file is read.
        git(origin, "rm", "-r", "-q", "--cached", ".")
        git(origin, "add", "-A")
        git(origin, "commit", "-q", "-m", "release B", date="2026-12-09T00:00:00+00:00")
        git(base, "clone", "-q", str(origin), str(release))
    if kind != "mirror":
        git(copy, "add", "-A")
        git(copy, "commit", "-q", "-m", "Start from the Water Mill starter")
    plant(copy)
    return SimpleNamespace(copy=copy, release=release, base=base)


def run(release: Path, copy: Path, *flags: str) -> subprocess.CompletedProcess:
    return subprocess.run(["python3", str(release / "scripts/take_release.py"), *flags, str(copy)],
                          capture_output=True, text=True, env=HERMETIC)


def say(done: subprocess.CompletedProcess) -> str:
    return f"exit {done.returncode}\n--- stdout\n{done.stdout}\n--- stderr\n{done.stderr}"


@pytest.fixture(scope="module", params=KINDS)
def taken(request, factory) -> SimpleNamespace:
    """A dry run, then the real thing, in a copy of each kind."""
    made = make_copy(request.param, factory, request.param)
    before = snap(made.copy)
    head = git(made.copy, "rev-parse", "HEAD")
    dry = run(made.release, made.copy)
    after_dry = snap(made.copy)
    status_dry = git(made.copy, "status", "--porcelain")
    done = run(made.release, made.copy, "--apply")
    return SimpleNamespace(**vars(made), kind=request.param, before=before, head=head, dry=dry,
                           after_dry=after_dry, status_dry=status_dry, done=done, after=snap(made.copy), fx=factory)


OWNED = ("projects.yaml", "projects/mine.yaml", "knowledge/agent-runs/mine.jsonl",
         ".beads/issues.jsonl", "knowledge/findings.jsonl", "runs/night.log")


# -- the dry run ----------------------------------------------------------------------

def test_a_dry_run_writes_nothing_and_says_from_which_release_to_which(taken):
    assert taken.dry.returncode == 0, say(taken.dry)
    assert taken.after_dry == taken.before
    assert taken.status_dry == ""
    text = taken.dry.stdout
    assert f"from {taken.fx.a.commit[:8]} (2026-12-05) to {taken.fx.b.commit[:8]} (2026-12-09)" in text
    assert "Nothing was written" in text
    for rel in ("docs/CALIBRATION.md", "docs/RELEASE-TEST.md", "scripts/release-test.sh",
                "docs/OLD-NOTE-2.md", "docs/OBSERVABILITY.md", "docs/OLD-NOTE.md",
                "docs/ONBOARDING.md", "docs/CONTRACT.md"):
        assert f"    {rel}" in text, rel
    assert taken.fx.new_finding in text and taken.fx.dropped_finding in text


# -- the real thing -------------------------------------------------------------------

def test_the_copy_ends_up_as_the_release_except_where_it_is_yours(taken):
    assert taken.done.returncode == 0, say(taken.done)
    release = snap(taken.fx.b.tree)
    yours = {"docs/CONTRACT.md", "docs/OBSERVABILITY.md", "docs/OLD-NOTE.md", *OWNED}
    for rel, got in release.items():
        if rel in yours or rel in ("docs/ONBOARDING.md",) or starter_owned(rel):
            continue
        assert taken.after.get(rel) == got, rel
    assert taken.after["docs/CALIBRATION.md"] == release["docs/CALIBRATION.md"]
    assert taken.after["scripts/release-test.sh"][1] == 0o755
    assert "docs/OLD-NOTE-2.md" not in taken.after


def starter_owned(rel: str) -> bool:
    return rel in ("STARTER.md", "knowledge/findings.jsonl") or rel.startswith("releases/")


def test_the_record_and_the_file_lists_are_the_releases(taken):
    release = snap(taken.fx.b.tree)
    assert taken.after["STARTER.md"] == release["STARTER.md"]
    assert f"- base commit: {taken.fx.b.commit}\n" in taken.after["STARTER.md"][0].decode()
    shelf = {r for r in taken.after if r.startswith("releases/")}
    assert shelf == {r for r in release if r.startswith("releases/")}
    assert f"releases/{taken.fx.a.commit}.sha256" not in shelf


def test_what_the_copy_owns_is_byte_identical_afterwards(taken):
    for rel in OWNED:
        if rel == "knowledge/findings.jsonl":
            continue  # only appended to: the next test
        assert taken.after[rel] == taken.before[rel], rel
    assert not [r for r in taken.after if r.startswith(("projects.yaml.", "projects/mine.yaml."))]
    assert "# a comment only release B has" not in taken.after["projects.yaml"][0].decode()


def test_a_file_you_edited_that_the_release_did_not_change_stays_yours(taken):
    assert taken.after["docs/CONTRACT.md"] == taken.before["docs/CONTRACT.md"]
    assert "docs/CONTRACT.md.release-new" not in taken.after


def test_a_conflict_keeps_your_file_and_puts_the_releases_beside_it(taken):
    mine = taken.before["docs/OBSERVABILITY.md"]
    release = snap(taken.fx.b.tree)["docs/OBSERVABILITY.md"]
    assert taken.after["docs/OBSERVABILITY.md"] == mine
    assert taken.after["docs/OBSERVABILITY.md.release-new"][0] == release[0]
    # the release removed it and you edited it: yours stays, nothing beside it
    assert taken.after["docs/OLD-NOTE.md"] == taken.before["docs/OLD-NOTE.md"]
    assert "docs/OLD-NOTE.md.release-new" not in taken.after
    # you deleted it and the release changed it: still deleted, the release's version beside it
    assert "docs/ONBOARDING.md" not in taken.after
    assert (taken.after["docs/ONBOARDING.md.release-new"][0]
            == snap(taken.fx.b.tree)["docs/ONBOARDING.md"][0])
    assert "3 CONFLICT(S)" in taken.done.stdout


def test_findings_are_only_appended_and_your_own_lines_are_byte_identical(taken):
    before = taken.before["knowledge/findings.jsonl"][0]
    after = taken.after["knowledge/findings.jsonl"][0]
    assert after.startswith(before) and after != before
    added = [json.loads(ln)["id"] for ln in after[len(before):].decode().splitlines()]
    assert added == [taken.fx.new_finding]
    have = {json.loads(ln)["id"] for ln in after.decode().splitlines()}
    assert taken.fx.dropped_finding in have and OWN_FINDING["id"] in have  # nothing removed
    assert taken.fx.dropped_finding in taken.done.stdout  # named, not removed


def test_nothing_is_committed_staged_or_pushed(taken):
    assert git(taken.copy, "rev-parse", "HEAD") == taken.head
    assert git(taken.copy, "diff", "--cached", "--name-only") == ""
    assert git(taken.copy, "status", "--porcelain")  # an uncommitted change, for you to review


def test_the_output_says_what_to_do_next_and_does_not_do_it(taken):
    text = taken.done.stdout
    assert "NOT committed" in text and "make verify" in text and "git diff" in text
    assert "canon/ changed" in text and "watermill sync <project> --local" in text
    assert not (taken.copy / ".venv").exists()


def test_running_it_again_after_committing_changes_and_appends_nothing(taken):
    for beside in taken.copy.rglob("*.release-new"):
        beside.unlink()
    git(taken.copy, "add", "-A")
    git(taken.copy, "commit", "-q", "-m", "take the release", date="2026-12-10T00:00:00+00:00")
    settled = snap(taken.copy)
    for flags in ((), ("--apply",)):
        again = run(taken.release, taken.copy, *flags)
        assert again.returncode == 0, say(again)
        assert "already on this release" in again.stdout
        assert snap(taken.copy) == settled
        assert git(taken.copy, "status", "--porcelain") == ""


# -- the copy is sound afterwards, cheaply ----------------------------------------------

#: The copy's own tests that would notice a release taken by halves, and why each:
SOUND_TESTS = (
    # the rules of the script the copy now holds, against that script: a copy left with the
    # old script and the new tests (or the other way round) fails here first
    "tests/test_take_release_rules.py",
    # the README and START-HERE against the files and commands they name (scripts, Makefile
    # targets, the release block in both): guides from one release and files from another fail
    "tests/test_starter_guide.py",
    # canon/'s skills against each other (the twelve folders, their cross-references, the
    # attribution blocks): a canon/ that took some of a release's skill files and not others fails
    "tests/test_skills.py",
)


def promised(fx: SimpleNamespace, before: dict, release: dict) -> dict:
    """What the procedure promises for the planted copy, file by file, written out from the
    plant and the release, not from the script's plan."""
    yours = {"docs/CONTRACT.md", "docs/OBSERVABILITY.md", "docs/OLD-NOTE.md"}
    owned = {r for r in before if r in OWNED or r.startswith(("projects/", "knowledge/agent-runs/",
                                                              ".beads/", "runs/"))}
    out = {r: got for r, got in release.items() if r not in yours and r != "docs/ONBOARDING.md"}
    out.update({r: before[r] for r in yours | owned})
    out["docs/OBSERVABILITY.md.release-new"] = release["docs/OBSERVABILITY.md"]
    out["docs/ONBOARDING.md.release-new"] = release["docs/ONBOARDING.md"]
    added = [ln for ln in release["knowledge/findings.jsonl"][0].splitlines(keepends=True)
             if json.loads(ln)["id"] == fx.new_finding]
    mine = before["knowledge/findings.jsonl"]
    out["knowledge/findings.jsonl"] = (mine[0] + b"".join(added), mine[1])
    return out


def test_a_copy_that_took_a_release_is_sound(factory, tmp_path):
    """The full gate of such a copy is a step of the release process (docs/RELEASING.md), not
    of this gate. Here: the tree is exactly what was promised, and the copy's own guard, lint,
    `watermill validate` and the tests in SOUND_TESTS pass in it."""
    made = make_copy("template", factory, "sound")
    before = snap(made.copy)
    done = run(made.release, made.copy, "--apply")
    assert done.returncode == 0, say(done)
    want, got = promised(factory, before, snap(factory.b.tree)), snap(made.copy)
    assert sorted(got) == sorted(want)
    assert [r for r in want if got[r] != want[r]] == []
    (made.copy / ".venv").mkdir()
    for entry in (REPO_ROOT / ".venv").iterdir():
        (made.copy / ".venv" / entry.name).symlink_to(entry)
    git(made.copy, "add", "-A")
    home = tmp_path / "home"
    home.mkdir()
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and k not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS",
                                                      "WATERMILL_MAKE", "WATERMILL_ROOT")}
    env.update(HOME=str(home), GIT_CONFIG_NOSYSTEM="1", PYTHONDONTWRITEBYTECODE="1",
               GIT_CONFIG_GLOBAL=os.devnull,
               PATH=hide(os.environ["PATH"], ("claude", "codex", "gmake"), tmp_path / "path"))
    python = str(made.copy / ".venv" / "bin" / "python")
    for argv in ([gate_make(), "guard", "lint"], [python, "bin/watermill", "validate"],
                 [python, "-m", "pytest", "-q", "-p", "no:cacheprovider", *SOUND_TESTS]):
        step = subprocess.run(argv, cwd=made.copy, env=env, capture_output=True, text=True)
        assert step.returncode == 0, f"{argv}:\n{step.stdout[-3000:]}{step.stderr[-1000:]}"
    assert " passed" in step.stdout and "skipped" not in step.stdout, step.stdout[-500:]


# -- findings, the edge cases ---------------------------------------------------------

def fresh(factory, name: str) -> SimpleNamespace:
    return make_copy("template", factory, name)


def test_a_findings_file_that_does_not_end_in_a_newline_keeps_its_last_line_whole(factory):
    made = fresh(factory, "no-newline")
    path = made.copy / "knowledge/findings.jsonl"
    path.write_bytes(path.read_bytes().rstrip(b"\n"))
    git(made.copy, "commit", "-q", "-am", "no trailing newline")
    before = path.read_bytes()
    assert not before.endswith(b"\n")
    assert run(made.release, made.copy, "--apply").returncode == 0
    after = path.read_bytes()
    assert after.startswith(before + b"\n") and after.endswith(b"\n")
    assert all(json.loads(ln) for ln in after.decode().splitlines())


def hook_violation(command: str):
    """What the git guardrail the starter ships says of `command` (None: allowed). Compiled from
    its text, so no `__pycache__` is written into canon/ (which sync would then try to render)."""
    path = REPO_ROOT / "canon/common/.claude/hooks/block-dangerous-git.py"
    hook: dict = {"__name__": "guardrail"}
    exec(compile(path.read_text(), str(path), "exec"), hook)
    return hook["violation"](command)


def test_the_printed_undo_puts_the_copy_back_and_the_guardrail_allows_it(factory):
    made = make_copy("mirror", factory, "undo")
    before = snap(made.copy)
    done = run(made.release, made.copy, "--apply")
    assert done.returncode == 0, say(done)
    marker = "To undo all of it before you commit"
    assert marker in done.stdout and snap(made.copy) != before
    undo = textwrap.dedent(done.stdout.split(marker, 1)[1].split("\n", 1)[1])
    for forbidden in ("reset --hard", "git clean", "git stash", "restore .", "checkout ."):
        assert forbidden not in done.stdout + done.stderr, forbidden
    assert hook_violation(undo) is None
    assert hook_violation("git reset --hard HEAD") is not None  # the check can say no
    back = subprocess.run(["bash", "-c", undo], cwd=made.copy, capture_output=True, text=True,
                          env=HERMETIC)
    assert back.returncode == 0, say(back)
    assert snap(made.copy) == before
    assert git(made.copy, "status", "--porcelain", "--untracked-files=all") == ""


# -- refusals: nothing is written ----------------------------------------------------

def refused(factory, name, break_it, expect: str, kind="template"):
    made = make_copy(kind, factory, name)
    break_it(made)
    before = snap(made.copy)
    done = run(made.release, made.copy, "--apply")
    assert done.returncode == 3, say(done)
    assert expect in done.stderr, say(done)
    assert snap(made.copy) == before
    assert done.stdout == ""


def test_a_copy_with_uncommitted_changes_is_refused(factory):
    refused(factory, "dirty", lambda m: append(m.copy, "docs/CONTRACT.md", "unsaved\n"),
            "not committed")


def test_a_copy_with_an_untracked_file_is_refused(factory):
    refused(factory, "untracked", lambda m: write(m.copy, "notes.txt", "x"), "not committed")


def test_a_folder_that_is_not_a_repository_is_refused(factory):
    refused(factory, "no-repo", lambda m: shutil.rmtree(m.copy / ".git"),
            "git rev-parse --show-toplevel failed")


def test_a_folder_inside_a_repository_is_refused(factory):
    made = make_copy("template", factory, "inside")
    inner = made.base / "outer" / "water-mill"
    git(made.base, "init", "-q", "-b", "main", str(made.base / "outer"))
    shutil.copytree(made.copy, inner, ignore=shutil.ignore_patterns(".git"))
    git(made.base / "outer", "add", "-A")
    git(made.base / "outer", "commit", "-q", "-m", "x")
    done = run(made.release, inner, "--apply")
    assert done.returncode == 3 and "not the top folder" in done.stderr, say(done)


def test_the_release_folder_as_the_copy_is_refused(factory):
    made = make_copy("template", factory, "same")
    git(made.release, "init", "-q", "-b", "main")
    done = run(made.release, made.release, "--apply")
    assert done.returncode == 3 and "same folder" in done.stderr, say(done)


def test_a_release_that_was_edited_after_the_build_is_refused(factory):
    refused(factory, "tampered", lambda m: append(m.release, "docs/CALIBRATION.md", "edited\n"),
            "incomplete or was edited")


def test_a_release_without_its_file_list_is_refused(factory):
    refused(factory, "no-list",
            lambda m: (m.release / f"releases/{factory.b.commit}.sha256").unlink(),
            "release is incomplete")


def test_a_list_that_names_a_path_outside_the_folder_is_refused(factory):
    def plant_path(m):
        listing = m.release / f"releases/{factory.b.commit}.sha256"
        listing.write_text(listing.read_text() + f"{'0' * 64}  ../outside.txt\n")
    refused(factory, "outside", plant_path, "not a path inside the folder")


def test_a_copy_on_a_release_nobody_has_the_list_of_overwrites_nothing(factory):
    """No list for the copy's release anywhere: the script names the missing list and how the
    sender makes it, and compares two ways. Every file that differs from the release stays
    byte-identical (a file the copy lacks stays missing), the release's version goes beside it
    as `.release-new`, nothing is removed, and the record moves to the new release."""
    made = make_copy("template", factory, "unknown-base")
    (made.copy / f"releases/{factory.a.commit}.sha256").unlink()
    git(made.copy, "commit", "-q", "-am", "lost the list")
    assert not (made.release / f"releases/{factory.a.commit}.sha256").exists()
    before, release = snap(made.copy), snap(factory.b.tree)
    dry = run(made.release, made.copy)
    assert dry.returncode == 0 and snap(made.copy) == before, say(dry)
    for done in (dry, run(made.release, made.copy, "--apply")):
        assert done.returncode == 0, say(done)
        assert done.stdout.startswith(f"take-release: from {factory.a.commit[:8]} (2026-12-05) "
                                      f"to {factory.b.commit[:8]} (2026-12-09)"), say(done)
        assert f"releases/{factory.a.commit}.sha256 is in neither your copy nor" in done.stdout
        assert f"./bin/watermill starter release-list {factory.a.commit}" in done.stdout
    after = snap(made.copy)
    differs = [r for r in release if not starter_owned(r) and r not in OWNED
               and before.get(r) != release[r]]
    assert {"docs/CALIBRATION.md", "docs/RELEASE-TEST.md", "docs/ONBOARDING.md"} <= set(differs)
    for rel in differs:
        assert after.get(rel) == before.get(rel), rel  # not overwritten, not added in place
        assert after[rel + ".release-new"][0] == release[rel][0], rel
    for rel, got in before.items():
        if rel != "STARTER.md" and not rel.startswith(("releases/", "knowledge/findings")):
            assert after.get(rel) == got, rel  # nothing removed (OLD-NOTE-2.md included)
    assert after["STARTER.md"] == release["STARTER.md"]
    # the next release is taken three ways again: the copy now holds the list it is on
    assert f"releases/{factory.b.commit}.sha256" in after


def test_a_copy_without_a_release_record_is_refused(factory):
    def drop(m):
        (m.copy / "STARTER.md").unlink()
        git(m.copy, "commit", "-q", "-am", "no record")
    refused(factory, "no-record", drop, "is not a copy of the starter")


def test_a_release_older_than_the_copys_is_refused(factory):
    made = make_copy("template", factory, "older")
    shutil.rmtree(made.copy)
    shutil.rmtree(made.release)
    shutil.copytree(factory.b.tree, made.copy)  # this copy is on release B ...
    shutil.copytree(factory.a.tree, made.release)  # ... and is offered release A
    git(made.copy, "init", "-q", "-b", "main")
    git(made.copy, "add", "-A")
    git(made.copy, "commit", "-q", "-m", "on B")
    done = run(made.release, made.copy, "--apply")
    assert done.returncode == 3 and "is older than the one your copy is on" in done.stderr, say(done)


def test_a_leftover_release_new_file_in_the_way_is_refused(factory):
    def leave(m):
        write(m.copy, "docs/OBSERVABILITY.md.release-new", "an earlier conflict\n")
        git(m.copy, "add", "-A")
        git(m.copy, "commit", "-q", "-m", "left over")
    refused(factory, "leftover", leave, "already exists")


def test_a_folder_where_the_release_ships_a_file_is_refused(factory):
    def folder(m):
        (m.copy / "docs/CALIBRATION.md").unlink()
        write(m.copy, "docs/CALIBRATION.md/inner.txt", "x")
        git(m.copy, "add", "-A")
        git(m.copy, "commit", "-q", "-m", "a folder")
    refused(factory, "folder", folder, "is a folder or a link")


def test_the_dry_run_refuses_too(factory):
    made = make_copy("template", factory, "dry-refuses")
    append(made.copy, "docs/CONTRACT.md", "unsaved\n")
    done = run(made.release, made.copy)
    assert done.returncode == 3 and "not committed" in done.stderr


# -- the documented commands, as written ----------------------------------------------

def test_the_documented_command_does_not_run_the_script_when_the_download_fails(factory, tmp_path):
    from test_starter_guide import release_commands

    block = release_commands((factory.b.tree / "README.md").read_text())
    assert block, "the README has no release block"
    work = tmp_path / "work"
    work.mkdir()
    script = block.replace("<starter-url>", str(tmp_path / "no-such-repository")).replace(
        "python3 ", "echo THE-SCRIPT-RAN python3 ")
    done = subprocess.run(["bash", "-c", script], cwd=work, capture_output=True, text=True,
                          env=HERMETIC)
    assert done.returncode != 0 and "THE-SCRIPT-RAN" not in done.stdout, say(done)


def test_the_documented_commands_take_a_release_from_a_clone_of_the_starter(factory):
    from test_starter_guide import release_commands

    made = make_copy("mirror", factory, "documented")
    block = release_commands((factory.b.tree / "README.md").read_text())
    script = block.replace("<starter-url>", str(made.base / "starter-repo"))
    done = subprocess.run(["bash", "-c", script], cwd=made.base, capture_output=True, text=True,
                          env=HERMETIC)
    assert done.returncode == 0, say(done)
    assert "from " in done.stdout and "Nothing was written" in done.stdout
    assert hashlib.sha256((made.copy / "docs/CONTRACT.md").read_bytes()).hexdigest()
