"""The Makefile's recipe shell must not read the system bashrc.

Recipes run under `bash -eu`. Bash reads /etc/bash.bashrc even for a
non-interactive shell when its stdin is a socket and SHLVL is unset or 0 (the
"run by a remote shell daemon" rule), which is how an agent's tool shell can
look. Debian-style bashrc files then expand an unset `$PS1` on their first
line, `-u` turns that into an error, and a recipe fails on code that is fine:
in claudiverse the first `make install && make verify` of two crew runs
failed in `guard` this way and passed on a rerun (2026-10-27). `--norc` in
.SHELLFLAGS keeps the recipe shell from reading any startup file.
"""

from __future__ import annotations

import os
import re
import socket
import subprocess
from pathlib import Path

from gate_make import VARIABLE, gate_make

REPO = Path(__file__).resolve().parent.parent


def _wrapper(tmp_path):
    """A makefile that includes the real one and adds a target printing the flags.

    `make --eval` would do it in one line but only exists from GNU Make 3.82,
    and the check that the Makefile is not run by an older make must itself run
    on every make the Makefile accepts.
    """
    wrapper = tmp_path / "flags.mk"
    wrapper.write_text(f"include {REPO / 'Makefile'}\nprint-flags: ; @echo '$(.SHELLFLAGS)'\n")
    return wrapper


def _shellflags(tmp_path, *extra, env=None):
    return subprocess.run(
        [gate_make(), "-s", *extra, "-f", str(_wrapper(tmp_path)), "print-flags"],
        cwd=REPO, capture_output=True, text=True, check=True, timeout=60, env=env,
    ).stdout.split()


def _make_in_empty_dir(tmp_path, *args, env_extra=None):
    """Run the real Makefile, copied into an empty directory, as a top-level make.

    Empty, so that a recipe which did run (`guard` above all) would print. Not
    under `make verify`'s own flags: a nested make prints "Entering directory"
    lines on stdout, which are not a recipe having run.
    """
    (tmp_path / "Makefile").write_text((REPO / "Makefile").read_text())
    env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS")}
    env.update(env_extra or {})
    return subprocess.run(
        [gate_make(), *args], cwd=tmp_path, capture_output=True, text=True, timeout=60, env=env,
    )


def _assert_refused(proc, version, what):
    assert proc.returncode != 0, what
    assert proc.stdout == "", f"a recipe ran for {what}: {proc.stdout}"
    for needed in ("GNU Make 3.82 or newer", f"this is {version}.", "brew install make",
                   "gmake verify"):
        assert needed in proc.stderr, (what, needed, proc.stderr)


def test_the_installed_make_passes_the_version_check(tmp_path):
    # The wrapper includes the real Makefile; it only gets as far as printing
    # when the check at the top of the Makefile let this make through.
    assert "-eu" in _shellflags(tmp_path)


def test_a_make_without_the_3_82_feature_is_refused_naming_its_own_version(tmp_path):
    # The branch that protects a Mac: no `undefine` in .FEATURES. Emptying
    # .FEATURES on the command line is how a make that has it is made to look
    # like one that does not; the version named must be the running make's own.
    version = subprocess.run(
        [gate_make(), "--version"], capture_output=True, text=True, check=True, timeout=60,
    ).stdout.splitlines()[0].split()[-1]
    for target in ("verify", "help"):
        proc = _make_in_empty_dir(tmp_path, "FAKE_OLD_MAKE_VERSION=", ".FEATURES=", target)
        _assert_refused(proc, version, target)


def test_an_old_make_is_refused_before_any_recipe_runs(tmp_path):
    # A real 3.81 cannot be had here, so the old-version condition is simulated
    # through FAKE_OLD_MAKE_VERSION, and everything after it is real.
    for args in (("verify",), ("help",), ("install",), ("-n", "verify"), ()):
        proc = _make_in_empty_dir(tmp_path, "FAKE_OLD_MAKE_VERSION=3.81", *args)
        _assert_refused(proc, "3.81", args)


def _check_variable():
    # The variable the refusal names, read from the Makefile so that renaming
    # it cannot leave these tests probing a name nothing reads.
    return re.search(r"this is \$\((\w+)\)", (REPO / "Makefile").read_text()).group(1)


def test_the_check_cannot_be_switched_off_from_outside(tmp_path):
    # The check's own variable is `override`: neither the command line,
    # MAKEFLAGS, nor `make -e` with the environment can empty it once an old
    # make has been detected.
    var = _check_variable()
    attempts = {
        "command line": ([f"{var}="], {}),
        "MAKEFLAGS": ([], {"MAKEFLAGS": f"{var}="}),
        "make -e": (["-e"], {var: ""}),
    }
    for what, (args, env_extra) in attempts.items():
        proc = _make_in_empty_dir(
            tmp_path, "FAKE_OLD_MAKE_VERSION=3.81", *args, "help", env_extra=env_extra,
        )
        _assert_refused(proc, "3.81", what)


def test_a_stray_variable_does_not_refuse_a_good_make(tmp_path):
    # The other direction: a value left in the environment must not make the
    # check refuse a make that has what the Makefile needs.
    env = {**os.environ, _check_variable(): "1"}
    assert "-eu" in _shellflags(tmp_path, env=env)
    assert "-eu" in _shellflags(tmp_path, "-e", env=env)
    assert "-eu" in _shellflags(tmp_path, "FAKE_OLD_MAKE_VERSION=")


def test_recipes_ignore_the_system_bashrc_when_stdin_is_a_socket(tmp_path):
    # A bashrc that fails under -u, as the container's /etc/bash.bashrc does.
    # BASH_ENV cannot stand in for it (bash reads BASH_ENV whatever the
    # flags), so the check is on the flags themselves: --norc must be there.
    flags = _shellflags(tmp_path)
    assert "--norc" in flags, f".SHELLFLAGS lacks --norc: {flags}"

    # And the behaviour, where the system bashrc exists and breaks under -u.
    bashrc = Path("/etc/bash.bashrc")
    if not bashrc.exists() or "$PS1" not in bashrc.read_text(errors="ignore"):
        return
    env = {k: v for k, v in os.environ.items() if k not in ("SHLVL", "PS1")}
    a, _b = socket.socketpair()
    try:
        proc = subprocess.run([gate_make(), "-s", "help"], cwd=REPO, env=env, stdin=a,
                              capture_output=True, text=True, timeout=60)
    finally:
        a.close()
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "unbound variable" not in proc.stderr


# -- the make that runs the gate is the make the tests run ---------------------


_ON_PURPOSE = "# the PATH make, on purpose"


def _runs_make_by_name(text):
    # An argv list whose first item is the bare name make takes whatever make
    # is first on PATH. A line saying it means that is let through.
    return [hit for line in text.splitlines() if _ON_PURPOSE not in line
            for hit in re.findall(r"""\[\s*["']make["']""", line)]


def test_no_test_runs_make_by_name():
    # On a Mac the PATH `make` is the 3.81 the Makefile refuses, even under
    # `gmake verify`; a test that ran it by name would fail there and only there.
    found = {p.name: hits for p in sorted((REPO / "tests").glob("*.py"))
             if (hits := _runs_make_by_name(p.read_text()))}
    assert found == {}, f"run gate_make() (tests/gate_make.py) instead: {found}"
    assert _runs_make_by_name('subprocess.run(["make", "verify"])')  # the PATH make, on purpose
    assert _runs_make_by_name("run([ 'make', 'verify'])")  # the PATH make, on purpose
    assert not _runs_make_by_name('shutil.which("make")')


def test_under_gmake_the_tests_that_run_make_pass_with_an_old_make_first_on_path(tmp_path):
    # The Mac after `brew install make`: `make` on PATH is refused as old,
    # `gmake` is a good one, and the gate is started as `gmake`. Simulated on
    # this machine's make (no real 3.81 here): the stand-in `make` forces the
    # refusal. Every test file that runs a make is run under that gate, minus
    # this test itself.
    real = os.path.realpath(gate_make())
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    old = bin_dir / "make"
    old.write_text(f'#!/bin/sh\nexec "{real}" FAKE_OLD_MAKE_VERSION=3.81 "$@"\n')
    old.chmod(0o755)
    (bin_dir / "gmake").symlink_to(real)
    me = f"tests/{Path(__file__).name}::{test_under_gmake_the_tests_that_run_make_pass_with_an_old_make_first_on_path.__name__}"
    files = sorted(f"tests/{p.name}" for p in (REPO / "tests").glob("test_*.py")
                   if "gate_make()" in p.read_text())
    assert f"tests/{Path(__file__).name}" in files and "tests/test_make_example.py" in files
    env = {k: v for k, v in os.environ.items()
           if k not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", VARIABLE)}
    env["PATH"] = f"{bin_dir}{os.pathsep}{env.get('PATH', '')}"
    env["STANDIN_PYTEST_ARGS"] = " ".join(
        ["-q", "-p", "no:cacheprovider", "--deselect", me, *files])

    old_make = subprocess.run(["make", "-C", str(REPO), "help"], env=env,  # the PATH make, on purpose
                              capture_output=True, text=True, timeout=60)
    assert old_make.returncode != 0 and "this is 3.81." in old_make.stderr, old_make.stderr

    wrapper = tmp_path / "standin.mk"
    wrapper.write_text(f"include {REPO / 'Makefile'}\n"
                       "standin-tests: ; $(VENV_PY) -m pytest $$STANDIN_PYTEST_ARGS\n")
    proc = subprocess.run(["gmake", "-s", "-f", str(wrapper), "standin-tests"], cwd=REPO,
                          env=env, capture_output=True, text=True, timeout=600)
    assert proc.returncode == 0, proc.stdout[-4000:] + proc.stderr[-2000:]
    assert " passed" in proc.stdout and "failed" not in proc.stdout, proc.stdout[-2000:]


def test_outside_make_the_tests_prefer_gmake_to_the_path_make(tmp_path, monkeypatch):
    # A bare `pytest` on that Mac: no WATERMILL_MAKE, `make` is 3.81, `gmake`
    # is Homebrew's. Inside the gate, the gate's own make wins over both.
    for name in ("make", "gmake"):
        (tmp_path / name).write_text("#!/bin/sh\n")
        (tmp_path / name).chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.delenv(VARIABLE, raising=False)
    assert gate_make() == str(tmp_path / "gmake")
    (tmp_path / "gmake").unlink()
    assert gate_make() == str(tmp_path / "make")
    monkeypatch.setenv(VARIABLE, "/the/gate/make")
    assert gate_make() == "/the/gate/make"
