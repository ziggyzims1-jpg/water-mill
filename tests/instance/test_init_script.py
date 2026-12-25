"""scripts/init.sh (water-mill-5xv): the one first-run command, driven in a BUILT starter.

Each test builds a starter (`starter.build`) and runs the script in it as a newcomer
would: no git identity, an empty home folder. It lives here, in tests/instance/,
because it needs `starter/` and a git checkout of the source to build from; the
text-level checks (bash 3.2 constructs, --help, argument errors) ship with the starter
in tests/test_init_script_static.py.

WHAT IS REAL and WHAT IS A STAND-IN
  Real: the script; git; bd; make-example.sh; `watermill add/validate/doctor`; the
  example's own gate. The first run of the module-scoped `real` fixture is real from
  end to end: the real `make install` (pip, from the network, as a newcomer's is) and
  the starter's real `make verify` (about two minutes, the whole starter suite). It is
  the ONLY real install in this file. The red-gate test runs the real gate too: a
  planted lint error stops it in the lint step, in seconds.
  Stand-in: a `make`/`gmake` shim on PATH (see `shim`) that answers `--version` with
  the version the test wants and otherwise hands over to the real make. Where a test
  says SHIM_GATE, the shim also answers `verify` IN THE FACTORY (cwd has
  bin/watermill) with a fixed result, so that the test does not repeat a two-minute
  suite it is not about. Where it says SHIM_INSTALL=lend, the shim answers `install` in
  the factory by LENDING this repository's own .venv (`lend_venv`: a real .venv folder
  whose entries are links to this checkout's), instead of a pip install from the
  network for every test; =red makes the install fail. The example's own `make
  verify` is never answered by the shim. An "old make" is a shim that SAYS 3.81 and
  runs a modern make: it exercises the script's choice and its printed text, not GNU
  Make 3.81 itself, which is not here.

WITHOUT bd (a newcomer's first run has none; CI installs it, so these hide it on purpose). Nothing here skips.
  bd is a prerequisite of the script, so every run would be refused without it.
  * A test whose subject is not the practice project uses the STRICT stand-in bd
    (`stand_in_bd`), on every machine: it answers `--version` with the pinned
    version, which is all the script asks of bd before the practice project, and
    refuses anything else loudly (exit 97), so a test that wanders into bd work
    fails instead of passing on a fake.
  * A run that makes the practice project (`example_bd`) uses the REAL bd where
    there is one, and otherwise the QUEUE stand-in, given both as INIT_BD and as
    `bd` on PATH (the example's contract runs plain `bd`). It replaces exactly:
    make-example's `bd init` and `bd import` (it accepts both and writes nothing,
    so the example holds its beads only in .beads/issues.jsonl, as make-example's
    own no-bd path leaves it), and the example's queue commands that `doctor`
    runs, `bd ready --json` (the open rows of .beads/issues.jsonl, as JSON) and
    `bd list --status in_progress --json` (`[]`). Anything else is refused. So
    without bd, "3 ready" is the stand-in reading the example's issues.jsonl, not
    bd's database. The one assertion that differs is what the run leaves in the
    home folder: `~/.dolt/config_global.json` is written by the real `bd init`
    only (see test_outside_the_folder_...).

A CI RUNNER'S PATH, ALWAYS. Every child gets PATH from `runner_path.hide(PATH,
  ("bd", "claude", "codex"))`: whatever this machine has, the script finds none of the
  three unless a test puts one there by name (test_no_child_finds_..._unless_a_test_
  puts_it_there pins it). `gmake` is not hidden here, because a Mac needs it to run
  any make at all; `python tests/runner_path.py <dir>` hides it too, for a whole-gate
  run as the runner sees it (that module's docstring).
  * `claude`: a stand-in on PATH (`stand_in_claude`), for every run but the one that
    tests its absence. The script only looks for it (`command -v`), and so does
    `watermill doctor` (its tooling check, `shutil.which` of its default agent); the
    stand-in refuses loudly (exit 97) if anything runs it. The real `claude` is never
    used. In the `real` fixture it is kept out of the factory's own real gate.

Seams:
  * the script's exit code and its output (what a person reads);
  * the folder after it: files, git state, registry, compared before and after (what
    reached the disk, never what the script says about itself);
  * the PATH, to choose a make; INIT_BD to name the bd the script uses: the real
    one, one that is not there, the strict stand-in (`stand_in_bd`), or one that
    fails;
  * the home folder (an empty one per test): what the first run left there.
"""

from __future__ import annotations

import hashlib
import os
import pty
import re
import select
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest
from gate_make import gate_make
from runner_path import AGENTS_AND_BD, hide
from test_check_session_hook import guide_block
from test_starter_guide import duplicate_commands

from watermill import starter

REPO_ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".git"}
# A shell word from the running gate must not leak into the script's own make.
DROP = ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "WATERMILL_MAKE", "FAKE_OLD_MAKE_VERSION",
        "WATERMILL_ROOT", "PYTHON", "INIT_BD")


REAL_BD = shutil.which("bd")      # looked up on this machine's PATH, never on a child's
HAVE_BD = REAL_BD is not None
_BASE: dict[str, str] = {}


@pytest.fixture(scope="module", autouse=True)
def _runner_like_base_path(tmp_path_factory):
    """Every child's PATH starts from this machine's PATH without bd, claude, codex."""
    _BASE["PATH"] = hide(os.environ["PATH"], AGENTS_AND_BD, tmp_path_factory.mktemp("runner-path"))
    yield
    _BASE.clear()


def base_path() -> str:
    return _BASE["PATH"]


def stand_in_agent(where: Path, name: str) -> Path:
    """A folder holding an agent command (`claude`, `codex`) that is only to be FOUND
    (exit 97 if run). Doctor looks for it on PATH and never starts it, so this proves
    only that the check looked: nothing here has run the real thing."""
    folder = where / f"{name}-stand-in"
    if not folder.exists():
        folder.mkdir(parents=True)
        (folder / name).write_text(f'#!/bin/sh\necho "stand-in {name}: refused \'$*\': '
                                   'only its presence is checked" >&2\nexit 97\n')
        (folder / name).chmod(0o755)
    return folder


def stand_in_claude(where: Path) -> Path:
    return stand_in_agent(where, "claude")


def stand_in_bd(where: Path) -> str:
    """A bd that reports the pinned version and refuses everything else (exit 97)."""
    path = where / "stand-in-bd" / "bd"
    if not path.exists():
        path.parent.mkdir(parents=True)
        path.write_text(f"""#!/bin/sh
case "${{1:-}}" in
  --version|version) echo "bd version {pin()} (stand-in for a test)"; exit 0 ;;
esac
echo "stand-in bd: refused '$*': this test is not about bd and must not ask it for work" >&2
exit 97
""")
        path.chmod(0o755)
    return str(path)


def recording_bd(where: Path) -> tuple[str, Path]:
    """A bd that records every call but --version (arguments, the metrics switch, the
    folder it ran in), makes `.beads/` on `init`, writes on `setup codex` the files the real
    bd 1.3.4 was measured to write (so the tests below read a changed AGENTS.md even on a
    machine without bd), and refuses all else (exit 97)."""
    path, log = where / "recording-bd" / "bd", where / "recording-bd" / "calls.log"
    if not path.exists():
        path.parent.mkdir(parents=True)
        path.write_text(f"""#!/bin/sh
case "${{1:-}}" in
  --version|version) echo "bd version {pin()} (stand-in for a test)"; exit 0 ;;
esac
echo "bd $* | BD_DISABLE_METRICS=${{BD_DISABLE_METRICS:-unset}} | $(basename "$PWD")" >> "{log}"
case "${{1:-}}" in
  init) mkdir -p .beads; exit 0 ;;
  setup) if [ "${{2:-}}" = codex ]; then   # what the real bd 1.3.4 was measured to write
           mkdir -p .codex .agents/skills/beads/agents
           echo '{{}}' > .codex/hooks.json; echo '[features]' > .codex/config.toml
           echo '# beads skill' > .agents/skills/beads/SKILL.md; echo 'name: beads' > .agents/skills/beads/agents/openai.yaml
           sed 's|docs/SYNC_CONCEPTS.md|docs/core-concepts/sync-concepts.md|' AGENTS.md > AGENTS.md.tmp && mv AGENTS.md.tmp AGENTS.md
           exit 0
         fi ;;
esac
echo "stand-in bd: refused '$*'" >&2
exit 97
""")
        path.chmod(0o755)
    return str(path), log


def example_bd(where: Path) -> tuple[str, list[Path]]:
    """The bd for a run that makes the practice project: (INIT_BD, PATH prefixes).

    The real bd where there is one; otherwise the queue stand-in (module docstring)."""
    if HAVE_BD:
        folder = where / "real-bd"
        if not folder.exists():
            folder.mkdir(parents=True)
            (folder / "bd").symlink_to(REAL_BD)
        return REAL_BD, [folder]
    path = where / "queue-bd" / "bd"
    if not path.exists():
        path.parent.mkdir(parents=True)
        ready = ("import json, pathlib; rows = [json.loads(line) for line in "
                 "pathlib.Path('.beads/issues.jsonl').read_text().splitlines() if line.strip()]; "
                 "print(json.dumps([r for r in rows if r.get('status') == 'open']))")
        path.write_text(f"""#!/bin/sh
# The queue stand-in bd of tests/instance/test_init_script.py (no real bd here).
case "${{1:-}}" in
  --version|version) echo "bd version {pin()} (stand-in for a test)"; exit 0 ;;
  init) exit 0 ;;
  import) echo "stand-in bd: import accepted; .beads/issues.jsonl stays the queue"; exit 0 ;;
  ready) [ "${{2:-}}" = --json ] && exec "{sys.executable}" -c "{ready}" ;;
  list) [ "$*" = "list --status in_progress --json" ] && {{ echo "[]"; exit 0; }} ;;
esac
echo "stand-in bd: refused '$*'" >&2
exit 97
""")
        path.chmod(0o755)
    return str(path), [path.parent]


def keep_out_of_the_gate(where: Path, stand_in_dirs: list[Path]) -> list[Path]:
    """Pass-through wrappers for the makes the child's PATH has, which report the real
    version and, for the factory's own `verify`, drop the stand-ins' folders (claude's,
    and the queue bd's when there is no real bd) from PATH. The factory's suite then
    sees no claude and no stand-in bd, as on a CI runner, instead of taking a stand-in
    for the real tool. The gate itself is real."""
    drop = {str(d) for d in stand_in_dirs}
    for name in ("gmake", "make"):
        real = shutil.which(name, path=base_path())
        if real:
            (where / name).write_text(f"""#!/bin/sh
if [ "${{1:-}}" = verify ] && [ -f bin/watermill ]; then
  PATH="$(printf '%s' "$PATH" | tr ':' '\\n' | grep -vxF -e '{"' -e '".join(drop)}' | paste -sd: -)"; export PATH
fi
exec "{real}" "$@"
""")
            (where / name).chmod(0o755)
    return [where]


def pin() -> str:
    """The bd version the starter pins, read the way a person would (independently)."""
    match = re.search(r"^BD_VERSION=([0-9.]+)", (REPO_ROOT / "scripts/cloud-setup.sh").read_text(), re.M)
    assert match
    return match.group(1)


def expected_make() -> str:
    return "gmake" if shutil.which("gmake", path=base_path()) else "make"


def stand_in(home: Path, shims: Path, example: bool = False, claude: bool = True,
             codex: bool = False, **extra: str) -> dict[str, str]:
    """A newcomer's environment with the stand-in make, gate and install, and the
    strict stand-in bd; with `example`, the bd that can make the practice project."""
    prefixes = [shims]
    if example:
        init_bd, more = example_bd(home.parent)
        prefixes += more
    else:
        init_bd = stand_in_bd(home.parent)
    extra.setdefault("INIT_BD", init_bd)
    return newcomer_env(home, *prefixes, claude=claude, codex=codex,
                        **{"SHIM_GATE": "pass", "SHIM_INSTALL": "lend", **extra})


def home_files(home: Path) -> list[str]:
    """What is in the home folder, below pip's cache (its contents vary by download)."""
    found = []
    for dirpath, dirs, names in os.walk(home):
        rel = Path(dirpath).relative_to(home).as_posix()
        if rel == ".cache/pip":
            found.append(".cache/pip/")
            dirs[:] = []
            continue
        found += [f"{rel}/{n}".removeprefix("./") for n in names]
    return sorted(found)


def newcomer_env(home: Path, *path_prefixes: Path, claude: bool = True, codex: bool = False,
                 **extra: str) -> dict[str, str]:
    """A newcomer's environment: empty home, no git identity, a first-run PATH (no bd,
    claude or codex) plus `path_prefixes` and, unless `claude=False`, the claude stand-in."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and k not in DROP}
    home.mkdir(parents=True, exist_ok=True)
    env.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), GIT_CONFIG_NOSYSTEM="1",
               BD_DOLT_AUTO_PUSH="false")
    prefixes = [*path_prefixes, *([stand_in_claude(home.parent)] if claude else []),
                *([stand_in_agent(home.parent, "codex")] if codex else [])]
    env["PATH"] = os.pathsep.join([*map(str, prefixes), base_path()])
    env.update(extra)
    return env


def lend_venv(root: Path) -> None:
    """A real `.venv` folder in `root` whose entries link to this checkout's .venv.

    The script sees a complete environment and does not install; python finds the
    packages through the linked pyvenv.cfg and lib. A real folder, not one link, so
    the starter's `.venv/` ignore line still matches it when the script runs
    `git add -A`."""
    (root / ".venv").mkdir()
    for entry in (REPO_ROOT / ".venv").iterdir():
        (root / ".venv" / entry.name).symlink_to(entry)


def shim(directory: Path, name: str, version: str) -> None:
    """A stand-in make: says `version`, otherwise the real make (see the module docstring)."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / name
    path.write_text(f"""#!/bin/bash
if [ "${{1:-}}" = "--version" ]; then echo "GNU Make {version}"; echo "Built for a test"; exit 0; fi
if [ -n "${{SHIM_LOG:-}}" ]; then echo "{name} $*" >> "$SHIM_LOG"; fi
if [ "${{1:-}}" = install ] && [ -f bin/watermill ]; then
  case "${{SHIM_INSTALL:-}}" in
    lend) mkdir .venv && for e in $(ls -A "{REPO_ROOT}/.venv"); do ln -s "{REPO_ROOT}/.venv/$e" ".venv/$e"; done
          echo "stand-in install: lent the repository's .venv"; exit 0 ;;
    red) echo "stand-in install: pip could not reach the index"; exit 2 ;;
  esac
fi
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


def git_ok(root: Path, *args: str) -> str:
    """`git` that must succeed: its stdout, stripped. Two identical error messages
    would otherwise compare equal as if they were two identical answers."""
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    assert done.returncode == 0, f"git {' '.join(args)}: {out(done)}"
    return done.stdout.strip()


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


def closing_make_line(done, make: str) -> list[str]:
    """The command the last `codex:` line tells a person to type, which must use `make`."""
    last = [line for line in done.stdout.splitlines() if line.startswith("init: codex:")][-1]
    command = f"{make} doctor AGENT=codex"
    assert last.startswith(f"init: codex:   {command} ("), last
    assert "with none registered it checks nothing" in last, last
    return command.split()


# -- the real first run, then a second run --------------------------------------


@pytest.fixture(scope="module")
def real(tmp_path_factory):
    """A plain download (no .git), a real first run with the practice project, then
    a second run. The first run is entirely real, gate included. The second runs the
    stand-in gate (it is the script's other steps whose idempotence is under test; a
    real second gate was run by hand and changed nothing, see the handoff)."""
    base = tmp_path_factory.mktemp("real")
    root = build(base)
    init_bd, prefixes = example_bd(tmp_path_factory.mktemp("bd"))
    stand_ins = [stand_in_claude(base)] + ([] if HAVE_BD else prefixes)
    gate_sees_no_stand_in = keep_out_of_the_gate(tmp_path_factory.mktemp("makes"), stand_ins)
    env = newcomer_env(base / "home", *gate_sees_no_stand_in, *prefixes, INIT_BD=init_bd)
    first = run_init(root, "--example", env=env)
    after_first = snapshot(root)
    home_first = home_files(base / "home")
    example_after_first = snapshot(base / "example") if (base / "example").exists() else None
    shim_dir, log = good_shims(base / "shims"), base / "shim.log"
    second = run_init(root, "--example", env=newcomer_env(
        base / "home", shim_dir, *prefixes, INIT_BD=init_bd, SHIM_GATE="pass", SHIM_LOG=str(log)))
    return {"base": base, "root": root, "first": first, "second": second,
            "after_first": after_first, "after_second": snapshot(root),
            "home_first": home_first, "home_second": home_files(base / "home"),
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
    registry = (root / "projects.yaml").read_text()
    assert "- name: example" in registry and "path: ../example" in registry
    # no red line: the crew was written into the example (one local commit, no remote)
    # before validate ran, so validate and doctor are both green with no extra step
    assert "example: ok" in text
    assert "synced files DIFFER" not in text and "expected" not in text
    assert "example: synced files match canon" in text
    assert re.search(r"committed \d+ file\(s\) on main as [0-9a-f]+: one local commit\. "
                     r"Nothing was pushed and no pull request was opened\.", text)
    assert "validate is green" in text
    assert "doctor passed" in text
    assert "baseline gate" in text
    example = base / "example"
    for rel in (".claude/agents/millstone.md", ".claude/agents/tailrace.md",
                ".claude/skills/mill/SKILL.md", ".agents/skills/mill/SKILL.md",
                ".claude/hooks/block-dangerous-git.py", ".claude/settings.json"):
        assert (example / rel).is_file(), rel
    assert git(example, "rev-list", "--count", "HEAD").strip() == "2"
    assert git(example, "log", "-1", "--format=%s").startswith("chore(sync): water-mill canon, local")
    assert git(example, "status", "--porcelain").strip() == ""
    assert git(example, "remote").strip() == ""
    # the commands the text tells a person to type stand on their own afterwards
    for argv in (["validate", "example"], ["sync", "example", "--local"]):
        again = subprocess.run([str(root / ".venv/bin/python"), "bin/watermill", *argv], cwd=root,
                               capture_output=True, text=True)
        assert again.returncode == 0, again.stdout + again.stderr


def test_what_next_is_three_lines_and_names_the_make_that_was_used(real):
    text = real["first"].stdout
    nexts = [line for line in text.splitlines() if line.startswith("init: next:")]
    assert len(nexts) == 3, nexts
    assert "docs/START-HERE.md" in nexts[0]
    make = expected_make()
    assert f"run {make} verify" in nexts[2]
    # make-example's own next: line, said before the example is registered or synced, is left out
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
    # the real first run left the tree as staged: every file added, and only the
    # registry (written by `watermill add` after the staging) modified since
    status = real["after_first"]["state"]["status"].splitlines()
    assert len(status) > 200
    assert [line for line in status if not line.startswith("A  ")] == ["AM projects.yaml"], status[:5]
    # the stand-in gate was the only gate the second run asked for, once, in the factory
    assert real["log"].read_text().split("\n").count("gmake verify") == 1


def test_outside_the_folder_the_first_run_wrote_only_pips_cache_and_bds_dolt_file(real):
    # Measured with bd 1.3.4: `bd init` in the example writes ~/.dolt/config_global.json;
    # pip keeps its cache. bd's metrics are off (BD_DISABLE_METRICS=1), so there is no
    # ~/.config/bd (where bd records its metrics choice) and no ~/.beads (its queue).
    # gh is never run, so no ~/.local/state/gh. THE ONE CONDITIONAL ASSERTION: without
    # a real bd the queue stand-in ran `bd init`, and it writes nothing, so there is
    # no ~/.dolt either. Both cases are exact.
    expected = [".cache/pip/", ".dolt/config_global.json"] if HAVE_BD else [".cache/pip/"]
    assert real["home_first"] == expected, real["home_first"]
    assert real["home_second"] == real["home_first"]
    base = real["base"]
    assert sorted(p.name for p in base.iterdir()) == ["claude-stand-in", "example", "home", "shim.log",
                                                      "shims", "water-mill"]


@pytest.fixture(scope="module")
def codex_setup_run(tmp_path_factory):
    """The flag with the REAL bd where there is one (otherwise the recording stand-in), in a
    built starter, no example: the stand-in gate and a lent .venv keep it to seconds. Then
    the same again. The gate that matters (the starter's own, after the flag) is the
    test below it."""
    base = tmp_path_factory.mktemp("codex-setup")
    root, shims, home = build(base), good_shims(base / "shims"), base / "home"
    init_bd = REAL_BD if HAVE_BD else recording_bd(base)[0]   # real bd where there is one
    env = stand_in(home, shims, INIT_BD=init_bd)
    first = run_init(root, "--no-example", "--codex-setup", env=env)
    after_first, home_first = snapshot(root), home_files(home)
    second = run_init(root, "--no-example", "--codex-setup", env=env)
    return {"root": root, "home": home, "first": first, "second": second, "after_first": after_first,
            "after_second": snapshot(root), "home_first": home_first, "home_second": home_files(home)}


def tracked_and_untracked(snap: dict) -> dict:
    """The snapshot without bd's database, which is not what git sees."""
    return {p: v for p, v in snap["files"].items() if not p.startswith(".beads/embeddeddolt/")}


def test_outside_the_folder_the_flag_wrote_only_bds_dolt_file(codex_setup_run):
    # Same measurement as the first-run test above, now for --codex-setup: with a real bd,
    # `bd init` writes ~/.dolt/config_global.json and nothing else is written in the home
    # folder (no pip cache here: the install is lent; no ~/.config/bd: metrics are off);
    # `bd setup codex` writes nothing there. The recording stand-in writes nothing at all.
    run = codex_setup_run
    assert run["first"].returncode == 0, out(run["first"])
    expected = [".dolt/config_global.json"] if HAVE_BD else []
    assert run["home_first"] == expected, run["home_first"]
    assert run["home_second"] == run["home_first"]


def test_the_flag_says_what_it_did_and_never_that_codex_works(codex_setup_run):
    text = codex_setup_run["first"].stdout
    assert "codex-setup: bd init --prefix water-mill --skip-hooks --skip-agents" in text
    assert "codex-setup: bd setup codex" in text
    assert "generated by bd" in text and "nothing is committed by this script" in text
    assert "trusting the project is Codex's own prompt and stays yours" in text
    assert "to be tried" in text and "observed with bd 1.3.4" in text
    assert not re.search(r"works?\s+(fine\s+|well\s+)?in\s+Codex", text, re.I)
    # after the gate, before the next lines
    assert text.index("gate: green") < text.index("codex-setup: done") < text.index("init: next:")


def test_a_second_run_of_the_flag_changes_nothing_and_does_not_init_over_the_task_list(codex_setup_run):
    run = codex_setup_run
    assert run["second"].returncode == 0, out(run["second"])
    assert ".beads/ is already here (a task list exists); bd init was NOT run over it" in run["second"].stdout
    assert tracked_and_untracked(run["after_second"]) == tracked_and_untracked(run["after_first"])
    assert run["after_second"]["state"] == run["after_first"]["state"]
    root = run["root"]   # what the real bd wrote (measured with bd 1.3.4), or the stand-in's copy of it
    for path in (".codex/hooks.json", ".codex/config.toml", ".agents/skills/beads/SKILL.md",
                 ".agents/skills/beads/agents/openai.yaml"):
        assert (root / path).is_file(), path
    status = git(root, "status", "--short")
    assert re.search(r"^.M AGENTS\.md$", status, re.M) and "?? .codex/" in status, status


def codex_setup_lines(done) -> list[str]:
    return [line.removeprefix("init: codex-setup:").strip()
            for line in done.stdout.splitlines() if line.startswith("init: codex-setup:")]


def assert_says_bd_init_did_not_run(done) -> None:
    """The closing lines of a run that found a task list: nothing of bd init's is called written."""
    lines = codex_setup_lines(done)
    said = "\n".join(lines[lines.index(next(x for x in lines if x.startswith("done."))):])
    assert "bd init did not run in this folder this time, so nothing it writes here was written" in said
    assert "What bd setup codex writes" in said
    assert "any already there and unedited keeps the same content" in said
    assert "git status of the paths bd's two commands write" in said
    assert "outside this folder: bd setup codex was observed to write nothing (bd 1.3.4)" in said
    assert "bd init, which writes ~/.dolt/config_global.json, did not run in this folder this time" in said
    assert "this step committed nothing and staged nothing; the list below shows how these files stand" in said
    assert "the gate above ran BEFORE bd setup codex: if that added or changed a file" in said
    for untrue_here in ("What bd wrote", "a few lines in .gitignore", "(bd init)", "bd wrote only",
                        "paths bd touched", "BEFORE these files were written",
                        "did not run this time", "are not staged"):
        assert untrue_here not in said, untrue_here


OUTSIDE_THIS_FOLDER = ("outside this folder bd wrote only ~/.dolt/config_global.json "
                       "(its usage metrics are off for this command).")


def test_the_first_run_of_the_flag_still_says_what_both_commands_wrote(codex_setup_run):
    lines = codex_setup_lines(codex_setup_run["first"])
    for line in (
            "done. What bd wrote (generated by bd, read it before you rely on it; docs/CODEX.md section 2.1, "
            "observed with bd 1.3.4 on 2026-12-09):",
            ".beads/ and a few lines in .gitignore (bd init); .codex/hooks.json, .codex/config.toml, "
            ".agents/skills/beads/SKILL.md,",
            ".agents/skills/beads/agents/openai.yaml, and one link line of AGENTS.md (bd setup codex).",
            "git: nothing is committed by this script; bd staged .beads/ and .gitignore when it ran bd init, "
            "and AGENTS.md and the Codex files are not staged.",
            "git status of the paths bd touched (A: staged, ?? untracked, a second column M: edited since staged):",
            OUTSIDE_THIS_FOLDER,
            "the gate above ran BEFORE these files were written: run gmake verify to run it after them."):
        assert line in lines, line


def test_a_second_run_of_the_flag_does_not_say_bd_init_wrote_anything(codex_setup_run):
    assert_says_bd_init_did_not_run(codex_setup_run["second"])


def test_a_task_list_made_another_way_gets_new_codex_files_and_no_bd_init_claims(tmp_path):
    # The task list is made first, by bd init with its flags, so there is no Codex file yet:
    # the script skips bd init and bd setup codex writes new ones. The script gets its own
    # empty home, so a real bd also measures the line about outside the folder.
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    init_bd = REAL_BD if HAVE_BD else recording_bd(tmp_path)[0]
    made_with = stand_in(tmp_path / "home-of-bd-init", shims, INIT_BD=init_bd) | {"BD_DISABLE_METRICS": "1"}
    made = subprocess.run([init_bd, "init", "--prefix", "water-mill", "--skip-hooks", "--skip-agents"],
                          cwd=root, env=made_with, capture_output=True, text=True, timeout=300,
                          stdin=subprocess.DEVNULL)
    assert made.returncode == 0, out(made)
    ignored = (root / ".gitignore").read_text()
    assert (root / ".beads").is_dir() and not (root / ".codex").exists()
    done = run_init(root, "--no-example", "--codex-setup", env=stand_in(home, shims, INIT_BD=init_bd))
    assert done.returncode == 0, out(done)
    assert (root / ".codex/hooks.json").is_file() and (root / ".agents/skills/beads/SKILL.md").is_file()
    assert (root / ".gitignore").read_text() == ignored
    assert home_files(home) == []
    assert_says_bd_init_did_not_run(done)
    # The person stages bd's files, then runs the flag again: they stay staged, and the
    # script lists them so instead of calling them unstaged.
    git_ok(root, "add", "AGENTS.md", ".codex", ".agents/skills/beads")
    staged = git_ok(root, "ls-files", "-s")
    again = run_init(root, "--no-example", "--codex-setup", env=stand_in(home, shims, INIT_BD=init_bd))
    assert again.returncode == 0, out(again)
    assert git_ok(root, "ls-files", "-s") == staged
    assert re.search(r"^init: +A  \.codex/hooks\.json$", again.stdout, re.M), again.stdout
    assert_says_bd_init_did_not_run(again)


def test_after_the_flag_the_starters_own_checks_on_agents_md_and_the_hook_still_pass(codex_setup_run):
    # The check that matters: bd setup codex edits AGENTS.md, and a test fails when
    # AGENTS.md and CLAUDE.md drift. The starter's own full gate was run by hand after
    # the flag (handoff); these are the tests that read what the flag changed. With a real
    # bd they read bd's own files; without one, the recording stand-in's copy of them.
    root = codex_setup_run["root"]
    env = {k: v for k, v in os.environ.items() if k not in DROP}
    done = subprocess.run([str(root / ".venv/bin/python"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
                           "tests/test_starter_guide.py", "tests/test_session_start_hook.py",
                           "tests/test_codex_doc.py"],
                          cwd=root, env=env, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout[-3000:] + done.stderr[-1000:]


# -- the documented `bd init`, then the starter's whole gate ----------------------------


def documented_bd_init(root: Path) -> list[str]:
    """The command the guide tells a newcomer to type in the factory, read from the guide
    itself (the one fenced line that starts with `bd init --prefix water-mill`), so that
    this test and the page cannot name two different commands."""
    lines = [ln.strip() for ln in (root / "docs/START-HERE.md").read_text().splitlines()
             if ln.startswith("bd init --prefix water-mill")]
    assert len(lines) == 1, lines
    return lines[0].split()


@pytest.fixture(scope="module")
def documented_task_list(tmp_path_factory):
    """A built starter made a git repository (one commit, as a newcomer's first
    `git commit` leaves it), the documented `bd init` with the REAL bd, then the starter's
    own `make verify` and `watermill validate`, run for real. The one extra whole-starter
    gate of this file (about three minutes); the .venv is lent so that no pip runs."""
    base = tmp_path_factory.mktemp("documented-bd-init")
    root, home = build(base), base / "home"
    lend_venv(root)
    # A folder holding only the real bd, and no claude stand-in: the starter's gate then sees
    # what a CI runner has (bd, no claude, no codex), not the rest of bd's install folder.
    bd_only = example_bd(base)[1]
    env = newcomer_env(home, *bd_only, claude=False, BD_DISABLE_METRICS="1", GIT_AUTHOR_NAME="t",
                       GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
                       GIT_COMMITTER_EMAIL="t@example.invalid")
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "initial"]):
        done = subprocess.run(["git", *args], cwd=root, env=env, capture_output=True, text=True)
        assert done.returncode == 0, out(done)
    command = documented_bd_init(root)
    init = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=300)
    gate = subprocess.run([gate_make(), "verify"], cwd=root, env=env, capture_output=True,
                          text=True, timeout=1500)
    validate = subprocess.run([str(root / ".venv/bin/python"), "bin/watermill", "validate"],
                              cwd=root, env=env, capture_output=True, text=True, timeout=300)
    return {"root": root, "command": command, "init": init, "gate": gate, "validate": validate,
            "files": git(root, "show", "--name-only", "--format=", "HEAD").split()}


needs_bd = pytest.mark.skipif(not HAVE_BD, reason="the documented command is bd's: needs a real bd")


@needs_bd
def test_with_a_task_list_here_a_new_practice_project_still_gets_its_own_bd_init(tmp_path):
    # Both in one run: the script skips bd init in the factory, and make-example.sh runs it
    # in the example, so the home folder does gain bd's file. The closing lines must speak
    # of this folder only.
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    (root / ".beads").mkdir()
    done = run_init(root, "--example", "--codex-setup", env=stand_in(home, shims, example=True))
    assert done.returncode == 0, out(done)
    assert (tmp_path / "example/.beads").is_dir()
    assert ".dolt/config_global.json" in home_files(home)
    assert_says_bd_init_did_not_run(done)
    assert "was a separate one" not in done.stdout


OUTSIDE_WITH_A_NEW_EXAMPLE = (
    "outside this folder and ../example, bd wrote only ~/.dolt/config_global.json, and only if that "
    "file was not there yet (bd's usage metrics are off for this command). The bd init in ../example "
    "was a separate one, scripts/make-example.sh's own: it ran first and wrote that project's .beads/.")


def outside_lines(done) -> list[str]:
    return [line for line in codex_setup_lines(done) if line.startswith("outside this folder")]


@needs_bd
def test_a_run_that_makes_the_example_and_the_task_list_names_both_places(tmp_path):
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    done = run_init(root, "--example", "--codex-setup", env=stand_in(home, shims, example=True))
    assert done.returncode == 0, out(done)
    # What the line says, on disk: the example has a task list of its own, made by its own
    # bd init (metadata.json is bd's) and committed there; the home folder has bd's one file.
    example = tmp_path / "example"
    assert (example / ".beads/metadata.json").is_file() and (root / ".beads/metadata.json").is_file()
    first = git_ok(example, "rev-list", "--max-parents=0", "HEAD")
    assert ".beads/metadata.json" in git_ok(example, "show", "--name-only", "--format=", first).split()
    assert home_files(home) == [".dolt/config_global.json"]
    assert outside_lines(done) == [OUTSIDE_WITH_A_NEW_EXAMPLE]


@needs_bd
def test_a_home_that_already_has_bds_file_keeps_it_when_the_example_is_made(tmp_path):
    # The other half of "only if that file was not there yet": neither bd init touches it.
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    config = home / ".dolt/config_global.json"
    config.parent.mkdir(parents=True)
    config.write_text('{"user.name":"Already Here"}')
    os.utime(config, (1_600_000_000, 1_600_000_000))
    done = run_init(root, "--example", "--codex-setup", env=stand_in(home, shims, example=True))
    assert done.returncode == 0, out(done)
    assert (tmp_path / "example/.beads/metadata.json").is_file() and (root / ".beads/metadata.json").is_file()
    assert home_files(home) == [".dolt/config_global.json"]
    assert (config.read_text(), config.stat().st_mtime) == ('{"user.name":"Already Here"}', 1_600_000_000)
    assert outside_lines(done) == [OUTSIDE_WITH_A_NEW_EXAMPLE]


@needs_bd
def test_an_example_made_by_an_earlier_run_leaves_the_outside_line_as_it_was(tmp_path):
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    env = stand_in(home, shims, example=True)
    made = run_init(root, "--example", env=env)
    assert made.returncode == 0, out(made)
    assert not (root / ".beads").exists()
    history = git_ok(tmp_path / "example", "rev-list", "HEAD")
    done = run_init(root, "--example", "--codex-setup", env=env)
    assert done.returncode == 0, out(done)
    assert "is already the practice project; not rewritten" in done.stdout
    assert git_ok(tmp_path / "example", "rev-list", "HEAD") == history
    assert home_files(home) == [".dolt/config_global.json"]
    assert outside_lines(done) == [OUTSIDE_THIS_FOLDER]


@needs_bd
def test_the_documented_bd_init_is_the_flags_form_and_it_succeeds(documented_task_list):
    run = documented_task_list
    assert run["command"] == ["bd", "init", "--prefix", "water-mill", "--skip-hooks", "--skip-agents"]
    assert run["init"].returncode == 0, out(run["init"])


@needs_bd
def test_the_documented_bd_init_writes_only_the_task_list_and_gitignore_lines(documented_task_list):
    root = documented_task_list["root"]
    assert (root / ".beads").is_dir()
    assert documented_task_list["files"], "bd init made no commit"
    assert all(f == ".gitignore" or f.startswith(".beads/") for f in documented_task_list["files"]), \
        documented_task_list["files"]
    for absent in (".codex", ".cursor", ".agents/skills/beads"):
        assert not (root / absent).exists(), absent
    assert git(root, "status", "--short").strip() == ""      # AGENTS.md, CLAUDE.md, settings untouched


@needs_bd
def test_after_the_documented_bd_init_the_starters_make_verify_is_green(documented_task_list):
    gate = documented_task_list["gate"]
    assert gate.returncode == 0, gate.stdout[-3000:] + gate.stderr[-1000:]
    assert "verify: passed" in gate.stdout


@needs_bd
def test_after_the_documented_bd_init_watermill_validate_is_green(documented_task_list):
    done = documented_task_list["validate"]
    assert done.returncode == 0, out(done)
    assert "water-mill: synced files match canon" in done.stdout


# -- plain `bd init` in the factory: told in one sentence, and the way back is the guide's -----


@pytest.fixture(scope="module")
def plain_task_list(tmp_path_factory):
    """A built starter made a git repository, then PLAIN `bd init --prefix water-mill` with the
    REAL bd (it adds a second SessionStart hook, points core.hooksPath at .beads/hooks and
    commits). Then the gate's `guard` step, the block the guide gives to undo it (run as
    written with plain bash), and what must be green after them: `guard`, the
    hook-shape tests, `validate`. The whole starter gate after the undo was run by hand
    (handoff; the flags form's gate is `documented_task_list`), so this carries no second one."""
    base = tmp_path_factory.mktemp("plain-bd-init")
    root, home = build(base), base / "home"
    lend_venv(root)
    bd_only = example_bd(base)[1]
    env = newcomer_env(home, *bd_only, claude=False, BD_DISABLE_METRICS="1", GIT_AUTHOR_NAME="t",
                       GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
                       GIT_COMMITTER_EMAIL="t@example.invalid")

    def sh(*argv, timeout=300):
        return subprocess.run(list(argv), cwd=root, env=env, capture_output=True, text=True, timeout=timeout)

    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "initial"]):
        assert sh("git", *args).returncode == 0
    init = sh("bd", "init", "--prefix", "water-mill")
    before = sh(gate_make(), "guard")
    hooks_path = sh("git", "config", "--local", "--get", "core.hooksPath").stdout.strip()
    undo = guide_block((root / "docs/START-HERE.md").read_text())
    printed = "".join(ln + "\n" for ln in before.stdout.splitlines()[1:])
    done = sh("bash", "-c", undo)  # the guide's block as written, with plain bash
    assert done.returncode == 0, out(done)
    return {"init": init, "before": before, "undo": undo, "printed": printed, "root": root,
            "hooks_path": hooks_path,
            "hooks_after": sh("git", "config", "--local", "--get", "core.hooksPath"),
            "after": sh(gate_make(), "guard"),
            "hook_tests": sh(str(root / ".venv/bin/python"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
                             "tests/test_session_start_hook.py", timeout=600),
            "validate": sh(str(root / ".venv/bin/python"), "bin/watermill", "validate"),
            "status": sh("git", "status", "--short").stdout}


@needs_bd
def test_plain_bd_init_in_the_factory_is_told_in_one_sentence_what_to_type(plain_task_list):
    run = plain_task_list
    assert run["init"].returncode == 0, out(run["init"])
    assert run["before"].returncode != 0, out(run["before"])
    sentence = run["before"].stdout.splitlines()[0]
    assert sentence.startswith("guard: plain `bd init` added a second SessionStart hook")
    assert "bd init --prefix water-mill --skip-hooks --skip-agents" in sentence


@needs_bd
def test_the_commands_the_guide_gives_are_the_ones_the_gate_prints(plain_task_list):
    assert plain_task_list["undo"] and plain_task_list["undo"] == plain_task_list["printed"]


@needs_bd
def test_after_those_commands_the_gate_hook_tests_and_validate_are_green_and_the_task_list_stays(plain_task_list):
    run = plain_task_list
    assert run["after"].returncode == 0 and "guard: ok" in run["after"].stdout, out(run["after"])
    assert run["hook_tests"].returncode == 0, run["hook_tests"].stdout[-2000:]
    assert run["validate"].returncode == 0, out(run["validate"])
    assert "water-mill: synced files match canon" in run["validate"].stdout
    assert (run["root"] / ".beads/config.yaml").is_file() and not (run["root"] / ".beads/hooks").exists()
    assert run["hooks_path"].endswith(".beads/hooks"), run["hooks_path"]  # bd set it; the block removed it
    assert run["hooks_after"].returncode == 1, out(run["hooks_after"])
    assert run["status"].strip() == "", run["status"]


def test_the_flag_runs_exactly_the_two_commands_in_order_with_the_metrics_switch(tmp_path):
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    init_bd, log = recording_bd(tmp_path)
    done = run_init(root, "--no-example", "--codex-setup", env=stand_in(home, shims, INIT_BD=init_bd))
    assert done.returncode == 0, out(done)
    assert log.read_text().splitlines() == [
        "bd init --prefix water-mill --skip-hooks --skip-agents | BD_DISABLE_METRICS=1 | water-mill",
        "bd setup codex | BD_DISABLE_METRICS=1 | water-mill"]
    # a second run: the task list is there, so only bd setup codex
    again = run_init(root, "--no-example", "--codex-setup", env=stand_in(home, shims, INIT_BD=init_bd))
    assert again.returncode == 0, out(again)
    assert log.read_text().splitlines()[2:] == ["bd setup codex | BD_DISABLE_METRICS=1 | water-mill"]


def test_without_the_flag_no_bd_command_runs_not_even_with_agent_codex(tmp_path):
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    init_bd, log = recording_bd(tmp_path)
    for args in (("--no-example",), ("--no-example", "--agent", "codex")):
        done = run_init(root, *args, env=stand_in(home, shims, INIT_BD=init_bd))
        assert done.returncode == 0, out(done)
        assert "codex-setup:" not in done.stdout
    assert not log.exists()
    # --agent codex with the flag does not also say "printed only"
    both = run_init(root, "--no-example", "--agent", "codex", "--codex-setup",
                    env=stand_in(home, shims, INIT_BD=init_bd))
    assert both.returncode == 0, out(both)
    assert "printed only" not in both.stdout and "codex-setup: done" in both.stdout
    closing_make_line(both, "gmake")
    assert [c.split(" |")[0] for c in log.read_text().splitlines()] == [
        "bd init --prefix water-mill --skip-hooks --skip-agents", "bd setup codex"]


def test_an_existing_task_list_is_not_initialised_over(tmp_path):
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    (root / ".beads").mkdir()
    (root / ".beads/mine.txt").write_text("somebody's task list\n")
    init_bd, log = recording_bd(tmp_path)
    done = run_init(root, "--no-example", "--codex-setup", env=stand_in(home, shims, INIT_BD=init_bd))
    assert done.returncode == 0, out(done)
    assert "bd init was NOT run over it" in done.stdout
    assert [c.split(" |")[0] for c in log.read_text().splitlines()] == ["bd setup codex"]
    assert (root / ".beads/mine.txt").read_text() == "somebody's task list\n"


def test_the_flag_says_bd_committed_only_when_this_run_moved_head(tmp_path):
    # bd init commits its files when git has an identity (measured, bd 1.3.4). The script
    # must report what THIS run did: on a second run bd init is skipped, and HEAD still
    # carrying bd's subject from the first is not a commit made now.
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    committing = tmp_path / "committing-bd" / "bd"
    committing.parent.mkdir()
    committing.write_text(f'#!/bin/sh\ncase "$1" in --version) echo "bd version {pin()}"; exit 0 ;;\n'
                          '  init) mkdir -p .beads && git -c user.name=stand-in -c user.email=stand-in@example.invalid '
                          'commit -q --allow-empty -m "bd init: initialize beads issue tracking"; exit $? ;;\n'
                          '  setup) exit 0 ;; esac\nexit 97\n')
    committing.chmod(0o755)
    env = stand_in(home, shims, INIT_BD=str(committing))
    first = run_init(root, "--no-example", "--codex-setup", env=env)
    assert first.returncode == 0, out(first)
    assert "bd (not this script) made a commit just now: bd init: initialize beads issue tracking" in first.stdout
    second = run_init(root, "--no-example", "--codex-setup", env=env)
    assert second.returncode == 0, out(second)
    assert "made a commit" not in second.stdout
    assert "git: this step committed nothing and staged nothing" in second.stdout


def test_a_beads_that_is_not_a_folder_is_a_refusal_and_changes_nothing(tmp_path):
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    (root / ".beads").write_text("not a folder\n")
    init_bd, log = recording_bd(tmp_path)
    before = snapshot(root)
    done = run_init(root, "--no-example", "--codex-setup", env=stand_in(home, shims, INIT_BD=init_bd))
    assert done.returncode == 3, out(done)
    assert "--codex-setup: .beads exists here and is not a folder" in done.stderr
    assert "refused: nothing was changed" in done.stderr
    assert snapshot(root) == before and not log.exists()
    # and a missing bd refuses the flag like anything else, before a thing is changed
    gone = run_init(root, "--no-example", "--codex-setup",
                    env=newcomer_env(home, INIT_BD="no-such-bd-for-this-test"))
    assert gone.returncode == 3 and "bd is not installed" in gone.stderr


def test_a_red_gate_runs_no_bd_command_even_with_the_flag(tmp_path):
    root = build(tmp_path)
    (root / "tests/test_planted_red.py").write_text("import os\n")
    lend_venv(root)
    init_bd, log = recording_bd(tmp_path)
    done = run_init(root, "--no-example", "--codex-setup", env=newcomer_env(tmp_path / "home", INIT_BD=init_bd))
    assert done.returncode == 1, out(done)
    assert not log.exists() and not (root / ".beads").exists()


def test_a_failing_bd_setup_exits_1_with_its_output(tmp_path):
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    failing = tmp_path / "failing-bd" / "bd"
    failing.parent.mkdir()
    failing.write_text(f'#!/bin/sh\ncase "$1" in --version) echo "bd version {pin()}"; exit 0 ;; '
                       'init) exit 0 ;; esac\necho "bd: setup went wrong" >&2\nexit 5\n')
    failing.chmod(0o755)
    done = run_init(root, "--no-example", "--codex-setup", env=stand_in(home, shims, INIT_BD=str(failing)))
    assert done.returncode == 1, out(done)
    assert "bd: setup went wrong" in out(done) and "failed part-way at: bd setup codex" in done.stderr
    assert "codex-setup: done" not in done.stdout


# -- refusals: exit 3, nothing changed --------------------------------------------


def test_a_missing_bd_exits_3_and_changes_nothing(tmp_path):
    root = build(tmp_path)
    before = snapshot(root)
    done = run_init(root, env=newcomer_env(tmp_path / "home", INIT_BD="no-such-bd-for-this-test"))
    assert done.returncode == 3, out(done)
    assert "refused: nothing was changed" in done.stderr
    assert "bd is not installed" in done.stderr
    # the command of the workflow's install step (tests/test_bd_install_command.py pins the wording)
    assert f'env -u CI npm install -g --allow-scripts=@beads/bd "@beads/bd@{pin()}"' in done.stderr
    assert "bd --version" in done.stderr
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
    for tool in ("git", "bash", "sed", "grep", "head", "tr", "cat", "ls", "dirname", "basename",
                 "mktemp", "rm", "python3", "uname", "env", "gh", "awk"):
        found = shutil.which(tool, path=base_path())
        if found:
            (tools / tool).symlink_to(found)
    env = newcomer_env(tmp_path / "home", INIT_BD=stand_in_bd(tmp_path))
    env["PATH"] = os.pathsep.join([str(shims), str(tools), str(stand_in_claude(tmp_path))])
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
    done = run_init(root, "--example", env=newcomer_env(tmp_path / "home", INIT_BD=stand_in_bd(tmp_path)))
    assert done.returncode == 3, out(done)
    assert "is not empty and is not the practice project" in done.stderr
    assert snapshot(root) == before
    assert snapshot(tmp_path / "example") == mine


# -- a red gate: exit 1, the gate's own output --------------------------------------


def test_a_red_gate_exits_1_shows_the_gates_output_and_goes_no_further(tmp_path):
    root = build(tmp_path)
    # A real lint failure: the gate's second step, so the real gate is red in seconds.
    (root / "tests/test_planted_red.py").write_text("import os\n")
    lend_venv(root)
    done = run_init(root, "--example", env=newcomer_env(tmp_path / "home", INIT_BD=stand_in_bd(tmp_path)))
    assert done.returncode == 1, out(done)
    assert "F401" in out(done) and "test_planted_red.py" in out(done)     # ruff's own words
    assert "failed part-way at: the gate" in done.stderr
    assert "gate: green" not in done.stdout
    assert not (tmp_path / "example").exists()                              # nothing after the gate ran
    assert "next:" not in done.stdout


# -- which make ---------------------------------------------------------------------


def keep_make_examples_output(root: Path) -> Path:
    """Put a pass-through in front of the starter's make-example.sh which also copies what
    the real script prints to $SEEN: init.sh shows only part of it."""
    real = root / "scripts/make-example.sh"
    real.rename(real.with_name("make-example.real.sh"))
    real.write_text('#!/usr/bin/env bash\n'
                    'bash "$(dirname "$0")/make-example.real.sh" "$@" | tee "$SEEN"\n'
                    'exit "${PIPESTATUS[0]}"\n')
    return root.parent / "make-example.out"


def test_an_old_make_first_on_path_and_gmake_good_runs_gmake_and_says_gmake(tmp_path):
    root = build(tmp_path)
    shims, log = tmp_path / "shims", tmp_path / "shim.log"
    shim(shims, "make", "3.81")
    shim(shims, "gmake", "4.4.1")
    seen = keep_make_examples_output(root)
    done = run_init(root, "--example", env=stand_in(tmp_path / "home", shims, example=True,
                                                    SHIM_LOG=str(log), SEEN=str(seen)))
    assert done.returncode == 0, out(done)
    text = done.stdout
    # make-example.sh was told the chosen make; init.sh still does not repeat its line mid-run
    assert seen.read_text().splitlines()[-1].endswith("&& gmake verify, then read README.md")
    assert "make-example: next:" not in text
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
    # and it says so, on success too: the PATH make is older than the one it chose
    assert "with the make on your PATH (3.81), not gmake" in text


def test_the_path_make_is_used_when_there_is_no_gmake_and_it_is_good(tmp_path):
    root = build(tmp_path)
    shims, log = tmp_path / "shims", tmp_path / "shim.log"
    shim(shims, "make", "4.3")
    shim(shims, "gmake", "3.81")      # an old gmake is passed over, and said so
    done = run_init(root, "--no-example", "--agent", "codex",
                    env=stand_in(tmp_path / "home", shims, SHIM_LOG=str(log)))
    assert done.returncode == 0, out(done)
    assert "ok    make 4.3" in done.stdout
    closing_make_line(done, "make")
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
    done = run_init(root, "--no-example", env=stand_in(tmp_path / "home", shims))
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
    done = run_init(root, env=stand_in(home, shims))   # no flag, no keyboard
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
                    env=stand_in(home, shims))
    assert done.returncode == 0, out(done)
    lines = [line for line in done.stdout.splitlines() if line.startswith("init: codex:")]
    text = "\n".join(lines)
    assert "printed only: this script performs none of these steps" in text
    assert "nobody has run any of them in Codex" in text
    assert "bd setup codex edits AGENTS.md" in text           # why it is printed, not performed
    assert "bd init --prefix water-mill --skip-hooks --skip-agents" in text and "bd setup codex" in text
    assert "to be tried" in text and "[help]" in text and "observed with bd" in text
    assert not re.search(r"works?\s+in\s+Codex", done.stdout, re.I)
    # the printed Make form runs as typed; no project is registered and there is no
    # codex command here, and it still passes, as the line says: it checked nothing
    typed = subprocess.run(closing_make_line(done, "gmake"), cwd=root, env=stand_in(home, shims),
                           capture_output=True, text=True)
    assert typed.returncode == 0, out(typed)
    assert "tooling" not in typed.stdout and "REFUSE" not in typed.stdout, typed.stdout
    # printed, not performed: nothing of bd's or Codex's was written, in the folder or in the home
    for gone in (".beads", ".codex", ".agents/skills/beads", ".dolt"):
        assert not (root / gone).exists(), gone
    assert (root / "AGENTS.md").read_bytes() == agents_before
    assert not (home / ".dolt").exists() and not (home / ".codex").exists()
    # without --agent codex, no Codex text at all
    quiet = run_init(root, "--no-example", env=stand_in(home, shims))
    assert "codex:" not in quiet.stdout


def test_the_closing_make_line_checks_the_registered_practice_project_for_codex(
        tmp_path, monkeypatch):
    monkeypatch.delenv("BD_DISABLE_METRICS", raising=False)
    root = build(tmp_path)
    shims = good_shims(tmp_path / "shims")
    home = tmp_path / "home"
    env = stand_in(home, shims, example=True, codex=True, claude=False)
    done = run_init(root, "--example", "--agent", "codex", env=env)
    assert done.returncode == 0, out(done)
    typed = subprocess.run(closing_make_line(done, "gmake"), cwd=root,
                           env=env | {"BD_DISABLE_METRICS": "1"}, capture_output=True, text=True)
    assert not (home / ".config/bd").exists()  # where bd records a call with metrics on
    assert typed.returncode == 0, out(typed)
    assert "\nexample\n" in typed.stdout and "tooling" in typed.stdout, typed.stdout
    assert "The baseline gate was not run" in typed.stdout


@pytest.mark.parametrize(("answer", "made"), [("n", False), ("y", True)])
def test_at_a_keyboard_it_asks_before_making_the_practice_project(tmp_path, answer, made):
    root = build(tmp_path)
    shims = good_shims(tmp_path / "shims")
    env = stand_in(tmp_path / "home", shims, example=made)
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


# -- failures part-way: exit 1, and what a rerun does ----------------------------------


def test_a_red_install_exits_1_with_its_output_and_runs_no_gate(tmp_path):
    root = build(tmp_path)
    shims, log = good_shims(tmp_path / "shims"), tmp_path / "shim.log"
    done = run_init(root, "--example", env=stand_in(tmp_path / "home", shims, SHIM_INSTALL="red",
                                                    SHIM_LOG=str(log)))
    assert done.returncode == 1, out(done)
    assert "pip could not reach the index" in out(done)                       # the install's own words
    assert "failed part-way at: install (gmake install)" in done.stderr
    assert "gmake verify" not in log.read_text() and not (tmp_path / "example").exists()


def test_a_red_line_for_the_factory_in_validate_stops_the_run(tmp_path):
    root = build(tmp_path)
    # Drift in the factory's own synced files: `validate example` prints a DIFFER line for
    # water-mill although the local sync left the example matching canon. It exits 1.
    agent = root / ".claude/agents/sluice.md"
    agent.write_text(agent.read_text() + "\nedited by hand, not in canon/\n")
    done = run_init(root, "--example", env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims"),
                                                    example=True))
    assert done.returncode == 1, out(done)
    assert "water-mill: synced files DIFFER from canon" in out(done)
    assert "failed part-way at: watermill validate example" in done.stderr
    assert "the DIFFER line is expected" not in done.stdout and "done." not in done.stdout


def _fail_make_example(tmp_path: Path) -> tuple[Path, Path, Path]:
    """A first run whose make-example.sh stops at `bd init`, after writing its files:
    the stand-in bd refuses `init` (exit 97) as it refuses all work."""
    root, shims, home = build(tmp_path), good_shims(tmp_path / "shims"), tmp_path / "home"
    done = run_init(root, "--example", env=stand_in(home, shims))
    assert done.returncode == 1, out(done)
    assert "failed part-way at: scripts/make-example.sh ../example" in done.stderr
    assert "stand-in bd: refused 'init" in out(done)
    assert (tmp_path / "example/watermill.yaml").is_file()                   # it was part-way
    return root, shims, home


def test_a_failing_make_example_exits_1_and_a_rerun_refuses_the_partial_example(tmp_path):
    root, shims, home = _fail_make_example(tmp_path)
    # A rerun does not take the partial example for the finished one: exit 3, unchanged.
    before, partial = snapshot(root), snapshot(tmp_path / "example")
    again = run_init(root, "--example", env=stand_in(home, shims))
    assert again.returncode == 3, out(again)
    assert "holds a partial practice project" in again.stderr
    assert snapshot(root) == before and snapshot(tmp_path / "example") == partial


def test_after_a_failing_make_example_deleting_it_and_running_again_finishes(tmp_path):
    root, shims, home = _fail_make_example(tmp_path)
    shutil.rmtree(tmp_path / "example")                       # what the refusal says to do
    third = run_init(root, "--example", env=stand_in(home, shims, example=True))
    assert third.returncode == 0, out(third)
    assert "doctor passed" in third.stdout


def test_an_example_registered_at_another_path_is_refused_and_nothing_changes(tmp_path):
    root = build(tmp_path)
    (tmp_path / "elsewhere").mkdir()
    registry = root / "projects.yaml"
    registry.write_text(registry.read_text().replace(
        "projects: []", "projects:\n  - name: example\n    path: ../elsewhere"))
    assert "../elsewhere" in registry.read_text()
    before = snapshot(root)
    done = run_init(root, "--example", env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims")))
    assert done.returncode == 3, out(done)
    assert "a project named example is already registered, at ../elsewhere" in done.stderr
    assert snapshot(root) == before and not (tmp_path / "example").exists()


def test_a_folder_whose_path_has_a_space_runs_through_without_the_example(tmp_path):
    root = build(tmp_path / "my code")
    done = run_init(root, "--no-example", env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims")))
    assert done.returncode == 0, out(done)
    assert f"first run in {root.resolve()}" in done.stdout and "done." in done.stdout
    assert (root / ".git").is_dir()


def test_a_folder_whose_path_has_a_space_runs_through(tmp_path):
    root = build(tmp_path / "my code")
    done = run_init(root, "--example", env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims"),
                                                    example=True))
    assert done.returncode == 0, out(done)
    assert (tmp_path / "my code/example/.git").is_dir()
    assert "doctor passed" in done.stdout
    assert "path: ../example" in (root / "projects.yaml").read_text()


# -- the own copy: the guide's duplicate commands, as written (water-mill-8p2) --------


def test_the_duplicate_commands_as_written_make_a_copy_whose_first_run_exits_0(tmp_path):
    """A local bare repository stands in for GitHub twice: the starter's address and the
    new empty repository of the reader's own. The commands are read out of the guide's
    own text (the block with `git clone --bare`), so a change to them is a change here."""
    starter_tree = build(tmp_path / "src", "water-mill")
    ident = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    git_ok(starter_tree, "init", "-q", "-b", "main")
    git_ok(starter_tree, "add", "-A")
    git_ok(starter_tree, *ident, "commit", "-q", "-m", "the starter")
    starter_url = tmp_path / "hosted" / "starter.git"
    starter_url.parent.mkdir()
    git_ok(tmp_path, "clone", "-q", "--bare", str(starter_tree), str(starter_url))
    your_copy = tmp_path / "hosted" / "yours.git"
    git_ok(tmp_path, "init", "-q", "--bare", "-b", "main", str(your_copy))  # GitHub's new repository: main

    guide = (REPO_ROOT / "starter/files/docs/START-HERE.md").read_text()
    script = duplicate_commands(guide)  # the fenced block only, fence lines excluded
    assert script, "START-HERE has no fenced block with `git clone --bare`"
    script = script.replace("<starter-url>", str(starter_url)).replace("<your-copy>", str(your_copy))
    work = tmp_path / "work"
    work.mkdir()
    env = stand_in(tmp_path / "home", good_shims(tmp_path / "shims"))
    made = subprocess.run(["bash", "-e", "-c", script], cwd=work, env=env, capture_output=True,
                          text=True, timeout=120)
    assert made.returncode == 0, out(made)
    mine = work / "water-mill"
    assert not (work / "water-mill-original.git").exists(), "the temporary copy was not deleted"
    # The history came with it: the same commits as the starter, in a repository of its own.
    head = git_ok(starter_tree, "rev-parse", "HEAD")
    assert re.fullmatch(r"[0-9a-f]{40}", head), head
    assert git_ok(mine, "rev-parse", "HEAD") == head
    assert git_ok(mine, "remote", "get-url", "origin") == str(your_copy)

    done = run_init(mine, "--no-example", env=env)
    assert done.returncode == 0, out(done)
    assert "done." in done.stdout and "your own copy of the starter" in done.stdout


# -- the practice project needs `claude` on PATH (doctor's tooling check) --------------


def test_no_child_finds_bd_claude_or_codex_unless_a_test_puts_it_there(tmp_path):
    # The guard against finding CI's missing tools on this machine: built from a
    # runner's PATH, a child finds none of the three, whatever is installed here.
    bare = newcomer_env(tmp_path / "home", claude=False)["PATH"]
    for name in AGENTS_AND_BD:
        assert shutil.which(name, path=bare) is None, name
    usual = stand_in(tmp_path / "home", good_shims(tmp_path / "shims"))
    assert shutil.which("bd", path=usual["PATH"]) is None          # the strict stand-in is INIT_BD only
    assert Path(usual["INIT_BD"]).parent.name == "stand-in-bd"
    assert Path(shutil.which("claude", path=usual["PATH"])).parent == stand_in_claude(tmp_path)
    assert shutil.which("codex", path=usual["PATH"]) is None


@pytest.mark.parametrize("agent", ["claude", "codex"])
def test_example_without_the_agent_on_path_is_refused_and_nothing_changes(tmp_path, agent):
    root = build(tmp_path)
    before = snapshot(root)
    done = run_init(root, "--example", "--agent", agent,
                    env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims"), claude=False))
    assert done.returncode == 3, out(done)
    assert "refused: nothing was changed" in done.stderr
    assert f"watermill doctor, refuses without the {agent} command on PATH" in done.stderr
    assert "--no-example, which runs everything else" in done.stderr
    assert "out of scope" not in done.stderr and "not settled" not in done.stderr
    assert not re.search(r"works?\s+in\s+Codex", out(done), re.I)
    assert snapshot(root) == before and not (tmp_path / "example").exists()
    assert not (root / ".git").exists() and not (root / ".venv").exists()


def test_example_with_only_codex_and_no_agent_flag_names_the_flag_and_changes_nothing(tmp_path):
    # The script does not guess the agent: it refuses, and says the one flag that works.
    root = build(tmp_path)
    before = snapshot(root)
    done = run_init(root, "--example",
                    env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims"), claude=False, codex=True))
    assert done.returncode == 3, out(done)
    assert "Run with --agent codex --example (Codex is on PATH)" in done.stderr
    assert "refuses without the claude command on PATH" in done.stderr
    assert snapshot(root) == before and not (tmp_path / "example").exists()


def test_with_neither_agent_on_path_the_refusal_does_not_point_at_codex(tmp_path):
    root = build(tmp_path)
    done = run_init(root, "--example",
                    env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims"), claude=False))
    assert done.returncode == 3, out(done)
    assert "Install Claude Code" in done.stderr
    assert "Codex is on PATH" not in done.stderr


def test_only_codex_on_path_with_agent_codex_reaches_a_passing_doctor(tmp_path, monkeypatch):
    monkeypatch.delenv("BD_DISABLE_METRICS", raising=False)
    root = build(tmp_path)
    shims = tmp_path / "shims"
    shim(shims, "make", "3.81")
    shim(shims, "gmake", "4.4.1")
    home = tmp_path / "home"
    env = stand_in(home, shims, example=True, claude=False, codex=True)
    assert shutil.which("claude", path=env["PATH"]) is None
    done = run_init(root, "--example", "--agent", "codex", env=env)
    assert done.returncode == 0, out(done)
    text = done.stdout
    assert "doctor example --gate --agent codex" in text
    assert "doctor passed" in text and "REFUSE" not in text
    assert "doctor only looked for codex on PATH; it did not run it" in text
    assert "has no adapter for codex" in text
    assert "not settled" not in text and "out of scope" not in text
    assert not re.search(r"works?\s+(fine\s+|well\s+)?in\s+Codex", text, re.I)
    # the command the script tells a Codex user to type is the one that passes
    by_hand = env | {"BD_DISABLE_METRICS": "1"}  # no script here to set it for these two
    again = subprocess.run([str(root / ".venv/bin/python"), "bin/watermill", "doctor", "example", "--gate",
                            "--agent", "codex"], cwd=root, env=by_hand, capture_output=True, text=True)
    assert again.returncode == 0, out(again)
    plain = subprocess.run([str(root / ".venv/bin/python"), "bin/watermill", "doctor", "example"],
                           cwd=root, env=by_hand, capture_output=True, text=True)
    assert plain.returncode == 3 and "missing: claude" in plain.stdout
    assert not (home / ".config/bd").exists()  # where bd records a call with metrics on


def test_at_a_keyboard_with_only_codex_and_no_flag_the_example_is_not_offered_and_names_the_flag(tmp_path):
    root = build(tmp_path)
    env = stand_in(tmp_path / "home", good_shims(tmp_path / "shims"), claude=False, codex=True)
    master, slave = pty.openpty()
    try:
        done = subprocess.run(["bash", str(root / "scripts/init.sh")], cwd=root, env=env, stdin=slave,
                              capture_output=True, text=True, timeout=300)
    finally:
        os.close(slave)
        os.close(master)
    assert done.returncode == 0, out(done)
    assert "[Y/n]" not in done.stdout
    assert "codex is on PATH: if Codex is the agent you work in, run with --agent codex --example" in done.stdout
    assert "run this with --agent codex" in done.stdout
    assert not (tmp_path / "example").exists()


def test_at_a_keyboard_without_claude_the_example_is_not_offered_and_the_rest_runs(tmp_path):
    root = build(tmp_path)
    env = stand_in(tmp_path / "home", good_shims(tmp_path / "shims"), claude=False)
    master, slave = pty.openpty()
    try:
        done = subprocess.run(["bash", str(root / "scripts/init.sh")], cwd=root, env=env, stdin=slave,
                              capture_output=True, text=True, timeout=300)
    finally:
        os.close(slave)
        os.close(master)
    assert done.returncode == 0, out(done)
    assert "[Y/n]" not in done.stdout
    assert "no practice project offered: the practice project's last check, watermill doctor" in done.stdout
    assert "Codex is on PATH" not in done.stdout and "--agent codex" not in done.stdout
    assert "done." in done.stdout and not (tmp_path / "example").exists()


def test_a_doctor_refusal_that_is_not_the_gate_does_not_blame_make(tmp_path):
    root = build(tmp_path)
    shims = tmp_path / "shims"
    shim(shims, "make", "3.81")
    shim(shims, "gmake", "4.4.1")
    home = tmp_path / "home"
    first = run_init(root, "--example", env=stand_in(home, shims, example=True))
    assert first.returncode == 0, out(first)
    (tmp_path / "example/left-behind.txt").write_text("untracked\n")   # doctor: clean tree
    done = run_init(root, "--example", env=stand_in(home, shims, example=True))
    assert done.returncode == 1, out(done)
    assert "REFUSE] clean tree" in done.stdout
    assert "Its REFUSE line above says which check" in done.stderr
    assert "make on your PATH" not in done.stderr and "brew info make" not in done.stderr


# -- the closing Codex lines name `doctor example` only when it is registered ------------


def codex_lines(done) -> list[str]:
    return [line.removeprefix("init: codex:").strip()
            for line in done.stdout.splitlines() if line.startswith("init: codex:")]


DOCTOR_EXAMPLE_LINES = [
    "the practice project's check, watermill doctor, looks for the command named by --agent. With only Codex, type it as",
    "./bin/watermill doctor example --gate --agent codex (without --agent it looks for claude). "
    "It only looks for codex on PATH; it does not run it.",
]
TO_A_PROJECT_OF_YOUR_OWN = [
    "watermill doctor looks for the command named by --agent. For a project of your own, once watermill add has "
    "registered it, with only Codex type:",
    "./bin/watermill doctor <name> --gate --agent codex (without --agent it looks for claude). "
    "It only looks for codex on PATH; it does not run it.",
]
NOT_REGISTERED = ("no practice project is registered here (./bin/watermill projects lists none named example), "
                  "so there is no practice project to check yet.")
NOT_LISTED = ("./bin/watermill projects could not list the registered projects (run it to see why), "
              "so no practice project check is named here.")


def register(root: Path, entries: str) -> None:
    registry = root / "projects.yaml"
    assert "projects: []" in registry.read_text()
    registry.write_text(registry.read_text().replace("projects: []", entries))


@pytest.mark.parametrize(("entries", "said"), [
    ("projects: []", NOT_REGISTERED),
    ("projects:\n  - name: myexample\n    path: ../mine", NOT_REGISTERED),
    ("projects:\n  - name: example\n    path: [", NOT_LISTED),
], ids=["nothing-registered", "another-project", "registry-unreadable"])
def test_without_a_registered_practice_project_no_doctor_example_is_printed(tmp_path, entries, said):
    root = build(tmp_path)
    register(root, entries)
    done = run_init(root, "--no-example", "--agent", "codex",
                    env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims")))
    assert done.returncode == 0, out(done)
    assert "doctor example" not in done.stdout
    lines = codex_lines(done)
    assert lines[-4:-1] == [said, *TO_A_PROJECT_OF_YOUR_OWN], lines
    closing_make_line(done, "gmake")


@pytest.mark.parametrize("entry", ["path: ../gone", "path: ../gone\n    enabled: false"],
                         ids=["folder-gone", "disabled"])
def test_a_registered_practice_project_that_projects_flags_is_still_named(tmp_path, entry):
    # `projects` writes "example  [MISSING, ...]" or "[disabled, ...]": registered all the same.
    root = build(tmp_path)
    register(root, f"projects:\n  - name: example\n    {entry}")
    done = run_init(root, "--no-example", "--agent", "codex",
                    env=stand_in(tmp_path / "home", good_shims(tmp_path / "shims")))
    assert done.returncode == 0, out(done)
    assert codex_lines(done)[-3:-1] == DOCTOR_EXAMPLE_LINES


def test_a_later_run_without_example_still_names_the_registered_practice_project(tmp_path):
    root = build(tmp_path)
    env = stand_in(tmp_path / "home", good_shims(tmp_path / "shims"), example=True, codex=True, claude=False)
    first = run_init(root, "--example", "--agent", "codex", env=env)
    assert first.returncode == 0, out(first)
    later = run_init(root, "--no-example", "--agent", "codex", env=env)
    assert later.returncode == 0, out(later)
    for done in (first, later):
        assert codex_lines(done)[-3:-1] == DOCTOR_EXAMPLE_LINES
