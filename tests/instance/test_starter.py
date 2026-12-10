"""`watermill starter build` (water-mill-r3j.1): the clean copy of this factory.

These tests need `starter/` and a git checkout of the source, neither of which a
built starter has, so they live in tests/instance/, which the starter does not
ship. The real-build tests are cheap on purpose: they build and inspect, and
never run the starter's own suite.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

from watermill import leakcheck, starter
from watermill.cli import main
from watermill.registry import Registry

REPO_ROOT = Path(__file__).resolve().parents[2]

NEVER_SHIPPED = [".beads", "HANDOFF-mill", "mods",
                 ".claude-plugin", "tests/instance", "starter", "projects"]


def tree(root: Path) -> dict[str, tuple[bytes, int]]:
    return {p.relative_to(root).as_posix(): (p.read_bytes(), p.stat().st_mode & 0o777)
            for p in sorted(root.rglob("*")) if p.is_file()}


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    dest = tmp_path_factory.mktemp("starter") / "out"
    starter.build(REPO_ROOT, dest)
    return dest


# -- the real build ----------------------------------------------------------


def test_the_owners_data_is_not_shipped(built):
    for path in NEVER_SHIPPED:
        assert not (built / path).exists(), path
    assert not list(built.glob("HANDOFF*.md"))
    knowledge = sorted(p.relative_to(built).as_posix() for p in (built / "knowledge").rglob("*")
                       if p.is_file())
    assert knowledge == ["knowledge/README.md", "knowledge/findings.jsonl"]
    # the graph holds exactly the listed findings (tests/instance/test_inherited_findings.py says more)
    shipped_ids = {json.loads(line)["id"] for line in
                   (built / "knowledge/findings.jsonl").read_text().splitlines()}
    assert shipped_ids == {i for _, i, _, _ in leakcheck.inherited_list(REPO_ROOT)}
    # The owner's calibration records stay; the template the docs and `calibrate` need ships.
    assert sorted(p.name for p in (built / "docs/calibration").iterdir()) == ["TEMPLATE.md"]
    # The owner's workshop page stays; a neutral placeholder from the overlay ships.
    assert [p.name for p in (built / "canon/workshop").iterdir()] == ["CLAUDE.md"]
    assert ((built / "canon/workshop/CLAUDE.md").read_bytes()
            == (REPO_ROOT / starter.OVERLAY / "canon/workshop/CLAUDE.md").read_bytes())


def test_the_registry_is_empty_and_parses(built):
    assert Registry.load(built).projects == ()


def test_every_shipped_file_is_explained_by_the_manifest_the_overlay_or_the_record(built):
    tracked = set(subprocess.run(["git", "-C", str(REPO_ROOT), "ls-files"], capture_output=True,
                                 text=True, check=True).stdout.splitlines())
    patterns = [starter.pattern_regex(p) for _, p in
                starter.read_manifest((REPO_ROOT / starter.MANIFEST).read_text())]
    overlay = {p.removeprefix(starter.OVERLAY + "/") for p in tracked
               if p.startswith(starter.OVERLAY + "/")}
    generated = starter.generated(REPO_ROOT)  # the record, the findings and this commit's list
    for rel, (data, _) in tree(built).items():
        if rel in generated:  # test_inherited_findings.py and test_take_release.py read them
            continue
        if rel in overlay:
            assert data == (REPO_ROOT / starter.OVERLAY / rel).read_bytes(), rel
        else:
            assert rel in tracked and any(rx.match(rel) for rx in patterns), rel
            assert data == (REPO_ROOT / rel).read_bytes(), rel


def test_the_record_names_the_base_commit_and_its_date_not_today(built):
    head = subprocess.run(["git", "-C", str(REPO_ROOT), "show", "-s", "--format=%H %ct", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.split()
    when = datetime.fromtimestamp(int(head[1]), UTC).isoformat()
    text = (built / starter.RECORD).read_text()
    assert f"- base commit: {head[0]}\n" in text
    assert f"- base commit date: {when}\n" in text
    assert f"- files: {len(tree(built))} " in text


def test_two_builds_of_the_same_tree_are_byte_identical(built, tmp_path):
    starter.build(REPO_ROOT, tmp_path / "again")
    assert tree(tmp_path / "again") == tree(built)


def test_the_example_project_script_and_its_tests_ship(built):
    # water-mill-r3j.5: the practice project a newcomer makes with the starter.
    script = built / "scripts" / "make-example.sh"
    assert script.read_bytes() == (REPO_ROOT / "scripts" / "make-example.sh").read_bytes()
    assert script.stat().st_mode & 0o111, "make-example.sh must stay executable"
    assert (built / "tests" / "test_make_example.py").is_file()


@pytest.mark.parametrize("command", [["projects"], ["validate"], ["doctor"], ["status"],
                                     ["drift"], ["review", "--check"], ["recall", "x"]])
def test_the_first_run_commands_exit_0_in_a_built_starter(built, command):
    env = {k: v for k, v in os.environ.items() if k != "WATERMILL_ROOT"}
    env["PATH"] = f"{Path(sys.executable).parent}{os.pathsep}{env.get('PATH', '')}"
    done = subprocess.run([str(built / "bin" / "watermill"), *command], cwd=built, env=env,
                          capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, (done.stdout, done.stderr)


#: Relative markdown links in the starter whose target is not shipped. It may only
#: shrink: a new broken link fails the test below, and so does an entry that is no
#: longer broken. The skill entries are example text, not links into this tree.
KNOWN_BROKEN_LINKS = {
    (".claude/skills/domain-modeling/CONTEXT-FORMAT.md", "./src/ordering/CONTEXT.md"),
    (".claude/skills/domain-modeling/CONTEXT-FORMAT.md", "./src/billing/CONTEXT.md"),
    (".claude/skills/domain-modeling/CONTEXT-FORMAT.md", "./src/fulfillment/CONTEXT.md"),
    (".claude/skills/wayfinder/SKILL.md", "link"),
    (".agents/skills/domain-modeling/CONTEXT-FORMAT.md", "./src/ordering/CONTEXT.md"),
    (".agents/skills/domain-modeling/CONTEXT-FORMAT.md", "./src/billing/CONTEXT.md"),
    (".agents/skills/domain-modeling/CONTEXT-FORMAT.md", "./src/fulfillment/CONTEXT.md"),
    (".agents/skills/wayfinder/SKILL.md", "link"),
    ("canon/common/.claude/skills/domain-modeling/CONTEXT-FORMAT.md", "./src/ordering/CONTEXT.md"),
    ("canon/common/.claude/skills/domain-modeling/CONTEXT-FORMAT.md", "./src/billing/CONTEXT.md"),
    ("canon/common/.claude/skills/domain-modeling/CONTEXT-FORMAT.md",
     "./src/fulfillment/CONTEXT.md"),
    ("canon/common/.claude/skills/wayfinder/SKILL.md", "link"),
}


def test_no_shipped_markdown_links_to_a_path_that_is_not_shipped(built):
    broken = set()
    for md in sorted(built.rglob("*.md")):
        for target in re.findall(r"\]\(([^)\s]+)\)", md.read_text()):
            path = target.split("#", 1)[0]
            if not path or re.match(r"[a-z][a-z0-9+.-]*:", path) or path[0] in "/<":
                continue
            if not (md.parent / path).resolve().exists():
                broken.add((md.relative_to(built).as_posix(), target))
    assert broken == KNOWN_BROKEN_LINKS, (
        f"new broken links: {sorted(broken - KNOWN_BROKEN_LINKS)}; "
        f"listed but no longer broken, remove them: {sorted(KNOWN_BROKEN_LINKS - broken)}")


def test_calibrate_finds_its_template_in_a_built_starter(built, tmp_path):
    copy = tmp_path / "starter"
    shutil.copytree(built, copy)
    (copy / "demo").mkdir()
    (copy / "projects.yaml").write_text("version: 1\nprojects:\n  - name: demo\n    path: demo\n")
    assert main(["--root", str(copy), "calibrate", "demo"]) == 0
    assert "PROJECT_NAME" not in (copy / "docs/calibration/demo.md").read_text()


def test_the_shipped_settings_hold_only_the_managed_entries_and_the_session_hook(built):
    shipped = json.loads((built / ".claude/settings.json").read_text())
    managed = json.loads((REPO_ROOT / "canon/settings.managed.json").read_text())
    session = json.loads((REPO_ROOT / ".claude/settings.json").read_text())["hooks"]["SessionStart"]
    assert set(shipped) <= {"hooks", "permissions"}
    for event, entries in shipped["hooks"].items():
        allowed = managed.get("hooks", {}).get(event, []) + (session if event == "SessionStart"
                                                              else [])
        assert all(entry in allowed for entry in entries), event
    for key, entries in shipped.get("permissions", {}).items():
        assert all(e in managed.get("permissions", {}).get(key, []) for e in entries), key
    assert shipped["hooks"]["SessionStart"] == session
    assert (built / "scripts/session-start.sh").is_file()
    assert not re.search(r"/Users/|/home/|[A-Za-z]:[\\/]Users", json.dumps(shipped))


def test_validate_and_drift_report_the_shipped_settings_as_matching_canon(built, capsys):
    assert main(["--root", str(built), "validate"]) == 0
    assert main(["--root", str(built), "drift"]) == 0
    out = capsys.readouterr().out
    assert "water-mill: synced files match canon" in out
    assert "canon drift: checked 1, all match canon" in out


def test_the_personal_details_ratchet_passes_in_a_built_starter(built, tmp_path):
    """It lists files with `git ls-files`, so it runs in a starter made a git repository."""
    copy = tmp_path / "starter"
    shutil.copytree(built, copy)
    assert json.loads((copy / "tests/personal_details_baseline.json").read_text()) == []
    git(copy, "init", "-q")
    git(copy, "add", "-A")
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                           "tests/test_personal_details.py"], cwd=copy, capture_output=True,
                          text=True, timeout=120)
    assert done.returncode == 0, done.stdout[-2000:]


# -- the rules, on a small source repository ---------------------------------


def git(cwd: Path, *args: str) -> str:
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
           "GIT_COMMITTER_DATE": "2026-01-02T05:04:05+02:00"}  # 03:04:05 UTC
    return subprocess.run(["git", "-C", str(cwd), *args], env=env, check=True,
                          capture_output=True, text=True).stdout


def source(tmp_path: Path, files: dict[str, str], manifest: str) -> Path:
    root = tmp_path / "src"
    listing = {leakcheck.INHERITED_LIST: "# no findings ship from this source\n"}
    for rel, text in {**listing, **files, starter.MANIFEST: manifest}.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "base")
    return root


def build(root: Path, dest: Path) -> int:
    return main(["--root", str(root), "starter", "build", str(dest)])


def test_glob_semantics():
    def hits(pattern, path):
        return bool(starter.pattern_regex(pattern).match(path))

    assert hits("docs/adr/**", "docs/adr/a/b.md")
    assert hits("**/x.md", "x.md") and hits("**/x.md", "a/b/x.md")
    assert hits("a/**/b.md", "a/b.md") and hits("a/**/b.md", "a/x/y/b.md")
    assert hits("tests/*.py", "tests/a.py") and not hits("tests/*.py", "tests/fixtures/a.py")
    assert hits("a?.md", "ab.md") and not hits("a?.md", "a/.md")
    assert not hits("docs", "docs/a.md")  # a bare directory matches nothing
    assert not hits("a.md", "xa.md") and not hits("a.md", "a.md.bak")  # anchored
    assert not hits("a.md", "aXmd")  # '.' is literal


def test_only_listed_tracked_files_ship(tmp_path):
    root = source(tmp_path, {"keep/a.py": "a", "keep/sub/b.py": "b", "unlisted.md": "u"},
                  "# a comment\n\nkeep/*.py\n")
    (root / "keep" / "untracked.py").write_text("never tracked")
    assert build(root, tmp_path / "out") == 0
    own_list = starter.release_list_path(git(root, "rev-parse", "HEAD").strip())
    assert sorted(tree(tmp_path / "out")) == sorted(
        [starter.RECORD, "keep/a.py", starter.FINDINGS, own_list])
    assert (tmp_path / "out" / own_list).read_text().splitlines() == [
        f"{hashlib.sha256(b'a').hexdigest()}  keep/a.py"]


def test_every_released_commit_has_its_list_in_the_overlay():
    released = starter.released_commits(REPO_ROOT)
    assert "cb5319c60fee0c944b6f3b126d123a94c3481986" in released
    assert starter.missing_release_lists(REPO_ROOT) == []


def test_release_list_writes_what_the_build_of_that_commit_wrote(tmp_path, capsys):
    root = source(tmp_path, {"keep/a.py": "a", "starter/files/o.md": "o"}, "keep/*.py\n")
    first = git(root, "rev-parse", "HEAD").strip()
    assert build(root, tmp_path / "first") == 0
    (root / "keep/a.py").write_text("changed after the release")
    (root / "keep/b.py").write_text("new after the release")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "later")
    assert main(["--root", str(root), "starter", "release-list", first[:7]]) == 0
    written = root / starter.OVERLAY / starter.release_list_path(first)
    assert written.read_bytes() == (tmp_path / "first" / starter.release_list_path(first)).read_bytes()
    assert written.read_text() == f"{hashlib.sha256(b'a').hexdigest()}  keep/a.py\n" + \
        f"{hashlib.sha256(b'o').hexdigest()}  o.md\n"
    assert len(git(root, "worktree", "list").splitlines()) == 1  # the scratch worktree is gone
    capsys.readouterr()
    assert main(["--root", str(root), "starter", "release-list", "no-such-commit"]) == 3
    assert "'no-such-commit' is not a commit" in capsys.readouterr().err


def test_the_build_refuses_while_a_released_commit_has_no_list(tmp_path, capsys):
    root = source(tmp_path, {"keep/a.py": "a"}, "keep/*.py\n")
    sent = git(root, "rev-parse", "HEAD").strip()
    (root / starter.RELEASED).write_text(f"# released\n{sent}  sent to a tester\n")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "release sent")
    capsys.readouterr()
    assert build(root, tmp_path / "refused") == 3
    err = capsys.readouterr().err
    assert f"{starter.OVERLAY}/{starter.release_list_path(sent)}" in err
    assert "starter release-list <commit>" in err
    assert not (tmp_path / "refused").exists()
    assert main(["--root", str(root), "starter", "release-list", sent]) == 0
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "its list")
    assert build(root, tmp_path / "out") == 0
    assert (tmp_path / "out" / starter.release_list_path(sent)).is_file()


def test_the_overlay_ships_at_its_own_path_and_wins_over_the_manifest(tmp_path):
    root = source(tmp_path, {"a.md": "source", "starter/files/a.md": "overlay",
                             "starter/files/d/b.md": "new"}, "a.md\n")
    assert build(root, tmp_path / "out") == 0
    assert (tmp_path / "out/a.md").read_text() == "overlay"
    assert (tmp_path / "out/d/b.md").read_text() == "new"
    assert not (tmp_path / "out/starter").exists()


def test_a_line_matching_nothing_is_refused_and_nothing_is_written(tmp_path, capsys):
    root = source(tmp_path, {"a.md": "a"}, "a.md\ngone/**\n")
    assert build(root, tmp_path / "out") == 3
    assert not (tmp_path / "out").exists()
    assert "starter/manifest.txt:2: 'gone/**'" in capsys.readouterr().err


def test_a_negation_line_is_refused(tmp_path, capsys):
    root = source(tmp_path, {"a.md": "a"}, "a.md\n!b.md\n")
    assert build(root, tmp_path / "out") == 3
    assert not (tmp_path / "out").exists()
    # Refused as a negation, not merely as a line matching nothing.
    assert "the manifest has no negation" in capsys.readouterr().err


def test_a_non_empty_directory_is_refused_and_left_as_it_was(tmp_path):
    root = source(tmp_path, {"a.md": "a"}, "a.md\n")
    dest = tmp_path / "out"
    dest.mkdir()
    (dest / "mine.txt").write_text("keep me")
    assert build(root, dest) == 3
    assert tree(dest) == {"mine.txt": (b"keep me", (dest / "mine.txt").stat().st_mode & 0o777)}
    (tmp_path / "afile").write_text("x")
    assert build(root, tmp_path / "afile") == 3
    (tmp_path / "empty").mkdir()
    assert build(root, tmp_path / "empty") == 0


def test_a_directory_directly_under_the_filesystem_root_is_refused(tmp_path, monkeypatch,
                                                                    capsys):
    root = source(tmp_path, {"a.md": "a"}, "a.md\n")
    made = []
    monkeypatch.setattr(Path, "mkdir", lambda self, *a, **k: made.append(self))
    assert build(root, Path("/starter-out-never-written")) == 3
    assert made == []
    assert "filesystem root" in capsys.readouterr().err
    assert not Path("/starter-out-never-written").exists()


def test_a_built_starter_refuses_to_build_and_says_so(tmp_path, capsys):
    root = source(tmp_path, {"a.md": "a"}, "a.md\n")
    assert build(root, tmp_path / "out") == 0
    assert build(tmp_path / "out", tmp_path / "again") == 3
    assert "built starter" in capsys.readouterr().err
    assert not (tmp_path / "again").exists()


def test_the_executable_bit_is_kept(tmp_path):
    root = source(tmp_path, {"run.sh": "#!/bin/sh\n", "plain.txt": "x"}, "run.sh\nplain.txt\n")
    (root / "run.sh").chmod(0o755)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "exec")
    assert build(root, tmp_path / "out") == 0
    assert os.access(tmp_path / "out/run.sh", os.X_OK)
    assert not os.access(tmp_path / "out/plain.txt", os.X_OK)


def test_a_tracked_symlink_is_refused(tmp_path):
    root = source(tmp_path, {"a.md": "a"}, "*.md\n")
    (root / "link.md").symlink_to("a.md")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "link")
    assert build(root, tmp_path / "out") == 3
    assert not (tmp_path / "out").exists()


def test_a_modified_tree_is_recorded_and_warned_about(tmp_path, capsys):
    root = source(tmp_path, {"a.md": "a", "b.md": "b"}, "a.md\n")
    assert build(root, tmp_path / "clean") == 0
    record = (tmp_path / "clean" / starter.RECORD).read_text()
    assert "- built from a modified tree: no\n" in record
    assert "- base commit date: 2026-01-02T03:04:05+00:00\n" in record
    assert "WARNING" not in capsys.readouterr().err
    (root / "b.md").write_text("an unshipped change does not count")
    assert build(root, tmp_path / "still-clean") == 0
    assert "- built from a modified tree: no\n" in (tmp_path / "still-clean" / starter.RECORD
                                                   ).read_text()
    (root / "a.md").write_text("changed")
    assert build(root, tmp_path / "dirty") == 0
    assert "- built from a modified tree: yes\n" in (tmp_path / "dirty" / starter.RECORD).read_text()
    assert (tmp_path / "dirty/a.md").read_text() == "changed"  # from the working tree
    assert "WARNING built from a modified tree" in capsys.readouterr().err
