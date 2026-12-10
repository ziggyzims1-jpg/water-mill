"""The release maker's steps in docs/RELEASING.md, run exactly as written.

docs/RELEASING.md is not shipped, and these tests build starters from a scratch repository
shaped like this one, so they live in tests/instance/.

THE FIXTURE. `factory` copies this checkout's tracked files into a scratch git repository and
makes three commits: PREV, a release made before lists existed (its build code is patched to
write no list, as the release built from cb5319c wrote none); the record of PREV (its list,
written by `starter release-list`, and its line in `starter/released-commits.txt`); and NEW,
which changes one shipped doc. Each test runs a block of the page with plain `bash -c` in a
fresh clone, with a `make` stand-in that logs each call and passes (or fails one target, to
show the block stops), so the builds, the worktree, the copy and `take_release.py` are real
and only the two full gates are stood in for. Those two gates are the release maker's step;
nothing here claims to run them.

SEAMS. Exit code, output, the make calls made, and the files on disk afterwards.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
from runner_path import hide

from watermill import starter

REPO_ROOT = Path(__file__).resolve().parents[2]
DOC = REPO_ROOT / "docs" / "RELEASING.md"
CHANGED = "docs/CALIBRATION.md"
NO_LIST = "    listing.write_text(release_list(root, chosen))\n    listing.chmod(0o644)\n"
FENCE = re.compile(r"^```bash\n(.*?)^```", re.M | re.S)


def blocks() -> list[str]:
    return FENCE.findall(DOC.read_text())


def env_for(tmp: Path, fail: str = "") -> dict[str, str]:
    shims = tmp / "shims"
    shims.mkdir(exist_ok=True)
    make = shims / "make"
    make.write_text('#!/bin/sh\necho "$(pwd) $*" >> "$MAKE_LOG"\n'
                    f'[ "$1" != "{fail}" ]\n' if fail else
                    '#!/bin/sh\necho "$(pwd) $*" >> "$MAKE_LOG"\n')
    make.chmod(0o755)
    home = tmp / "home"
    home.mkdir(exist_ok=True)
    keep = {k: v for k, v in os.environ.items()
            if not k.startswith("GIT_") and k not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS",
                                                       "WATERMILL_MAKE", "WATERMILL_ROOT")}
    path = hide(os.environ["PATH"], ("gmake",), tmp / "no-gmake")  # the block prefers gmake
    return {**keep, "PATH": f"{shims}{os.pathsep}{path}", "HOME": str(home),
            "MAKE_LOG": str(tmp / "make.log"), "TMPDIR": str(tmp), "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
            "PYTHONDONTWRITEBYTECODE": "1"}


def git(cwd: Path, *args: str, date: str = "2026-12-01T00:00:00+00:00") -> str:
    env = {**env_for_git(), "GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date}
    done = subprocess.run(["git", "-C", str(cwd), *args], env=env, capture_output=True, text=True)
    assert done.returncode == 0, f"git {args}: {done.stderr}"
    return done.stdout


def env_for_git() -> dict[str, str]:
    return {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")},
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


@pytest.fixture(scope="module")
def factory(tmp_path_factory) -> SimpleNamespace:
    src = tmp_path_factory.mktemp("releasing") / "factory"
    files = subprocess.run(["git", "-C", str(REPO_ROOT), "ls-files", "-z"], capture_output=True,
                           text=True, check=True).stdout.split("\0")
    for rel in filter(None, files):
        original = REPO_ROOT / rel
        if original.is_file() and not original.is_symlink():
            (src / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(original, src / rel)
    code = src / "watermill/starter.py"
    assert code.read_text().count(NO_LIST) == 1
    code.write_text(code.read_text().replace(NO_LIST, "    pass  # a release before lists\n"))
    git(src, "init", "-q", "-b", "main")
    git(src, "add", "-A")
    git(src, "commit", "-q", "-m", "PREV", date="2026-12-05T00:00:00+00:00")
    prev = git(src, "rev-parse", "HEAD").strip()
    (src / "watermill/starter.py").write_text((REPO_ROOT / "watermill/starter.py").read_text())
    starter.write_release_list(src, prev)
    with (src / starter.RELEASED).open("a") as out:
        out.write(f"{prev}  2026-12-05  a tester\n")
    git(src, "add", "-A")
    git(src, "commit", "-q", "-m", "record PREV", date="2026-12-06T00:00:00+00:00")
    with (src / CHANGED).open("a") as out:
        out.write("\nA line only NEW has.\n")
    git(src, "commit", "-q", "-am", "NEW", date="2026-12-09T00:00:00+00:00")
    return SimpleNamespace(src=src, prev=prev, new=git(src, "rev-parse", "HEAD").strip())


def clone(factory, tmp: Path) -> Path:
    here = tmp / "factory"
    git(tmp, "clone", "-q", str(factory.src), str(here))
    (here / ".venv").mkdir()  # what `make install` makes (gitignored), lent from this checkout
    for entry in (REPO_ROOT / ".venv").iterdir():
        (here / ".venv" / entry.name).symlink_to(entry)
    return here


def run(block: str, cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", block], cwd=cwd, env=env, capture_output=True, text=True)


def say(done) -> str:
    return f"exit {done.returncode}\n--- stdout\n{done.stdout[-3000:]}\n--- stderr\n{done.stderr[-3000:]}"


def made_calls(tmp: Path) -> list[str]:
    log = tmp / "make.log"
    return log.read_text().splitlines() if log.exists() else []


def work_folder(done) -> Path:
    return Path(re.search(r"^release: building \S+ .* in (\S+)$", done.stdout, re.M).group(1))


def test_the_page_has_the_two_blocks_and_each_stops_by_itself():
    found = blocks()
    assert len(found) == 2
    assert all(b.startswith("set -euo pipefail\n") for b in found)


def test_step_1_builds_checks_and_takes_the_release_into_a_copy_of_the_one_out_now(factory, tmp_path):
    here = clone(factory, tmp_path)
    done = run(blocks()[0], here, env_for(tmp_path))
    assert done.returncode == 0, say(done)
    work = work_folder(done)
    assert f"building {factory.new} (the release out now is {factory.prev})" in done.stdout
    assert f"from {factory.prev[:8]} (2026-12-05) to {factory.new[:8]} (2026-12-09)" in done.stdout
    assert f"release: {factory.new} is ready to send" in done.stdout
    assert made_calls(tmp_path) == [f"{work}/new install", f"{work}/new verify",
                                    f"{work}/copy install", f"{work}/copy verify"]
    copy = work / "copy"
    assert f"- base commit: {factory.new}\n" in (copy / "STARTER.md").read_text()
    assert (copy / CHANGED).read_bytes() == (work / "new" / CHANGED).read_bytes()
    assert not list(copy.rglob("*.release-new"))
    assert len(git(here, "worktree", "list").splitlines()) == 1
    assert git(here, "status", "--porcelain") == ""


def test_step_1_refuses_a_tree_that_is_not_clean(factory, tmp_path):
    here = clone(factory, tmp_path)
    (here / CHANGED).write_text("an edit not committed\n")
    done = run(blocks()[0], here, env_for(tmp_path))
    assert done.returncode == 1 and "the tree is not clean" in done.stderr, say(done)
    assert "building" not in done.stdout and made_calls(tmp_path) == []


def test_step_1_stops_when_the_new_releases_own_gate_fails(factory, tmp_path):
    here = clone(factory, tmp_path)
    done = run(blocks()[0], here, env_for(tmp_path, fail="verify"))
    assert done.returncode != 0, say(done)
    assert made_calls(tmp_path)[-1].endswith("/new verify")
    assert "take-release" not in done.stdout and "ready to send" not in done.stdout


def test_step_1_stops_when_an_untouched_copy_does_not_take_the_release_cleanly(factory, tmp_path):
    here = clone(factory, tmp_path)
    listing = here / starter.OVERLAY / starter.release_list_path(factory.prev)
    lines = listing.read_text().splitlines()
    lines = [("0" * 64 + "  " + CHANGED) if ln.endswith("  " + CHANGED) else ln for ln in lines]
    listing.write_text("\n".join(lines) + "\n")  # a backfilled list that is not what was sent
    git(here, "commit", "-q", "-am", "a wrong list", date="2026-12-10T00:00:00+00:00")
    done = run(blocks()[0], here, env_for(tmp_path))
    assert done.returncode == 1, say(done)
    assert "does not take" in done.stderr and "CONFLICT" in done.stdout
    assert not [c for c in made_calls(tmp_path) if "/copy " in c]
    assert "ready to send" not in done.stdout


def test_step_3_records_the_release_so_the_next_build_carries_its_list(factory, tmp_path):
    here = clone(factory, tmp_path)
    block = blocks()[1].replace("<the commit from step 1>", factory.new).replace(
        "<to whom>", "a tester")
    done = run(block, here, env_for(tmp_path))
    assert done.returncode == 0, say(done)
    assert starter.released_commits(here)[-1] == factory.new
    assert git(here, "status", "--porcelain") == ""
    assert git(here, "log", "-1", "--format=%s").strip() == (
        f"starter: record the release built from {factory.new[:8]}")
    # the list it wrote is the one the build of that commit writes
    built = tmp_path / "built"
    git(here, "worktree", "add", "-q", "--detach", str(tmp_path / "at-new"), factory.new)
    starter.build(tmp_path / "at-new", built)
    assert ((here / starter.OVERLAY / starter.release_list_path(factory.new)).read_bytes()
            == (built / starter.release_list_path(factory.new)).read_bytes())


def test_step_3_stops_when_the_commit_is_not_one(factory, tmp_path):
    here = clone(factory, tmp_path)
    block = blocks()[1].replace("<the commit from step 1>", "0" * 40).replace(
        "<to whom>", "a tester")
    done = run(block, here, env_for(tmp_path))
    assert done.returncode != 0, say(done)
    assert git(here, "status", "--porcelain") == ""  # no line appended, nothing committed
