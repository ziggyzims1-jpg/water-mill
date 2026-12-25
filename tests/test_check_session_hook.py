"""`make guard` refuses a second SessionStart hook in one sentence (scripts/check_session_hook.py).

Plain `bd init` in the factory adds one (`bd prime --hook-json`). The five tests in
test_session_start_hook.py that guard the hook's shape stay strict on purpose; this
only says, ahead of them, what happened and what to type. Seams: the script as a
command (exit code, stdout) and `make guard` (the real Makefile, in a folder that
holds only what the guard reads). The commands it prints are brought to a green gate
in a built starter by tests/instance/test_init_script.py, with the real bd.

The block that undoes plain `bd init` is the script's BLOCK; the guide carries the same
text, and the tests here take it from the guide and run it as written with plain `bash`
in a git repository that holds what bd's commit holds (no bd needed; the real bd's run
is the instance test's). The guide has a second block for a git with no name and email,
where bd stages its files and commits none; it is run the same way, ahead of the first.

Each guard has its own planted case, and the same case with that guard removed goes
through: a guard no case needs is not a guard.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from gate_make import gate_make

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "check_session_hook.py"
#: The guide: in this repository under the starter's overlay, in a built starter in docs/.
GUIDE = next(p for p in (REPO / "starter/files/docs/START-HERE.md", REPO / "docs/START-HERE.md")
             if p.is_file())
#: The words just before the block in the guide; the block is the next fenced one.
LEAD_IN = "the block below undoes the hook"
#: The words just before the second block: for when bd staged its files and committed none.
UNCOMMITTED_LEAD_IN = "so the block above stops"

sys.path.insert(0, str(SCRIPT.parent))
import check_session_hook  # noqa: E402

ONE = {"hooks": {"SessionStart": [{"matcher": "", "hooks": [{"type": "command", "command": "x"}]}]}}
# the shape plain `bd init` 1.3.4 left, measured in a built starter
TWO = {"hooks": {"SessionStart": ONE["hooks"]["SessionStart"] + [
    {"matcher": "", "hooks": [{"type": "command", "command": "bd prime --hook-json"}]}]}}


def settings(tmp_path: Path, data) -> Path:
    path = tmp_path / "settings.json"
    path.write_text(data if isinstance(data, str) else json.dumps(data))
    return path


def run(script: Path, *args: str):
    return subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True)


def test_one_session_start_hook_passes_silently(tmp_path):
    done = run(SCRIPT, str(settings(tmp_path, ONE)))
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


def test_a_second_hook_is_refused_in_one_sentence_that_names_what_to_type(tmp_path):
    done = run(SCRIPT, str(settings(tmp_path, TWO)))
    assert done.returncode == 1 and done.stderr == ""
    sentence, *commands = done.stdout.splitlines()
    assert sentence.startswith("guard: plain `bd init` added a second SessionStart hook")
    assert "`bd init --prefix water-mill --skip-hooks --skip-agents`" in sentence
    assert "if bd could not commit, START-HERE.md, section 7, says what to do first" in sentence
    assert sentence.count(". ") == 0 and sentence.endswith(".")  # one sentence
    assert "\n".join(commands) + "\n" == guide_block()  # the guide's block, as printed


def test_nothing_to_read_is_not_this_guards_to_report(tmp_path):
    for data in ("{not json", {}, {"hooks": {}}, {"hooks": {"SessionStart": "x"}}):
        assert run(SCRIPT, str(settings(tmp_path, data))).returncode == 0, data
    assert run(SCRIPT, str(tmp_path / "absent.json")).returncode == 0


def guard_folder(tmp_path: Path, data, makefile: str | None = None) -> Path:
    """What `make guard` reads: the Makefile, tests/, a .venv, the script and the settings."""
    root = tmp_path / "factory"
    (root / "tests").mkdir(parents=True)
    (root / "scripts").mkdir()
    (root / ".claude").mkdir()
    (root / ".venv").symlink_to(REPO / ".venv")
    shutil.copy(SCRIPT, root / "scripts" / SCRIPT.name)
    (root / "Makefile").write_text(makefile if makefile is not None else (REPO / "Makefile").read_text())
    (root / ".claude" / "settings.json").write_text(json.dumps(data))
    return root


def guard(root: Path):
    return subprocess.run([gate_make(), "guard"], cwd=root, capture_output=True, text=True)


def test_make_guard_stops_on_a_second_hook_and_passes_on_one(tmp_path):
    red = guard(guard_folder(tmp_path / "two", TWO))
    assert red.returncode != 0 and "guard: plain `bd init` added a second SessionStart hook" in red.stdout
    assert "guard: ok" not in red.stdout
    green = guard(guard_folder(tmp_path / "one", ONE))
    assert green.returncode == 0 and "guard: ok" in green.stdout


def test_the_same_case_goes_through_when_the_guard_line_is_removed(tmp_path):
    makefile = (REPO / "Makefile").read_text()
    kept = [ln for ln in makefile.splitlines(True) if "check_session_hook.py" not in ln]
    assert len(kept) == len(makefile.splitlines(True)) - 1
    done = guard(guard_folder(tmp_path, TWO, "".join(kept)))
    assert done.returncode == 0 and "guard: ok" in done.stdout


# -- the block that undoes plain `bd init`, as the guide gives it ------------------------------


def guide_block(text: str | None = None, lead_in: str = LEAD_IN) -> str:
    """The fenced block that follows `lead_in` in the guide, as text ('' when there is none)."""
    text = GUIDE.read_text() if text is None else text
    lead = re.search(r"\s+".join(map(re.escape, lead_in.split())), text)
    found = lead and re.compile(r"^```bash\n(.*?)^```$", re.M | re.S).search(text, lead.end())
    return found.group(1) if found else ""


def test_the_guide_gives_the_block_the_script_prints_and_it_opens_with_set_eu():
    block = guide_block()
    assert block == check_session_hook.BLOCK
    assert block.splitlines()[0] == "set -eu"


def test_the_guide_and_the_printed_sentence_state_the_same_condition():
    paragraph = " ".join(GUIDE.read_text().split())
    assert check_session_hook.CONDITION in check_session_hook.sentence()
    assert check_session_hook.CONDITION in paragraph[paragraph.find(LEAD_IN):][:600]


BD_SUBJECT = "bd init: initialize beads issue tracking"
#: What bd's commit adds, measured with bd 1.3.4 in a built starter (one file each stands in).
BD_FILES = (".beads/config.yaml", ".beads/hooks/pre-commit", ".codex/config.toml",
            ".cursor/hooks.json", ".agents/skills/beads/SKILL.md")


def git_env(tmp_path: Path) -> dict[str, str]:
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    return {"PATH": os.environ["PATH"], "HOME": str(home), "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}


def git(root: Path, env, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=root, env=env, capture_output=True, text=True)
    assert done.returncode == 0, (args, done.stderr)
    return done.stdout.strip()


def after_plain_bd_init(tmp_path: Path, hooks: str | None = "bd", skip: tuple[str, ...] = (),
                        committed: bool = True):
    """A repository whose latest commit is what plain `bd init` commits: a second hook,
    its blocks in CLAUDE.md and AGENTS.md, its folders. `hooks`: "bd" sets core.hooksPath
    the way bd does (the absolute path of .beads/hooks), None leaves it unset, any other
    value is set as is (a person's own). `committed=False` leaves bd's files staged and
    not committed, as bd does when git has no name and email."""
    root, env = tmp_path / "factory", git_env(tmp_path)
    (root / ".claude").mkdir(parents=True)
    git(root, env, "init", "-q", "-b", "main")
    (root / ".claude/settings.json").write_text(json.dumps(ONE))
    (root / "CLAUDE.md").write_text("mine\n")
    (root / "AGENTS.md").write_text("agents\n")
    git(root, env, "add", "-A")
    git(root, env, "commit", "-qm", "initial")
    (root / ".claude/settings.json").write_text(json.dumps(TWO))
    (root / "CLAUDE.md").write_text("mine\nbd's block\n")
    (root / "AGENTS.md").write_text("agents\nbd's block\n")
    for rel in BD_FILES:
        if not rel.startswith(skip):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text("bd\n")
    git(root, env, "add", "-A")
    if committed:
        git(root, env, "commit", "-qm", BD_SUBJECT)
    if hooks is not None:
        top = git(root, env, "rev-parse", "--show-toplevel")
        git(root, env, "config", "--local", "core.hooksPath", f"{top}/.beads/hooks" if hooks == "bd" else hooks)
    return root, env


def run_block(root: Path, env, block: str):
    """The block as written, with plain bash."""
    return subprocess.run(["bash", "-c", block], cwd=root, env=env, capture_output=True, text=True)


def without(block: str, old: str, new: str = "") -> str:
    """The block with one guard taken out (the guard must be there to take out)."""
    assert old in block, old
    return block.replace(old, new)


def hooks_path(root: Path, env) -> str | None:
    done = subprocess.run(["git", "config", "--local", "--get", "core.hooksPath"], cwd=root, env=env,
                          capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def subject(root: Path, env) -> str:
    return git(root, env, "log", "-1", "--format=%s")


@pytest.mark.parametrize("hooks", ["bd", ".beads/hooks"])
def test_right_after_plain_bd_init_the_block_undoes_it_and_keeps_the_task_list(tmp_path, hooks):
    root, env = after_plain_bd_init(tmp_path, hooks)
    done = run_block(root, env, guide_block())
    assert done.returncode == 0, done.stdout + done.stderr
    assert subject(root, env) == "undo plain bd init"
    assert json.loads((root / ".claude/settings.json").read_text()) == ONE
    assert (root / "CLAUDE.md").read_text() == "mine\n" and (root / "AGENTS.md").read_text() == "agents\n"
    assert (root / ".beads/config.yaml").is_file()
    assert not any((root / d).exists() for d in (".beads/hooks", ".codex", ".cursor", ".agents/skills/beads"))
    assert hooks_path(root, env) is None
    assert git(root, env, "status", "--short") == ""
    assert subprocess.run([sys.executable, str(SCRIPT), str(root / ".claude/settings.json")]).returncode == 0


# guard: the latest commit is bd's own


def test_after_a_later_commit_of_your_own_it_stops_and_changes_nothing(tmp_path):
    root, env = after_plain_bd_init(tmp_path)
    (root / "CLAUDE.md").write_text("mine\nbd's block\nmy own line\n")
    git(root, env, "commit", "-qam", "my own change")
    head, hooks = git(root, env, "rev-parse", "HEAD"), hooks_path(root, env)
    done = run_block(root, env, guide_block())
    assert done.returncode == 1
    assert done.stdout.startswith("stopped, nothing changed: the latest commit is not bd's own")
    assert git(root, env, "rev-parse", "HEAD") == head and git(root, env, "status", "--short") == ""
    assert (root / "CLAUDE.md").read_text().endswith("my own line\n") and hooks_path(root, env) == hooks


def test_without_the_check_a_later_commit_of_your_own_is_thrown_away(tmp_path):
    root, env = after_plain_bd_init(tmp_path)
    (root / "CLAUDE.md").write_text("mine\nbd's block\nmy own line\n")
    git(root, env, "commit", "-qam", "my own change")
    block = guide_block()
    case = block[block.index("case \"$(git log"):block.index("esac\n") + len("esac\n")]
    run_block(root, env, without(block, case))
    assert "my own line" not in (root / "CLAUDE.md").read_text()


def test_with_no_commit_from_bd_it_stops_and_changes_nothing(tmp_path):
    root, env = after_plain_bd_init(tmp_path)
    (root / "x").write_text("x\n")
    git(root, env, "add", "x")
    git(root, env, "commit", "-qm", "initial")  # bd staged its files, git had no name: no bd commit
    done = run_block(root, env, guide_block())
    assert done.returncode == 1 and done.stdout.startswith("stopped, nothing changed")


# guard: core.hooksPath is removed only when it is bd's

HOOKS_CASE = "case \"$hooks\" in"


def hooks_guard_removed(block: str) -> str:
    case = block[block.index(HOOKS_CASE):block.index("esac\n", block.index(HOOKS_CASE)) + len("esac\n")]
    return without(block, case, "git config --local --unset core.hooksPath\n")


def test_with_core_hookspath_unset_the_block_goes_on(tmp_path):
    root, env = after_plain_bd_init(tmp_path, hooks=None)
    done = run_block(root, env, guide_block())
    assert done.returncode == 0, done.stderr
    assert subject(root, env) == "undo plain bd init" and git(root, env, "status", "--short") == ""


def test_without_the_hooks_guard_an_unset_core_hookspath_stops_the_block(tmp_path):
    root, env = after_plain_bd_init(tmp_path, hooks=None)
    done = run_block(root, env, hooks_guard_removed(guide_block()))
    assert done.returncode != 0 and subject(root, env) == BD_SUBJECT


def test_a_core_hookspath_of_your_own_is_left_alone_and_said_so(tmp_path):
    root, env = after_plain_bd_init(tmp_path, hooks="my-hooks")
    done = run_block(root, env, guide_block())
    assert done.returncode == 0, done.stderr
    assert "left alone: core.hooksPath is my-hooks" in done.stdout
    assert hooks_path(root, env) == "my-hooks" and subject(root, env) == "undo plain bd init"


def test_without_the_hooks_guard_a_core_hookspath_of_your_own_is_removed(tmp_path):
    root, env = after_plain_bd_init(tmp_path, hooks="my-hooks")
    run_block(root, env, hooks_guard_removed(guide_block()))
    assert hooks_path(root, env) is None


# guard: set -eu (a step that fails stops the rest)


def test_a_step_that_fails_stops_the_rest_before_the_commit(tmp_path):
    root, env = after_plain_bd_init(tmp_path, skip=(".cursor",))  # a bd that wrote no .cursor/
    done = run_block(root, env, guide_block())
    assert done.returncode != 0 and subject(root, env) == BD_SUBJECT
    assert hooks_path(root, env) is not None


def test_without_set_eu_a_step_that_fails_goes_on_to_commit(tmp_path):
    root, env = after_plain_bd_init(tmp_path, skip=(".cursor",))
    run_block(root, env, without(guide_block(), "set -eu\n"))
    assert subject(root, env) == "undo plain bd init"


# -- the block for a git with no name and email: bd staged its files and committed none --------

COMMITTED_SUBJECT = "bd init: commit what bd init staged"


def commit_block() -> str:
    return guide_block(lead_in=UNCOMMITTED_LEAD_IN)


def guard_removed(block: str, start: str) -> str:
    """The block without the `if ... fi` check that starts with `start`."""
    begin = block.index(start)
    return without(block, block[begin:block.index("\nfi\n", begin) + len("\nfi\n")])


def commits(root: Path, env) -> list[str]:
    done = subprocess.run(["git", "log", "--format=%s"], cwd=root, env=env, capture_output=True, text=True)
    return done.stdout.splitlines()  # none at all: git log fails and prints nothing


def refused(root: Path, env, message: str, block: str | None = None) -> None:
    """The block stops with `message`, and commits, stages and edits nothing."""
    def state():
        return commits(root, env), git(root, env, "status", "--short"), git(root, env, "diff")

    before = state()
    done = run_block(root, env, commit_block() if block is None else block)
    assert done.returncode == 1 and done.stdout.startswith("stopped, nothing changed: " + message), (
        done.returncode, done.stdout, done.stderr)
    assert state() == before


def test_with_nothing_committed_by_bd_the_two_blocks_undo_it(tmp_path):
    root, env = after_plain_bd_init(tmp_path, committed=False)
    assert commit_block().splitlines()[0] == "set -eu"
    assert not re.search(r"!\S", commit_block())  # a pasted `!x` can mean history to bash
    for block in (commit_block(), guide_block()):
        done = run_block(root, env, block)
        assert done.returncode == 0, done.stdout + done.stderr
    assert commits(root, env) == ["undo plain bd init", COMMITTED_SUBJECT, "initial"]
    assert json.loads((root / ".claude/settings.json").read_text()) == ONE
    assert (root / "CLAUDE.md").read_text() == "mine\n" and (root / "AGENTS.md").read_text() == "agents\n"
    assert (root / ".beads/config.yaml").is_file() and not (root / ".beads/hooks").exists()
    assert hooks_path(root, env) is None and git(root, env, "status", "--short") == ""


# guard: there is a commit to go back to


def bd_files_staged_in_a_repository_with_no_commit(tmp_path: Path):
    root, env = tmp_path / "factory", git_env(tmp_path)
    root.mkdir()
    git(root, env, "init", "-q", "-b", "main")
    for rel in (*BD_FILES, "CLAUDE.md"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text("bd\n")
    git(root, env, "add", "-A")
    return root, env


def test_with_no_commit_yet_it_stops_and_changes_nothing(tmp_path):
    refused(*bd_files_staged_in_a_repository_with_no_commit(tmp_path), "this folder has no commit yet")


def test_without_the_commit_check_it_makes_a_first_commit_with_nothing_to_go_back_to(tmp_path):
    root, env = bd_files_staged_in_a_repository_with_no_commit(tmp_path)
    run_block(root, env, guard_removed(commit_block(), "if ! git rev-parse"))
    assert commits(root, env) == [COMMITTED_SUBJECT]


# guard: what bd staged is what is staged


def bd_committed_and_an_edit_of_your_own_staged(tmp_path: Path):
    root, env = after_plain_bd_init(tmp_path)
    (root / "CLAUDE.md").write_text("mine\nbd's block\nmy own line\n")
    git(root, env, "add", "CLAUDE.md")
    return root, env


def test_with_nothing_of_bds_staged_it_stops_and_changes_nothing(tmp_path):
    refused(*bd_committed_and_an_edit_of_your_own_staged(tmp_path), "what bd init staged is not staged here")


def test_without_that_check_your_own_edit_is_committed_as_if_it_were_bds(tmp_path):
    root, env = bd_committed_and_an_edit_of_your_own_staged(tmp_path)
    run_block(root, env, guard_removed(commit_block(), "if git diff --cached --quiet"))
    assert commits(root, env)[0] == COMMITTED_SUBJECT


# guard: nothing staged that bd did not write


def bd_staged_and_a_file_of_your_own_staged(tmp_path: Path, name: str = "mine.txt"):
    root, env = after_plain_bd_init(tmp_path, committed=False)
    (root / name).write_text("mine\n")
    git(root, env, "add", name)
    return root, env


#: One in the root, one in `.beads/`, one in each folder the block above deletes.
@pytest.mark.parametrize("name", ["mine.txt", ".beads/mine.txt", ".beads/hooks/commit-msg",
                                  ".codex/mine.toml", ".cursor/mine.txt", ".agents/skills/beads/mine.md"])
def test_with_a_staged_file_of_your_own_it_stops_and_changes_nothing(tmp_path, name):
    refused(*bd_staged_and_a_file_of_your_own_staged(tmp_path, name), f"also staged, and not written by bd init: {name}")


def test_without_that_check_your_own_staged_file_goes_into_the_commit(tmp_path):
    root, env = bd_staged_and_a_file_of_your_own_staged(tmp_path)
    run_block(root, env, guard_removed(commit_block(), 'if [ -n "$other" ]'))
    assert "mine.txt" in git(root, env, "show", "--name-only", "--format=", "HEAD").splitlines()


# guard: the three files the undo takes back have no change that is not staged


def bd_staged_and_a_later_edit(tmp_path: Path, name: str = "CLAUDE.md"):
    root, env = after_plain_bd_init(tmp_path, committed=False)
    with (root / name).open("a") as file:
        file.write("my own line\n")
    return root, env


@pytest.mark.parametrize("name", ["CLAUDE.md", "AGENTS.md", ".claude/settings.json"])
def test_with_an_unstaged_change_in_one_of_the_three_files_it_stops_and_changes_nothing(tmp_path, name):
    root, env = bd_staged_and_a_later_edit(tmp_path, name)
    refused(root, env, "settings.json, CLAUDE.md or AGENTS.md has a change not staged")
    assert (root / name).read_text().endswith("my own line\n")


def test_without_that_check_the_two_blocks_throw_your_later_edit_away(tmp_path):
    root, env = bd_staged_and_a_later_edit(tmp_path)
    run_block(root, env, guard_removed(commit_block(), "if ! git diff --quiet"))
    run_block(root, env, guide_block())
    assert "my own line" not in (root / "CLAUDE.md").read_text()


# guard: set -eu (a check that could not be made is not a check that passed)


def git_that_cannot_list_what_is_staged(tmp_path: Path, env) -> dict[str, str]:
    stand_in = tmp_path / "broken-git" / "git"
    stand_in.parent.mkdir()
    stand_in.write_text('#!/bin/sh\ncase "$*" in "diff --cached --name-only"*) exit 128 ;; esac\n'
                        f'exec "{shutil.which("git")}" "$@"\n')
    stand_in.chmod(0o755)
    return {**env, "PATH": f"{stand_in.parent}{os.pathsep}{env['PATH']}"}


def test_a_check_that_fails_to_run_stops_the_block_before_the_commit(tmp_path):
    root, env = bd_staged_and_a_file_of_your_own_staged(tmp_path)
    done = run_block(root, git_that_cannot_list_what_is_staged(tmp_path, env), commit_block())
    assert done.returncode != 0 and commits(root, env) == ["initial"]


def test_without_set_eu_a_check_that_fails_to_run_goes_on_to_commit(tmp_path):
    root, env = bd_staged_and_a_file_of_your_own_staged(tmp_path)
    run_block(root, git_that_cannot_list_what_is_staged(tmp_path, env), without(commit_block(), "set -eu\n"))
    assert commits(root, env)[0] == COMMITTED_SUBJECT
