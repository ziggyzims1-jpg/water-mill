"""Who commits a handoff note on the laptop path, and that the steps given leave it committed.

Before this, the crew files said three different things: millstone, sluice and tailrace said
the orchestrator commits handoffs at the end of the session, bolter said the orchestrator or,
in some repositories, sluice, and the `mill` skill (the orchestrator's procedure) said nothing.
So in a practice project the note stayed untracked: every agent followed its own file and the
commit was nobody's. Now tailrace commits it after the merge; a run that stops before the merge
tells the person the commands; a repository's own rule that puts handoffs on the bead's pull
request overrides both.

Seams (and why there):
  1. The text of the skill, the four canon crew files and their rendered copies: what an agent
     is told. Each check is a pure function of (name, text), with a planted offender below, so
     a rule that cannot fail is not a rule.
  2. Real `git` in a practice project made by `scripts/make-example.sh`: the shell blocks that
     tailrace's "Commit the handoff" and the skill's "The handoff notes" give are run as
     written, with their variables set, against a bare repository standing in for the forge:
     once with a default branch that accepts pushes and once with one that refuses them (a
     pre-receive hook, which is how branch protection looks to `git push`). Nothing here runs
     an agent; the commands are all that is proved.
Not tested: that an agent given these files follows them (that needs a live run, and none has
been made in Codex), and the steps that need a forge: `gh pr create`, the wait for the pull
request's checks, and its merge. The file-list check that gates that merge is run, passing and
refusing.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CANON = ROOT / "canon" / "common" / ".claude"
RENDERED = ROOT / ".claude"
AGENT_NAMES = ("millstone", "bolter", "sluice", "tailrace")
SCRIPT = ROOT / "scripts" / "make-example.sh"
NOTE = "brain/handoffs/mill/example-1.md"


def crew_files() -> list[Path]:
    return [d / "agents" / f"{a}.md" for d in (CANON, RENDERED) for a in AGENT_NAMES]


def skill_files() -> list[Path]:
    return [CANON / "skills" / "mill" / "SKILL.md", RENDERED / "skills" / "mill" / "SKILL.md"]


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def section(text: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert m, f"no `## {heading}` section"
    return m.group(1)


def sh_blocks(text: str) -> list[str]:
    return re.findall(r"```sh\n(.*?)```", text, re.S)


# What every file must say, as a function of its text (so a planted offender can fail it).
def crew_problems(name: str, text: str) -> list[str]:
    t = flat(text)
    out = []
    for stale in ("orchestrator commits handoffs", "orchestrator (or", "`brain/` is fenced"):
        if stale in t:
            out.append(f"{name}: still says {stale!r}")
    if "the repository's own rule" not in t or "handoffs on the bead's pull request" not in t:
        out.append(f"{name}: does not defer to a repository's own rule for handoffs")
    if name.startswith("tailrace"):
        if "never a findings pull request" not in t or "only a person merges" not in t:
            out.append(f"{name}: does not keep the handoff pull request apart from the findings one")
        if "left open" in t or "leave it open" in t:
            out.append(f"{name}: still leaves the handoff pull request open")
        if "you commit it after the merge" not in t:
            out.append(f"{name}: does not say tailrace commits the note after the merge")
        if "## Commit the handoff" not in text or len(sh_blocks(section(text, "Commit the handoff"))) != 3:
            out.append(f"{name}: has no `Commit the handoff` section with its three blocks")
    elif "tailrace commits it after the merge" not in t:
        out.append(f"{name}: does not say tailrace commits the note after the merge")
    if name.startswith("bolter") and "sluice commits your section with its own" not in t:
        out.append(f"{name}: does not say sluice commits bolter's section under such a rule")
    if name.startswith("sluice") and "you commit bolter's section and your own" not in t:
        out.append(f"{name}: does not say sluice commits both sections under such a rule")
    if name.startswith("millstone") and "commit it with the code" not in t:
        out.append(f"{name}: does not say millstone commits its section with the code")
    return out


def skill_problems(name: str, text: str) -> list[str]:
    t = flat(text)
    out = []
    if "## The handoff notes" not in text:
        return [f"{name}: has no `The handoff notes` section"]
    body = flat(section(text, "The handoff notes"))
    for need in ("tailrace does", "pull requests only", "own rule", "untracked"):
        if need not in body:
            out.append(f"{name}: `The handoff notes` lacks {need!r}")
    blocks = sh_blocks(section(text, "The handoff notes"))
    if len(blocks) != 1 or not all(w in blocks[0] for w in ("git add", "git commit", "git push")):
        out.append(f"{name}: `The handoff notes` has no add/commit/push block")
    if "orchestrator commits handoffs" in t:
        out.append(f"{name}: still says the orchestrator commits handoffs")
    return out


@pytest.mark.parametrize("path", crew_files(), ids=lambda p: str(p.relative_to(ROOT)))
def test_each_crew_file_says_who_commits_the_note(path):
    assert crew_problems(path.name, path.read_text()) == []


@pytest.mark.parametrize("path", skill_files(), ids=lambda p: str(p.relative_to(ROOT)))
def test_the_skill_says_what_happens_when_the_run_stops_before_the_merge(path):
    assert skill_problems(str(path.relative_to(ROOT)), path.read_text()) == []


def test_the_checks_can_fail():
    # planted offenders: the old sentences, and a file with no step at all
    tail = (CANON / "agents" / "tailrace.md").read_text()
    mill = (CANON / "agents" / "millstone.md").read_text()
    skill = skill_files()[0].read_text()
    assert crew_problems("tailrace.md", tail.replace("you commit it after the merge", "x"))
    assert crew_problems("tailrace.md", tail.replace("## Commit the handoff", "## Other"))
    assert crew_problems("millstone.md", mill + " the orchestrator commits handoffs at the end.")
    assert crew_problems("millstone.md", mill + " `brain/` is fenced, so.")
    assert crew_problems("millstone.md", mill.replace("tailrace commits it after the merge", "x"))
    assert crew_problems("millstone.md", mill.replace("the repository's own rule", "a rule"))
    bolter = (CANON / "agents" / "bolter.md").read_text()
    sluice = (CANON / "agents" / "sluice.md").read_text()
    assert crew_problems("bolter.md", bolter.replace("sluice commits your section with its own", "x"))
    assert crew_problems("sluice.md", sluice.replace("you commit bolter's section and your own", "x"))
    assert skill_problems("s", skill.replace("## The handoff notes", "## Other"))
    assert skill_problems("s", skill.replace("git commit", "git status"))


def test_canon_and_rendered_copies_say_the_same_after_the_header():
    # the rendered copy is the canon file with a managed-by header line; the sync drift check
    # owns byte equality, this only pins that the new sentences reached the copies
    for name in AGENT_NAMES:
        canon = (CANON / "agents" / f"{name}.md").read_text()
        rendered = (RENDERED / "agents" / f"{name}.md").read_text()
        assert flat(section(canon, "Sign off with a handoff")) in flat(rendered)


# ---- the commands, run as written in a practice project ------------------------------------

def env(home: Path, **extra) -> dict[str, str]:
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    e.update(HOME=str(home), XDG_CONFIG_HOME=str(home / ".config"), GIT_CONFIG_NOSYSTEM="1",
             MAKE_EXAMPLE_BD="no-such-bd-for-this-test", BD_DOLT_AUTO_PUSH="false")
    e.update(extra)
    return e


def git(cwd: Path, *args: str, home: Path, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, env=env(home), capture_output=True, text=True,
                          check=check)


class Practice:
    """A practice project with a bare repository as `origin`, and a handoff note on disk."""

    def __init__(self, tmp: Path, *, protected: bool):
        self.home = tmp / "home"
        self.home.mkdir()
        self.repo = tmp / "example"
        done = subprocess.run(["bash", str(SCRIPT), str(self.repo)], env=env(self.home),
                              capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stderr
        self.remote = tmp / "forge.git"
        git(tmp, "init", "-q", "--bare", "-b", "main", str(self.remote), home=self.home)
        if protected:
            hook = self.remote / "hooks" / "pre-receive"
            hook.write_text('#!/bin/sh\nwhile read old new ref; do\n'
                            '  [ "$ref" = refs/heads/main ] && { echo "main takes pull requests only" >&2; exit 1; }\n'
                            'done\nexit 0\n')
            hook.chmod(0o755)
        git(self.repo, "remote", "add", "origin", str(self.remote), home=self.home)
        # the setup push goes first, before any hook can refuse it
        if protected:
            (self.remote / "hooks" / "pre-receive").rename(self.remote / "hook.off")
        git(self.repo, "push", "-q", "-u", "origin", "main", home=self.home)
        if protected:
            (self.remote / "hook.off").rename(self.remote / "hooks" / "pre-receive")
        path = self.repo / NOTE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Handoff -- example-1\n\n## Millstone\n\nwhere things stand\n")
        self.msg = tmp / "msg.txt"
        self.msg.write_text("docs: example-1 handoff\n\nMill-Agent: tailrace\nMill-Bead: example-1\n"
                            "Co-Authored-By: model not named by session <noreply@anthropic.com>\n")

    def status(self) -> str:
        return git(self.repo, "status", "--porcelain", home=self.home).stdout

    def run(self, block: str) -> subprocess.CompletedProcess:
        e = env(self.home, REPO=str(self.repo), HANDOFFS=str(self.repo / "brain/handoffs/mill"),
                SLUG="example-1", BEAD="example-1", DEFAULT="main", MSG=str(self.msg))
        return subprocess.run(["bash", "-e", "-c", block], cwd=self.repo, env=e,
                              capture_output=True, text=True)

    def on_remote(self, ref: str) -> str:
        return git(self.remote, "ls-tree", "-r", "--name-only", ref, home=self.home,
                   check=False).stdout


def tailrace_blocks() -> tuple[str, str, str]:
    a, b, c = sh_blocks(section((CANON / "agents" / "tailrace.md").read_text(), "Commit the handoff"))
    return a, b, c


def test_the_symptom_is_real_before_any_step_is_followed(tmp_path):
    p = Practice(tmp_path, protected=False)
    # the red: the note is written and the repository is exactly as the first run left it
    assert p.status().strip() == "?? brain/"
    assert NOTE not in p.on_remote("main")


def test_an_unprotected_main_ends_with_the_note_committed_and_pushed(tmp_path):
    p = Practice(tmp_path, protected=False)
    direct, _, _ = tailrace_blocks()
    done = p.run(direct)
    assert done.returncode == 0, done.stderr
    assert p.status() == ""
    assert NOTE in p.on_remote("main")
    log = git(p.repo, "log", "-1", "--format=%(trailers:key=Mill-Agent,valueonly)", home=p.home)
    assert log.stdout.strip() == "tailrace"


def test_a_main_that_takes_pull_requests_only_ends_with_the_note_on_a_pushed_branch(tmp_path):
    p = Practice(tmp_path, protected=True)
    direct, fallback, check = tailrace_blocks()
    refused = p.run(direct)
    assert refused.returncode != 0 and "pull requests only" in refused.stderr
    assert NOTE not in p.on_remote("main")
    moved = p.run(fallback)
    assert moved.returncode == 0, moved.stderr
    assert NOTE in p.on_remote("refs/heads/docs/example-1-handoff")
    assert NOTE not in p.on_remote("main")
    # nothing is left behind: a clean tree on main, level with the remote, ready for the next bead
    assert p.status() == ""
    assert git(p.repo, "rev-parse", "main", home=p.home).stdout == \
        git(p.repo, "rev-parse", "origin/main", home=p.home).stdout
    assert git(p.repo, "branch", "--show-current", home=p.home).stdout.strip() == "main"
    # the file-list check, as tailrace runs it before merging the handoff pull request: it passes
    # when the branch holds the note alone ...
    assert p.run(check).returncode == 0
    # ... and refuses when anything else rides along (a code file added to that branch)
    git(p.repo, "switch", "docs/example-1-handoff", home=p.home)
    (p.repo / "till" / "extra.py").write_text("x = 1\n")
    git(p.repo, "add", "till/extra.py", home=p.home)
    git(p.repo, "commit", "-q", "-m", "stray", home=p.home)
    git(p.repo, "switch", "main", home=p.home)
    refused_check = p.run(check)
    assert refused_check.returncode != 0


def test_the_person_can_follow_the_skills_commands_after_a_run_that_stopped_before_the_merge(tmp_path):
    p = Practice(tmp_path, protected=False)
    block = sh_blocks(section(skill_files()[0].read_text(), "The handoff notes"))[0]
    done = p.run(block)
    assert done.returncode == 0, done.stderr
    assert p.status() == "" and NOTE in p.on_remote("main")
