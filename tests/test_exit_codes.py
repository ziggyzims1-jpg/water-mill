"""A refusal exits 3, a failure exits 1 (CLAUDE.md, "Refusals and failures are different").

Seams: `watermill.cli.main` (the command line: exit code and what is on disk afterwards),
`watermill.cli.build_parser` (which subcommands exist) and the source of `watermill/cli.py`
(which literal exit codes it can produce).

Three checks, so a new command cannot quietly copy a neighbour's wrong code:

1. Every subcommand the parser has is in `REFUSALS`, with the refusal paths it can reach here,
   or in `NO_REFUSAL`, with a reason. A new one is in neither and fails.
2. Each listed path is run in a throwaway factory. It must exit with the listed code and write
   nothing. A code other than 3 needs a reason, and the row fails once the code changes, so a
   fixed command cannot stay on the list of exceptions.
3. Every literal exit code in `cli.py` other than 0 and 3, and every bare `WatermillError`
   (exit 1) it raises, is counted in `OTHER_EXITS`. A new one, or one that is gone, fails.

What this cannot see: a new refusal path added to a command that lets a library exception other
than `WatermillError` escape, or returns a computed code. Give a new refusal path a row.
"""

from __future__ import annotations

import argparse
import ast
import inspect
import json
import subprocess
import urllib.error
import urllib.request
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import pytest

from watermill import cli, knowledge

# -- the throwaway factory ------------------------------------------------------------------


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A factory root with a few registered projects and a few findings, all in tmp_path."""
    for name in ("LOKI_URL", "LOKI_USER", "LOKI_TOKEN", "ZIMMY_URL", "ZIMMY_API_KEY",
                 "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_REMOTE"):
        monkeypatch.delenv(name, raising=False)
    root = tmp_path / "factory"
    root.mkdir()
    contracts = {
        "demo": "version: 1\nname: demo\ncommands:\n  gate: 'true'\ngit:\n  base_branch: main\n",
        "bare": "version: 1\n",  # no name and no gate: refused at load
    }
    registry = "version: 1\nprojects:\n"
    for name, contract in contracts.items():
        (tmp_path / name).mkdir()
        (tmp_path / name / "watermill.yaml").write_text(contract)
        registry += f"  - name: {name}\n    path: ../{name}\n"
    (root / "projects.yaml").write_text(registry)
    (root / "runs" / "bare").mkdir(parents=True)  # a project that ran but left no report
    (root / "runs" / "index.jsonl").write_text(
        json.dumps({"project": "demo", "started_at": "2026-10-05T01:00:00+00:00",
                    "run_id": "r1"}) + "\n")

    def finding(text):
        return knowledge.record(root, "", "lesson", text, observed_at="2026-10-05",
                                root_cause="none", tags=("t",))["id"]

    ids = {"live": finding("A live one."), "old": finding("An old one."),
           "new": finding("Its replacement.")}
    knowledge.supersede(root, ids["old"], ids["new"])
    ids["proposed"] = knowledge.propose(root, "", "lesson", "A proposal.", tags=("t",),
                                        root_cause="pending")["id"]
    (tmp_path / "bad-batch.jsonl").write_text("not json\n")
    (tmp_path / "bad-tags.jsonl").write_text(json.dumps({"id": ids["live"], "tags": 5}) + "\n")
    (tmp_path / "unknown-batch.jsonl").write_text('{"id": "f-nope", "tags": ["x"]}\n')
    ids["tmp"] = str(tmp_path)
    monkeypatch.chdir(tmp_path)
    return root, ids


def tree(top: Path, skip_runs: bool) -> dict[str, bytes]:
    skip = {"runs"} if skip_runs else set()
    return {str(p.relative_to(top)): p.read_bytes() for p in sorted(top.rglob("*"))
            if p.is_file() and not skip & set(p.relative_to(top).parts)}


def exit_code(argv: list[str]) -> int:
    """What the shell would see. An exception nothing caught is raised here, so a row cannot
    pass on an unrelated traceback."""
    try:
        return cli.main(argv)
    except SystemExit as exc:
        return exc.code


# -- the table ------------------------------------------------------------------------------


@dataclass(frozen=True)
class Case:
    argv: str  # split on spaces, then {live}, {old}, {proposed} and {tmp} are filled in
    code: int = 3
    why: str = ""  # required when code is not 3
    logs: bool = False  # the command writes its run log under runs/ even when it refuses
    without: str = ""  # a file under the factory root removed before the run
    registry: str = ""  # what projects.yaml holds instead, for this run


# Why some rows are not 3.
BAD_INPUT = "bad input or usage is 2 here, as argparse's own usage errors are"
CONFIG = "a registry or contract that cannot be used is 2 (errors.py)"

LONG = "x" * knowledge.MAX_LINE_BYTES

REFUSALS: dict[str, list[Case]] = {
    "add": [Case("add demo ../demo"),
            Case("add new ../demo --no-sync", 2, CONFIG, registry="version: 2\n"),
            Case("add new ../demo --no-sync", registry="version: 1\nprojects: {}\n"),
            # the two names `sync` gives a meaning of its own
            Case("add workshop ../demo --no-sync"),
            Case("add water-mill ../demo --no-sync")],
    "sync": [Case("sync"), Case("sync demo --no-commit"),
             Case("sync --local --all")],
    "init": [Case("init {tmp}/demo")],
    "validate": [Case("validate nope", 2, CONFIG)],
    "doctor": [Case("doctor demo", logs=True), Case("doctor nope", 2, CONFIG),
               Case("doctor bare", 2, CONFIG)],
    # demo is not a git repository either; the absent agent keeps this row from starting one.
    "run": [Case("run demo --max-spend 1 --agent no-such-agent-binary", logs=True),
            Case("run nope --max-spend 1", 2, CONFIG),
            Case("run demo", 2, BAD_INPUT),
            Case("run demo --max-spend 1 --unattended --supervised", 2, BAD_INPUT)],
    "land": [Case("land demo")],
    # One row per way there is nothing to print: never ran, no reports, no such run.
    "report": [Case("report nope", 2, CONFIG), Case("report demo"), Case("report bare"),
               Case("report bare no-such-run")],
    "tasks": [Case("tasks nope", 2, CONFIG)],
    "annotate": [Case("annotate demo t-1 no-such-cause", 2, BAD_INPUT)],
    "calibrate": [Case("calibrate demo")],
    "remember": [Case("remember nope lesson text", 2, CONFIG),
                 Case("remember demo lesson text", 2, BAD_INPUT),
                 Case("remember demo lesson text --cause pending --tag t --supersedes {live}"),
                 Case("remember demo lesson text --cause pending --tag t --by tailrace "
                      "--supersedes {live} --why w"),
                 Case("remember demo lesson text --cause pending --tag t --supersedes {live} "
                      "--why " + LONG, 2, BAD_INPUT)],
    "annotate-finding": [
        Case("annotate-finding f-nope --tag x"),
        Case("annotate-finding {live} f-nope --tag x"),
        Case("annotate-finding --batch {tmp}/unknown-batch.jsonl"),
        Case("annotate-finding --batch {tmp}/no-such-file.jsonl"),
        Case("annotate-finding", 2, BAD_INPUT),
        Case("annotate-finding {live}", 2, BAD_INPUT),
        Case("annotate-finding {live} --cause no-such-cause", 2, BAD_INPUT),
        Case("annotate-finding --batch {tmp}/bad-batch.jsonl", 2, BAD_INPUT),
        Case("annotate-finding --batch {tmp}/bad-tags.jsonl", 2, BAD_INPUT),
    ],
    "confirm": [Case("confirm f-nope"), Case("confirm {old}"),
                Case("confirm {live} --on yesterday")],
    "proposals": [Case("proposals --promote f-nope"), Case("proposals --reject f-nope"),
                  Case("proposals --promote {live}"), Case("proposals --reject {live}"),
                  Case("proposals --reject {proposed} --why " + LONG)],
    "drop": [Case("drop"), Case("drop f-nope"), Case("drop {live} --all-inherited")],
    "findings-pr": [Case("findings-pr")],
    # An unregistered --cell is refused, and so is a file question that cannot be asked.
    # An unknown --detail id is not: it is said in the answer.
    "recall": [Case("recall x --cell nope"), Case("recall x --cell nope --json"),
               Case("recall --path="), Case("recall --repo {tmp}"),
               Case("recall --diff a..b"), Case("recall --diff a --repo {tmp}"),
               Case("recall --diff a..b --repo {tmp}"), Case("recall --diff a..b --repo="),
               # no words and no files: a blank query, or a filter alone, asks nothing
               Case("recall"), Case("recall "), Case("recall --json"), Case("recall --factory-only"),
               Case("recall --since 2026-01-01"), Case("recall --cause pending"),
               Case("recall --detail f-nope", 0, "a query; the answer says there is no such id")],
    "review": [Case("review --record --note " + LONG),
               Case("review --record --by " + LONG),
               *[Case(f"review{form}", without="knowledge/findings.jsonl")
                 for form in ("", " --inherited", " --lag", " --check", " --record")],
               Case("review --lag --record"), Case("review --check --record"),
               Case("review --check --lag"), Case("review --inherited --record"),
               Case("review --inherited --check"), Case("review --inherited --lag")],
    "ship": [Case("ship")],
    "publish": [Case("publish")],
    "agents sweep": [Case("agents sweep --json", 2, BAD_INPUT)],
    "agents compare": [Case("agents compare --kind crew", 2, BAD_INPUT)],
    "agents record": [Case("agents record --bead !", 2, BAD_INPUT)],
    "agents whoami": [Case("agents whoami --json", 2, BAD_INPUT)],
    "trial enroll": [Case("trial enroll")],
    "trial start": [Case("trial start x-1")],
    "trial brief": [Case("trial brief x-1")],
    "trial collect": [Case("trial collect --pr x")],
    "trial score": [Case("trial score x-1 --none")],
    "trial pause": [Case("trial pause", 2, BAD_INPUT)],
    "trial resume": [Case("trial resume", 2, BAD_INPUT)],
    "starter build": [Case("starter build {tmp}/demo")],
    "starter release-list": [Case("starter release-list 0123456789")],
    "release": [Case("release demo t-1")],
}

# No precondition of their own to refuse on: they read and report.
NO_REFUSAL = {
    "projects": "lists what is registered, a broken contract included",
    "drift": "a warning that always exits 0",
    "status": "reads the ledger",
    "ledger": "reads the ledger; an unknown project is an empty history",
    "mcp": "a stdio server",
    "trial status": "reads the trial ledger",
    "trial scorepack": "refuses only a session bound to a trial bead: tests/test_trial.py",
}


def subcommands(parser: argparse.ArgumentParser) -> list[str]:
    """Every subcommand the parser has, one entry per `action` choice where it has them."""
    [subs] = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
    found = []
    for name, sub in subs.choices.items():
        actions = [a for a in sub._actions if a.dest == "action" and a.choices]
        found += [f"{name} {c}" for c in actions[0].choices] if actions else [name]
    return found


def unlisted(parser: argparse.ArgumentParser) -> list[str]:
    return sorted(set(subcommands(parser)) - set(REFUSALS) - set(NO_REFUSAL))


ROWS = [(name, case) for name, cases in REFUSALS.items() for case in cases]


@pytest.mark.parametrize("name,case", ROWS, ids=[f"{c.argv[:60]}" for _, c in ROWS])
def test_a_refusal_exits_as_listed_and_writes_nothing(world, name, case):
    root, ids = world
    argv = [part.format(**ids) for part in case.argv.split(" ")]
    assert " ".join(argv).startswith(name)
    top = Path(ids["tmp"])
    if case.without:
        (root / case.without).unlink()
    if case.registry:
        (root / "projects.yaml").write_text(case.registry)
    before = tree(top, case.logs)
    assert exit_code(["--root", str(root), *argv]) == case.code
    assert tree(top, case.logs) == before


def test_every_row_that_is_not_3_says_why():
    assert [c.argv for _, c in ROWS if c.code != 3 and not c.why] == []


def test_every_subcommand_is_listed():
    assert unlisted(cli.build_parser()) == [], (
        "a new subcommand: add its refusal paths to REFUSALS (they exit 3), "
        "or add it to NO_REFUSAL with a reason")


def test_the_lists_name_only_subcommands_that_exist():
    listed = set(REFUSALS) | set(NO_REFUSAL)
    assert sorted(listed - set(subcommands(cli.build_parser()))) == []
    assert sorted(set(REFUSALS) & set(NO_REFUSAL)) == []


def test_a_planted_subcommand_is_noticed():
    parser = cli.build_parser()
    [subs] = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
    subs.add_parser("planted")
    assert unlisted(parser) == ["planted"]


# -- the source -----------------------------------------------------------------------------


def literal_exits(source: str) -> Counter:
    """(function, code) for every literal exit code other than 0 and 3 in `source`.

    Counted: a `return`, and an assignment to `worst` or `exit_code`, holding such a number;
    `parser.error(...)` (2); `raise WatermillError(...)` (the base class, 1)."""
    found: Counter = Counter()

    def numbers(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            yield node.value
        elif isinstance(node, ast.IfExp):
            yield from numbers(node.body)
            yield from numbers(node.orelse)
        elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "max":
            for arg in node.args:
                yield from numbers(arg)

    for function in ast.walk(ast.parse(source)):
        if not isinstance(function, ast.FunctionDef):
            continue
        for node in ast.walk(function):
            codes = []
            returns = isinstance(node, ast.Return) and node.value is not None
            keeps = isinstance(node, ast.Assign) and any(
                getattr(t, "id", "") in ("worst", "exit_code") for t in node.targets)
            if returns or keeps:
                codes = list(numbers(node.value))
            elif isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "error":
                codes = [2]
            elif isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) \
                    and getattr(node.exc.func, "id", "") == "WatermillError":
                codes = [1]
            for code in codes:
                if code not in (0, 3):
                    found[(function.name, code)] += 1
    return found


#: (function, code): how many, and what they are.
OTHER_EXITS: dict[tuple[str, int], tuple[int, str]] = {
    ("cmd_validate", 1): (1, "the check ran and found drift or a bad contract"),
    ("cmd_add", 1): (1, "the sync step refused or failed after the project was registered"),
    ("cmd_doctor", 2): (1, CONFIG),
    ("cmd_release", 1): (1, "the release command failed"),
    ("cmd_land", 1): (1, "the land was attempted and failed"),
    ("cmd_annotate", 2): (1, BAD_INPUT),
    ("cmd_remember", 2): (1, BAD_INPUT),
    ("cmd_annotate_finding", 2): (5, BAD_INPUT),
    ("cmd_ship", 1): (1, "the push failed, or a stream label was refused"),
    ("cmd_agents", 2): (1, BAD_INPUT),
    ("_record", 2): (2, BAD_INPUT),
    ("_compare", 2): (1, BAD_INPUT),
    ("cmd_trial", 2): (3, BAD_INPUT + "; the unreachable last line"),
    ("_trial_enroll", 1): (1, "a label could not be written: a failure"),
    ("main", 2): (2, BAD_INPUT),
    ("main", 130): (1, "interrupted by the keyboard"),
}


def test_every_other_literal_exit_code_in_the_command_line_is_accounted_for():
    found = literal_exits(inspect.getsource(cli))
    assert dict(found) == {site: count for site, (count, _) in OTHER_EXITS.items()}, (
        "an exit code appeared or went: a refusal returns 3; anything else gets an "
        "OTHER_EXITS line with a reason")


def test_a_planted_exit_1_is_noticed():
    planted = inspect.getsource(cli) + (
        "\ndef cmd_planted(args):\n    print('refused')\n    return 1\n")
    before = literal_exits(inspect.getsource(cli))
    assert literal_exits(planted) - before == Counter({("cmd_planted", 1): 1})


# -- the failures beside those refusals stay 1 ----------------------------------------------


def test_add_whose_sync_step_fails_exits_1_and_stays_registered(world):
    root, ids = world

    assert exit_code(["--root", str(root), "add", "new", f"{ids['tmp']}/demo"]) == 1

    assert "name: new" in (root / "projects.yaml").read_text()


def test_a_local_sync_over_uncommitted_canon_refuses_with_3(world, monkeypatch, capsys):
    root, ids = world
    top = Path(ids["tmp"])
    for name in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(name, "t")
    for name in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(name, "t@t")
    (root / "canon/common/.claude/agents").mkdir(parents=True)
    (root / "canon/common/.claude/agents/crew.md").write_text("crew\n")
    subprocess.run(["git", "init", "-q", "-b", "main", str(top / "demo")], check=True)
    for args in (("add", "-A"), ("commit", "-q", "-m", "init")):
        subprocess.run(["git", "-C", str(top / "demo"), *args], check=True)
    assert exit_code(["--root", str(root), "sync", "demo", "--local", "--no-commit"]) == 0
    capsys.readouterr()
    before = tree(top, False)
    assert exit_code(["--root", str(root), "sync", "demo", "--local"]) == 3
    assert "is not committed" in capsys.readouterr().out
    assert tree(top, False) == before


def test_a_release_command_that_fails_exits_1(world, capsys):
    root, ids = world
    (Path(ids["tmp"]) / "demo" / "watermill.yaml").write_text(
        "version: 1\nname: demo\ncommands:\n  gate: 'true'\ngit:\n  base_branch: main\n"
        "queue:\n  kind: command\n  ready: 'true'\n  claim: 'true'\n  close: 'true'\n"
        "  release: 'false {id}'\n")

    assert exit_code(["--root", str(root), "release", "demo", "t-1"]) == 1

    assert capsys.readouterr().out == "could not release t-1\n"


def test_a_push_that_fails_exits_1(world, monkeypatch, capsys):
    root, _ = world

    def refused(*args, **kwargs):
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(urllib.request, "urlopen", refused)

    assert exit_code(["--root", str(root), "ship", "--url", "http://loki.invalid"]) == 1

    assert capsys.readouterr().out == "ship failed: could not reach Loki: connection refused\n"


def test_a_sweep_note_too_long_is_said_in_one_line(world, capsys):
    root, _ = world

    assert exit_code(["--root", str(root), "review", "--record", "--note", LONG]) == 3

    said = capsys.readouterr()
    assert (said.out.count("\n"), said.err) == (1, "")
    assert said.out.startswith("refused: ")


def test_the_command_as_a_process_refuses_with_3(world):
    """The one row run as the shell runs it, so `bin/watermill` passes the code on."""
    import sys

    root, _ = world
    script = Path(__file__).resolve().parent.parent / "bin" / "watermill"
    done = subprocess.run([sys.executable, str(script), "--root", str(root), "confirm", "f-nope"],
                          capture_output=True, text=True, timeout=60, check=False)
    assert done.returncode == 3, done.stdout + done.stderr
