"""scripts/make-example.sh (water-mill-r3j.5): the practice project a newcomer
gets beside the factory.

Every test runs the real script with real `git`, `make` and `python3` and asserts
on what it left on disk: the generated repository, its gate, and what the
factory's own commands make of it. Nothing here reads `starter/`, the registry
of this checkout or its history, because this file ships in the starter and must
pass there too.

Seams:
  * the script itself (exit code, the directory it leaves),
  * the example's own gate, `make verify`, run as a newcomer runs it,
  * `watermill add/validate/sync --local/doctor` against a throwaway factory root
    (`--root`) that carries `canon/`, so the exit codes are the real ones,
  * the README it writes, its `bin/watermill` lines run and its file names held
    to what that run really adds,
  * `Engine.run()` with the stub agent of tests/conftest.py, for the fence.

The example is generated twice per module, once without `bd` (the script is
pointed at a name that does not exist) and once with the real one; a test that
changes a tree works on a copy. Tests that need `bd` skip only themselves when
it is absent, exactly as tests/test_cloud_setup.py does, so the no-bd tests
still cover the refusal, the gate, the contract, the fence and the leak check.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from gate_make import gate_make

from watermill import sync
from watermill.caps import Caps
from watermill.cli import main
from watermill.contract import Contract
from watermill.engine import FAILED, Engine
from watermill.registry import Project, Registry

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "make-example.sh"
FENCED_SOURCE = "till/money.py"

needs_bd = pytest.mark.skipif(shutil.which("bd") is None, reason="needs real bd")


def _env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.pop("WATERMILL_ROOT", None)
    env.pop("MAKE_EXAMPLE_MAKE", None)
    env["BD_DOLT_AUTO_PUSH"] = "false"
    env.update(extra)
    return env


@pytest.fixture(autouse=True)
def _no_bd_metrics_file_left(_no_real_home, monkeypatch):
    """No test may start a bd that leaves its metrics file in the test's HOME. The
    caller's own switch is dropped, so only the fixture below can keep it away."""
    monkeypatch.delenv("BD_DISABLE_METRICS", raising=False)
    home = Path(os.environ["HOME"])
    yield
    assert not (home / ".config/bd").exists()  # where bd records a call with metrics on


@pytest.fixture(autouse=True)
def _bd_metrics_off(_no_bd_metrics_file_left, monkeypatch):
    """For the bd that `main()` and `Engine` start in this process, and for `_env`,
    which copies this environment. test_bd_metrics_off.py, not this file, checks that
    make-example.sh sets the switch itself."""
    monkeypatch.setenv("BD_DISABLE_METRICS", "1")


def _run_script(dest, *, bd=False, home=None, cwd=None, **env):
    """Run the script as a newcomer with no git identity: an empty HOME, no system
    config. `home` defaults to a fresh directory beside `dest` (pass it for a
    relative `dest`); `env` adds variables, `cwd` is where the script starts."""
    extra = {} if bd else {"MAKE_EXAMPLE_BD": "no-such-bd-for-this-test"}
    args = [] if dest is None else [str(dest)]
    if home is None and dest is not None:
        assert Path(dest).is_absolute(), "pass home= with a relative dest"
        home = Path(dest).parent / f".home-{Path(dest).name}"
    if home is not None:
        home.mkdir(parents=True, exist_ok=True)
        extra.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"),
                     GIT_CONFIG_NOSYSTEM="1")
    extra.update(env)
    return subprocess.run(["bash", str(SCRIPT), *args], env=_env(**extra), cwd=cwd,
                          capture_output=True, text=True, timeout=120)


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, env=_env(), capture_output=True,
                          text=True, check=True).stdout.strip()


def _bd(repo, *args):
    return subprocess.run(["bd", *args], cwd=repo, env=_env(), capture_output=True,
                          text=True, check=True).stdout


def _make_verify(repo):
    return subprocess.run([gate_make(), "verify"], cwd=repo, env=_env(), capture_output=True,
                          text=True, timeout=120)


def _snapshot(path):
    return {p.relative_to(path).as_posix(): p.read_bytes()
            for p in sorted(path.rglob("*")) if p.is_file()}


@pytest.fixture(scope="module")
def plain(tmp_path_factory):
    """An example made without bd. Read only: copy it before changing anything."""
    dest = tmp_path_factory.mktemp("plain") / "example"
    done = _run_script(dest)
    assert done.returncode == 0, done.stderr
    return dest


@pytest.fixture(scope="module")
def with_bd(tmp_path_factory):
    """An example made with the real bd (one Dolt init, about 3 s)."""
    if shutil.which("bd") is None:
        pytest.skip("needs real bd")
    dest = tmp_path_factory.mktemp("withbd") / "example"
    done = _run_script(dest, bd=True)
    assert done.returncode == 0, done.stderr
    return dest


@pytest.fixture
def copy_of(tmp_path):
    def _copy(src):
        dest = tmp_path / "copy"
        shutil.copytree(src, dest, symlinks=True)
        return dest
    return _copy


# -- refusals -----------------------------------------------------------------


def test_a_missing_argument_is_a_usage_error():
    done = _run_script(None)
    assert done.returncode == 2
    assert "usage:" in done.stderr


def test_a_non_empty_dir_is_refused_and_nothing_is_written(tmp_path):
    dest = tmp_path / "mine"
    dest.mkdir()
    (dest / "notes.txt").write_text("already here\n")
    before = _snapshot(dest)
    done = _run_script(dest)
    assert done.returncode == 3, done.stdout + done.stderr
    assert "not empty" in done.stderr
    assert _snapshot(dest) == before
    assert sorted(p.name for p in dest.iterdir()) == ["notes.txt"]


def test_a_path_that_is_a_file_is_refused(tmp_path):
    dest = tmp_path / "a-file"
    dest.write_text("x\n")
    assert _run_script(dest).returncode == 3
    assert dest.read_text() == "x\n"


def test_an_existing_empty_dir_is_used(tmp_path):
    dest = tmp_path / "empty"
    dest.mkdir()
    assert _run_script(dest).returncode == 0
    assert (dest / "watermill.yaml").is_file()


@pytest.fixture
def lookalike(tmp_path):
    """A start directory `work` (holding one file), and a non-empty directory
    elsewhere that a careless `cd` could land in instead of the one checked."""
    work = tmp_path / "work"
    work.mkdir()
    (work / "keep.txt").write_text("mine\n")
    elsewhere = tmp_path / "elsewhere"
    (elsewhere / "ex").mkdir(parents=True)
    (elsewhere / "ex" / "notes.txt").write_text("already here\n")
    return work, elsewhere, tmp_path / "home"


def _wrote_example_in(path):
    return (path / "watermill.yaml").is_file() and (path / ".git").is_dir()


def test_cdpath_does_not_send_the_script_into_another_directory(lookalike):
    # `ex` is new in the start directory; a CDPATH entry holds a non-empty `ex`.
    work, elsewhere, home = lookalike
    before = _snapshot(elsewhere)
    done = _run_script("ex", home=home, cwd=work, CDPATH=str(elsewhere))
    assert done.returncode == 0, done.stdout + done.stderr
    assert _snapshot(elsewhere) == before
    assert _wrote_example_in(work / "ex")


def test_a_dash_is_a_directory_name_not_oldpwd(lookalike):
    work, elsewhere, home = lookalike
    before = _snapshot(elsewhere)
    done = _run_script("-", home=home, cwd=work, OLDPWD=str(elsewhere / "ex"))
    assert done.returncode == 0, done.stdout + done.stderr
    assert _snapshot(elsewhere) == before
    assert _wrote_example_in(work / "-")


def test_a_name_starting_with_a_dash_is_a_name_not_an_option(lookalike):
    work, _, home = lookalike
    done = _run_script("-x", home=home, cwd=work)
    assert done.returncode == 0, done.stdout + done.stderr
    assert _wrote_example_in(work / "-x")
    assert sorted(p.name for p in work.iterdir()) == ["-x", "keep.txt"]


def test_a_non_empty_dir_named_with_a_dash_is_refused(lookalike):
    work, _, home = lookalike
    (work / "-x").mkdir()
    (work / "-x" / "notes.txt").write_text("already here\n")
    before = _snapshot(work)
    done = _run_script("-x", home=home, cwd=work)
    assert done.returncode == 3, done.stdout + done.stderr
    assert _snapshot(work) == before


def test_a_directory_that_cannot_be_listed_is_refused_not_taken_as_empty(tmp_path):
    # Root reads any directory whatever its mode bits (these tests run as root
    # in the cloud), so the unreadable listing is a stand-in `ls` that fails.
    dest = tmp_path / "unreadable"
    dest.mkdir()
    shims = tmp_path / "shims"
    shims.mkdir()
    fake_ls = shims / "ls"
    fake_ls.write_text("#!/bin/sh\necho 'ls: cannot open directory: Permission denied' >&2\n"
                       "exit 2\n")
    fake_ls.chmod(0o755)
    done = _run_script(dest, PATH=f"{shims}{os.pathsep}{os.environ['PATH']}")
    assert done.returncode == 3, done.stdout + done.stderr
    assert "cannot be read" in done.stderr
    assert list(dest.iterdir()) == []


def test_a_failure_part_way_exits_1_even_when_the_command_returned_3(tmp_path):
    # 3 means "refused, nothing written"; a bd that fails with 3 after the files
    # are written must not read as that.
    bd = tmp_path / "failing-bd"
    bd.write_text("#!/bin/sh\nexit 3\n")
    bd.chmod(0o755)
    dest = tmp_path / "ex"
    done = _run_script(dest, bd=True, MAKE_EXAMPLE_BD=str(bd))
    assert done.returncode == 1, done.stdout + done.stderr
    assert "failed part-way" in done.stderr


# -- the generated repository ---------------------------------------------------


def test_the_example_is_a_fresh_repository_with_one_commit_on_main(plain):
    assert _git(plain, "rev-list", "--count", "HEAD") == "1"
    assert _git(plain, "branch", "--show-current") == "main"
    assert _git(plain, "status", "--porcelain") == ""
    assert _git(plain, "remote") == ""
    tracked = set(_git(plain, "ls-files").splitlines())
    for path in ("Makefile", "README.md", "watermill.yaml", ".gitignore",
                 ".github/workflows/verify.yml", FENCED_SOURCE, "till/receipt.py",
                 "tests/test_rules.py", ".beads/issues.jsonl"):
        assert path in tracked, path


def test_with_no_git_identity_a_neutral_one_is_set_in_the_example_only(plain):
    assert _git(plain, "config", "--local", "user.email") == "example@example.invalid"
    assert _git(plain, "config", "--local", "user.name") == "Example Maker"


def test_an_identity_already_configured_is_left_alone(tmp_path):
    home = tmp_path / "home"
    (home / ".config").mkdir(parents=True)
    (home / ".gitconfig").write_text("[user]\n\tname = Someone\n\temail = a@example.org\n")
    dest = tmp_path / "ex"
    assert _run_script(dest, home=home).returncode == 0
    local = subprocess.run(["git", "config", "--local", "--get", "user.email"], cwd=dest,
                           capture_output=True, text=True)
    assert local.returncode == 1 and local.stdout == ""


def test_ci_runs_exactly_the_gate(plain):
    workflow = yaml.safe_load((plain / ".github/workflows/verify.yml").read_text())
    runs = [step["run"] for job in workflow["jobs"].values()
            for step in job["steps"] if "run" in step]
    assert runs == ["make verify"]
    assert Contract.load(plain / "watermill.yaml").commands.gate == "make verify"


def test_three_ready_beads_ship_in_the_jsonl(plain):
    rows = [json.loads(line) for line in
            (plain / ".beads/issues.jsonl").read_text().splitlines() if line.strip()]
    assert [r["id"] for r in rows] == ["example-1", "example-2", "example-3"]
    assert {r["status"] for r in rows} == {"open"}
    assert {r["issue_type"] for r in rows} == {"task"}


def test_without_bd_the_script_says_what_it_skipped(tmp_path):
    done = _run_script(tmp_path / "ex")
    assert done.returncode == 0
    assert "no beads database" in done.stdout
    assert "bd import .beads/issues.jsonl" in done.stdout


@pytest.mark.parametrize(("given", "printed"), [
    ({}, "make"),                                          # run on its own
    ({"MAKE_EXAMPLE_MAKE": ""}, "make"),
    ({"MAKE_EXAMPLE_MAKE": "gmake"}, "gmake"),             # the caller's choice
    ({"MAKE_EXAMPLE_MAKE": "$(touch ran) %s"}, "$(touch ran) %s"),   # printed, never run
])
def test_the_last_line_names_the_make_the_caller_chose(tmp_path, given, printed):
    dest = tmp_path / "ex"
    done = _run_script(dest, cwd=tmp_path, **given)
    assert done.returncode == 0, done.stderr
    assert done.stdout.splitlines()[-1] == (
        f'make-example: next: cd "{dest.resolve()}" && {printed} verify, then read README.md')
    assert not (tmp_path / "ran").exists() and not (dest / "ran").exists()
    # only the line said to a person follows the caller: the gate and CI stay `make verify`
    assert Contract.load(dest / "watermill.yaml").commands.gate == "make verify"
    assert "- run: make verify\n" in (dest / ".github/workflows/verify.yml").read_text()


# -- the gate -----------------------------------------------------------------


def test_make_verify_passes_and_leaves_the_tree_clean(plain, copy_of):
    repo = copy_of(plain)
    done = _make_verify(repo)
    assert done.returncode == 0, done.stdout + done.stderr
    assert re.search(r"Ran \d+ tests", done.stderr)
    # Doctor and every run refuse a dirty tree: the gate must leave none behind.
    assert _git(repo, "status", "--porcelain") == ""


def test_a_planted_bug_fails_the_gate(plain, copy_of):
    repo = copy_of(plain)
    receipt = repo / "till/receipt.py"
    text = receipt.read_text()
    planted = text.replace("money.percent_of(self.subtotal - self.discount, TAX_PERCENT)",
                           "money.percent_of(self.subtotal, TAX_PERCENT)")
    assert planted != text
    receipt.write_text(planted)
    done = _make_verify(repo)
    assert done.returncode != 0
    assert "test_a_worked_example" in done.stderr


def test_the_obvious_average_breaks_the_money_rule(plain, copy_of):
    """example-2's premise: `/` and `round()` are what the gate refuses."""
    repo = copy_of(plain)
    receipt = repo / "till/receipt.py"
    receipt.write_text(receipt.read_text() + (
        "\n\ndef average_item_cents(receipt):\n"
        "    items = sum(line.quantity for line in receipt.lines)\n"
        "    return round(receipt.subtotal / items)\n"))
    done = _make_verify(repo)
    assert done.returncode != 0
    assert "test_the_till_keeps_the_rule" in done.stderr
    assert "true division" in done.stderr and "round()" in done.stderr


# -- the factory's view of it ------------------------------------------------------


@pytest.fixture
def factory(tmp_path):
    """A throwaway factory root: never this checkout's projects.yaml."""
    root = tmp_path / "factory"
    root.mkdir()
    return root


def test_add_then_validate_accepts_the_contract(plain, factory, capsys):
    assert main(["--root", str(factory), "add", "example", str(plain), "--no-sync"]) == 0
    assert [p.name for p in Registry.load(factory).projects] == ["example"]
    assert main(["--root", str(factory), "validate", "example"]) == 0
    out = capsys.readouterr().out
    assert "example: ok" in out
    assert "gate:    make verify" in out
    assert "fence:   5 path(s)" in out
    assert "queue:   beads" in out


@pytest.fixture
def canon_factory(tmp_path):
    """A throwaway factory root that carries this checkout's `canon/` (the practice
    project's `validate` has something to differ from), and whose own copy of canon
    is current, so the example's line is the only one that can be red. The test above
    runs against a root with no `canon/` and so could not see this."""
    root = tmp_path / "factory"
    root.mkdir()
    shutil.copytree(ROOT / "canon", root / "canon", ignore=shutil.ignore_patterns("workshop"))
    sync.apply_plan(root, sync.make_plan(root, sync.fs_reader(root), "project"))
    return root


def test_against_a_factory_with_canon_validate_is_red_until_the_local_sync_and_green_after(
        plain, copy_of, canon_factory, capsys):
    repo = copy_of(plain)
    assert main(["--root", str(canon_factory), "add", "example", str(repo), "--no-sync"]) == 0
    assert main(["--root", str(canon_factory), "validate", "example"]) == 1
    red = capsys.readouterr().out
    assert "example: synced files DIFFER from canon: " in red
    assert " files missing (first three: " in red
    # the fix it names is one a project with no remote can run
    assert "watermill sync example --local" in red
    assert subprocess.run(["git", "remote"], cwd=repo, capture_output=True, text=True,
                          env=_env()).stdout == ""

    head = _git(repo, "rev-parse", "HEAD")
    assert main(["--root", str(canon_factory), "sync", "example", "--local"]) == 0
    assert _git(repo, "rev-list", "--count", f"{head}..HEAD") == "1"
    assert _git(repo, "status", "--porcelain") == ""
    for rel in (".claude/agents/millstone.md", ".claude/agents/sluice.md",
                ".claude/skills/mill/SKILL.md", ".agents/skills/mill/SKILL.md",
                ".claude/hooks/block-dangerous-git.py", ".claude/settings.json"):
        assert (repo / rel).is_file(), rel
    capsys.readouterr()
    assert main(["--root", str(canon_factory), "validate", "example"]) == 0
    assert "example: synced files match canon" in capsys.readouterr().out
    assert main(["--root", str(canon_factory), "sync", "example", "--local"]) == 0
    assert _git(repo, "rev-list", "--count", f"{head}..HEAD") == "1"   # a rerun adds nothing


def test_the_example_still_passes_its_own_gate_after_the_local_sync(
        plain, copy_of, canon_factory):
    repo = copy_of(plain)
    assert main(["--root", str(canon_factory), "add", "example", str(repo), "--no-sync"]) == 0
    assert main(["--root", str(canon_factory), "sync", "example", "--local"]) == 0
    done = _make_verify(repo)
    assert done.returncode == 0, done.stderr
    assert _git(repo, "status", "--porcelain") == ""


@needs_bd
def test_against_a_factory_with_canon_doctor_with_the_gate_passes_after_the_local_sync(
        with_bd, copy_of, canon_factory, capsys):
    repo = copy_of(with_bd)
    root = str(canon_factory)
    assert main(["--root", root, "add", "example", str(repo), "--no-sync"]) == 0
    assert main(["--root", root, "sync", "example", "--local"]) == 0
    assert main(["--root", root, "validate", "example"]) == 0
    capsys.readouterr()
    code = main(["--root", root, "doctor", "example", "--gate", "--agent", sys.executable])
    out = capsys.readouterr().out
    assert code == 0, out
    assert "clean tree" in out and "3 ready" in out
    assert _git(repo, "status", "--porcelain") == ""


def test_the_fence_covers_the_gate_the_workflow_and_the_money_file(plain):
    fence = Contract.load(plain / "watermill.yaml").fence
    for path in ("Makefile", "watermill.yaml", ".github/workflows/verify.yml",
                 FENCED_SOURCE, "tests/test_rules.py"):
        assert fence.violations([path]) == [path], path
    assert fence.violations(["till/receipt.py", "tests/test_receipt.py",
                             ".beads/issues.jsonl", "README.md"]) == []


def _readme_commands(repo):
    """The `bin/watermill` lines of the example's README, as a newcomer types them."""
    lines = (repo / "README.md").read_text(encoding="utf-8").splitlines()
    typed = [line.replace("<this directory>", shlex.quote(str(repo))) for line in lines
             if line.startswith("       bin/watermill ")]
    return [shlex.split(line)[1:] for line in typed]


@needs_bd
def test_the_readmes_register_commands_pass_as_written(with_bd, copy_of, canon_factory, capsys):
    repo = copy_of(with_bd)
    commands = _readme_commands(repo)
    assert [c[0] for c in commands] == ["add", "validate", "doctor"]
    for args in commands:
        if args[0] == "doctor":
            args += ["--agent", sys.executable]   # no agent is installed where the tests run
        code = main(["--root", str(canon_factory), *args])
        assert code == 0, f"{args}: {capsys.readouterr().out}"
    assert _git(repo, "rev-list", "--count", "HEAD") == "2"
    assert _git(repo, "remote") == ""


def test_the_readme_names_every_file_registering_adds(plain, copy_of, canon_factory):
    repo = copy_of(plain)
    readme = (repo / "README.md").read_text(encoding="utf-8")
    before = set(_git(repo, "ls-files").splitlines())
    assert main(["--root", str(canon_factory), "add", "example", str(repo)]) == 0
    added = set(_git(repo, "ls-files").splitlines()) - before
    # Only this paragraph: the fence row and the one about bd name whole folders too.
    paragraph = readme[readme.index("\nRegistering the project"):readme.index("\nWhen `bd` was")]
    named = re.findall(r"`([^`\s]+)`", paragraph)
    unnamed = sorted(path for path in added
                     if not any(path == n or (n.endswith("/") and n.startswith(".")
                                              and path.startswith(n)) for n in named))
    assert added and not unnamed
    # and what it says about when the second workflow acts is what the file says
    workflows = {path for path in added if path.startswith(".github/workflows/")}
    assert workflows == {".github/workflows/beads-sync.yml"}
    on = yaml.safe_load((repo / ".github/workflows/beads-sync.yml").read_text())[True]
    assert on == {"push": {"branches": ["claude/**"], "paths": [".beads/issues.jsonl"]}}
    assert "a `claude/...` branch is pushed with a change to `.beads/issues.jsonl`" in (
        " ".join(readme.split()))


def test_the_readme_says_to_skip_add_where_init_has_registered(plain, copy_of, canon_factory):
    """What `scripts/init.sh --example` runs, then the README's first command."""
    repo = copy_of(plain)
    root = str(canon_factory)
    assert main(["--root", root, "add", "example", str(repo), "--no-sync"]) == 0
    assert main(["--root", root, "sync", "example", "--local"]) == 0
    assert main(["--root", root, "add", "example", str(repo)]) == 3
    readme = " ".join((repo / "README.md").read_text(encoding="utf-8").split())
    assert "it is registered already: skip the first command" in readme


def test_the_readme_says_what_has_and_has_not_run_in_codex(plain):
    """In the words the factory's own guide uses, so neither goes stale alone."""
    readme, guide = (" ".join(path.read_text(encoding="utf-8").split())
                     for path in (plain / "README.md", ROOT / "docs" / "ONBOARDING.md"))
    for said in ("One practice bead has been run through the four roles once in Codex, "
                 "by the owner, on 2026-12-09",
                 "everything else on that page is still unrun in Codex"):
        assert said in guide and said in readme
    assert "nothing has been run in Codex" not in readme


def _stub_queue(where: Path, task_id: str) -> dict:
    from conftest import STUB_QUEUE

    where.mkdir()
    script = where / "stub_queue.py"
    script.write_text(STUB_QUEUE)
    (where / "queue.json").write_text(json.dumps([{
        "id": task_id, "title": "Accept a currency sign", "spec": "",
        "issue_type": "task", "status": "open"}]))
    py = sys.executable
    return {
        "kind": "command",
        "ready": f"{py} {script} ready", "stale": f"{py} {script} stale",
        "show": f"{py} {script} show {{id}}", "claim": f"{py} {script} claim {{id}}",
        "release": f"{py} {script} release {{id}}", "close": f"{py} {script} close {{id}}",
        "comment": f"{py} {script} comment {{id}} {{text}}",
    }


def _fence_crossing_agent(where: Path) -> str:
    """The engine tests' stub agent, pointed at the example's fenced file."""
    from conftest import STUB_AGENT

    assert "PROTECTED.md" in STUB_AGENT
    agent = where / "stub_agent.py"
    agent.write_text(STUB_AGENT.replace("PROTECTED.md", FENCED_SOURCE))
    return f"{sys.executable} {agent}"


def _engine(repo, contract, tmp_path):
    project = Project(name="example", path=repo, contract_path=None, enabled=True,
                      root=tmp_path)
    caps = Caps.resolve(contract.caps, {"max_spend_cents": 1_000, "max_tasks": 1})
    return Engine(project, contract, caps, tmp_path / "logs" / "run-1",
                  agent_command=_fence_crossing_agent(tmp_path), skip_backup=True)


def test_an_edit_to_the_fenced_file_is_reported_by_the_engine(
        plain, copy_of, tmp_path, stub_env):
    repo = copy_of(plain)
    raw = yaml.safe_load((repo / "watermill.yaml").read_text())
    raw["queue"] = _stub_queue(tmp_path / "queue", "example-3")
    contract = Contract.parse(raw)
    before_log = _git(repo, "rev-parse", "HEAD")
    before = (repo / FENCED_SOURCE).read_bytes()
    stub_env("fenced", STUB_TASK_ID="example-3")

    state = _engine(repo, contract, tmp_path).run()

    assert [t.outcome for t in state.tasks] == [FAILED]
    assert "modified fenced path(s): till/money.py" in state.tasks[0].reason
    assert (repo / FENCED_SOURCE).read_bytes() == before
    assert _git(repo, "rev-parse", "main") == before_log


# -- nothing in it names the owner's projects -------------------------------------
# Only the scanner's behaviour on a planted factory ships. The check against THIS
# checkout's registry and word list is tests/instance/test_real_tree_names.py: in a
# starter, the newcomer's own `watermill add example ...` would make it fail.


def _offenders(tree: Path, patterns) -> list[str]:
    hits = []
    for path in [SCRIPT] + sorted(tree.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for p in patterns:
            if p.rx.search(text):
                hits.append(f"{path.name}: {p.label}")
    return hits


def test_the_leak_check_finds_a_planted_name(plain, copy_of, tmp_path):
    from watermill.leakcheck import forbidden

    root = tmp_path / "other-factory"
    root.mkdir()
    (root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: acme-widgets\n    path: ../acme-widgets\n")
    repo = copy_of(plain)
    (repo / "README.md").write_text("Borrowed from Acme Widgets.\n")
    assert _offenders(repo, forbidden(root)) == [
        "README.md: registered project 'acme-widgets'"]


# -- with the real bd -----------------------------------------------------------------


@needs_bd
def test_with_bd_the_three_beads_are_ready_in_one_clean_commit(with_bd):
    assert _git(with_bd, "rev-list", "--count", "HEAD") == "1"
    assert _git(with_bd, "status", "--porcelain") == ""
    assert sorted(r["id"] for r in json.loads(_bd(with_bd, "ready", "--json"))) == [
        "example-1", "example-2", "example-3"]
    # --skip-agents: bd wrote no agent instructions of its own into the project.
    for path in ("CLAUDE.md", "AGENTS.md", ".claude", ".codex", ".cursor"):
        assert not (with_bd / path).exists(), path
    tracked = set(_git(with_bd, "ls-files").splitlines())
    assert {".beads/config.yaml", ".beads/metadata.json"} <= tracked


_DRIFT = ("this is the alarm for the day the pinned bd (BD_VERSION in scripts/cloud-setup.sh) "
          "changes what `bd export` writes: the bead file scripts/make-example.sh writes no "
          "longer matches it. Rewrite the three lines of that file as `bd export` now writes "
          "them, or tailrace's close step will see every line differ and stop on the first "
          "bead of every practice run")


@needs_bd
def test_import_then_export_gives_back_the_bead_file_byte_for_byte(plain, with_bd, copy_of):
    written = (plain / ".beads/issues.jsonl").read_bytes()
    # the same bytes whether or not bd was there when the script ran
    assert (with_bd / ".beads/issues.jsonl").read_bytes() == written
    repo = copy_of(with_bd)
    _bd(repo, "import", ".beads/issues.jsonl")
    exported = _bd(repo, "export").encode()
    assert exported == written, _DRIFT
    rows = [json.loads(line) for line in exported.decode().splitlines()]
    assert [(r["id"], r["priority"], r["created_at"], r["updated_at"]) for r in rows] == [
        ("example-1", 2, "2026-12-08T00:00:00Z", "2026-12-08T00:00:00Z"),
        ("example-2", 2, "2026-12-08T00:00:00Z", "2026-12-08T00:00:00Z"),
        ("example-3", 2, "2026-12-08T00:00:00Z", "2026-12-08T00:00:00Z")]
    assert rows[2]["description"].startswith('Goal: staff type prices with a dollar sign. '
                                              'parse_line("2 x Coffee @ $4.50")')
    assert "\n\nVerification: " in rows[0]["description"]


@needs_bd
def test_closing_one_bead_changes_only_that_beads_line(with_bd, copy_of):
    repo = copy_of(with_bd)
    before = (repo / ".beads/issues.jsonl").read_text().splitlines()
    _bd(repo, "close", "example-2")
    after = _bd(repo, "export").splitlines()
    assert len(after) == len(before) == 3
    assert [a == b for a, b in zip(after, before, strict=True)] == [True, False, True], _DRIFT
    closed = json.loads(after[1])
    assert (closed["id"], closed["status"]) == ("example-2", "closed")
    assert "closed_at" in closed


@needs_bd
def test_doctor_with_the_gate_passes(with_bd, copy_of, factory, capsys):
    repo = copy_of(with_bd)
    assert main(["--root", str(factory), "add", "example", str(repo), "--no-sync"]) == 0
    code = main(["--root", str(factory), "doctor", "example", "--gate",
                 "--agent", sys.executable])
    out = capsys.readouterr().out
    assert code == 0, out
    assert "3 ready" in out
    assert _git(repo, "status", "--porcelain") == ""


@needs_bd
def test_with_the_real_queue_a_fence_crossing_is_discarded_and_the_bead_released(
        with_bd, copy_of, tmp_path, stub_env, monkeypatch):
    repo = copy_of(with_bd)
    monkeypatch.setenv("BD_DOLT_AUTO_PUSH", "false")
    contract = Contract.load(repo / "watermill.yaml")
    stub_env("fenced", STUB_TASK_ID="example-3")

    state = _engine(repo, contract, tmp_path).run()

    assert [t.outcome for t in state.tasks] == [FAILED]
    assert "modified fenced path(s): till/money.py" in state.tasks[0].reason
    assert len(json.loads(_bd(repo, "ready", "--json"))) == 3  # claimed, then released
