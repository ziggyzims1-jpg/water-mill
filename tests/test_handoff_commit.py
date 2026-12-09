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
        for pin in ("--match-head-commit", "-f sha="):
            if pin not in t:
                out.append(f"{name}: does not pin the handoff pull request's head ({pin})")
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
    for need in ("tailrace commits it after the merge", "pull requests only", "own rule", "untracked"):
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
    assert crew_problems("tailrace.md", tail.replace("--match-head-commit", "x"))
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

BEADS = ".beads/issues.jsonl"
RECORD = "knowledge/agent-runs/tailrace-example-1.jsonl"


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
    """A practice project with a bare repository as `origin`, and a handoff note on disk.

    `protected` makes origin refuse pushes to `main` (a pre-receive hook, which is how branch
    protection looks to `git push`); `beads_sync` puts the beads-sync workflow on main."""

    def __init__(self, tmp: Path, *, protected: bool, beads_sync: bool = True,
                 refuse: str = "refs/heads/main"):
        self.home = tmp / "home"
        self.home.mkdir()
        self.repo = tmp / "example"
        done = subprocess.run(["bash", str(SCRIPT), str(self.repo)], env=env(self.home),
                              capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stderr
        self.remote = tmp / "forge.git"
        git(tmp, "init", "-q", "--bare", "-b", "main", str(self.remote), home=self.home)
        (self.repo / ".beads").mkdir(exist_ok=True)
        (self.repo / BEADS).write_text('{"id":"example-1","status":"open"}\n')
        if beads_sync:
            wf = self.repo / ".github" / "workflows" / "beads-sync.yml"
            wf.parent.mkdir(parents=True, exist_ok=True)
            wf.write_text("name: beads-sync\n")
        git(self.repo, "add", "-A", home=self.home)
        git(self.repo, "commit", "-q", "-m", "setup", home=self.home)
        git(self.repo, "remote", "add", "origin", str(self.remote), home=self.home)
        git(self.repo, "push", "-q", "-u", "origin", "main", home=self.home)
        if protected:
            hook = self.remote / "hooks" / "pre-receive"
            hook.write_text('#!/bin/sh\nwhile read old new ref; do\n'
                            '  case "$ref" in refs/heads/main|' + refuse + ')\n'
                            '    echo "main takes pull requests only" >&2; exit 1;; esac\n'
                            'done\nexit 0\n')
            hook.chmod(0o755)
        path = self.repo / NOTE
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Handoff -- example-1\n\n## Millstone\n\nwhere things stand\n")
        self.msg = tmp / "msg.txt"
        self.msg.write_text("docs: example-1 handoff\n\nMill-Agent: tailrace\nMill-Bead: example-1\n"
                            "Co-Authored-By: model not named by session <noreply@anthropic.com>\n")

    def status(self) -> str:
        return git(self.repo, "status", "--porcelain", home=self.home).stdout

    def commit(self, rel: str, text: str, message: str) -> None:
        """A local commit of one file, as tailrace's steps 4 and 5b make (never pushed here)."""
        f = self.repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
        git(self.repo, "add", "--", rel, home=self.home)
        git(self.repo, "commit", "-q", "-m", message, home=self.home)

    def run(self, block: str) -> subprocess.CompletedProcess:
        e = env(self.home, REPO=str(self.repo), HANDOFFS=str(self.repo / "brain/handoffs/mill"),
                SLUG="example-1", BEAD="example-1", DEFAULT="main", MSG=str(self.msg))
        # plain `bash -c`: a block stops at a failing line only because its own text says so
        return subprocess.run(["bash", "-c", block], cwd=self.repo, env=e,
                              capture_output=True, text=True)

    def on_remote(self, ref: str) -> str:
        return git(self.remote, "ls-tree", "-r", "--name-only", ref, home=self.home,
                   check=False).stdout

    def rev(self, ref: str) -> str:
        return git(self.repo, "rev-parse", ref, home=self.home, check=False).stdout.strip()

    def level(self) -> bool:
        return self.rev("main") == self.rev("origin/main")


def tailrace_blocks() -> tuple[str, str, str]:
    a, b, c = sh_blocks(section((CANON / "agents" / "tailrace.md").read_text(), "Commit the handoff"))
    return a, b, c


def refused_run(p: Practice, *, bead_close: bool = True) -> None:
    """What a laptop tailrace has done when it reaches the refusal: steps 4 and 5b committed
    locally and their pushes were refused, then the note is committed and its push is refused."""
    if bead_close:
        p.commit(BEADS, '{"id":"example-1","status":"closed"}\n', "chore(beads): close example-1")
    p.commit(RECORD, "{}\n", "chore(agent-runs): example-1")
    direct, _, _ = tailrace_blocks()
    refused = p.run(direct)
    assert refused.returncode != 0 and "pull requests only" in refused.stderr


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


def test_a_commit_sweeps_in_nothing_else_that_is_staged(tmp_path):
    p = Practice(tmp_path, protected=False)
    (p.repo / "stray.txt").write_text("x\n")
    git(p.repo, "add", "stray.txt", home=p.home)
    direct, _, _ = tailrace_blocks()
    assert p.run(direct).returncode == 0
    assert "stray.txt" not in p.on_remote("main")


def test_a_main_that_takes_pull_requests_only_places_each_commit_by_the_files_it_touches(tmp_path):
    p = Practice(tmp_path, protected=True)
    refused_run(p)  # the bead close, the run record and the note are all ahead of origin
    _, place, check = tailrace_blocks()
    moved = p.run(place)
    assert moved.returncode == 0, moved.stderr
    # the bead close alone on the branch beads-sync watches, the note and the record on the docs branch
    close_diff = git(p.repo, "diff", "--name-only", "origin/main...origin/claude/example-1-close-beads",
                     home=p.home).stdout.split()
    docs_diff = git(p.repo, "diff", "--name-only", "origin/main...origin/docs/example-1-handoff",
                    home=p.home).stdout.split()
    assert close_diff == [BEADS]
    assert sorted(docs_diff) == sorted([NOTE, RECORD])
    # nothing is stranded: main is level with the remote and clean, and the checkout is on it
    assert p.status() == "" and p.level()
    assert git(p.repo, "branch", "--show-current", home=p.home).stdout.strip() == "main"
    # the check passes on the branch as pushed and prints the head to pin
    passed = p.run(check)
    assert passed.returncode == 0, passed.stderr
    assert passed.stdout.strip() == p.rev("origin/docs/example-1-handoff")


def test_a_bead_close_ahead_of_origin_is_never_dropped_when_main_is_set_level(tmp_path):
    p = Practice(tmp_path, protected=True)
    refused_run(p)
    _, place, _ = tailrace_blocks()
    assert p.run(place).returncode == 0
    # main no longer holds the local commit, so the remote branch must: the closed bead is on it
    shown = git(p.repo, "show", "origin/claude/example-1-close-beads:" + BEADS, home=p.home).stdout
    assert '"closed"' in shown
    assert '"closed"' not in git(p.repo, "show", "main:" + BEADS, home=p.home).stdout


def test_nothing_is_changed_when_a_commit_ahead_is_none_of_the_three(tmp_path):
    p = Practice(tmp_path, protected=True)
    p.commit("till/money.py", "x = 1\n", "feat: unrelated")
    refused_run(p, bead_close=False)
    before = p.rev("main")
    _, place, _ = tailrace_blocks()
    stopped = p.run(place)
    assert stopped.returncode != 0 and "not a bead close" in stopped.stderr
    assert p.rev("main") == before and p.status() == ""
    assert git(p.repo, "branch", "--list", "docs/*", "claude/*", home=p.home).stdout.strip() == ""


def test_nothing_is_changed_when_a_bead_close_is_ahead_and_the_repository_has_no_beads_sync(tmp_path):
    p = Practice(tmp_path, protected=True, beads_sync=False)
    refused_run(p)
    before = p.rev("main")
    _, place, _ = tailrace_blocks()
    stopped = p.run(place)
    assert stopped.returncode != 0
    untouched(p, before)


def test_without_a_bead_close_ahead_only_the_docs_branch_is_made(tmp_path):
    p = Practice(tmp_path, protected=True, beads_sync=False)
    refused_run(p, bead_close=False)
    _, place, _ = tailrace_blocks()
    assert p.run(place).returncode == 0
    assert NOTE in p.on_remote("refs/heads/docs/example-1-handoff")
    assert p.on_remote("refs/heads/claude/example-1-close-beads") == ""
    assert p.level()


def test_the_file_list_check_can_fail(tmp_path):
    p = Practice(tmp_path, protected=True)
    _, place, check = tailrace_blocks()
    # a branch that does not exist: the check must refuse, not pass on an empty list
    missing = p.run(check)
    assert missing.returncode != 0
    refused_run(p)
    assert p.run(place).returncode == 0
    assert p.run(check).returncode == 0
    # the bead file riding on the docs branch is refused
    git(p.repo, "switch", "docs/example-1-handoff", home=p.home)
    p.commit(BEADS, '{"id":"example-1","status":"closed","x":1}\n', "stray bead file")
    git(p.repo, "push", "-q", "origin", "docs/example-1-handoff", home=p.home)
    bead_file = p.run(check)
    assert bead_file.returncode != 0 and "more than notes" in bead_file.stderr
    # so is an unrelated file
    git(p.repo, "reset", "-q", "--keep", "HEAD~1", home=p.home)
    p.commit("till/extra.py", "x = 1\n", "stray code")
    git(p.repo, "push", "-q", "-f", "origin", "docs/example-1-handoff", home=p.home)
    code = p.run(check)
    assert code.returncode != 0 and "more than notes" in code.stderr


def test_the_person_can_follow_the_skills_commands_after_a_run_that_stopped_before_the_merge(tmp_path):
    p = Practice(tmp_path, protected=False)
    block = sh_blocks(section(skill_files()[0].read_text(), "The handoff notes"))[0]
    done = p.run(block)
    assert done.returncode == 0, done.stderr
    assert p.status() == "" and NOTE in p.on_remote("main")


# ---- the blocks stop by their own text, and a stop leaves nothing half-moved ----------------

def test_every_block_tailrace_runs_says_to_stop_at_the_first_failing_line():
    for block in tailrace_blocks():
        assert block.startswith("set -euf\n"), block.splitlines()[0]


def untouched(p: Practice, before: str) -> None:
    """main where it was, nothing on origin but main, no scratch worktree left, checkout on main."""
    assert p.rev("main") == before
    assert p.on_remote("refs/heads/docs/example-1-handoff") == ""
    assert p.on_remote("refs/heads/claude/example-1-close-beads") == ""
    assert len(git(p.repo, "worktree", "list", home=p.home).stdout.splitlines()) == 1
    assert git(p.repo, "branch", "--show-current", home=p.home).stdout.strip() == "main"
    assert p.status() == ""


def forge_commit(p: Practice, tmp: Path, rel: str, text: str) -> None:
    """Somebody else's commit lands on origin's main (the hook set aside for it, as a merge would)."""
    other = tmp / "other"
    git(tmp, "clone", "-q", str(p.remote), str(other), home=p.home)
    (other / rel).write_text(text)
    git(other, "-c", "user.name=Other", "-c", "user.email=other@example.invalid", "commit", "-q",
        "-am", "elsewhere", home=p.home)
    hook = p.remote / "hooks" / "pre-receive"
    hook.rename(hook.with_suffix(".off"))
    git(other, "push", "-q", "origin", "main", home=p.home)
    hook.with_suffix(".off").rename(hook)


def test_a_cherry_pick_conflict_is_aborted_with_nothing_pushed(tmp_path):
    p = Practice(tmp_path, protected=True)
    refused_run(p)
    forge_commit(p, tmp_path, BEADS, '{"id":"example-1","status":"in_progress"}\n')
    before = p.rev("main")
    _, place, _ = tailrace_blocks()
    stopped = p.run(place)
    assert stopped.returncode != 0 and "cherry-pick conflict" in stopped.stderr
    untouched(p, before)


def test_a_second_push_that_fails_names_the_branch_already_on_origin(tmp_path):
    p = Practice(tmp_path, protected=True, refuse="refs/heads/claude/*")
    refused_run(p)
    before = p.rev("main")
    _, place, _ = tailrace_blocks()
    stopped = p.run(place)
    assert stopped.returncode != 0
    assert p.rev("main") == before  # never set level while a commit is on no pushed branch
    assert NOTE in p.on_remote("refs/heads/docs/example-1-handoff")
    assert p.on_remote("refs/heads/claude/example-1-close-beads") == ""
    assert "already on origin: docs/example-1-handoff" in stopped.stderr
    assert "push origin --delete docs/example-1-handoff" in stopped.stderr
    finish = re.search(r"to finish: (.*)", stopped.stderr).group(1)
    assert "refs/heads/claude/example-1-close-beads" in finish and "reset --keep origin/main" in finish


def test_a_handoff_folder_whose_name_holds_a_dot_matches_only_itself(tmp_path):
    p = Practice(tmp_path, protected=True)
    p.commit("handxoffs/a.md", "x\n", "a note in a look-alike folder")
    refused_run(p, bead_close=False)
    before = p.rev("main")
    _, place, _ = tailrace_blocks()
    e = env(p.home, REPO=str(p.repo), HANDOFFS=str(p.repo / "hand.offs"), SLUG="example-1",
            BEAD="example-1", DEFAULT="main", MSG=str(p.msg))
    stopped = subprocess.run(["bash", "-c", place], cwd=p.repo, env=e, capture_output=True, text=True)
    assert stopped.returncode != 0 and "handxoffs/a.md" in stopped.stderr
    assert p.rev("main") == before


def test_the_file_list_check_refuses_a_docs_branch_origin_does_not_have(tmp_path):
    # the branch is known locally (a remote-tracking ref left from before) but not on origin:
    # only the fetch notices
    p = Practice(tmp_path, protected=True)
    refused_run(p, bead_close=False)
    git(p.repo, "update-ref", "refs/remotes/origin/docs/example-1-handoff", "main", home=p.home)
    _, _, check = tailrace_blocks()
    assert p.run(check).returncode != 0


def test_the_file_list_check_refuses_an_empty_list(tmp_path):
    # a docs branch on origin that changes nothing: only the non-empty test notices
    p = Practice(tmp_path, protected=True)
    git(p.repo, "push", "-q", "origin", "main:refs/heads/docs/example-1-handoff", home=p.home)
    _, _, check = tailrace_blocks()
    assert p.run(check).returncode != 0
