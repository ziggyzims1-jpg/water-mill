"""The make that is running the gate, for the tests that run make themselves.

On a Mac the stock `make` is GNU Make 3.81, which the Makefile refuses; the
user installs a newer one as `gmake` and runs `gmake verify`. The PATH `make`
is still 3.81 there, so a test that ran plain `make` would meet the refusal
and the gate would go red on exactly the machine the refusal sent to `gmake`.
The Makefile therefore exports its own `$(MAKE)` as WATERMILL_MAKE, and every
test that runs a make takes it from here.

Run outside make (a bare `pytest`, as docs/START-HERE.md suggests for listing
skips), there is no WATERMILL_MAKE: then `gmake` if there is one on PATH, which
on a Mac with Homebrew's make (or on a BSD) is the GNU make and elsewhere is the
same program as `make`, and `make` otherwise.

Not `MAKE` itself: an exported MAKE would reach every make the tests start,
where an environment value beats make's own default, and change what `$(MAKE)`
means inside them.
"""

from __future__ import annotations

import os
import shutil

VARIABLE = "WATERMILL_MAKE"


def gate_make() -> str:
    """The make to run, resolved now so that a child's PATH or cwd cannot change it."""
    named = os.environ.get(VARIABLE)
    if named:
        return shutil.which(named) or named
    return shutil.which("gmake") or shutil.which("make") or "make"
