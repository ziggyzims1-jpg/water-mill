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


def _shellflags(tmp_path):
    return subprocess.run(
        ["make", "-s", "-f", str(_wrapper(tmp_path)), "print-flags"],
        cwd=REPO, capture_output=True, text=True, check=True,
    ).stdout.split()


def test_the_installed_make_passes_the_version_check(tmp_path):
    # The wrapper includes the real Makefile; it only gets as far as printing
    # when the check at the top of the Makefile let this make through.
    assert "-eu" in _shellflags(tmp_path)


def test_an_old_make_is_refused_before_any_recipe_runs(tmp_path):
    # A real 3.81 cannot be had here, so the old-version condition is simulated
    # through the variable the check reads, and everything after it is real.
    # Run in an empty directory: if a recipe did run, `guard` would print.
    makefile = tmp_path / "Makefile"
    makefile.write_text((REPO / "Makefile").read_text())
    # Not under `make verify`'s own flags: a nested make prints "Entering
    # directory" lines on stdout, which are not a recipe having run.
    env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS")}
    for target in ("verify", "help", "install"):
        proc = subprocess.run(
            ["make", "FAKE_OLD_MAKE_VERSION=3.81", target],
            cwd=tmp_path, capture_output=True, text=True, timeout=60, env=env,
        )
        assert proc.returncode != 0, target
        assert proc.stdout == "", f"a recipe ran for {target}: {proc.stdout}"
        for needed in ("GNU Make 3.82 or newer", "3.81", "brew install make", "gmake verify"):
            assert needed in proc.stderr, (needed, proc.stderr)


def test_the_simulation_variable_cannot_weaken_the_check(tmp_path):
    # Empty means "not simulating", and the real feature test still decides:
    # no value of the variable lets an old make through.
    assert "-eu" in subprocess.run(
        ["make", "-s", "FAKE_OLD_MAKE_VERSION=", "-f", str(_wrapper(tmp_path)), "print-flags"],
        cwd=REPO, capture_output=True, text=True, check=True,
    ).stdout.split()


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
