"""Tailrace's bead close, run as the crew file writes it, in a container that is behind main.

The fault: in a cloud container the bead database is built from the bead file of the commit the
session was cloned at, and main has gained lines since (beads-sync, `scripts/beads_merge.py`).
`bd export` then differs from main on dozens of lines, and a text comparison also differs on
lines that are equal as JSON (key order, escaping, a derived `dependent_count`). Tailrace could
not tell its own close from the noise, so it stopped or improvised. The crew file now says to
import main's file before the close and to put the export through `scripts/beads_merge.py`
onto main's file, so that the commit is main's file with only the closed bead's line replaced.

Seams (and why there):
  1. The two ```sh blocks of the crew file's "Closing the bead" section, taken from the file as
     written and run with plain `bash -c` (so a block stops only because its own text says so),
     with the real `bd` and real git, against a practice project (`scripts/make-example.sh`),
     a bare repository standing in for the forge, and a container whose database is behind it.
     This is what an agent is told; nothing here runs an agent.
  2. Pure functions of the crew file text, with a planted offender each, for the wording that
     must not come back (the checkout's file imported, a text comparison of the export).
Not tested: that an agent follows the file, `gh`, the wait for checks, the merge.

Every guard in block B has its own planted case, and the same case run on the block with that
one line deleted goes through: a guard that the case does not need is not a guard.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CANON = ROOT / "canon" / "common" / ".claude" / "agents" / "tailrace.md"
RENDERED = ROOT / ".claude" / "agents" / "tailrace.md"
SCRIPT = ROOT / "scripts" / "make-example.sh"
MERGE = ROOT / "scripts" / "beads_merge.py"
BEADS = ".beads/issues.jsonl"

needs_bd = pytest.mark.skipif(shutil.which("bd") is None, reason="needs real bd")


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def closing_blocks(text: str | None = None) -> tuple[str, str]:
    text = CANON.read_text() if text is None else text
    m = re.search(r"^## Closing the bead[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert m, "no `## Closing the bead` section"
    a, b = re.findall(r"```sh\n(.*?)```", m.group(1), re.S)
    return a, b


# ---- the wording, with planted offenders --------------------------------------------------


def wording_problems(name: str, text: str) -> list[str]:
    t = flat(text)
    out = []
    if "first agent to touch bd" in t:
        out.append(f"{name}: still imports the checkout's file only when first to touch bd")
    if "<(sort" in t:
        out.append(f"{name}: still compares the export to main as sorted text")
    if "bd export -o .beads/issues.jsonl" in t or 'bd export -o "$WT/.beads/issues.jsonl"' in t:
        out.append(f"{name}: still commits the export itself")
    a, b = closing_blocks(text)
    if 'git show "origin/$DEFAULT:.beads/issues.jsonl"' not in a or "bd import" not in a:
        out.append(f"{name}: block A does not import main's bead file")
    if "bd import" in a and a.index("bd import") > a.index("bd close"):
        out.append(f"{name}: block A closes before it imports")
    if "scripts/beads_merge.py" not in b:
        out.append(f"{name}: block B does not use scripts/beads_merge.py")
    for label, block in (("A", a), ("B", b)):
        if not block.startswith("set -euf\n"):
            out.append(f"{name}: block {label} does not stop at the first failing line")
        if "|" in re.sub(r"\|\|", "", block):
            out.append(f"{name}: block {label} pipes, so `set -e` would not see its left side")
    if "Block A" not in t or "Block B" not in t:
        out.append(f"{name}: the cloud steps do not point at the blocks")
    return out


@pytest.mark.parametrize("path", [CANON, RENDERED], ids=["canon", "rendered"])
def test_the_crew_file_says_it(path):
    assert wording_problems(path.name, path.read_text()) == []


def test_the_wording_check_can_fail():
    text = CANON.read_text()
    bad = text.replace("The container's db is behind main", "If you are the first agent to touch bd")
    assert wording_problems("t", bad) == ["t: still imports the checkout's file only when first to touch bd"]
    assert wording_problems("t", text + "\n<(sort x)\n")
    a, b = closing_blocks(text)
    assert wording_problems("t", text.replace(a, a.replace("bd import -i", "bd restore -i"), 1))
    assert wording_problems("t", text.replace(b, b.replace("scripts/beads_merge.py", "x.py"), 1))
    late = a.replace('bd import -i "$T/main.jsonl"\n', "") + 'bd import -i "$T/main.jsonl"\n'
    assert wording_problems("t", text.replace(a, late, 1)) == ["t: block A closes before it imports"]
    assert wording_problems("t", text.replace(a, a.replace("set -euf", "set -eu"), 1))
    assert wording_problems("t", text.replace(b, b + "cat x | cut -f1\n", 1))


def test_the_rendered_copy_is_canon_after_the_managed_header():
    canon, rendered = CANON.read_text(), RENDERED.read_text()
    assert rendered.replace(next(ln for ln in rendered.splitlines(True) if "managed by water-mill" in ln),
                            "", 1) == canon


# ---- the commands, run as written -----------------------------------------------------------


def env(home: Path, **extra) -> dict[str, str]:
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    e.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), GIT_CONFIG_NOSYSTEM="1",
             BD_DOLT_AUTO_PUSH="false", BD_DISABLE_METRICS="1")
    e.update(extra)
    return e


def run(cmd: list[str], cwd: Path, home: Path, **extra) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, env=env(home, **extra), capture_output=True, text=True)


def git(cwd: Path, home: Path, *args: str) -> str:
    done = run(["git", "-c", "user.name=T", "-c", "user.email=t@example.invalid", *args], cwd, home)
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


def bd(cwd: Path, home: Path, *args: str) -> str:
    done = run(["bd", *args], cwd, home)
    assert done.returncode == 0, done.stderr
    return done.stdout


def ids(text: str) -> dict[str, str]:
    return {json.loads(ln)["id"]: ln for ln in text.splitlines() if ln.strip()}


def as_json(text: str) -> dict[str, dict]:
    return {i: json.loads(ln) for i, ln in ids(text).items()}


def merge(base: Path, incoming: Path, out: Path | None = None) -> None:
    """What the beads-sync workflow does to main's file."""
    cmd = ["python3", str(MERGE), str(base), str(incoming)] + (["-o", str(out)] if out else [])
    done = subprocess.run(cmd, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def carry_the_script(repo: Path, home: Path) -> None:
    """A synced project carries scripts/beads_merge.py (canon/project); the practice project is not synced."""
    (repo / "scripts").mkdir(exist_ok=True)
    shutil.copy(MERGE, repo / "scripts" / "beads_merge.py")
    git(repo, home, "add", "scripts/beads_merge.py")
    git(repo, home, "commit", "-q", "-m", "sync: beads_merge.py")


class World:
    """A practice project (real bd) whose container is behind main.

    `container` is the checkout the agent works in: its database and its bead file are those of
    the first commit. `main` (the bare repository) has one more commit, written the way
    beads-sync writes it: a parent and its child another session created, put on main's file by
    `scripts/beads_merge.py`, a line of main's re-serialised (equal as JSON, different as
    text) and a stale derived count on the parent."""

    def __init__(self, tmp: Path):
        self.tmp = tmp
        self.home = tmp / "home"
        self.home.mkdir()
        self.container = tmp / "container"
        done = run(["bash", str(SCRIPT), str(self.container)], tmp, self.home)
        assert done.returncode == 0, done.stderr
        carry_the_script(self.container, self.home)
        self.forge = tmp / "forge.git"
        git(tmp, self.home, "init", "-q", "--bare", "-b", "main", str(self.forge))
        git(self.container, self.home, "remote", "add", "origin", str(self.forge))
        git(self.container, self.home, "push", "-q", "-u", "origin", "main")
        self.stage = tmp / "stage"
        self.stage.mkdir()
        self.old_file = (self.container / BEADS).read_text()
        self._main_moves()

    def _main_moves(self) -> None:
        other = self.tmp / "other"  # another session: its own database, its own beads
        shutil.copytree(self.container, other, symlinks=True)
        bd(other, self.home, "create", "Parent", "-p", "2", "--id", "example-4")
        bd(other, self.home, "create", "Child", "-p", "2", "--parent", "example-4")
        bd(other, self.home, "export", "-o", str(self.tmp / "incoming.jsonl"))
        main_file = other / BEADS
        merge(main_file, self.tmp / "incoming.jsonl")
        rows = ids(main_file.read_text())
        noisy = json.dumps(json.loads(rows["example-2"]), sort_keys=True)  # ascii, other key order
        assert noisy != rows["example-2"] and json.loads(noisy) == json.loads(rows["example-2"])
        rows["example-2"] = noisy
        # bd stamps updated_at to the second, so a bead created in the same second as the test
        # closes it ties with main's line and the merge keeps main's: date the other session's
        # two beads earlier, as they would be in life
        for rid in ("example-4", "example-4.1"):
            row = json.loads(rows[rid])
            row["created_at"] = row["updated_at"] = "2026-01-02T00:00:00Z"
            rows[rid] = json.dumps(row, separators=(",", ":"))
        stale = json.loads(rows["example-4"])
        stale["dependent_count"] = 7  # a derived count main's file holds and a fresh export does not
        rows["example-4"] = json.dumps(stale, separators=(",", ":"))
        self.main_text = "".join(r + "\n" for r in rows.values())
        main_file.write_text(self.main_text)
        git(other, self.home, "add", BEADS)
        git(other, self.home, "commit", "-q", "-m", "beads-sync")
        git(other, self.home, "push", "-q", "origin", "main")
        self.noisy_line = noisy

    def env(self, bead: str, **extra) -> dict[str, str]:
        base = dict(REPO=str(self.container), BEAD=bead, PR="42", DEFAULT="main",
                    T=str(self.stage), DEST=str(self.container))
        return env(self.home, **{**base, **extra})

    def block(self, text: str, bead: str, **extra) -> subprocess.CompletedProcess:
        return subprocess.run(["bash", "-c", text], cwd=self.container, env=self.env(bead, **extra),
                              capture_output=True, text=True)

    def worktree(self) -> Path:
        """`$WT`: tailrace's detached worktree off main (cloud step 2)."""
        wt = self.tmp / "wt"
        git(self.container, self.home, "worktree", "add", "-q", "--detach", str(wt), "origin/main")
        return wt


@pytest.fixture
def world(tmp_path):
    if shutil.which("bd") is None:
        pytest.skip("needs real bd")
    return World(tmp_path)


@needs_bd
def test_the_fault_is_real_before_the_blocks_are_followed(world):
    # the crew file as it was: close in the stale database, export, compare as sorted text
    bd(world.container, world.home, "close", "example-1")
    bd(world.container, world.home, "export", "-o", str(world.stage / "old.jsonl"))
    export = (world.stage / "old.jsonl").read_text()
    differing = [i for i in set(as_json(export)) | set(as_json(world.main_text))
                 if as_json(export).get(i) != as_json(world.main_text).get(i)]
    assert "example-4" in differing and "example-4.1" in differing  # the beads main gained are gone
    old_lines = set(world.main_text.splitlines()) ^ set(export.splitlines())
    assert len(old_lines) > 2


@needs_bd
def test_a_stale_database_and_a_merged_file_commit_exactly_the_closed_beads_line(world):
    a, b = closing_blocks()
    done = world.block(a, "example-1")
    assert done.returncode == 0, done.stderr
    wt = world.worktree()
    done = world.block(b, "example-1", DEST=str(wt))
    assert done.returncode == 0, done.stdout + done.stderr
    after = ids((wt / BEADS).read_text())
    before = ids(world.main_text)
    assert list(after) == list(before)  # main's order, no bead dropped, none added
    assert [i for i in after if after[i] != before[i]] == ["example-1"]
    # the closed bead's line is bd's own bytes, and it is closed
    assert after["example-1"] in (world.stage / "db.jsonl").read_text().splitlines()
    assert json.loads(after["example-1"])["status"] == "closed"
    # the noise stays as main has it: the re-serialised line and the stale derived count
    assert after["example-2"] == world.noisy_line
    assert json.loads(after["example-4"])["dependent_count"] == 7
    stat = git(wt, world.home, "diff", "--numstat", "--", BEADS)
    assert stat.split("\t")[:2] == ["1", "1"]


@needs_bd
def test_a_child_closed_leaves_the_parents_line_as_main_has_it(world):
    a, b = closing_blocks()
    assert world.block(a, "example-4.1").returncode == 0
    wt = world.worktree()
    done = world.block(b, "example-4.1", DEST=str(wt))
    assert done.returncode == 0, done.stdout + done.stderr
    after, before = ids((wt / BEADS).read_text()), ids(world.main_text)
    assert [i for i in after if after[i] != before[i]] == ["example-4.1"]
    assert after["example-4"] == before["example-4"]
    # and a fresh export does disagree with main about the parent: the count is noise, not a close
    export = as_json((world.stage / "db.jsonl").read_text())
    assert export["example-4"]["dependent_count"] != 7


@needs_bd
def test_the_import_is_of_mains_file_not_the_checkouts(world):
    a, _ = closing_blocks()
    assert world.block(a, "example-1").returncode == 0
    rows = as_json((world.stage / "db.jsonl").read_text())
    assert {"example-4", "example-4.1"} <= set(rows)  # the container's own file lacks both
    assert "example-4" not in (world.container / BEADS).read_text()


@needs_bd
def test_a_database_holding_something_main_does_not_stops_the_close(world):
    a, b = closing_blocks()
    assert world.block(a, "example-1").returncode == 0
    # a bead the container's database changed that main has not seen, newer than main's line
    path = world.stage / "db.jsonl"
    rows = ids(path.read_text())
    other = json.loads(rows["example-3"])
    other["title"] = "changed in the container"
    other["updated_at"] = "2099-01-01T00:00:00Z"
    rows["example-3"] = json.dumps(other, separators=(",", ":"))
    path.write_text("".join(r + "\n" for r in rows.values()))
    wt = world.worktree()
    before = (wt / BEADS).read_text()
    done = world.block(b, "example-1", DEST=str(wt))
    assert done.returncode != 0
    assert "changed ids: example-1 example-3" in done.stderr
    assert (wt / BEADS).read_text() == before


@needs_bd
def test_guard_the_changed_bead_must_be_the_closed_one(world):
    a, b = closing_blocks()
    assert world.block(a, "example-3").returncode == 0  # the database closed example-3 ...
    wt = world.worktree()
    done = world.block(b, "example-1", DEST=str(wt))  # ... and tailrace was told example-1
    assert done.returncode != 0 and "changed ids: example-3" in done.stderr
    # one line differs either way, so the line count cannot be what catches this
    unguarded = "".join(ln for ln in b.splitlines(True) if not ln.startswith('test "$M"'))
    assert unguarded != b
    assert world.block(unguarded, "example-1", DEST=str(wt)).returncode == 0


@needs_bd
def test_guard_main_is_one_line_per_bead(world, tmp_path):
    a, b = closing_blocks()
    assert world.block(a, "example-1").returncode == 0
    wt = world.worktree()
    path = wt / BEADS
    lines = path.read_text().splitlines()
    path.write_text("\n".join(lines[:1] + [""] + lines[1:]) + "\n")  # a blank line in main's file
    git(wt, world.home, "-c", "core.safecrlf=false", "add", BEADS)  # numstat needs it tracked
    git(wt, world.home, "commit", "-q", "-m", "blank line")
    done = world.block(b, "example-1", DEST=str(wt))
    assert done.returncode != 0
    assert (wt / BEADS).read_text().splitlines()[1] == ""  # the file is as it was
    unguarded = "".join(ln for ln in b.splitlines(True) if "$T/stat" not in ln)
    assert unguarded != b
    assert world.block(unguarded, "example-1", DEST=str(wt)).returncode == 0


@needs_bd
def test_guard_a_failing_line_stops_the_block(world):
    a, _ = closing_blocks()
    done = world.block(a, "example-1", DEFAULT="nowhere")  # no such branch on origin
    assert done.returncode != 0
    assert not (world.stage / "db.jsonl").exists()
    assert json.loads(ids(bd(world.container, world.home, "export"))["example-1"])["status"] == "open"
    unguarded = a.replace("set -euf\n", "set -uf\n")
    assert unguarded != a
    assert world.block(unguarded, "example-1", DEFAULT="nowhere").returncode == 0  # it goes on and closes


@needs_bd
def test_a_malformed_export_is_refused_with_the_scripts_own_words(world):
    a, b = closing_blocks()
    assert world.block(a, "example-1").returncode == 0
    (world.stage / "db.jsonl").write_text("not json\n")
    wt = world.worktree()
    done = world.block(b, "example-1", DEST=str(wt))
    assert done.returncode != 0 and "refused" in done.stderr


# ---- the laptop: the same two blocks, in a project where bd export is the only writer -------


def laptop(world: World) -> Path:
    """A practice project with an origin and no container: the checkout is current."""
    tmp = world.tmp / "laptop"
    tmp.mkdir()
    repo = tmp / "example"
    done = run(["bash", str(SCRIPT), str(repo)], tmp, world.home)
    assert done.returncode == 0, done.stderr
    carry_the_script(repo, world.home)
    forge = tmp / "forge.git"
    git(tmp, world.home, "init", "-q", "--bare", "-b", "main", str(forge))
    git(repo, world.home, "remote", "add", "origin", str(forge))
    git(repo, world.home, "push", "-q", "-u", "origin", "main")
    return repo


def laptop_close(world: World, repo: Path, bead: str, scratch: Path) -> None:
    a, b = closing_blocks()
    e = env(world.home, REPO=str(repo), DEST=str(repo), BEAD=bead, PR="1", DEFAULT="main", T=str(scratch))
    scratch.mkdir(exist_ok=True)
    one = subprocess.run(["bash", "-c", a], cwd=repo, env=e, capture_output=True, text=True)
    assert one.returncode == 0, one.stderr
    git(repo, world.home, "pull", "-q", "--ff-only")
    two = subprocess.run(["bash", "-c", b], cwd=repo, env=e, capture_output=True, text=True)
    assert two.returncode == 0, two.stdout + two.stderr
    git(repo, world.home, "commit", "-q", "-am", f"chore(beads): close {bead}")
    git(repo, world.home, "push", "-q", "origin", "main")


def changed_lines(repo: Path, home: Path) -> list[str]:
    out = git(repo, home, "diff", "--numstat", "HEAD~1", "HEAD", "--", BEADS)
    return out.split("\t")[:2]


@needs_bd
def test_a_practice_project_closed_twice_in_a_row_commits_one_line_each_time(world):
    repo = laptop(world)
    laptop_close(world, repo, "example-1", world.tmp / "s1")
    assert changed_lines(repo, world.home) == ["1", "1"]
    laptop_close(world, repo, "example-2", world.tmp / "s2")
    assert changed_lines(repo, world.home) == ["1", "1"]
    rows = as_json((repo / BEADS).read_text())
    assert [rows[i]["status"] for i in ("example-1", "example-2", "example-3")] == [
        "closed", "closed", "open"]


def legacy_laptop_close(world: World, repo: Path, bead: str) -> int:
    """The laptop step before: pull, import, export over the file, sorted text diff."""
    git(repo, world.home, "pull", "-q", "--ff-only")
    bd(repo, world.home, "import", BEADS)
    bd(repo, world.home, "close", bead)
    bd(repo, world.home, "export", "-o", BEADS)
    old = git(repo, world.home, "show", f"HEAD:{BEADS}").splitlines()
    new = (repo / BEADS).read_text().splitlines()
    return len(set(old) ^ set(new))


@needs_bd
def test_the_old_laptop_step_was_fine_until_the_file_went_through_the_merge_script(world):
    repo = laptop(world)
    assert legacy_laptop_close(world, repo, "example-1") == 2  # the inference held: one old, one new
    git(repo, world.home, "commit", "-q", "-am", "close 1")
    git(repo, world.home, "push", "-q", "origin", "main")
    # beads-sync lands a line from another session, written by another serialiser
    other = world.tmp / "laptop-other"
    git(world.tmp, world.home, "clone", "-q", str(world.tmp / "laptop" / "forge.git"), str(other))
    rows = ids((other / BEADS).read_text())
    rows["example-3"] = json.dumps(json.loads(rows["example-3"]), sort_keys=True)
    (other / "in.jsonl").write_text("".join(r + "\n" for r in rows.values()))
    merge(other / BEADS, other / "in.jsonl")  # a tie keeps the base line: nothing changes
    assert (other / BEADS).read_text() == (repo / BEADS).read_text()
    # so make the line newer, as a real second writer's would be
    third = json.loads(rows["example-3"])
    third["updated_at"] = "2026-12-09T00:00:00Z"
    (other / "in.jsonl").write_text(json.dumps(third, sort_keys=True) + "\n")
    merge(other / BEADS, other / "in.jsonl")
    git(other, world.home, "commit", "-q", "-am", "beads-sync")
    git(other, world.home, "push", "-q", "origin", "main")
    # the old step now sees a line it did not write differ as text: two extra lines, a false stop
    assert legacy_laptop_close(world, repo, "example-2") > 2
    git(repo, world.home, "checkout", "-q", "--", BEADS)
    # the blocks do not
    laptop_close(world, repo, "example-2", world.tmp / "s3")
    assert changed_lines(repo, world.home) == ["1", "1"]
    assert (repo / BEADS).read_text().count(json.dumps(third, sort_keys=True)) == 1
