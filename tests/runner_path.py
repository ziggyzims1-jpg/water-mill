"""A PATH without chosen commands: what a CI runner sees, on a machine that has more.

A CI runner for this factory has no `claude`, no `codex` and no `gmake`
(observed on GitHub's runner on 2026-12-08; it does have `gh` and GNU Make
4.4.1). It has `bd` only because .github/workflows/verify.yml installs the pin
from scripts/cloud-setup.sh before the gate; the 2026-12-08 observation was of a
runner with none, and the tests that hide bd (below) still do, on purpose. A
developer's machine usually has some of them, and then a test that leans on one
passes here and fails there. `hide()` returns PATH with every folder
that holds one of the named commands replaced by a shadow folder of links to
everything else in it. Nothing is uninstalled and nothing outside `where` is
written.

tests/instance/test_init_script.py builds every child's PATH from
`hide(PATH, AGENTS_AND_BD)` and then adds, by name, the stand-ins (or the real
`bd`) a test needs, so a test cannot pass by finding a tool that CI lacks.

To run the gate, or any tests, as the runner would: `claude`, `codex` and `gmake`
hidden, `bd` left on PATH (the runner installs it, and the gate then skips
nothing), an empty home folder, and `gh` logged out (no token in the
environment). `CI=true` makes the gate fail on any skip, as on the runner:

    P="$(.venv/bin/python tests/runner_path.py "$TMPDIR/runner-path")"
    mkdir -p "$TMPDIR/runner-home"
    env -u GH_TOKEN -u GITHUB_TOKEN -u XDG_CONFIG_HOME -u XDG_CACHE_HOME CI=true \
        HOME="$TMPDIR/runner-home" PATH="$P" make verify

The command line also puts first on that PATH a `python3` that runs the real one
with `-S` (no site-packages, so no PyYAML), as CI's python3 has none: a script
started by its own `#!/usr/bin/env python3` line, such as bin/watermill, then fails
here as it does there. The gate itself still finds its dependencies, because the
Makefile runs the venv's python by path. The library `hide()` does not add it:
tests that build a child PATH keep the container's python3 as it is.

`--hide a,b,c` chooses the commands to hide instead of RUNNER_LACKS (`--hide bd,claude,codex,gmake`
is the runner before bd was installed there).
"""

from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path

RUNNER_LACKS = ("claude", "codex", "gmake")
AGENTS_AND_BD = ("bd", "claude", "codex")


def _holds(folder: Path, names: tuple[str, ...]) -> bool:
    return any((folder / n).exists() or (folder / n).is_symlink() for n in names)


def hide(path: str, names: tuple[str, ...], where: Path) -> str:
    """`path` with each folder holding one of `names` replaced by a shadow without them."""
    out = []
    for index, entry in enumerate(path.split(os.pathsep)):
        folder = Path(entry)
        if not entry or not folder.is_dir() or not _holds(folder, names):
            out.append(entry)
            continue
        shadow = where / f"{index}-{folder.name or 'root'}"
        if not shadow.exists():
            shadow.mkdir(parents=True)
            for item in folder.iterdir():
                if item.name not in names:
                    (shadow / item.name).symlink_to(item)
        out.append(str(shadow))
    return os.pathsep.join(out)


def bare_python3(path: str, where: Path) -> Path:
    """A folder in `where` whose `python3` is the first real one on `path` run with -S.

    `-S` drops site-packages, user site included, so that python3 has no PyYAML. A
    `python3` already in that folder (an earlier call's) is skipped, so a second call
    with the same folder never writes a python3 that runs itself.
    """
    shim = where / "bare-python"
    rest = os.pathsep.join(e for e in path.split(os.pathsep)
                           if e and Path(e).resolve() != shim.resolve())
    found = shutil.which("python3", path=rest)
    if not found:
        raise SystemExit("runner_path: no python3 on PATH to shadow")
    shim.mkdir(parents=True, exist_ok=True)
    (shim / "python3").write_text(f'#!/bin/sh\nexec "{os.path.realpath(found)}" -S "$@"\n')
    (shim / "python3").chmod(0o755)
    return shim


def without_pyyaml(path: str, where: Path) -> str:
    """`path` with `bare_python3`'s folder first, so its `python3` has no PyYAML."""
    return str(bare_python3(path, where)) + os.pathsep + path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Print PATH without the named commands, with a python3 that has no PyYAML first.")
    parser.add_argument("where", type=Path, help="a folder for the shadow folders (made if absent)")
    parser.add_argument("--hide", default=",".join(RUNNER_LACKS),
                        help="comma-separated commands to hide (default: %(default)s)")
    args = parser.parse_args(argv)
    names = tuple(n for n in args.hide.split(",") if n)
    where = args.where.resolve()
    print(without_pyyaml(hide(os.environ.get("PATH", ""), names, where), where))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
