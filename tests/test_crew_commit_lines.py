"""The crew's commit lines (owner's decision 2026-12-08): every crew commit ends with
`Mill-Agent`, `Mill-Bead` and a `Co-Authored-By` naming the model the agent's own session
names; the squash commit lists one `Mill-Agent` line per agent and model, then the bead.

Seams: the text of the four canon crew files and their rendered copies (what an agent is
told), and real `git` (what a commit made with those lines is read back as). The commit
messages below are built from the fenced blocks the canon sections carry, with their
placeholders filled, so a change to the rule's keys or their order breaks them. No model
name is written in this file or in any crew file: the model is a placeholder everywhere.

What `test_no_crew_file_names_a_model_in_prose` cannot see: a model family word with no
version after it, a name written in lower case in prose, a name split across a line break,
and any name not shaped like a capitalised word followed by a version number or like a
hyphenated lower-case model id. It carries no list of model names, because such a list
would itself be a file that names models.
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
ADDRESS = "<noreply@anthropic.com>"
KEYS_IN_ORDER = ("Mill-Agent:", "Mill-Bead:", "Co-Authored-By:")

# A model name in prose, by shape: a capitalised word and another, then a version
# ("Vendor Family 5"); a capitalised word, then a dotted version ("Family 5.5"); a
# capitalised word, then a one- or two-digit number ("Family 5"), except the structural
# words a crew file numbers its steps with; a hyphenated lower-case id ending in numbers.
MODEL_SHAPES = (
    re.compile(r"\b[A-Z][a-z]+ [A-Z][a-z]+ \d+(?:\.\d+)*\b"),
    re.compile(r"\b[A-Z][a-z]+ \d{1,2}\.\d+\b"),
    re.compile(r"\b(?!(?:Step|Section)\b)[A-Z][a-z]+ \d{1,2}\b"),
    re.compile(r"\b[a-z]+(?:-[a-z]+)+-\d+(?:-\d+)*\b"),
)


def block(path: Path) -> str:
    """The `Crew commit lines` section of one crew file, to the next `## ` heading."""
    text = path.read_text()
    m = re.search(r"^## Crew commit lines.*?(?=^## )", text, re.M | re.S)
    assert m, f"{path} has no `## Crew commit lines` section"
    return m.group(0)


def fenced(text: str) -> list[str]:
    """The lines of the first fenced block in `text`."""
    return re.search(r"```\n(.*?)```", text, re.S).group(1).splitlines()


def fill(line: str, value: str) -> str:
    """`line` with its one placeholder (`<...>`, never the address) replaced by `value`."""
    filled, n = re.subn(r"<(?!noreply@)[^>]*>", value, line)
    assert n == 1, f"expected one placeholder in {line!r}"
    return filled


def squash_block() -> list[str]:
    t = (CANON / "tailrace.md").read_text()
    return fenced(t[t.index("## Squash message"):])


def without_front_matter(text: str) -> str:
    """`text` without its leading `---` front matter, whose `model:` line is the harness's
    alias for which model runs the agent, not a model name written into a commit."""
    m = re.match(r"(?:<!--[^\n]*-->\n)?---\n.*?\n---\n", text, re.S)
    return text[m.end():] if m else text


def model_shapes(text: str) -> list[str]:
    return [m.group(0) for shape in MODEL_SHAPES for m in shape.finditer(text)]


def crew_files() -> list[Path]:
    return [d / f"{a}.md" for d in (CANON, RENDERED) for a in CREW]


def test_every_crew_file_and_rendered_copy_exists():
    # Both folders ship in the starter (starter/manifest.txt) and are tracked here, so a
    # deletion is a failure, never a skip.
    missing = [str(p.relative_to(ROOT)) for p in crew_files() if not p.is_file()]
    assert not missing, missing


def test_the_four_canon_files_carry_one_identical_section():
    blocks = {a: block(CANON / f"{a}.md") for a in CREW}
    assert len(set(blocks.values())) == 1, "the four crew files disagree on `Crew commit lines`"


def test_the_section_states_the_three_lines_in_order_and_the_rules():
    text = block(CANON / "millstone.md")
    fence = fenced(text)
    assert [ln.split(" ")[0] for ln in fence] == list(KEYS_IN_ORDER)
    assert f"Co-Authored-By: {MODEL_PLACEHOLDER} {ADDRESS}" in fence
    assert f"`Co-Authored-By: {FALLBACK_MODEL} {ADDRESS}`" in text  # the one fallback
    assert "git's own commit date" in text  # the timestamp sentence
    assert "do not reword it or retry it" in text  # the refusal rule
    assert "attempted N / accepted N / refused N" in text
    assert "makes no commit" in text and "never appears as a `Mill-Agent`" in text  # bolter
    assert "add no second one" in text  # a harness that supplies its own Co-Authored-By
    assert "except your run record" in text  # `agents record` writes model fields by design


@pytest.mark.parametrize("path", crew_files(), ids=lambda p: str(p.relative_to(ROOT)))
def test_no_crew_file_hard_codes_a_model_name(path):
    text = path.read_text()
    for m in re.finditer(r"Co-Authored-By:([^\n`]*?)<noreply@anthropic\.com>", text):
        assert m.group(1).strip() in {MODEL_PLACEHOLDER, FALLBACK_MODEL}, m.group(0)
    for line in text.splitlines():  # every mention of the trailer names noreply right after the value
        if "Co-Authored-By:" in line:
            assert ADDRESS in line, line
    for m in re.finditer(r"Mill-Agent: \w+ \(([^)]*)\)", text):  # the squash lines
        assert m.group(1).startswith("<") and m.group(1).endswith(">"), m.group(0)


@pytest.mark.parametrize("path", crew_files(), ids=lambda p: str(p.relative_to(ROOT)))
def test_no_crew_file_names_a_model_in_prose(path):
    assert model_shapes(without_front_matter(path.read_text())) == []


def test_the_prose_check_finds_what_it_claims_and_skips_what_it_must():
    # one name per shape, each on its own line so no two shapes overlap
    for name in ("Acme Widget 3", "Widget 4.1", "Widget 7", "acme-widget-3-1"):
        assert name in model_shapes(f"see {name} here\n"), name
    structural = "see Step 1, then Section 8, on 2026-12-08, in wm-run-0197fb, for 5b.\n"
    assert model_shapes(structural) == []
    front = "---\nname: x\nmodel: some-alias-1\n---\nbody Widget 2\n"
    assert model_shapes(without_front_matter(front)) == ["Widget 2"]
    assert model_shapes(front) != ["Widget 2"]  # the front matter is what was dropped


@pytest.mark.parametrize("agent", CREW)
def test_the_rendered_copy_carries_the_same_section_as_canon(agent):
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
    assert "take the first" in t  # two Co-Authored-By lines on one commit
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


def crew_lines(agent: str, model: str) -> list[str]:
    """The canon fence's three lines, filled for one commit."""
    return [fill(ln, v) for ln, v in zip(fenced(block(CANON / "millstone.md")),
                                         (agent, "demo-abc.1", model), strict=True)]


def test_a_crew_commit_reads_back_as_three_trailers(repo):
    lines = crew_lines("millstone", "Example Model 1")
    commit(repo, "feat: x\n\nbody\n\n" + "\n".join(lines) + "\nClaude-Session: https://example.invalid/s\n")
    fmt = "%(trailers:key={},valueonly,separator=%x20)"
    assert git(repo, "log", "-1", "--format=" + fmt.format("Mill-Agent")).strip() == "millstone"
    assert git(repo, "log", "-1", "--format=" + fmt.format("Mill-Bead")).strip() == "demo-abc.1"
    assert (git(repo, "log", "-1", "--format=" + fmt.format("Co-Authored-By")).strip()
            == f"Example Model 1 {ADDRESS}")
    parsed = git(repo, "log", "-1", "--format=%B").rstrip("\n")
    assert git(repo, "interpret-trailers", "--parse", stdin=parsed).splitlines() == lines + [
        "Claude-Session: https://example.invalid/s"]


def test_the_fallback_wording_is_a_trailer_too(repo):
    commit(repo, "fix: y\n\n" + "\n".join(crew_lines("sluice", FALLBACK_MODEL)) + "\n")
    got = git(repo, "log", "-1", "--format=%(trailers:key=Co-Authored-By,valueonly)").strip()
    assert got == f"{FALLBACK_MODEL} {ADDRESS}"


def test_the_squash_form_reads_back_one_line_per_agent_and_model(repo):
    millstone, sluice, bead = squash_block()
    # sluice committed under two models, so it gets two lines (the section says so)
    written = [fill(millstone, "Example Model 1"), fill(sluice, "Example Model 2"),
               fill(sluice, "Example Model 1"), fill(bead, "demo-abc.1")]
    commit(repo, "feat: x (#7)\n\nWhat and why.\n\n" + "\n".join(written) + "\n")
    agents = git(repo, "log", "-1", "--format=%(trailers:key=Mill-Agent,valueonly)").strip().splitlines()
    assert agents == [w.removeprefix("Mill-Agent: ") for w in written[:3]]
    assert git(repo, "log", "-1", "--format=%(trailers:key=Mill-Bead,valueonly)").strip() == "demo-abc.1"
    body = git(repo, "log", "-1", "--format=%B").rstrip("\n")
    assert git(repo, "interpret-trailers", "--parse", stdin=body).splitlines() == written


def test_tailrace_command_reads_agent_and_model_per_commit_from_the_branch(repo):
    commit(repo, "base\n")
    commit(repo, "a\n\n" + "\n".join(crew_lines("millstone", "Example Model 1")) + "\n")
    # a harness that appended its own Co-Authored-By after the agent's: tailrace takes the first
    commit(repo, "b\n\n" + "\n".join(crew_lines("sluice", FALLBACK_MODEL))
           + f"\nCo-Authored-By: Example Model 2 {ADDRESS}\nClaude-Session: https://example.invalid/s\n")
    commit(repo, "c: no lines, so not counted\n")
    text = (CANON / "tailrace.md").read_text()
    fmt = re.search(r"--format='([^']*Mill-Agent[^']*)'", text).group(1)
    out = git(repo, "log", "--reverse", "HEAD~3..HEAD", f"--format={fmt}").splitlines()
    assert out == [f"millstone\tExample Model 1 {ADDRESS}",
                   f"sluice\t{FALLBACK_MODEL} {ADDRESS} Example Model 2 {ADDRESS}", "\t"]
    first = [(a, m.split(ADDRESS)[0].strip()) for a, m in (ln.split("\t") for ln in out) if a]
    assert first == [("millstone", "Example Model 1"), ("sluice", FALLBACK_MODEL)]
