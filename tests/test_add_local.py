"""The sync step of `watermill add`: the local route for a checkout with no git remote.

Real git in temporary repositories. A remote, where there is one, is a bare repository
on disk, and the one seam replaced is the call that talks to GitHub.

Seams: `watermill add`, then `watermill validate`, through `watermill.cli.main` (exit
code, what is printed, the registry, the project's files and history).
"""

from __future__ import annotations

import subprocess

import pytest
from test_sync_local import CONTRACT, factory, git, project, tree

from watermill import sync
from watermill.cli import main
from watermill.registry import Registry


@pytest.fixture(autouse=True)
def _identity(monkeypatch, tmp_path):
    for k, v in {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                 "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "no-gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


@pytest.fixture
def pull_requests(monkeypatch):
    seen = []
    monkeypatch.setattr(
        sync, "open_pull_request", lambda *a: seen.append(a) or "https://example.test/pr/2")
    monkeypatch.setattr(sync, "find_pull_request", lambda *a: "")
    return seen


def empty_factory(tmp_path):
    root = factory(tmp_path)
    (root / "projects.yaml").write_text("version: 1\nprojects: []\n")
    # the factory's own copy is current, so validate's only red line can be the project's
    sync.apply_plan(root, sync.make_plan(root, sync.fs_reader(root), "project"))
    return root


def add(root, path, *flags):
    return main(["--root", str(root), "add", "app", str(path), *flags])


def head(app):
    return git(app, "rev-parse", "HEAD")


def registered(root):
    return [p.name for p in Registry.load(root).projects]


def assert_one_canon_commit(app, before):
    assert git(app, "rev-list", "--count", f"{before.strip()}..HEAD").strip() == "1"
    assert (app / ".claude/agents/crew.md").is_file()
    assert (app / ".agents/skills/mill/SKILL.md").is_file()
    assert git(app, "status", "--porcelain") == ""


@pytest.mark.parametrize("contract", [True, False], ids=["contract", "no-contract"])
def test_a_checkout_with_no_remote_gets_one_local_commit(tmp_path, capsys, pull_requests,
                                                         contract):
    root, app = empty_factory(tmp_path), project(tmp_path)
    if not contract:  # the local route reads none; validate needs one, so it is not asked
        git(app, "rm", "-q", "watermill.yaml")
        git(app, "commit", "-q", "-m", "no contract")
    before = head(app)

    assert add(root, app) == 0

    assert_one_canon_commit(app, before)
    assert pull_requests == []
    assert registered(root) == ["app"]
    out = capsys.readouterr().out
    assert "no git remote here, so no pull request" in out
    assert "one local commit. Nothing was pushed" in out
    if contract:
        assert main(["--root", str(root), "validate"]) == 0


def test_a_worktree_of_a_repository_with_no_remote_gets_the_commit_on_its_branch(tmp_path):
    root, main_checkout = empty_factory(tmp_path), project(tmp_path)
    worktree = tmp_path / "wt"
    git(main_checkout, "worktree", "add", "-q", "-b", "side", str(worktree))
    assert (worktree / ".git").is_file()
    before = head(worktree)

    assert add(root, worktree) == 0

    assert_one_canon_commit(worktree, before)
    assert head(main_checkout) == before


def test_a_project_already_matching_canon_is_up_to_date_and_gets_no_commit(tmp_path, capsys):
    root, app = empty_factory(tmp_path), project(tmp_path)
    sync.sync_local(root, "app", app)
    before = head(app)

    assert add(root, app) == 0

    assert head(app) == before
    assert "app: up-to-date" in capsys.readouterr().out


@pytest.mark.parametrize("remote_name", ["origin", "upstream"])
def test_a_checkout_with_a_remote_takes_the_pull_request_route(tmp_path, capsys,
                                                               pull_requests, remote_name):
    root, app = empty_factory(tmp_path), project(tmp_path)
    bare = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    (app / "watermill.yaml").write_text(CONTRACT + f"  remote: {remote_name}\n")
    git(app, "commit", "-qam", "remote")
    git(app, "remote", "add", remote_name, str(bare))
    git(app, "push", "-q", remote_name, "main")
    before = head(app)

    assert add(root, app) == 0

    assert len(pull_requests) == 1
    assert head(app) == before and git(app, "status", "--porcelain") == ""
    assert not (app / ".claude").exists()
    assert "sync/water-mill-" in git(bare, "branch", "--list", "sync/*")
    out = capsys.readouterr().out
    assert "app: proposed" in out and "--local" not in out


def test_a_failure_with_a_remote_names_the_plain_sync_only(tmp_path, capsys):
    root, app = empty_factory(tmp_path), project(tmp_path, remote=True)
    before = head(app)

    assert add(root, app) == 1

    assert head(app) == before and registered(root) == ["app"]
    out = capsys.readouterr().out
    assert "sync did not run: " in out
    assert "Run it later:  watermill sync app\n" in out and "--local" not in out
    assert "a rerun does not" not in out  # the pull-request route writes nothing in the checkout


def dirty(app):
    (app / "notes.txt").write_text("mine\n")


def detached(app):
    git(app, "checkout", "-q", "--detach")


def no_identity(app):
    git(app, "config", "user.useConfigOnly", "true")


def ignored(app):
    (app / ".gitignore").write_text(".agents/\n")
    git(app, "add", ".gitignore")
    git(app, "commit", "-q", "-m", "ignore")


def own_file(app):
    (app / ".claude/agents").mkdir(parents=True)
    (app / ".claude/agents/crew.md").write_text("my own\n")
    git(app, "add", ".claude")
    git(app, "commit", "-q", "-m", "own")


@pytest.mark.parametrize(("spoil", "why"), [
    (dirty, "working tree is not clean"),
    (detached, "HEAD is detached"),
    (no_identity, "git has no name and email"),
    (ignored, ".gitignore would keep"),
    (own_file, "overwrite your own work"),
])
def test_a_refused_local_route_leaves_the_project_alone_and_registered(
        tmp_path, capsys, monkeypatch, spoil, why):
    root, app = empty_factory(tmp_path), project(tmp_path)
    spoil(app)
    if spoil is no_identity:
        for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL",
                  "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
            monkeypatch.delenv(k)
    before, files = head(app), tree(app)

    assert add(root, app) == 1

    assert (head(app), tree(app)) == (before, files)
    assert registered(root) == ["app"]
    out = capsys.readouterr().out
    assert "sync did not run: " in out and why in out
    assert "Run it later:  watermill sync app --local\n" in out
    assert "a rerun does not" not in out  # nothing was written, so there is nothing to commit


def test_a_commit_that_fails_says_files_may_be_left_uncommitted(tmp_path, capsys):
    root, app = empty_factory(tmp_path), project(tmp_path)
    hook = app / ".git/hooks/pre-commit"
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    before = head(app)

    assert add(root, app) == 1

    assert head(app) == before and (app / ".claude/agents/crew.md").is_file()
    out = capsys.readouterr().out
    assert (f"If `git status` in {app} lists files written by this, commit them there yourself: "
            "a rerun does not.") in out
    hook.unlink()
    assert main(["--root", str(root), "sync", "app", "--local"]) == 3
    assert head(app) == before  # why the line above is needed


@pytest.mark.parametrize("exists", [True, False], ids=["plain-folder", "no-folder"])
def test_a_path_that_is_not_a_checkout_names_no_command_that_works_as_it_is(
        tmp_path, capsys, exists):
    root, plain = empty_factory(tmp_path), tmp_path / "plain"
    if exists:
        plain.mkdir()
        (plain / "watermill.yaml").write_text(CONTRACT)

    assert add(root, plain) == 1

    assert registered(root) == ["app"]
    assert not (plain / ".claude").exists()
    out = capsys.readouterr().out
    assert "sync did not run: " in out
    assert (f"Run it later:  once {plain} is a git checkout, `watermill sync app` if it has a "
            "git remote, `watermill sync app --local` if it has none.") in out


def test_no_sync_still_writes_nothing_in_a_checkout_with_no_remote(tmp_path, capsys):
    root, app = empty_factory(tmp_path), project(tmp_path)
    before, files = head(app), tree(app)

    assert add(root, app, "--no-sync") == 0

    assert (head(app), tree(app)) == (before, files)
    assert "syncing canon" not in capsys.readouterr().out
