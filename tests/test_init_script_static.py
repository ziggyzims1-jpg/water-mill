"""scripts/init.sh, read as text and asked for --help: what holds without running a first run.

This file ships in the starter. The runs themselves (a clean first run, a second
run that changes nothing, a missing `bd`, a plain download, a red gate, which make
is used) are in tests/instance/test_init_script.py, because they build a starter
and drive the script in it.

NOT RUN ON bash 3.2. There is no bash 3.2 in this repository's environments and
no Mac. The script is written for it (macOS's bash), and this file is the
substitute: `bash -n`, and a scan for the constructs bash 3.2 lacks or that BSD
tools do not take. A scan cannot show the script runs there; it can show that
none of the constructs in BANNED is in it. BANNED is the whole list: anything
not named there is not checked (for example a GNU-only flag of a tool that is
not named, or a GNU regex escape inside an awk or a variable).

Two refusals run here for real, in this checkout, because both stop before
anything is changed: a CDPATH that would send `cd` elsewhere, and a git and a
python3 that are on PATH and do not run (a Mac without the Command Line Tools).

Seams: the script as text; `bash -n`; its `--help`; its argument errors (exit 2,
before it looks at anything); its output and exit code on a refusal, and the
checkout's `git status` before and after.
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
    "sed -i": r"\bsed\s+(-[a-zA-Z]*\s+)*-[a-zA-Z]*i",
    "readlink -f": r"\breadlink\s+-f",
    "grep -P": r"\bgrep\s+(-[a-zA-Z]*\s+)*-[a-zA-Z]*P",
    "date -d": r"\bdate\s+-d",
    "sort -V": r"\bsort\s+(-[a-zA-Z]*\s+)*-[a-zA-Z]*V",
    "stat -c": r"\bstat\s+-c",
    "xargs -r": r"\bxargs\s+-r",
    "mktemp -d without a template": r"\bmktemp\s+-d\s*(\)|$)",
    "declare -l/-u (case-changing attribute)": r"\b(declare|local|typeset)\s+-[a-zA-Z]*[lu]",
    "declare -a (an array)": r"\b(declare|local|typeset)\s+-[a-zA-Z]*a",
    "an array append +=(": r"\+=\(",
    "a negative substring length ${x:0:-1}": r"\$\{[A-Za-z_][A-Za-z_0-9]*:[^}:]*:\s*-[0-9]",
    "read -t with a fraction": r"\bread\b[^;|]*\s-t\s*[0-9]*\.[0-9]",
    "echo -e": r"\becho\s+-[a-zA-Z]*e",
    "a GNU-only long flag": r"--(in-place|date[= ]|no-run-if-empty|regexp-extended|null-data)",
    "head -n -N": r"\bhead\s+(-n\s*-[0-9]|--lines=-)",
    "a GNU-only command (realpath, timeout, tac, nproc)":
        r"(^|[;&|(`]|\$\(|\bthen|\bdo|\belse)\s*(realpath|timeout|tac|nproc)\b",
    "a GNU BRE escape \\+ or \\|": r"\\[+|]",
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
        "declare -l/-u (case-changing attribute)": "declare -l lower",
        "declare -a (an array)": "local -a list",
        "an array append +=(": "list+=(x)",
        "a negative substring length ${x:0:-1}": 'echo "${name:0:-1}"',
        "read -t with a fraction": "read -r -t 0.5 answer",
        "echo -e": 'echo -e "a\\tb"',
        "a GNU-only long flag": "xargs --no-run-if-empty rm",
        "head -n -N": "head -n -2 f",
        "a GNU-only command (realpath, timeout, tac, nproc)": 'x="$(realpath f)"',
        "a GNU BRE escape \\+ or \\|": "grep 'a\\|b' f",
    }
    assert set(samples) == set(BANNED), "every pattern needs a sample"
    for what, line in samples.items():
        assert hits({what: BANNED[what]}, [(1, line)]), f"{what!r} is not found in: {line}"
    plain = [(1, 'x="${HOME}"'), (2, "case $a in *) ;; esac"), (3, 'say "a && b"'),
             (4, 'say "a timeout here is prose"'), (5, "head -n 1 f"), (6, 'x="${name%%.*}"')]
    assert hits(BANNED, plain) == []


def test_help_names_what_it_is_not_and_the_exit_codes():
    done = _run("--help")
    assert done.returncode == 0, done.stderr
    assert "watermill init" in done.stdout and "not" in done.stdout.lower()
    for flag in ("--example", "--no-example", "--agent", "--codex-setup"):
        assert flag in done.stdout
    assert re.search(r"3: a prerequisite is missing, nothing was changed", done.stdout)
    assert done.stdout == _run("-h").stdout


def test_help_and_the_first_lines_point_at_the_readme_section_on_the_own_copy():
    pointer = 'README.md, "Make your own copy"'
    assert pointer in _run("--help").stdout
    # The script announces its folder first, then says where to read about the copy.
    announced = [line for line in SCRIPT.read_text().splitlines() if line.startswith("say ")]
    assert announced[0] == 'say "first run in $here"'
    assert "your own copy" in announced[1] and 'README.md, \\"Make your own copy\\"' in announced[1]
    # The section it names exists in the starter's README (overlay here, root in a built starter).
    readme = ROOT / "starter/files/README.md"
    readme = readme if readme.is_file() else ROOT / "README.md"
    assert "## Make your own copy" in readme.read_text()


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
    # Printed, not performed: no command line runs bd init/setup or a codex command,
    # except inside the one function --codex-setup calls (test below).
    assert performed(outside_function(executable_lines(), "codex_setup")) == []


# bd's or Codex's own set-up, in any spelling of the bd command: "$BD", ${BD}, $BD, bd.
PERFORMS = re.compile(r'("?\$\{?BD\}?"?|\bbd|\bcodex)\s+(init|setup|exec|login)\b')
SAID = re.compile(r'\b(say|err|add_problem)\s+"(?:[^"\\]|\\.)*"')


def executable_lines(lines: list[tuple[int, str]] | None = None) -> list[tuple[int, str]]:
    """Code lines, without the bodies of here-documents (the --help text is prose)."""
    out, end = [], None
    for n, line in code_lines() if lines is None else lines:
        if end is not None:
            if line.strip() == end:
                end = None
            continue
        out.append((n, line))
        heredoc = re.search(r"<<-?\s*'?\"?([A-Za-z_]+)", line)
        if heredoc:
            end = heredoc.group(1)
    return out


def performed(lines: list[tuple[int, str]]) -> list[str]:
    return [f"line {n}: {line.strip()}" for n, line in lines if PERFORMS.search(SAID.sub("", line))]


def test_the_performed_check_finds_each_spelling_and_skips_what_is_only_said():
    for line in ('"$BD" init --prefix x', "$BD init", "${BD} setup codex", "bd setup codex",
                 "codex exec 'do it'", 'x; say "y"; bd init'):
        assert performed([(1, line)]), line
    for line in ('say "codex:   bd setup codex"', 'err "run: bd init --prefix x"',
                 'add_problem "codex exec is unrun"', 'have_bd="$("$BD" --version)"'):
        assert performed([(1, line)]) == [], line
    text = ["usage() {", "  cat <<'EOF'", "  bd setup codex edits AGENTS.md", "EOF", "}"]
    kept = executable_lines(list(enumerate(text, 1)))
    assert [line for _, line in kept] == ["usage() {", "  cat <<'EOF'", "}"]


def outside_function(lines: list[tuple[int, str]], name: str) -> list[tuple[int, str]]:
    """`lines` without the body of the shell function `name` (it ends at a `}` in column 0)."""
    out, inside = [], False
    for n, line in lines:
        if line.startswith(f"{name}() {{"):
            inside = True
        elif inside and line == "}":
            inside = False
        elif not inside:
            out.append((n, line))
    return out


def test_outside_function_removes_only_the_named_body():
    text = ["a() {", "  bd init", "}", "bd setup codex", "b() {", '  "$BD" init', "}"]
    kept = outside_function(list(enumerate(text, 1)), "a")
    assert [line for _, line in kept] == ["bd setup codex", "b() {", '  "$BD" init', "}"]


def test_only_the_codex_setup_function_performs_bd_and_only_the_two_commands():
    lines = executable_lines()
    start = next(n for n, line in lines if line.startswith("codex_setup() {"))
    outside = outside_function(lines, "codex_setup")
    kept = {m for m, _ in outside}
    inside = [(n, line) for n, line in lines if n not in kept]
    assert inside and inside[0][0] == start
    run = [line.strip() for _, line in inside if PERFORMS.search(SAID.sub("", line))]
    assert run == ['run_logged "bd init" "$BD" init --prefix water-mill --skip-hooks --skip-agents || exit 1',
                   'run_logged "bd setup codex" "$BD" setup codex || exit 1'], run
    # plain `bd init` (no skip flags) is never a performed command anywhere
    for n, line in outside:
        assert not re.search(r'\$BD\}?"?\s+init\b', SAID.sub("", line)), (n, line)
    # the function is called once, and only when the flag was given
    code = [line.strip() for _, line in lines]
    assert code.count("codex_setup") == 1
    above = code.index("codex_setup") - 1
    while re.match(r"[a-z_]+=", code[above]):   # only plain assignments may sit between
        above -= 1
    assert code[above] == 'if [ "$CODEX_SETUP" = yes ]; then', code[above]
    assert "CODEX_SETUP=no" in code
    # ... and the flag is set by its own case arm and nowhere else
    assert [line for line in code if "CODEX_SETUP=yes" in line] == ["--codex-setup) CODEX_SETUP=yes ;;"]


def _git_status() -> str:
    return subprocess.run(["git", "status", "--porcelain", "--ignored"], cwd=ROOT,
                          capture_output=True, text=True).stdout


def _refusal_env(**extra: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items()
           if k not in ("MAKEFLAGS", "MAKELEVEL", "MFLAGS", "PYTHON", "INIT_BD", "CDPATH")}
    env.update(INIT_BD="no-such-bd-for-this-test", **extra)   # a refusal: nothing changes
    return env


def test_a_cdpath_does_not_move_the_script_out_of_its_folder(tmp_path):
    # `cd scripts/..` consults CDPATH; with a folder that has a scripts/ in it, a bare
    # `cd` would go there and print its name into $here.
    (tmp_path / "scripts").mkdir()
    before = _git_status()
    done = subprocess.run(["bash", "scripts/init.sh", "--no-example"], cwd=ROOT, capture_output=True,
                          text=True, timeout=120, stdin=subprocess.DEVNULL,
                          env=_refusal_env(CDPATH=str(tmp_path)))
    assert done.returncode == 3, done.stdout + done.stderr
    assert done.stdout.splitlines()[0] == f"init: first run in {ROOT.resolve()}"
    assert "does not look like the factory" not in done.stderr
    assert "bd is not installed" in done.stderr
    assert _git_status() == before


def test_a_git_and_a_python_that_do_not_run_are_missing_not_present(tmp_path):
    # A Mac without the Command Line Tools: /usr/bin/git and /usr/bin/python3 exist and fail.
    for name in ("git", "python3"):
        stub = tmp_path / name
        stub.write_text("#!/bin/sh\necho 'xcode-select: note: no developer tools were found' >&2\nexit 1\n")
        stub.chmod(0o755)
    before = _git_status()
    env = _refusal_env()
    env["PATH"] = f"{tmp_path}{os.pathsep}{env['PATH']}"
    done = subprocess.run(["bash", "scripts/init.sh", "--no-example"], cwd=ROOT, capture_output=True,
                          text=True, timeout=120, stdin=subprocess.DEVNULL, env=env)
    assert done.returncode == 3, done.stdout + done.stderr
    assert "MISSING  git (it is on PATH and does not run)" in done.stdout
    assert "MISSING  python3 (it is on PATH and does not run)" in done.stdout
    assert "xcode-select --install" in done.stderr
    assert "refused: nothing was changed" in done.stderr
    assert _git_status() == before


def test_the_bd_pin_is_read_from_the_cloud_setup_script_not_copied():
    code = "\n".join(line for _, line in code_lines())
    assert "cloud-setup.sh" in code
    assert not re.search(r"@beads/bd@[0-9]", code)


def test_gh_is_looked_for_and_never_run_so_the_home_folder_is_not_written(tmp_path):
    # On a CI runner, gh with no login wrote ~/.local/state/gh/device-id into an empty
    # home when the script ran `gh auth token`. This stand-in gh does the same if run
    # at all, and says it was run. Step 1 looks at every tool before the bd refusal.
    standin = tmp_path / "bin"
    standin.mkdir()
    (standin / "gh").write_text('#!/bin/sh\nmkdir -p "$HOME/.local/state/gh"\n'
                                'echo id > "$HOME/.local/state/gh/device-id"\n'
                                'echo "gh $*" >> "$GH_STANDIN_LOG"\nexit 1\n')
    (standin / "gh").chmod(0o755)
    home, log = tmp_path / "home", tmp_path / "gh.log"
    home.mkdir()
    env = _refusal_env(HOME=str(home), GH_STANDIN_LOG=str(log))
    env["PATH"] = f"{standin}{os.pathsep}{env['PATH']}"
    done = subprocess.run(["bash", "scripts/init.sh", "--no-example"], cwd=ROOT, capture_output=True,
                          text=True, timeout=120, stdin=subprocess.DEVNULL, env=env)
    assert done.returncode == 3, done.stdout + done.stderr
    assert sorted(p.relative_to(home).as_posix() for p in home.rglob("*")) == []
    assert not log.exists(), log.read_text()
    assert "gh is installed. Its login was NOT checked; to check it, run: gh auth status" in done.stdout
