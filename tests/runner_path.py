"""A PATH without chosen commands: what a CI runner sees, on a machine that has more.

A CI runner for this factory has no `bd`, no `claude`, no `codex` and no `gmake`
(observed on GitHub's runner on 2026-12-08; it does have `gh` and GNU Make
4.4.1). A developer's machine usually has some of them, and then a test that
leans on one passes here and fails there. `hide()` returns PATH with every folder
that holds one of the named commands replaced by a shadow folder of links to
everything else in it. Nothing is uninstalled and nothing outside `where` is
written.

tests/instance/test_init_script.py builds every child's PATH from
`hide(PATH, AGENTS_AND_BD)` and then adds, by name, the stand-ins (or the real
`bd`) a test needs, so a test cannot pass by finding a tool that CI lacks.

To run the gate, or any tests, as the runner would: `gmake` hidden too, an empty
home folder, and `gh` logged out (no token in the environment):

    P="$(.venv/bin/python tests/runner_path.py "$TMPDIR/runner-path")"
    mkdir -p "$TMPDIR/runner-home"
    env -u GH_TOKEN -u GITHUB_TOKEN -u XDG_CONFIG_HOME -u XDG_CACHE_HOME \
        HOME="$TMPDIR/runner-home" PATH="$P" make verify

`--hide a,b,c` chooses the commands to hide instead of RUNNER_LACKS.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

RUNNER_LACKS = ("bd", "claude", "codex", "gmake")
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print PATH without the named commands.")
    parser.add_argument("where", type=Path, help="a folder for the shadow folders (made if absent)")
    parser.add_argument("--hide", default=",".join(RUNNER_LACKS),
                        help="comma-separated commands to hide (default: %(default)s)")
    args = parser.parse_args(argv)
    names = tuple(n for n in args.hide.split(",") if n)
    print(hide(os.environ.get("PATH", ""), names, args.where.resolve()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
