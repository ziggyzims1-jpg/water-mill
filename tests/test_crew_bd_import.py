"""Millstone's and sluice's cloud `bd.` bullet: import the default branch's bead file.

The fault: both bullets imported the checkout's own bead file, and only when the agent was the
first to touch bd. A container's checkout and database are behind main, so a bead filed since
the clone could not be read.

Seams:
  1. Pure functions of the crew file text (canon and rendered), with a planted offender each.
  2. The command the bullet writes, taken from the file and run with plain `bash -c` and real
     `bd`, in the practice project of `test_bead_close` whose container is behind main.
"""

from __future__ import annotations

import re
import subprocess

import pytest
from test_bead_close import BEADS, ROOT, World, git, needs_bd, run

ROLES = ("millstone", "sluice")
FILES = [base / ".claude" / "agents" / f"{role}.md"
         for base in (ROOT / "canon" / "common", ROOT) for role in ROLES]
IDS = [f"{where}-{role}" for where in ("canon", "rendered") for role in ROLES]


def bullet(text: str) -> str:
    found = [ln for ln in text.splitlines() if ln.startswith("- **bd.**")]
    assert len(found) == 1, "expected one `bd.` bullet"
    return found[0]


def command(text: str) -> str:
    found = [span for span in re.findall(r"`([^`]*)`", bullet(text)) if "bd import" in span]
    assert len(found) == 1, f"expected one import command, got {found}"
    return found[0]


def wording_problems(name: str, text: str) -> list[str]:
    b = bullet(text)
    out = []
    if "first agent to touch bd" in text:
        out.append(f"{name}: still imports only when first to touch bd")
    if "bd import -i .beads/issues.jsonl" in b:
        out.append(f"{name}: still imports the checkout's file")
    if ('cd "$REPO" && F=$(mktemp) && git fetch origin HEAD '
            '&& git show FETCH_HEAD:.beads/issues.jsonl > "$F" '
            '&& BD_DOLT_AUTO_PUSH=false bd import -i "$F"') not in b:
        out.append(f"{name}: does not import the default branch's file")
    if "every time and whoever touched bd before you" not in b:
        out.append(f"{name}: does not say every time")
    return out


@pytest.mark.parametrize("path", FILES, ids=IDS)
def test_the_crew_file_says_it(path):
    assert wording_problems(path.name, path.read_text()) == []


def test_millstone_and_sluice_say_the_same_thing():
    assert len({bullet(path.read_text()) for path in FILES}) == 1


def test_the_wording_check_can_fail():
    good = FILES[0].read_text()
    first = good.replace(bullet(good), bullet(good) + " If you are the first agent to touch bd.")
    assert wording_problems("t", first) == ["t: still imports only when first to touch bd"]
    checkout = good.replace(bullet(good), bullet(good) + " `bd import -i .beads/issues.jsonl`")
    assert wording_problems("t", checkout) == ["t: still imports the checkout's file"]
    loose = good.replace('cd "$REPO" && F=$(mktemp) &&', 'cd "$REPO" && F=$(mktemp);')
    assert wording_problems("t", loose) == ["t: does not import the default branch's file"]
    local = good.replace("git show FETCH_HEAD:", "git show HEAD:")
    assert wording_problems("t", local) == ["t: does not import the default branch's file"]
    once = good.replace("every time and whoever touched bd before you", "once")
    assert wording_problems("t", once) == ["t: does not say every time"]


# ---- the command, run as written ------------------------------------------------------------


def follow(world: World, text: str, cwd=None, **extra) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", text], cwd=cwd or world.tmp,
                          env=world.env("example-4", **extra), capture_output=True, text=True)


def readable(world: World, bead: str) -> bool:
    return run(["bd", "show", bead], world.container, world.home).returncode == 0


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)


@needs_bd
@pytest.mark.parametrize("default", ["main", "trunk"])
def test_a_bead_only_the_default_branch_has_can_be_read(world, default):
    if default != "main":
        git(world.forge, world.home, "branch", "-m", "main", default)
    assert "example-4" not in (world.container / BEADS).read_text()
    assert not readable(world, "example-4")
    # from the checkout on `main`, from outside it on `trunk`: the command finds its own way
    done = follow(world, command(FILES[0].read_text()),
                  cwd=world.container if default == "main" else None)
    assert done.returncode == 0, done.stderr
    assert readable(world, "example-4")
    assert git(world.container, world.home, "status", "--porcelain") == ""  # the checkout is as it was


def fetch_fails(world: World) -> None:
    git(world.container, world.home, "remote", "set-url", "origin", str(world.tmp / "gone.git"))


def no_bead_file(world: World) -> None:
    other = world.tmp / "other"
    git(other, world.home, "rm", "-q", BEADS)
    git(other, world.home, "commit", "-q", "-m", "no bead file")
    git(other, world.home, "push", "-q", "origin", "main")


@needs_bd
@pytest.mark.parametrize("fault", [fetch_fails, no_bead_file])
def test_the_command_fails_and_imports_nothing(world, fault):
    written = command(FILES[0].read_text())
    fault(world)
    done = follow(world, written)
    assert done.returncode != 0
    assert "bd import" not in done.stderr and "Empty file" not in done.stdout + done.stderr
    assert not readable(world, "example-4")
    # the guard is the `&&`: joined with `;`, bd is handed an empty file and the command
    # reports success over a database that is still behind
    unguarded = written.replace("&&", ";")
    assert unguarded != written
    assert follow(world, unguarded).returncode == 0
    assert not readable(world, "example-4")


@needs_bd
def test_a_wrong_repo_imports_nothing_into_the_repository_the_caller_stands_in(world):
    written = command(FILES[0].read_text())
    wrong = str(world.tmp / "no-such-checkout")
    done = follow(world, written, cwd=world.container, REPO=wrong)
    assert done.returncode != 0
    assert not readable(world, "example-4")
    # only the first guard gone: the command carries on where the caller stands and reports success
    unguarded = written.replace('cd "$REPO" &&', 'cd "$REPO";')
    assert unguarded != written
    assert follow(world, unguarded, cwd=world.container, REPO=wrong).returncode == 0
    assert readable(world, "example-4")
