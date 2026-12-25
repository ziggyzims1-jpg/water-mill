"""`watermill sync <project> --local`: canon into a project that has no remote.

Real git throughout, in temporary repositories, and nothing here can reach a
network: a project's remote, where it has one, is a path that does not exist, so
a command that tried to fetch or push would fail the test.

Seams:
  * `watermill sync --local` through `watermill.cli.main` (exit code, files, history),
  * `watermill validate` / `drift` through `main` (what a newcomer reads next),
  * `sync.sync_project` against a bare repository, only to compare its bytes with
    the local route's: both must write exactly what canon renders.
"""

from __future__ import annotations

import json
import os
import re
import subprocess

import pytest

from watermill import sync
from watermill.cli import main

AGENT = "---\nname: x\n---\n\nbody\n"
SKILL = "---\nname: s\n---\n\nskill body\n"
HOOK = "#!/usr/bin/env python3\nprint('guard')\n"
MANAGED = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
    {"type": "command", "command": "python3 $CLAUDE_PROJECT_DIR/.claude/hooks/guard.py"}]}]}}
CONTRACT = "version: 1\nname: app\ncommands:\n  gate: make verify\ngit:\n  base_branch: main\n"
IDENT = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
         "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}


@pytest.fixture(autouse=True)
def _identity(monkeypatch):
    for k, v in IDENT.items():
        monkeypatch.setenv(k, v)


def git(repo, *args, check=True):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if check:
        assert done.returncode == 0, done.stderr
    return done.stdout


def factory(tmp_path):
    root = tmp_path / "factory"
    base = root / "canon/common/.claude"
    for rel, text in (("agents/crew.md", AGENT), ("skills/mill/SKILL.md", SKILL),
                      ("hooks/guard.py", HOOK)):
        (base / rel).parent.mkdir(parents=True, exist_ok=True)
        (base / rel).write_text(text)
    (root / "canon/settings.managed.json").write_text(json.dumps(MANAGED))
    return root


def project(tmp_path, files=None, remote=False):
    app = tmp_path / "app"
    subprocess.run(["git", "init", "-q", "-b", "main", str(app)], check=True)
    (app / "watermill.yaml").write_text(CONTRACT)
    (app / "README.md").write_text("hi\n")
    for rel, text in (files or {}).items():
        (app / rel).parent.mkdir(parents=True, exist_ok=True)
        (app / rel).write_text(text)
    git(app, "add", "-A")
    git(app, "commit", "-q", "-m", "init")
    if remote:
        git(app, "remote", "add", "origin", str(tmp_path / "no-such-remote.git"))
    return app


def register(root, app, extra=""):
    (root / "projects.yaml").write_text(
        f"version: 1\nprojects:\n  - name: app\n    path: {os.path.relpath(app, root)}\n" + extra)
    # the factory's own copy is current, so validate's only red line can be the project's
    sync.apply_plan(root, sync.make_plan(root, sync.fs_reader(root), "project"))


def local(root, *flags):
    return main(["--root", str(root), "sync", "app", "--local", *flags])


def tree(path):
    return {p.relative_to(path).as_posix(): p.read_bytes()
            for p in sorted(path.rglob("*")) if p.is_file() and ".git" not in p.parts}


def setup(tmp_path, **kw):
    root = factory(tmp_path)
    app = project(tmp_path, **kw)
    register(root, app)
    return root, app


# -- what it writes ------------------------------------------------------------------


def test_it_writes_the_bytes_a_pull_request_would_carry(tmp_path):
    root = factory(tmp_path)
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
    pr_dir = tmp_path / "pr"
    pr_dir.mkdir()
    via_pr = project(pr_dir)
    git(via_pr, "remote", "add", "origin", str(remote))
    git(via_pr, "push", "-q", "origin", "main")
    sync.sync_project(root, "app", via_pr, "main", open_pr=lambda *a: "u", find_pr=lambda *a: "")
    branch = next(b.strip() for b in git(remote, "branch", "--list").splitlines()
                  if "sync/" in b)
    carried = {rel: subprocess.run(["git", "-C", str(remote), "show", f"{branch}:{rel}"],
                                   capture_output=True).stdout
               for rel in git(remote, "ls-tree", "-r", "--name-only", branch).split()
               if rel not in ("README.md", "watermill.yaml")}

    local_dir = tmp_path / "local"
    local_dir.mkdir()
    app = project(local_dir)
    register(root, app)
    assert local(root) == 0
    written = {rel: data for rel, data in tree(app).items()
               if rel not in ("README.md", "watermill.yaml")}
    assert written == carried
    assert ".claude/settings.json" in written and ".agents/skills/mill/SKILL.md" in written


def test_it_makes_one_local_commit_of_exactly_the_files_it_wrote_and_leaves_a_clean_tree(
        tmp_path, capsys):
    root, app = setup(tmp_path)
    before = git(app, "rev-parse", "HEAD").strip()
    assert local(root) == 0
    out = capsys.readouterr().out
    assert git(app, "rev-list", "--count", f"{before}..HEAD").strip() == "1"
    changed = set(git(app, "show", "--name-only", "--format=", "HEAD").split())
    assert changed == {
        ".claude/agents/crew.md", ".claude/skills/mill/SKILL.md", ".agents/skills/mill/SKILL.md",
        ".claude/hooks/guard.py", ".claude/settings.json", ".claude/watermill-managed.json"}
    assert git(app, "status", "--porcelain") == ""
    assert "committed 6 file(s) on main as " in out
    assert "Nothing was pushed and no pull request was opened." in out
    assert os.access(app / ".claude/hooks/guard.py", os.X_OK) is False  # .py: no exec bit
    hook = json.loads((app / ".claude/settings.json").read_text())["hooks"]["PreToolUse"]
    assert hook == MANAGED["hooks"]["PreToolUse"]


def test_validate_then_reads_the_project_as_matching_canon(tmp_path, capsys):
    root, app = setup(tmp_path)
    assert main(["--root", str(root), "validate", "app"]) == 1
    red = capsys.readouterr().out
    assert "app: synced files DIFFER from canon: " in red
    assert "(watermill sync app --local: this checkout has no git remote, so no pull request)" in red
    assert local(root) == 0
    capsys.readouterr()
    assert main(["--root", str(root), "validate", "app"]) == 0
    assert "app: synced files match canon" in capsys.readouterr().out
    assert main(["--root", str(root), "drift"]) == 0


def test_a_project_with_a_remote_is_still_pointed_at_the_pull_request(tmp_path, capsys):
    root = factory(tmp_path)
    app = project(tmp_path, remote=True)
    register(root, app)
    assert main(["--root", str(root), "validate", "app"]) == 1
    assert "(watermill sync app)" in capsys.readouterr().out


def test_a_rerun_writes_nothing_and_adds_no_commit_even_when_the_tree_is_dirty(tmp_path, capsys):
    root, app = setup(tmp_path)
    assert local(root) == 0
    head = git(app, "rev-parse", "HEAD")
    (app / "notes.txt").write_text("mine\n")
    capsys.readouterr()
    assert local(root) == 0
    assert "app: up-to-date" in capsys.readouterr().out
    assert git(app, "rev-parse", "HEAD") == head


def test_a_later_canon_change_is_written_over_files_an_earlier_sync_wrote(tmp_path):
    root, app = setup(tmp_path)
    assert local(root) == 0
    (root / "canon/common/.claude/agents/crew.md").write_text(AGENT + "more\n")
    (root / "canon/common/.claude/skills/mill/SKILL.md").unlink()
    assert local(root) == 0
    assert "more" in (app / ".claude/agents/crew.md").read_text()
    assert not (app / ".claude/skills/mill/SKILL.md").exists()
    assert not (app / ".agents/skills/mill/SKILL.md").exists()
    assert git(app, "rev-list", "--count", "HEAD").strip() == "3"
    assert git(app, "status", "--porcelain") == ""


def test_a_manifest_that_is_not_json_is_a_failure_that_names_it_and_writes_nothing(
        tmp_path, capsys):
    root, app = setup(tmp_path, files={".claude/watermill-managed.json": "{not json"})
    head = git(app, "rev-parse", "HEAD")
    assert local(root) == 1  # a failure, not a refusal (exit 3)
    assert "app: FAILED -- .claude/watermill-managed.json: not valid JSON" in capsys.readouterr().out
    assert git(app, "rev-parse", "HEAD") == head
    assert git(app, "status", "--porcelain") == ""


def test_the_projects_own_settings_entries_are_kept(tmp_path):
    own = {"permissions": {"allow": ["Bash(ls)"]}}
    root = factory(tmp_path)
    app = project(tmp_path, {".claude/settings.json": json.dumps(own)})
    register(root, app)
    assert local(root) == 0
    merged = json.loads((app / ".claude/settings.json").read_text())
    assert merged["permissions"] == own["permissions"] and "hooks" in merged


# -- --no-commit and --dry-run ---------------------------------------------------------


def test_no_commit_writes_the_files_and_leaves_the_commit_to_the_person(tmp_path, capsys):
    root, app = setup(tmp_path)
    head = git(app, "rev-parse", "HEAD")
    assert local(root, "--no-commit") == 0
    assert git(app, "rev-parse", "HEAD") == head
    assert (app / ".claude/agents/crew.md").is_file()
    assert "not committed" in capsys.readouterr().out
    assert ".claude/agents/crew.md" in git(app, "status", "--porcelain", "-uall")


def test_dry_run_writes_nothing_and_still_says_what_would_refuse(tmp_path, capsys):
    root, app = setup(tmp_path)
    before = tree(app)
    assert local(root, "--dry-run") == 0
    assert "would write these files" in capsys.readouterr().out
    assert tree(app) == before
    (app / "scratch.txt").write_text("x\n")
    assert local(root, "--dry-run") == 3


# -- refusals: exit 3 and nothing written ----------------------------------------------


def untouched(app, head, before):
    assert git(app, "rev-parse", "HEAD") == head
    assert tree(app) == before


def test_a_dirty_tree_is_refused(tmp_path, capsys):
    root, app = setup(tmp_path)
    (app / "README.md").write_text("changed\n")
    head, before = git(app, "rev-parse", "HEAD"), tree(app)
    assert local(root) == 3
    assert "working tree is not clean" in capsys.readouterr().out
    untouched(app, head, before)


def test_a_file_of_the_persons_own_at_a_canon_path_is_not_overwritten(tmp_path, capsys):
    root = factory(tmp_path)
    app = project(tmp_path, {".claude/agents/crew.md": "my own crew\n"})
    register(root, app)
    head, before = git(app, "rev-parse", "HEAD"), tree(app)
    assert local(root) == 3
    out = capsys.readouterr().out
    assert "not ones a sync wrote" in out and ".claude/agents/crew.md" in out
    untouched(app, head, before)


def test_a_gitignored_canon_path_is_refused_naming_the_rule(tmp_path, capsys):
    root = factory(tmp_path)
    app = project(tmp_path, {".gitignore": ".claude/hooks/\n"})
    register(root, app)
    head, before = git(app, "rev-parse", "HEAD"), tree(app)
    assert local(root) == 3
    out = capsys.readouterr().out
    assert ".claude/hooks/guard.py" in out and ".gitignore:1:.claude/hooks/" in out
    untouched(app, head, before)


def test_a_detached_head_is_refused_unless_nothing_is_to_be_committed(tmp_path, capsys):
    root, app = setup(tmp_path)
    git(app, "checkout", "-q", "--detach")
    head, before = git(app, "rev-parse", "HEAD"), tree(app)
    assert local(root) == 3
    assert "HEAD is detached" in capsys.readouterr().out
    untouched(app, head, before)
    assert local(root, "--no-commit") == 0


def test_no_git_identity_is_refused_before_anything_is_written(tmp_path, monkeypatch, capsys):
    root, app = setup(tmp_path)
    git(app, "config", "user.useConfigOnly", "true")
    for k in IDENT:
        monkeypatch.delenv(k)
    monkeypatch.setenv("HOME", str(tmp_path / "empty-home"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    head, before = git(app, "rev-parse", "HEAD"), tree(app)
    assert local(root) == 3
    assert "no name and email" in capsys.readouterr().out
    untouched(app, head, before)
    assert local(root, "--no-commit") == 0


def test_a_folder_that_is_not_a_git_checkout_is_refused(tmp_path, capsys):
    root = factory(tmp_path)
    app = tmp_path / "app"
    app.mkdir()
    (app / "watermill.yaml").write_text(CONTRACT)
    register(root, app)
    assert local(root) == 3
    assert "is not a git checkout" in capsys.readouterr().out
    assert not (app / ".claude").exists()
    assert main(["--root", str(root), "validate", "app"]) == 1
    out = capsys.readouterr().out
    assert "(watermill sync app)" in out and "--local" not in out


@pytest.mark.parametrize("argv", [
    ["sync", "workshop", "--local"],
    ["sync", "water-mill", "--local"],
    ["sync", "--all", "--local"],
    ["sync", "app", "--no-commit"],
])
def test_the_flag_combinations_that_make_no_sense_are_refused(tmp_path, argv):
    root, app = setup(tmp_path)
    before = tree(app)
    assert main(["--root", str(root), *argv]) == 3
    assert tree(app) == before


# -- a checkout with a remote takes the pull request --------------------------------


def test_a_project_with_a_git_remote_is_refused_and_pointed_at_the_pull_request(
        tmp_path, capsys):
    root = factory(tmp_path)
    app = project(tmp_path, remote=True)
    register(root, app)
    head, before = git(app, "rev-parse", "HEAD"), tree(app)
    for flags in ((), ("--no-commit",), ("--dry-run",)):
        assert local(root, *flags) == 3
        out = capsys.readouterr().out
        assert "has a git remote" in out and "run `watermill sync app`" in out
        untouched(app, head, before)
    assert git(app, "branch", "-a", "--list", "origin/*") == ""


def test_a_project_synced_locally_and_then_given_a_remote_reruns_clean_until_canon_moves(
        tmp_path, capsys):
    root, app = setup(tmp_path)
    assert local(root) == 0
    git(app, "remote", "add", "origin", str(tmp_path / "no-such-remote.git"))
    head = git(app, "rev-parse", "HEAD")
    assert local(root) == 0
    assert git(app, "rev-parse", "HEAD") == head
    (root / "canon/common/.claude/agents/crew.md").write_text(AGENT + "more\n")
    capsys.readouterr()
    before = tree(app)
    assert local(root) == 3
    assert "run `watermill sync app`" in capsys.readouterr().out
    untouched(app, head, before)


# -- a rerun over files that were written and never committed -------------------------

WRITTEN = (".agents/skills/mill/SKILL.md", ".claude/agents/crew.md", ".claude/hooks/guard.py",
           ".claude/settings.json", ".claude/skills/mill/SKILL.md",
           ".claude/watermill-managed.json")


def failing_hook(app):
    """A pre-commit hook that fails without printing, in the throwaway repository's own folder."""
    hook = app / ".git/hooks/pre-commit"
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    return hook


def state(app):
    """What a rerun must leave alone: the history, the index and the working tree."""
    return (git(app, "rev-parse", "HEAD"),
            git(app, "status", "--porcelain", "--untracked-files=all"), tree(app))


def named(out):
    """The files a run listed as uncommitted, as `{path: git's two status letters}`."""
    return {path: xy for xy, path in re.findall(r"(?m)^    ([ ADMU?!]{2}) (\S+)$", out)}


def test_a_rerun_after_a_failed_commit_names_the_files_and_commits_nothing(tmp_path, capsys):
    root, app = setup(tmp_path)
    hook = failing_hook(app)
    assert local(root) == 1
    hook.unlink()
    (app / "notes.txt").write_text("mine\n")  # the person's, and not one of sync's to name
    before = state(app)
    capsys.readouterr()

    assert local(root) == 3

    out = capsys.readouterr().out
    assert "up-to-date" not in out and "is not committed" in out
    assert named(out) == dict.fromkeys(WRITTEN, "A ")
    assert "git ignores" not in out
    assert state(app) == before
    git(app, "commit", "-q", "-m", "by hand")
    assert local(root) == 0
    assert "app: up-to-date" in capsys.readouterr().out


def test_a_rerun_with_the_hook_still_failing_says_the_same_and_does_not_try_to_commit(
        tmp_path, capsys):
    root, app = setup(tmp_path)
    failing_hook(app)
    assert local(root) == 1
    before = state(app)
    capsys.readouterr()

    assert local(root) == 3

    assert named(capsys.readouterr().out) == dict.fromkeys(WRITTEN, "A ")
    assert state(app) == before


def test_a_failed_commit_says_one_line_of_the_message_and_that_nothing_was_printed(
        tmp_path, capsys):
    root, app = setup(tmp_path)
    failing_hook(app)

    assert local(root) == 1

    out = capsys.readouterr().out
    assert out == (
        "app: FAILED -- git commit -q -m chore(sync): water-mill canon, local (6 file(s)) [...] "
        f"failed in {app}: it exited 1 and printed nothing\n")


def test_a_git_failure_whose_reason_is_on_stdout_shows_it(tmp_path):
    app = project(tmp_path)
    with pytest.raises(sync.SyncError, match="nothing to commit"):
        sync._git(app, "commit", "-m", "x")


def test_a_rerun_names_a_file_sync_removed_and_did_not_commit(tmp_path, capsys):
    root, app = setup(tmp_path)
    assert local(root) == 0
    (root / "canon/common/.claude/skills/mill/SKILL.md").unlink()
    hook = failing_hook(app)
    assert local(root) == 1
    hook.unlink()
    before = state(app)
    capsys.readouterr()

    assert local(root) == 3

    assert named(capsys.readouterr().out) == {
        ".agents/skills/mill/SKILL.md": "D ", ".claude/skills/mill/SKILL.md": "D ",
        ".claude/watermill-managed.json": "M "}
    assert state(app) == before


def test_after_no_commit_a_rerun_with_no_commit_is_up_to_date_and_without_it_refuses(
        tmp_path, capsys):
    root, app = setup(tmp_path)
    assert local(root, "--no-commit") == 0
    before = state(app)
    for flags in (("--no-commit",), ("--no-commit", "--dry-run")):
        capsys.readouterr()
        assert local(root, *flags) == 0
        assert capsys.readouterr().out == (
            "app: up-to-date (some of canon's files here are not committed)\n")
        assert state(app) == before
    for flags in ((), ("--dry-run",)):
        capsys.readouterr()
        assert local(root, *flags) == 3
        assert named(capsys.readouterr().out) == dict.fromkeys(WRITTEN, "??")
        assert state(app) == before
    git(app, "add", "-A")
    git(app, "commit", "-q", "-m", "by hand")
    for flags in ((), ("--no-commit",)):
        capsys.readouterr()
        assert local(root, *flags) == 0
        assert capsys.readouterr().out == "app: up-to-date\n"


def test_uncommitted_files_that_do_not_match_canon_are_an_unclean_tree_with_or_without_no_commit(
        tmp_path, capsys):
    root, app = setup(tmp_path)
    assert local(root, "--no-commit") == 0
    (app / ".claude/agents/crew.md").write_text("edited since\n")
    before = state(app)
    for flags in ((), ("--no-commit",), ("--dry-run",)):
        capsys.readouterr()
        assert local(root, *flags) == 3
        assert "the working tree is not clean" in capsys.readouterr().out
        assert state(app) == before


@pytest.mark.parametrize("rules, ignored", [
    (".claude/\n.agents/\n", WRITTEN), (".claude/hooks/\n", (".claude/hooks/guard.py",))])
def test_a_canon_file_git_ignores_and_nobody_committed_is_named_too(
        tmp_path, capsys, rules, ignored):
    root, app = setup(tmp_path)
    assert local(root, "--no-commit") == 0
    (app / ".gitignore").write_text(rules)
    before = state(app)
    capsys.readouterr()

    assert local(root) == 3

    out = capsys.readouterr().out
    assert named(out) == {rel: "!!" if rel in ignored else "??" for rel in WRITTEN}
    assert "git ignores the files marked !!" in out
    assert state(app) == before


def with_own_permission(app):
    """The person's own, uncommitted, edit to settings.json; canon's entries stay."""
    settings = app / ".claude/settings.json"
    data = json.loads(settings.read_text())
    data["permissions"] = {"allow": ["Bash(ls)"]}
    settings.write_text(json.dumps(data))


def test_the_persons_own_edit_to_settings_is_not_called_a_leftover_of_sync(tmp_path, capsys):
    root, app = setup(tmp_path)
    assert local(root) == 0
    with_own_permission(app)
    before = state(app)
    for flags in ((), ("--no-commit",), ("--dry-run",)):
        capsys.readouterr()
        assert local(root, *flags) == 0
        out = capsys.readouterr().out
        assert "app: up-to-date" in out and "settings.json" not in out
        assert state(app) == before


def test_settings_with_the_persons_edit_and_canons_uncommitted_entries_is_named_not_committed(
        tmp_path, capsys):
    root = factory(tmp_path)
    app = project(tmp_path, {".claude/settings.json": "{}\n"})
    register(root, app)
    assert local(root, "--no-commit") == 0
    with_own_permission(app)
    before = state(app)
    capsys.readouterr()

    assert local(root) == 3

    assert named(capsys.readouterr().out)[".claude/settings.json"] == " M"
    assert state(app) == before


@pytest.mark.parametrize("rel, committed", [
    (".claude/settings.json", "{not json"), (".claude/settings.json", "[]"),
    (".claude/settings.json", '{"hooks": []}'), (".claude/watermill-managed.json", "[]")])
def test_a_committed_file_nothing_can_read_does_not_stop_the_names(
        tmp_path, capsys, rel, committed):
    root = factory(tmp_path)
    app = project(tmp_path, {rel: committed})
    register(root, app)
    (app / rel).write_text("{}\n")
    sync.apply_plan(app, sync.make_plan(root, sync.fs_reader(app), "project"))
    before = state(app)

    assert local(root) == 3

    assert set(named(capsys.readouterr().out)) == set(WRITTEN)
    assert state(app) == before


def test_what_left_canon_is_named_by_its_own_path_and_an_exempt_file_is_not(tmp_path, capsys):
    root = factory(tmp_path)
    guard = MANAGED["hooks"]["PreToolUse"][0]
    managed = root / "canon/settings.managed.json"
    managed.write_text(json.dumps({"hooks": {"PreToolUse": [guard, {"matcher": "X"}]}}))
    old = root / "canon/common/.claude/skills/mill/SKILL.md"
    old.write_text(SKILL + "a line\n" * 100)
    app = project(tmp_path)
    register(root, app)
    assert local(root) == 0
    managed.write_text(json.dumps(MANAGED))  # one settings entry leaves canon
    (old.parent.parent / "new").mkdir()
    old.rename(old.parent.parent / "new/SKILL.md")  # git would call this a rename
    assert local(root, "--no-commit") == 0
    git(app, "add", "-A")
    capsys.readouterr()
    assert local(root) == 3
    listed = {".agents/skills/mill/SKILL.md": "D ", ".agents/skills/new/SKILL.md": "A ",
              ".claude/skills/mill/SKILL.md": "D ", ".claude/skills/new/SKILL.md": "A ",
              ".claude/settings.json": "M ", ".claude/watermill-managed.json": "M "}
    assert named(capsys.readouterr().out) == listed

    register(root, app, "    sync_exempt:\n      .claude/settings.json: mine\n"
                        "      .claude/skills/mill/*: mine\n")
    assert local(root) == 3
    del listed[".claude/settings.json"], listed[".claude/skills/mill/SKILL.md"]
    assert named(capsys.readouterr().out) == listed


def test_a_checkout_with_a_remote_that_matches_canon_is_up_to_date_as_before(tmp_path, capsys):
    root = factory(tmp_path)
    app = project(tmp_path, remote=True)
    register(root, app)
    sync.apply_plan(app, sync.make_plan(root, sync.fs_reader(app), "project"))
    before = state(app)
    for flags in ((), ("--no-commit",), ("--dry-run",)):
        capsys.readouterr()
        assert local(root, *flags) == 0
        assert capsys.readouterr().out == "app: up-to-date\n"
        assert state(app) == before


def test_a_file_the_project_exempts_is_not_named_for_the_persons_own_change(tmp_path, capsys):
    root = factory(tmp_path)
    app = project(tmp_path, {".claude/agents/crew.md": "my own crew\n"})
    register(root, app, '    sync_exempt:\n      ".claude/agents/*": mine\n')
    assert local(root) == 0
    (app / ".claude/agents/crew.md").write_text("my own crew, edited\n")
    capsys.readouterr()

    assert local(root) == 0

    assert "app: up-to-date" in capsys.readouterr().out


def offer_session_start(root):
    (root / "canon/settings.session-start.json").write_text(json.dumps(
        {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "true"}]}]}}))


OWN_START = {"hooks": [{"type": "command", "command": "echo mine"}]}


def test_the_persons_own_session_start_hook_after_the_opt_in_is_not_called_a_leftover(
        tmp_path, capsys):
    root, app = setup(tmp_path)
    offer_session_start(root)
    assert local(root) == 0
    register(root, app, "    session_start_hook: true\n")
    settings = app / ".claude/settings.json"
    data = json.loads(settings.read_text())
    data["hooks"]["SessionStart"] = [OWN_START]
    settings.write_text(json.dumps(data))
    before = state(app)
    for flags in ((), ("--no-commit",), ("--dry-run",)):
        capsys.readouterr()
        assert local(root, *flags) == 0
        assert capsys.readouterr().out.splitlines()[0] == "app: up-to-date"
        assert state(app) == before


def test_canons_session_start_hook_written_over_a_committed_one_of_their_own_is_named(
        tmp_path, capsys):
    root = factory(tmp_path)
    offer_session_start(root)
    app = project(tmp_path, {".claude/settings.json": json.dumps(
        {"hooks": {"SessionStart": [OWN_START]}})})
    register(root, app, "    session_start_hook: true\n")
    assert local(root) == 0
    (app / ".claude/settings.json").write_text("{}\n")
    sync.apply_plan(app, sync.make_plan(root, sync.fs_reader(app), "project", None, True))
    assert "echo mine" not in (app / ".claude/settings.json").read_text()
    capsys.readouterr()

    assert local(root) == 3

    assert named(capsys.readouterr().out) == {
        ".claude/settings.json": " M", ".claude/watermill-managed.json": " M"}


def test_with_the_session_start_hook_the_persons_own_edit_is_still_not_named(tmp_path, capsys):
    root = factory(tmp_path)
    offer_session_start(root)
    app = project(tmp_path)
    register(root, app, "    session_start_hook: true\n")
    assert local(root) == 0
    assert "SessionStart" in (app / ".claude/settings.json").read_text()
    with_own_permission(app)
    capsys.readouterr()

    assert local(root) == 0

    assert "app: up-to-date" in capsys.readouterr().out
