"""scripts/init.sh (water-mill-5xv): the one first-run command, driven in a BUILT starter.

Each test builds a starter (`starter.build`) and runs the script in it as a newcomer
would: no git identity, an empty home folder. It lives here, in tests/instance/,
because it needs `starter/` and a git checkout of the source to build from; the
text-level checks (bash 3.2 constructs, --help, argument errors) ship with the starter
in tests/test_init_script_static.py.

WHAT IS REAL and WHAT IS A STAND-IN
  Real: the script; the real `make install` (it needs the network, as a newcomer's
  does); git; bd; make-example.sh; `watermill add/validate/doctor`; the example's own
  gate. The first run of the module-scoped `real` fixture also runs the starter's real
  `make verify` (about two minutes, the whole starter suite). The red-gate test runs
  the real gate too: a planted lint error stops it in the lint step, in seconds.
  Stand-in: a `make`/`gmake` shim on PATH (see `shim`) that answers `--version` with
  the version the test wants and otherwise hands over to the real make. Where a test
  says SHIM_GATE, the shim also answers `verify` IN THE FACTORY (cwd has
  bin/watermill) with a fixed result, so that the test does not repeat a two-minute
  suite it is not about. The example's own `make verify` is never answered by the shim.
  An "old make" is a shim that SAYS 3.81 and runs a modern make: it exercises the
  script's choice and its printed text, not GNU Make 3.81 itself, which is not here.

Seams:
  * the script's exit code and its output (what a person reads);
  * the folder after it: files, git state, registry, compared before and after (what
    reached the disk, never what the script says about itself);
  * the PATH, to choose a make; INIT_BD to name a bd that is not there.
"""

from __future__ import annotations

import hashlib
import os
import pty
import re
import select
import shutil
import subprocess
import time
from pathlib import Path

import pytest
from gate_make import gate_make

from watermill import starter

REPO_ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".git"}
# A shell word from the running gate must not leak into the script's own make.
DROP = ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "WATERMILL_MAKE", "FAKE_OLD_MAKE_VERSION",
        "WATERMILL_ROOT", "PYTHON", "INIT_BD")


def pin() -> str:
    """The bd version the starter pins, read the way a person would (independently)."""
    match = re.search(r"^BD_VERSION=([0-9.]+)", (REPO_ROOT / "scripts/cloud-setup.sh").read_text(), re.M)
    assert match
    return match.group(1)


def expected_make() -> str:
    return "gmake" if shutil.which("gmake") else "make"


def newcomer_env(home: Path, path_prefix: Path | None = None, **extra: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and k not in DROP}
    home.mkdir(parents=True, exist_ok=True)
    env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), GIT_CONFIG_NOSYSTEM="1",
               BD_DOLT_AUTO_PUSH="false")
    if path_prefix is not None:
        env["PATH"] = f"{path_prefix}{os.pathsep}{env['PATH']}"
    env.update(extra)
    return env


def shim(directory: Path, name: str, version: str) -> None:
    """A stand-in make: says `version`, otherwise the real make (see the module docstring)."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_text(f"""#!/bin/bash
if [ "${{1:-}}" = "--version" ]; then echo "GNU Make {version}"; echo "Built for a test"; exit 0; fi
if [ -n "${{SHIM_LOG:-}}" ]; then echo "{name} $*" >> "$SHIM_LOG"; fi
if [ "${{1:-}}" = verify ] && [ -f bin/watermill ]; then
  case "${{SHIM_GATE:-}}" in
    pass) echo "stand-in gate: the factory suite was not run"; echo "verify: passed"; exit 0 ;;
    red) echo "stand-in gate: RED"; exit 1 ;;
  esac
fi
exec "{gate_make()}" "$@"
""")
    path.chmod(0o755)


def good_shims(directory: Path, version: str = "4.4.1") -> Path:
    """`make` and `gmake` that both say `version`: the script takes gmake first."""
    shim(directory, "make", version)
    shim(directory, "gmake", version)
    return directory


def build(where: Path, name: str = "water-mill") -> Path:
    dest = where / name
    starter.build(REPO_ROOT, dest)
    return dest


def git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return done.stdout + done.stderr


def snapshot(root: Path) -> dict:
    """Every file outside the build products (hash, mode), plus the git state."""
    files = {}
    for dirpath, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            p = Path(dirpath) / name
            digest = os.readlink(p) if p.is_symlink() else hashlib.sha256(p.read_bytes()).hexdigest()
            files[p.relative_to(root).as_posix()] = (digest, p.lstat().st_mode & 0o777)
    state = {"is_repo": (root / ".git").exists(), "venv": (root / ".venv").exists()}
    if state["is_repo"]:
        state.update(status=git(root, "status", "--short"), index=git(root, "ls-files", "-s"),
                     log=git(root, "log", "--oneline"))
    return {"files": files, "state": state}


def changed(after: dict, before: dict) -> list[str]:
    """The paths whose content or mode differs, or that exist on one side only."""
    return sorted(p for p in set(after) | set(before) if after.get(p) != before.get(p))


def run_init(root: Path, *args: str, env: dict[str, str], timeout: int = 600):
    return subprocess.run(["bash", str(root / "scripts/init.sh"), *args], cwd=root, env=env,
                          capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)


def out(done) -> str:
    return done.stdout + done.stderr


# -- the real first run, then a second run --------------------------------------


@pytest.fixture(scope="module")
def real(tmp_path_factory):
    """A plain download (no .git), a real first run with the practice project, then
    a second run. The first run is entirely real, gate included. The second runs the
    stand-in gate (it is the script's other steps whose idempotence is under test; a
    real second gate was run by hand and changed nothing, see the handoff)."""
    base = tmp_path_factory.mktemp("real")
    root = build(base)
    env = newcomer_env(base / "home")
    first = run_init(root, "--example", env=env)
    after_first = snapshot(root)
    example_after_first = snapshot(base / "example") if (base / "example").exists() else None
    shim_dir, log = good_shims(base / "shims"), base / "shim.log"
    second = run_init(root, "--example", env=newcomer_env(base / "home", shim_dir, SHIM_GATE="pass",
                                                          SHIM_LOG=str(log)))
    return {"base": base, "root": root, "first": first, "second": second,
            "after_first": after_first, "after_second": snapshot(root),
            "example_first": example_after_first,
            "example_second": snapshot(base / "example"), "log": log}


def test_a_clean_first_run_of_a_plain_download_exits_0_and_makes_the_repository(real):
    first = real["first"]
    assert first.returncode == 0, out(first)
    text = first.stdout
    assert "this was a plain download, not a repository, so it is one now" in text
    root = real["root"]
    assert (root / ".git").is_dir()
    assert git(root, "symbolic-ref", "--short", "HEAD").strip() == "main"
    # No identity was set (an empty home): nothing is committed and nothing is invented.
    assert "does not have any commits" in git(root, "log")
    assert git(root, "ls-files").strip() != ""
    assert "not committed, because git has no name and email" in text
    assert "gate: green" in text and "verify: passed" in text
    assert (root / ".venv/bin/python").is_file()
    assert "done." in text


def test_the_first_run_made_registered_and_checked_the_practice_project(real):
    base, root, text = real["base"], real["root"], real["first"].stdout
    assert (base / "example/watermill.yaml").is_file()
    assert (base / "example/.git").is_dir()
    assert "name: example" in (root / "projects.yaml").read_text() or "- name: example" in (
        root / "projects.yaml").read_text()
    assert "path: ../example" in (root / "projects.yaml").read_text()
    # the one red line, explained, and the rest of validate shown
    assert "example: ok" in text
    assert re.search(r"example: synced files DIFFER from canon: .* \.\.\.\n", text)
    assert "the DIFFER line is expected and is the only red one" in text
    assert "doctor passed" in text
    assert "baseline gate" in text


def test_what_next_is_three_lines_and_names_the_make_that_was_used(real):
    text = real["first"].stdout
    nexts = [line for line in text.splitlines() if line.startswith("init: next:")]
    assert len(nexts) == 3, nexts
    assert "docs/START-HERE.md" in nexts[0]
    make = expected_make()
    assert f"run {make} verify" in nexts[2]
    # make-example's own "cd ... && make verify" line is not repeated to someone who types gmake
    assert "make-example: next:" not in text
    if make == "gmake":
        assert not re.search(r"(?<!g)make verify", "\n".join(nexts))


def test_a_second_run_exits_0_and_changes_nothing(real):
    second = real["second"]
    assert second.returncode == 0, out(second)
    text = second.stdout
    assert "this folder is already a repository; left as it is" in text
    assert "not reinstalling" in text
    assert "is already the practice project; not rewritten" in text
    assert "example: already registered" in text
    # on disk: the factory (files, git state, registry) and the example, identical
    for after, before in ((real["after_second"], real["after_first"]),
                          (real["example_second"], real["example_first"])):
        # The one thing a second run rewrites: the log `watermill doctor --gate` keeps of the
        # example's gate, under runs/ (git ignores it). The same path, new timings.
        moved = changed(after["files"], before["files"])
        assert moved in ([], ["runs/example/doctor/gate/baseline.log"]), moved
        assert after["state"] == before["state"]
    # the real first run left the tree exactly as staged: nothing but the registry is modified
    assert real["after_first"]["state"]["status"].count("\n") > 200
    # the stand-in gate was the only gate the second run asked for, once, in the factory
    assert real["log"].read_text().split("\n").count("gmake verify") == 1


# -- refusals: exit 3, nothing changed --------------------------------------------


def test_a_missing_bd_exits_3_and_changes_nothing(tmp_path):
    root = build(tmp_path)
    before = snapshot(root)
    done = run_init(root, env=newcomer_env(tmp_path / "home", INIT_BD="no-such-bd-for-this-test"))
    assert done.returncode == 3, out(done)
    assert "refused: nothing was changed" in done.stderr
    assert "bd is not installed" in done.stderr
    assert f'npm install -g "@beads/bd@{pin()}"' in done.stderr   # the pin, read from its one source
    assert snapshot(root) == before
    assert not (root / ".git").exists() and not (root / ".venv").exists()


def test_no_good_make_exits_3_with_the_fix_and_changes_nothing(tmp_path):
    root = build(tmp_path)
    before = snapshot(root)
    shims = tmp_path / "shims"
    shim(shims, "make", "3.81")
    shim(shims, "gmake", "3.81")
    # the PATH must hold no other make: only the shims and the tools the script needs
    tools = tmp_path / "tools"
    tools.mkdir()
    for tool in ("git", "bd", "bash", "sed", "grep", "head", "tr", "cat", "ls", "dirname", "basename",
                 "mktemp", "rm", "python3", "uname", "env", "gh", "claude"):
        found = shutil.which(tool)
        if found:
            (tools / tool).symlink_to(found)
    env = newcomer_env(tmp_path / "home")
    env["PATH"] = f"{shims}{os.pathsep}{tools}"
    done = run_init(root, "--no-example", env=env)
    assert done.returncode == 3, out(done)
    assert "GNU Make 3.82 or newer" in done.stderr
    assert "brew install make" in done.stderr
    assert snapshot(root) == before


def test_a_practice_folder_that_is_not_the_practice_project_exits_3_and_changes_nothing(tmp_path):
    root = build(tmp_path)
    (tmp_path / "example").mkdir()
    (tmp_path / "example/mine.txt").write_text("keep\n")
    before, mine = snapshot(root), snapshot(tmp_path / "example")
    done = run_init(root, "--example", env=newcomer_env(tmp_path / "home"))
    assert done.returncode == 3, out(done)
    assert "is not empty and is not the practice project" in done.stderr
    assert snapshot(root) == before
    assert snapshot(tmp_path / "example") == mine


# -- a red gate: exit 1, the gate's own output --------------------------------------


def test_a_red_gate_exits_1_shows_the_gates_output_and_goes_no_further(tmp_path):
    root = build(tmp_path)
    # A real lint failure: the gate's second step, so the real gate is red in seconds.
    (root / "tests/test_planted_red.py").write_text("import os\n")
    done = run_init(root, "--example", env=newcomer_env(tmp_path / "home"))
    assert done.returncode == 1, out(done)
    assert "F401" in out(done) and "test_planted_red.py" in out(done)     # ruff's own words
    assert "failed part-way at: the gate" in done.stderr
    assert "gate: green" not in done.stdout
    assert not (tmp_path / "example").exists()                              # nothing after the gate ran
    assert "next:" not in done.stdout


# -- which make ---------------------------------------------------------------------


def test_an_old_make_first_on_path_and_gmake_good_runs_gmake_and_says_gmake(tmp_path):
    root = build(tmp_path)
    shims, log = tmp_path / "shims", tmp_path / "shim.log"
    shim(shims, "make", "3.81")
    shim(shims, "gmake", "4.4.1")
    done = run_init(root, "--example", env=newcomer_env(tmp_path / "home", shims, SHIM_GATE="pass",
                                                        SHIM_LOG=str(log)))
    assert done.returncode == 0, out(done)
    text = done.stdout
    assert "ok    gmake 4.4.1" in text and "this is the make it will run" in text
    calls = log.read_text().splitlines()
    assert "gmake install" in calls and "gmake verify" in calls
    assert not any(c.startswith("make ") and c not in ("make verify",) for c in calls)
    nexts = [line for line in text.splitlines() if line.startswith("init: next:")]
    assert any("run gmake verify" in line for line in nexts)
    assert not re.search(r"(?<!g)make verify", "\n".join(nexts))
    # The factory ran the example's gate with the PATH make (the 3.81 shim): `make verify`
    # in the example, which has no version check, passed. A shim only SAYS 3.81.
    assert "doctor passed" in text
    assert "make verify in" in text
    assert "make verify" in log.read_text()


def test_the_path_make_is_used_when_there_is_no_gmake_and_it_is_good(tmp_path):
    root = build(tmp_path)
    shims, log = tmp_path / "shims", tmp_path / "shim.log"
    shim(shims, "make", "4.3")
    shim(shims, "gmake", "3.81")      # an old gmake is passed over, and said so
    done = run_init(root, "--no-example", env=newcomer_env(tmp_path / "home", shims, SHIM_GATE="pass",
                                                           SHIM_LOG=str(log)))
    assert done.returncode == 0, out(done)
    assert "ok    make 4.3" in done.stdout
    assert any(line.startswith("init: next:") and "run make verify" in line
               for line in done.stdout.splitlines())
    assert "gmake" not in log.read_text()


# -- other first runs ------------------------------------------------------------------


def test_a_first_run_in_a_repository_with_a_commit_leaves_the_history_and_the_tree_alone(tmp_path):
    root = build(tmp_path)
    ident = {"GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.com",
             "GIT_COMMITTER_NAME": "T", "GIT_COMMITTER_EMAIL": "t@example.com"}
    for args in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "mine")):
        subprocess.run(["git", *args], cwd=root, check=True, env={**os.environ, **ident})
    shims = good_shims(tmp_path / "shims")
    done = run_init(root, "--no-example", env=newcomer_env(tmp_path / "home", shims, SHIM_GATE="pass"))
    assert done.returncode == 0, out(done)
    assert "plain download" not in done.stdout and "already a repository" in done.stdout
    assert git(root, "log", "--oneline").count("\n") == 1
    assert git(root, "status", "--short") == ""
    assert not (tmp_path / "example").exists()


def test_with_a_git_identity_a_plain_download_is_committed_once(tmp_path):
    root = build(tmp_path)
    home = tmp_path / "home"
    home.mkdir()
    (home / ".gitconfig").write_text("[user]\n\tname = T\n\temail = t@example.com\n")
    shims = good_shims(tmp_path / "shims")
    done = run_init(root, env=newcomer_env(home, shims, SHIM_GATE="pass"))   # no flag, no keyboard
    assert done.returncode == 0, out(done)
    assert "no practice project (not at a keyboard)" in done.stdout
    assert not (tmp_path / "example").exists()
    assert git(root, "log", "--format=%s").strip() == "Start from the Water Mill starter"
    assert git(root, "status", "--short") == ""


def test_the_codex_route_prints_labelled_steps_and_runs_none_of_them(tmp_path):
    root = build(tmp_path)
    shims = good_shims(tmp_path / "shims")
    agents_before = (root / "AGENTS.md").read_bytes()
    home = tmp_path / "home"
    done = run_init(root, "--no-example", "--agent", "codex",
                    env=newcomer_env(home, shims, SHIM_GATE="pass"))
    assert done.returncode == 0, out(done)
    lines = [line for line in done.stdout.splitlines() if line.startswith("init: codex:")]
    text = "\n".join(lines)
    assert "nothing in this starter has been run in Codex" in text
    assert "bd init --prefix water-mill --skip-hooks --skip-agents" in text and "bd setup codex" in text
    assert "to be tried" in text and "[help]" in text and "observed with bd" in text
    assert not re.search(r"works?\s+in\s+Codex", done.stdout, re.I)
    # printed, not performed: nothing of bd's or Codex's was written, in the folder or in the home
    for gone in (".beads", ".codex", ".agents/skills/beads", ".dolt"):
        assert not (root / gone).exists(), gone
    assert (root / "AGENTS.md").read_bytes() == agents_before
    assert not (home / ".dolt").exists() and not (home / ".codex").exists()
    # without --agent codex, no Codex text at all
    quiet = run_init(root, "--no-example", env=newcomer_env(home, shims, SHIM_GATE="pass"))
    assert "codex:" not in quiet.stdout


@pytest.mark.parametrize(("answer", "made"), [("n", False), ("y", True)])
def test_at_a_keyboard_it_asks_before_making_the_practice_project(tmp_path, answer, made):
    root = build(tmp_path)
    shims = good_shims(tmp_path / "shims")
    env = newcomer_env(tmp_path / "home", shims, SHIM_GATE="pass")
    master, slave = pty.openpty()
    proc = subprocess.Popen(["bash", str(root / "scripts/init.sh")], cwd=root, env=env,
                            stdin=slave, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    os.close(slave)
    seen = b""
    deadline = time.time() + 120
    asked = False
    try:
        while proc.poll() is None and time.time() < deadline:
            if not asked:
                ready, _, _ = select.select([proc.stdout], [], [], 0.2)
                if ready:
                    chunk = os.read(proc.stdout.fileno(), 4096)
                    seen += chunk
                    if b"[Y/n]" in seen:
                        os.write(master, answer.encode() + b"\n")
                        asked = True
            else:
                break
        rest, _ = proc.communicate(timeout=300)
    finally:
        os.close(master)
        if proc.poll() is None:
            proc.kill()
    text = (seen + rest).decode()
    assert asked, text
    assert proc.returncode == 0, text
    assert (tmp_path / "example/watermill.yaml").exists() is made
