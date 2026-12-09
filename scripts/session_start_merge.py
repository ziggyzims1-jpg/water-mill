"""Merge the session-start report lines into `bd prime --hook-json`'s object.

    session_start_merge.py PRIME_STDOUT_FILE REPORT_LINES_FILE

The report lines are the setup's `canon drift:` and `session setup:` lines
(scripts/session-start.sh picks them out).

Prints one JSON object on stdout and nothing else, standard library only (it
runs under whatever python the machine has, not the project's venv). Exits
non-zero on any failure, and scripts/session-start.sh then prints bd prime's
output unchanged.

  * bd prime printed an object with hookSpecificOutput.additionalContext: the
    report lines are appended to that string after a blank line; every other key
    is kept as it was;
  * it printed anything else (text, a different shape, nothing): the text, if
    any, becomes the context and the report lines follow it;
  * systemMessage (the owner's warning, headed "At session start:") is set only
    when a line says a project DIFFERS, the report did NOT RUN or bd was NOT
    INSTALLED, and any systemMessage already there stays.
"""

from __future__ import annotations

import json
import sys

# The wording is owned by its producers: " DIFFERS from canon" by `watermill
# drift` (watermill/cli.py), "NOT RUN" by cloud-setup.sh, sync-factory.sh and
# session-start.sh, "NOT INSTALLED" by cloud-setup.sh's bd install.
# tests/test_session_start_hook.py drives the real producers through the real
# hook for the first two, and tests/test_bd_install_command.py drives the real
# cloud-setup.sh through the real hook for the third, so a rewording turns the
# gate red.
WARN_MARKS = (" DIFFERS from canon", "NOT RUN", "NOT INSTALLED")
EVENT = "SessionStart"


def merge(raw: str, lines: list[str]) -> dict:
    block = "\n".join(lines)
    obj = None
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            obj = parsed
    except ValueError:
        pass
    ctx = None
    if obj is not None:
        hso = obj.get("hookSpecificOutput", {})
        if isinstance(hso, dict):
            existing = hso.get("additionalContext", "")
            if isinstance(existing, str):
                ctx = existing
    if ctx is None:
        # Not the object bd prime should print: keep its text, add the lines.
        text = raw.strip()
        obj = {"hookSpecificOutput": {"hookEventName": EVENT}}
        ctx = text
    hso = obj.setdefault("hookSpecificOutput", {"hookEventName": EVENT})
    hso.setdefault("hookEventName", EVENT)
    hso["additionalContext"] = f"{ctx}\n\n{block}" if ctx else block
    bad = [line for line in lines if any(mark in line for mark in WARN_MARKS)]
    if bad:
        note = "At session start:\n" + "\n".join(bad)
        prior = obj.get("systemMessage")
        obj["systemMessage"] = f"{prior}\n{note}" if isinstance(prior, str) and prior else note
    return obj


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        return 2
    with open(argv[1], "rb") as f:
        raw = f.read().decode("utf-8")
    with open(argv[2], "rb") as f:
        lines = [ln for ln in f.read().decode("utf-8").splitlines() if ln.strip()]
    if not lines:
        return 1
    sys.stdout.write(json.dumps(merge(raw, lines)) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
