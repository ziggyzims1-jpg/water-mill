"""The crew's commit lines (owner's decision 2026-12-08): every crew commit ends with
`Mill-Agent`, `Mill-Bead` and a `Co-Authored-By` naming the model the agent's own session
names; the squash commit lists one `Mill-Agent` line per agent and model, then the bead.

Seams: the text of the four canon crew files and their rendered copies (what an agent is
told), and real `git` (what a commit made with those lines is read back as). No model
name is written in this file or in any crew file: the model is a placeholder everywhere.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CANON = ROOT / "canon" / "common" / ".claude" / "agents"
RENDERED = ROOT / ".claude" / "agents"
CREW = ("millstone", "bolter", "sluice", "tailrace")

MODEL_PLACEHOLDER = "<model name>"
FALLBACK_MODEL = "model not named by session"
KEYS_IN_ORDER = ("Mill-Agent:", "Mill-Bead:", "Co-Authored-By:")


def block(path: Path) -> str:
    """The `Crew commit lines` section of one crew file, to the next `## ` heading."""
    text = path.read_text()
    m = re.search(r"^## Crew commit lines.*?(?=^## )", text, re.M | re.S)
    assert m, f"{path} has no `## Crew commit lines` section"
    return m.group(0)


def crew_files() -> list[Path]:
    files = [CANON / f"{a}.md" for a in CREW]
    files += [RENDERED / f"{a}.md" for a in CREW if (RENDERED / f"{a}.md").exists()]
    return files


def test_the_four_canon_files_carry_one_identical_section():
    blocks = {a: block(CANON / f"{a}.md") for a in CREW}
    assert len(set(blocks.values())) == 1, "the four crew files disagree on `Crew commit lines`"


def test_the_section_states_the_three_lines_in_order_and_the_rules():
    text = block(CANON / "millstone.md")
    fence = re.search(r"```\n(.*?)```", text, re.S).group(1).splitlines()
    assert [ln.split(" ")[0] for ln in fence] == list(KEYS_IN_ORDER)
    assert f"Co-Authored-By: {MODEL_PLACEHOLDER} <noreply@anthropic.com>" in fence
    assert f"`Co-Authored-By: {FALLBACK_MODEL} <noreply@anthropic.com>`" in text  # the one fallback
    assert "git's own commit date" in text  # the timestamp sentence
    assert "do not reword it or retry it" in text  # the refusal rule
    assert "attempted N / accepted N / refused N" in text
    assert "makes no commit" in text and "never appears as a `Mill-Agent`" in text  # bolter


@pytest.mark.parametrize("path", crew_files(), ids=lambda p: f"{p.parent.parent.name}/{p.stem}")
def test_no_crew_file_hard_codes_a_model_name(path):
    text = path.read_text()
    for m in re.finditer(r"Co-Authored-By:([^\n`]*?)<noreply@anthropic\.com>", text):
        assert m.group(1).strip() in {MODEL_PLACEHOLDER, FALLBACK_MODEL}, m.group(0)
    for line in text.splitlines():  # every mention of the trailer names noreply right after the value
        if "Co-Authored-By:" in line:
            assert "<noreply@anthropic.com>" in line, line
    for m in re.finditer(r"Mill-Agent: \w+ \(([^)]*)\)", text):  # the squash lines
        assert m.group(1).startswith("<") and m.group(1).endswith(">"), m.group(0)


@pytest.mark.parametrize("agent", CREW)
def test_the_rendered_copy_carries_the_same_section_as_canon(agent):
    if not (RENDERED / f"{agent}.md").exists():
        pytest.skip("no rendered copy in this checkout")
    assert block(RENDERED / f"{agent}.md") == block(CANON / f"{agent}.md")


def test_each_committing_agent_points_at_the_lines_with_its_own_role():
    assert "`Mill-Agent: millstone`" in (CANON / "millstone.md").read_text()
    assert "`Mill-Agent: sluice`" in (CANON / "sluice.md").read_text()
    assert "`Mill-Agent: tailrace`" in (CANON / "tailrace.md").read_text()
    assert "Mill-Agent: bolter" not in (CANON / "bolter.md").read_text()


def test_tailrace_writes_the_squash_message_and_passes_it_explicitly():
    t = (CANON / "tailrace.md").read_text()
    assert '--squash --delete-branch --subject "<subject>" --body "<body>"' in t  # laptop
    assert '-f commit_title="<subject>" -f commit_message="<body>"' in t  # cloud REST fields
    assert "Mill-Agent: millstone (<model that millstone's commits named>)" in t
    assert "Mill-Agent: sluice (<model that sluice's commits named>)" in t
    assert "Mill-Bead: <bead id>" in t
    assert "%(trailers:key=Mill-Agent,valueonly" in t and "%(trailers:key=Co-Authored-By,valueonly" in t
    assert "A trial landing keeps the trial's own fixed message" in t
    squash = t[t.index("## Squash message"):]
    assert "Mill-Agent: bolter" not in squash.split("## When a tool call")[0]


def git(repo: Path, *args: str, stdin: str | None = None) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
        input=stdin, capture_output=True, text=True, check=True).stdout


@pytest.fixture
def repo(tmp_path):
    subprocess.run(["git", "init", "-q", "-b", "main", str(tmp_path)], check=True)
    return tmp_path


def commit(repo: Path, message: str) -> None:
    git(repo, "commit", "-q", "--allow-empty", "-F", "-", stdin=message)


def test_a_crew_commit_reads_back_as_three_trailers(repo):
    lines = ["Mill-Agent: millstone", "Mill-Bead: demo-abc.1",
             "Co-Authored-By: Example Model 1 <noreply@anthropic.com>"]
    commit(repo, "feat: x\n\nbody\n\n" + "\n".join(lines) + "\nClaude-Session: https://example.invalid/s\n")
    fmt = "%(trailers:key={},valueonly,separator=%x20)"
    assert git(repo, "log", "-1", "--format=" + fmt.format("Mill-Agent")).strip() == "millstone"
    assert git(repo, "log", "-1", "--format=" + fmt.format("Mill-Bead")).strip() == "demo-abc.1"
    assert (git(repo, "log", "-1", "--format=" + fmt.format("Co-Authored-By")).strip()
            == "Example Model 1 <noreply@anthropic.com>")
    parsed = git(repo, "log", "-1", "--format=%B").rstrip("\n")
    assert git(repo, "interpret-trailers", "--parse", stdin=parsed).splitlines() == lines + [
        "Claude-Session: https://example.invalid/s"]


def test_the_fallback_wording_is_a_trailer_too(repo):
    commit(repo, f"fix: y\n\nMill-Agent: sluice\nMill-Bead: demo-abc.1\n"
                 f"Co-Authored-By: {FALLBACK_MODEL} <noreply@anthropic.com>\n")
    got = git(repo, "log", "-1", "--format=%(trailers:key=Co-Authored-By,valueonly)").strip()
    assert got == f"{FALLBACK_MODEL} <noreply@anthropic.com>"


def test_the_squash_form_reads_back_one_line_per_agent_and_model(repo):
    written = ["Mill-Agent: millstone (Example Model 1)", "Mill-Agent: sluice (Example Model 2)",
               "Mill-Agent: sluice (Example Model 1)", "Mill-Bead: demo-abc.1"]
    commit(repo, "feat: x (#7)\n\nWhat and why.\n\n" + "\n".join(written) + "\n")
    agents = git(repo, "log", "-1", "--format=%(trailers:key=Mill-Agent,valueonly)").strip().splitlines()
    assert agents == [w.removeprefix("Mill-Agent: ") for w in written[:3]]
    assert git(repo, "log", "-1", "--format=%(trailers:key=Mill-Bead,valueonly)").strip() == "demo-abc.1"
    body = git(repo, "log", "-1", "--format=%B").rstrip("\n")
    assert git(repo, "interpret-trailers", "--parse", stdin=body).splitlines() == written


def test_tailrace_command_reads_agent_and_model_per_commit_from_the_branch(repo):
    commit(repo, "base\n")
    commit(repo, "a\n\nMill-Agent: millstone\nMill-Bead: demo-abc.1\n"
                 "Co-Authored-By: Example Model 1 <noreply@anthropic.com>\n")
    commit(repo, "b\n\nMill-Agent: sluice\nMill-Bead: demo-abc.1\n"
                 f"Co-Authored-By: {FALLBACK_MODEL} <noreply@anthropic.com>\n")
    commit(repo, "c: no lines, so not counted\n")
    text = (CANON / "tailrace.md").read_text()
    fmt = re.search(r"--format='([^']*Mill-Agent[^']*)'", text).group(1)
    out = git(repo, "log", "--reverse", "HEAD~3..HEAD", f"--format={fmt}").splitlines()
    assert out == ["millstone\tExample Model 1 <noreply@anthropic.com>",
                   f"sluice\t{FALLBACK_MODEL} <noreply@anthropic.com>", "\t"]
