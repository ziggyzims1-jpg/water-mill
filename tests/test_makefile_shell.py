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
        ["make", "-s", *extra, "-f", str(_wrapper(tmp_path)), "print-flags"],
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
        ["make", *args], cwd=tmp_path, capture_output=True, text=True, timeout=60, env=env,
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
        ["make", "--version"], capture_output=True, text=True, check=True, timeout=60,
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
        proc = subprocess.run(["make", "-s", "help"], cwd=REPO, env=env, stdin=a,
                              capture_output=True, text=True, timeout=60)
    finally:
        a.close()
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "unbound variable" not in proc.stderr
