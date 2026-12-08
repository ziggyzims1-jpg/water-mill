"""scripts/init.sh, read as text and asked for --help: what holds without running a first run.

This file ships in the starter. The runs themselves (a clean first run, a second
run that changes nothing, a missing `bd`, a plain download, a red gate, which make
is used) are in tests/instance/test_init_script.py, because they build a starter
and drive the script in it.

NOT RUN ON bash 3.2. There is no bash 3.2 in this repository's environments and
no Mac. The script is written for it (macOS's bash), and this file is the
substitute: `bash -n`, and a scan for the constructs bash 3.2 lacks or that BSD
tools do not take. A scan cannot show the script runs there; it can show that
none of the known pitfalls is in it.

Seams: the script as text; `bash -n`; its `--help`; its argument errors (exit 2,
before it looks at anything).
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "init.sh"

# What bash 3.2 does not have, and tool flags BSD (macOS) does not take. Each
# pattern is matched against the script without its comment lines.
BANNED = {
    "an associative array": r"\b(declare|local|typeset)\s+-[a-zA-Z]*A",
    "a nameref": r"\b(declare|local|typeset)\s+-[a-zA-Z]*n\b",
    "declare -g": r"\b(declare|typeset)\s+-[a-zA-Z]*g",
    "mapfile or readarray": r"\b(mapfile|readarray)\b",
    "case-changing expansion": r"\$\{[A-Za-z_][A-Za-z_0-9]*(,,|\^\^|,|\^)[^}]*\}",
    "&>> redirect": r"&>>",
    "|& pipe": r"\|&",
    "wait -n": r"\bwait\s+-n\b",
    "printf %(...)T": r"%\([^)]*\)T",
    "a negative array index": r"\[-[0-9]+\]|\[@\]:\s*-",
    "[[ -v ]]": r"\[\[\s+-v\s",
    "coproc": r"\bcoproc\b",
    "case fall-through ;& or ;;&": r";;&|;&",
    "globstar": r"\bglobstar\b",
    "an array (an empty one breaks under set -u in 3.2)": r"[A-Za-z_][A-Za-z_0-9]*=\(",
    "${var@op}": r"\$\{[A-Za-z_][A-Za-z_0-9]*@[A-Za-z]\}",
    "sed -i": r"\bsed\s+(-[a-zA-Z]*\s+)*-i",
    "readlink -f": r"\breadlink\s+-f",
    "grep -P": r"\bgrep\s+(-[a-zA-Z]*\s+)*-[a-zA-Z]*P",
    "date -d": r"\bdate\s+-d",
    "sort -V": r"\bsort\s+(-[a-zA-Z]*\s+)*-[a-zA-Z]*V",
    "stat -c": r"\bstat\s+-c",
    "xargs -r": r"\bxargs\s+-r",
    "mktemp -d without a template": r"\bmktemp\s+-d\s*(\)|$)",
}


def code_lines() -> list[tuple[int, str]]:
    return [(n, line) for n, line in enumerate(SCRIPT.read_text().splitlines(), 1)
            if not line.lstrip().startswith("#")]


def hits(patterns: dict[str, str], lines: list[tuple[int, str]]) -> list[str]:
    return [f"line {n}: {what}: {line.strip()}"
            for n, line in lines for what, pat in patterns.items() if re.search(pat, line)]


def _run(*args: str) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS")}
    return subprocess.run(["bash", str(SCRIPT), *args], capture_output=True, text=True,
                          timeout=60, env=env)


def test_the_script_is_executable_and_parses():
    assert os.access(SCRIPT, os.X_OK)
    assert SCRIPT.read_text().startswith("#!/usr/bin/env bash\n")
    done = subprocess.run(["bash", "-n", str(SCRIPT)], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_no_construct_bash_3_2_or_a_bsd_tool_lacks():
    assert hits(BANNED, code_lines()) == []


def test_the_scan_finds_each_banned_construct():
    # A scan that cannot fail is not a scan: one planted line per pattern.
    samples = {
        "an associative array": "declare -A seen",
        "a nameref": "local -n ref=x",
        "declare -g": "declare -g x=1",
        "mapfile or readarray": "mapfile -t lines < f",
        "case-changing expansion": 'x="${name,,}"',
        "&>> redirect": "cmd &>> log",
        "|& pipe": "cmd |& tee log",
        "wait -n": "wait -n",
        "printf %(...)T": "printf '%(%s)T' -1",
        "a negative array index": 'echo "${arr[-1]}"',
        "[[ -v ]]": "[[ -v name ]]",
        "coproc": "coproc cat",
        "case fall-through ;& or ;;&": "  a) x ;&",
        "globstar": "shopt -s globstar",
        "an array (an empty one breaks under set -u in 3.2)": "list=(a b)",
        "${var@op}": 'echo "${x@Q}"',
        "sed -i": "sed -i s/a/b/ f",
        "readlink -f": "readlink -f x",
        "grep -P": "grep -P x f",
        "date -d": "date -d yesterday",
        "sort -V": "sort -V f",
        "stat -c": "stat -c %a f",
        "xargs -r": "xargs -r rm",
        "mktemp -d without a template": "d=$(mktemp -d)",
    }
    assert set(samples) == set(BANNED), "every pattern needs a sample"
    for what, line in samples.items():
        assert hits({what: BANNED[what]}, [(1, line)]), f"{what!r} is not found in: {line}"
    plain = [(1, 'x="${HOME}"'), (2, "case $a in *) ;; esac"), (3, 'say "a && b"')]
    assert hits(BANNED, plain) == []


def test_help_names_what_it_is_not_and_the_exit_codes():
    done = _run("--help")
    assert done.returncode == 0, done.stderr
    assert "watermill init" in done.stdout and "not" in done.stdout.lower()
    for flag in ("--example", "--no-example", "--agent"):
        assert flag in done.stdout
    assert re.search(r"3: a prerequisite is missing, nothing was changed", done.stdout)
    assert done.stdout == _run("-h").stdout


@pytest.mark.parametrize("args", [["--nope"], ["--agent"], ["--agent", "bad name"], ["--agent="]])
def test_bad_arguments_exit_2_and_say_usage(args):
    done = _run(*args)
    assert done.returncode == 2, done.stdout + done.stderr
    assert "usage: scripts/init.sh" in done.stderr or "--agent takes" in done.stderr


def test_the_script_never_claims_anything_works_in_codex():
    # tests/test_codex_doc.py holds this rule for the doc; the script prints
    # Codex text too, and every Codex step in it is printed, never run.
    text = SCRIPT.read_text()
    assert not re.search(r"\bworks?\s+(fine\s+|well\s+)?in\s+Codex\b", text, re.I)
    codex_lines = [line for line in text.splitlines() if 'say "codex:' in line]
    assert codex_lines, "the Codex route prints nothing"
    assert "to be tried" in " ".join(codex_lines)
    assert "[help]" in " ".join(codex_lines)
    # Printed, not performed: no line outside a `say` or comment runs a codex command or bd's setup.
    performed = [f"line {n}: {line.strip()}" for n, line in code_lines()
                 if re.search(r'("\$BD"|\bbd)\s+(init|setup)\b', line) and "say " not in line]
    assert performed == []


def test_the_bd_pin_is_read_from_the_cloud_setup_script_not_copied():
    code = "\n".join(line for _, line in code_lines())
    assert "cloud-setup.sh" in code
    assert not re.search(r"@beads/bd@[0-9]", code)
