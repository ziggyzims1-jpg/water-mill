"""The master's runbook (docs/MASTER.md) and the rules file its briefs point at.

The runbook and the rules file are the factory's own and are not shipped, so these tests
live in tests/instance/.

Seams (and why there):
  1. The text: the `mill` skill names `docs/MASTER-RULES.md`, the file exists, the runbook
     points at it, the brief has exactly the blanks its paragraph explains, `docs/AI.md` and
     `docs/STATUS.md` point at the runbook, and nothing the starter would ship names a bead
     or finding id (the skill) and no tracked page names a model. A reader of this page with
     no memory can act from it only if each step names a file, a command or a person.
  2. Every fenced `bash` block of the runbook, taken from the page as written and run with
     plain `bash -c`, so a block stops only because its own text says so: the bead block
     against a practice project (real bd, real git, a bare repository as the forge, a
     container whose database is behind main, and again in one whose bd config exports into the
     tracked file, with and without bd's git hooks); the findings refresh against scratch
     repositories and the real `findings-pr`; the supersede check against the real
     `starter/inherited-findings.txt`; the file-list, green-checks and red-check blocks against a
     stand-in `gh` that returns canned output.
Each guard has its own planted case, and the same case on the block with that guard removed
goes through (or the block does the wrong thing, as the case says).

Not tested, and the page says so: what the real `gh` prints for a `--jq` expression (the
stand-in returns the result of one), the real merge call, the session tools (`create_session`
and the rest), an agent or a master following the page, and the cost figure.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

import pytest
from runner_path import bare_python3 as bare_python3_in
from test_bead_close import BEADS, World, bd, git, ids
from test_bead_close import env as bd_env

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / "docs" / "MASTER.md"
RULES = ROOT / "docs" / "MASTER-RULES.md"
CANON_SKILL = ROOT / "canon" / "common" / ".claude" / "skills" / "mill" / "SKILL.md"
RENDERED = [ROOT / ".claude" / "skills" / "mill" / "SKILL.md",
            ROOT / ".agents" / "skills" / "mill" / "SKILL.md"]
FENCE = re.compile(r"^```bash\n(.*?)^```", re.M | re.S)


def section(name: str, text: str | None = None) -> str:
    text = DOC.read_text() if text is None else text
    m = re.search(rf"^## {re.escape(name)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert m, f"no `## {name}` section"
    return m.group(1)


def block(name: str) -> str:
    found = FENCE.findall(section(name))
    assert len(found) == 1, f"{name}: {len(found)} blocks"
    return found[0]


def without(text: str, *needles: str) -> str:
    """The block with every line that holds one of `needles` removed (a guard taken out)."""
    kept = [ln for ln in text.splitlines(True) if not any(n in ln for n in needles)]
    assert len(kept) < len(text.splitlines(True)), needles
    return "".join(kept)


def cut(text: str, start: str, end: str) -> str:
    """The block without the lines from the first holding `start` to the next holding `end`."""
    lines = text.splitlines(True)
    first = next(i for i, ln in enumerate(lines) if start in ln)
    last = next(i for i in range(first, len(lines)) if lines[i].strip() == end)
    return "".join(lines[:first] + lines[last + 1:])


def bash(script: str, cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", "-c", script], cwd=cwd, env=env, capture_output=True, text=True)


# -- the text ----------------------------------------------------------------------------------

def test_the_skill_names_the_rules_file_and_the_runbook_points_at_it():
    skill = CANON_SKILL.read_text()
    assert "docs/MASTER-RULES.md" in skill and "docs/MASTER.md" in skill
    assert RULES.is_file() and DOC.is_file()
    assert "MASTER-RULES.md" in DOC.read_text()
    assert "MASTER.md" in RULES.read_text()


def test_the_rendered_skills_are_canon():
    canon = CANON_SKILL.read_text()
    for path in RENDERED:
        text = path.read_text()
        header = next((ln for ln in text.splitlines(True) if "managed by water-mill" in ln), "")
        assert text.replace(header, "", 1) == canon, path


def test_the_skill_states_a_masters_request_and_keeps_the_person_run_default():
    flat = " ".join(CANON_SKILL.read_text().split())
    assert "Stop before the merge." in flat and "Do **not** run tailrace" in flat
    assert "A master's request is always that form" in flat
    assert '"Yes, have tailrace merge and close from now on", 2026-12-09' in flat
    assert not re.search(r"water-mill-[a-z0-9]{3}\b|\bf-2026\d{4}-", flat), "an id in a shipped skill"


def test_the_brief_has_exactly_the_blanks_its_paragraph_explains():
    text = RULES.read_text()
    brief = re.search(r"^## The brief\n.*?```text\n(.*?)```", text, re.M | re.S).group(1)
    blanks = set(re.findall(r"<([A-Z_]+)>", brief))
    explained = set(re.findall(r"`<([A-Z_]+)>`", section("The brief", text)))
    assert blanks <= explained, f"unexplained: {blanks - explained}"
    assert {"BEAD", "SESSION_BRANCH", "FINDINGS_BRANCH", "IN_SCOPE", "OFF_LIMITS",
            "READ_FIRST"} <= blanks
    assert "and merge it" in brief.splitlines()[0]


def test_the_tailrace_launch_prompt_carries_the_ruling_and_the_merge_form_in_itself():
    text = RULES.read_text()
    prompt = re.search(r"### The launch prompt for tailrace\n.*?```text\n(.*?)```", text, re.S).group(1)
    assert '"Yes, have tailrace merge and close from now on"' in prompt
    assert "and merge it" in prompt and "its own call" in prompt
    assert not re.search(r"\bread\b", prompt), "the launch prompt must not send the agent to a file"


def test_the_recorded_section_holds_no_quote_and_no_page_names_a_model():
    text = RULES.read_text() + DOC.read_text()
    assert not re.search(r"\b(opus|sonnet|haiku|fable)\b", text, re.I)
    recorded = RULES.read_text().split("## What the master recorded")[1].split("\n## ")[0]
    assert '"' not in recorded.replace('"the master recorded it"', "")


def test_no_tier_is_named_and_no_place_is_marked_for_a_model_value():
    text = DOC.read_text() + RULES.read_text()
    flat = " ".join(text.split())
    assert "Crew session model" not in text and "`model`" not in text
    assert '"No, do not name tiers in case someone is using codex."' in flat
    assert "the master is the only session on the most capable tier" in flat
    assert "not in a tracked file" in flat


def test_every_harness_specific_step_says_where_it_was_done_and_claims_nothing_for_codex():
    table = section("Which harness each step was done in")
    assert "nowhere else" in table and "Nothing here has been run in Codex" in table
    for step in ("create_session", "list_sessions", "get_session", "gh api"):
        assert step in table


def section_of(text: str, heading: str) -> str:
    return text.split(heading, 1)[1].split("\n## ", 1)[0]


def test_the_handoff_rule_is_the_owners_and_the_masters_merging_only_its_own_fallback():
    owner = '"Have tailrace merge the handoff-only PR itself"'
    page = " ".join(DOC.read_text().split())
    first = " ".join(section("What a master is, and is not").split())
    assert owner in first and "own fallback" in first and "not an owner's ruling" in first
    assert '"Oke should be tailrace."' in first and "once more at the session's end" in first
    merge = " ".join(section("Merge a handoff-only pull request").split())
    assert merge.index(owner) < merge.index("The master's own practice, not an owner's ruling")
    assert "still open" not in merge and "water-mill-oke" not in merge
    assert '"Oke should be tailrace."' in merge and "once more at the session's end" in merge
    assert "refused" in merge and "(242)" in merge
    # the 242 launch was refused with "Undermining Oversight"; the source is that session's
    # orchestrator's report to the master, not a handoff, and the page says so
    practice_242 = " ".join(section_of(RULES.read_text(), "## The master's own practice").split())
    refused = " ".join(section("A tailrace launch that is refused").split())
    for text in (merge, practice_242, refused):
        assert "(242)" in text and '"Undermining Oversight"' in text
        assert "orchestrator" in text and "report" in text and "2026-12-11" in text
        assert "not in a handoff" in text and "not on record" not in text
    # the master's own refused message is a separate call, kept apart from the 242 launch
    for text in (practice_242, refused):
        own = text.split("master's own message proposing", 1)[1].split(".", 1)[0]
        assert "master's own permission system" in own and "the same words" in own
        assert text.index("(242)") < text.index("master's own message proposing")
    rules = RULES.read_text()
    assert "handoff" not in section_of(rules, "## What the master recorded").lower()
    practice = " ".join(section_of(rules, "## The master's own practice").split())
    assert "Not an owner's ruling" in practice
    assert "open question" not in practice and "water-mill-oke" not in practice
    assert "once more at the session's end" in practice and "launch is refused" in practice
    skill = " ".join(CANON_SKILL.read_text().split())
    master = skill.split("## When a master started the session", 1)[1].split(" ## ", 1)[0]
    assert owner in master and "the master's own fallback, not an owner's ruling" in master
    assert "once more" in master and "whole brief in the launch prompt" in master
    assert "stop and report the exact refusal text" in master
    context = " ".join((ROOT / "CONTEXT.md").read_text().split())
    for text in (page, master, context):
        assert "merges handoff-only" not in text and "merges** handoff-only" not in text
    assert "not an owner's ruling" in context


def test_one_session_is_the_top_level_and_follow_ups_stay_sluices_where_its_file_says():
    context = (ROOT / "CONTEXT.md").read_text()
    assert "The top-level session" not in context
    orchestrator = context.split("**Orchestrator**:", 1)[1].split("\n\n", 1)[0]
    assert "started by a person or by a master" in orchestrator
    master = context.split("**Master session**:", 1)[1].split("\n\n", 1)[0]
    assert "_Avoid_: lead, coordinator" not in master
    skill = " ".join(CANON_SKILL.read_text().split())
    assert "Follow-up beads are the orchestrator's to file" not in skill
    assert "sluice still files its `auto-mill` beads" in skill


def test_step_one_names_the_import_it_needs():
    start = " ".join(section("Starting a crew session").split())
    assert 'bd import -i "$T/main.jsonl"' in start
    assert start.index("bd import") < start.index("bd show <id>")


def test_the_other_docs_point_at_the_runbook():
    assert "docs/MASTER.md" in (ROOT / "docs" / "AI.md").read_text()
    assert "docs/MASTER.md" in (ROOT / "docs" / "STATUS.md").read_text()


def test_every_block_stops_by_itself_and_no_block_ends_in_or_true():
    found = FENCE.findall(DOC.read_text())
    assert len(found) == 7
    for b in found:
        assert b.startswith("set -euo pipefail\n"), b[:60]
        assert "|| true" not in b


def test_every_command_the_runbook_names_exists():
    text = DOC.read_text()
    for path in ("scripts/beads_merge.py", ".github/workflows/beads-sync.yml", "docs/RELEASING.md",
                 "starter/inherited-findings.txt"):
        assert path.split("/")[-1] in text and (ROOT / path).is_file(), path
    assert "RELEASING.md" in section("The starter release")


# -- the bead block ----------------------------------------------------------------------------

@pytest.fixture
def world(tmp_path):
    if shutil.which("bd") is None:
        pytest.skip("needs real bd")
    return World(tmp_path)


def bead_env(w: World) -> dict[str, str]:
    return bd_env(w.home, REPO=str(w.container), TITLE="A follow-up", DESC="Why it matters",
                  SLUG="demo", DEFAULT="main")


def test_the_bead_block_adds_one_line_to_mains_file_from_a_database_behind_main(world):
    done = bash(block("File or note a bead"), world.container, bead_env(world))
    assert done.returncode == 0, done.stderr
    new = re.search(r"bead: (\S+) is the one line added", done.stdout).group(1)
    assert new not in ids(world.main_text)
    out = ids((world.container / BEADS).read_text())
    assert set(out) == set(ids(world.main_text)) | {new}
    assert all(out[i] == ids(world.main_text)[i] for i in ids(world.main_text))
    assert git(world.container, world.home, "branch", "--show-current") == "claude/demo-beads"
    assert json.loads(out[new])["labels"] == ["starter"] and "parent" not in out[new]


def test_a_line_main_already_holds_is_never_replaced_the_line_count_guard_stops_it(world):
    code = block("File or note a bead")
    # a block that changes main's example-2 where it should add a bead (the one case the guard is for)
    clash = code.replace('ID=$(bd create "$TITLE" -d "$DESC" -l starter -p 3 --silent)',
                         'bd update example-2 --title Changed > /dev/null\nID=example-2')
    assert clash != code
    time.sleep(1.1)  # bd stamps updated_at to the second; a tie keeps main's line
    stopped = bash(clash, world.container, bead_env(world))
    assert stopped.returncode == 1 and "1 lines added and 1 removed" in stopped.stderr
    assert git(world.container, world.home, "branch", "--show-current") == "main"  # untouched
    through = bash(cut(clash, 'if [ "$ADDED"', "fi"), world.container, bead_env(world))
    assert through.returncode == 0, through.stderr  # the guard removed: it goes through ...
    out = ids((world.container / BEADS).read_text())
    assert out["example-2"] != ids(world.main_text)["example-2"]  # ... over a bead main has


# -- what a stopped run leaves, and what a later one files --------------------------------------

CREATE = 'ID=$(bd create "$TITLE" -d "$DESC" -l starter -p 3 --silent)'
EXPORT = 'bd export -o "$T/db.jsonl"\n'


def db_ids(w: World) -> set[str]:
    """The ids the container's database holds (the export goes to a scratch file)."""
    out = w.tmp / "held.jsonl"
    bd(w.container, w.home, "export", "-o", str(out))
    return set(ids(out.read_text()))


def planted(code: str, after: str, more: str) -> str:
    assert code.count(after) == 1, after
    return code.replace(after, after + more)


# the id filter, as the block has it, and the block that hands the merge the whole export instead
FILTER_START, FILTER_END = "python3 -c 'import json, sys", '"$ID" < "$T/db.jsonl" > "$T/new.jsonl"'


def unfiltered(code: str) -> str:
    start, end = code.index(FILTER_START), code.index(FILTER_END) + len(FILTER_END)
    return code[:start] + 'cp "$T/db.jsonl" "$T/new.jsonl"' + code[end:]


@pytest.mark.parametrize("guarded", [True, False], ids=["as written", "guard removed"])
def test_a_bead_the_database_holds_and_main_lacks_is_not_filed_with_the_new_one(world, guarded):
    bd(world.container, world.home, "create", "Left by a stopped run", "--id", "example-9")
    code = block("File or note a bead")
    if not guarded:
        code = unfiltered(code)
    done = bash(code, world.container, bead_env(world))
    if not guarded:
        assert done.returncode == 1 and "is left in the local database" in done.stderr, done.stderr
        assert git(world.container, world.home, "branch", "--show-current") == "main"
        return
    assert done.returncode == 0, done.stderr
    new = re.search(r"bead: (\S+) is the one line added", done.stdout).group(1)
    assert new != "example-9"
    assert git(world.container, world.home, "branch", "--show-current") == "claude/demo-beads"
    out = ids((world.container / BEADS).read_text())
    assert set(out) == set(ids(world.main_text)) | {new}
    assert added_and_removed(world) == (1, 0)


# another bead that names the new one, in its text and as a dependency: not the new one's line
NAMES_IT = ('\nbd create Other -d "see $ID" --id example-9 --silent > /dev/null'
            '\nbd dep add example-9 "$ID" > /dev/null')


def test_only_the_line_whose_id_is_the_new_one_is_taken_not_one_that_names_it(world):
    code = planted(block("File or note a bead"), CREATE, NAMES_IT)
    done = bash(code, world.container, bead_env(world))
    assert done.returncode == 0, done.stderr
    new = re.search(r"bead: (\S+) is the one line added", done.stdout).group(1)
    assert set(ids((world.container / BEADS).read_text())) == set(ids(world.main_text)) | {new}


def test_a_match_on_the_text_instead_of_the_id_takes_the_naming_bead_too(world):
    code = planted(block("File or note a bead"), CREATE, NAMES_IT)
    exact = 'json.loads(line).get("id") == sys.argv[1]'
    assert code.count(exact) == 1
    loose = code.replace(exact, "sys.argv[1].encode() in line")
    stopped = bash(loose, world.container, bead_env(world))
    assert stopped.returncode == 1 and "not hold exactly one line" in stopped.stderr, stopped.stderr
    assert git(world.container, world.home, "branch", "--show-current") == "main"


@pytest.mark.parametrize("guarded", [True, False], ids=["as written", "guard removed"])
def test_an_export_with_two_lines_for_the_new_id_stops_the_block(world, guarded):
    code = planted(block("File or note a bead"), EXPORT,
                   'cp "$T/db.jsonl" "$T/twice"; cat "$T/twice" >> "$T/db.jsonl"\n')
    if not guarded:
        code = cut(code, 'if [ "$(wc -l', "fi")
    done = bash(code, world.container, bead_env(world))
    branch = git(world.container, world.home, "branch", "--show-current")
    if guarded:
        new = re.search(r"not hold exactly one line with the id (\S+);", done.stderr).group(1)
        assert done.returncode == 1 and f"{new} is left in the local database" in done.stderr
        assert branch == "main" and new in db_ids(world)
    else:
        assert done.returncode == 0 and branch == "claude/demo-beads", done.stderr


def test_the_line_count_stop_names_the_bead_left_in_the_database(world):
    code = block("File or note a bead")
    clash = code.replace(CREATE, 'bd update example-2 --title Changed > /dev/null\nID=example-2')
    assert clash != code
    time.sleep(1.1)  # bd stamps updated_at to the second; a tie keeps main's line
    stopped = bash(clash, world.container, bead_env(world))
    assert stopped.returncode == 1
    assert "example-2 is left in the local database" in stopped.stderr, stopped.stderr
    assert "nothing was changed" not in stopped.stderr


# the line-count guard, and the same guard comparing the counts as text
COUNTS = 'if [ "$ADDED" -ne 1 ] || [ "$REMOVED" -ne 0 ]; then'
COUNTS_AS_TEXT = 'if [ "$ADDED" != 1 ] || [ "$REMOVED" != 0 ]; then'


@pytest.mark.parametrize("numeric", [True, False], ids=["as written", "compared as text"])
def test_a_wc_that_pads_its_number_does_not_stop_the_block(world, numeric):
    """macOS's `wc -l` prints leading spaces; a stand-in, first on PATH, does the same."""
    folder = world.tmp / "padding"
    folder.mkdir()
    wc = folder / "wc"
    wc.write_text(f'#!/bin/bash\nset -o pipefail\n{shutil.which("wc")} "$@" | sed "s/^/       /"\n')
    wc.chmod(0o755)
    code = block("File or note a bead")
    if not numeric:
        assert code.count(COUNTS) == 1
        code = code.replace(COUNTS, COUNTS_AS_TEXT)
    env = bead_env(world)
    done = bash(code, world.container, {**env, "PATH": f"{folder}{os.pathsep}{env['PATH']}"})
    branch = git(world.container, world.home, "branch", "--show-current")
    if numeric:
        assert done.returncode == 0, done.stderr
        assert branch == "claude/demo-beads" and added_and_removed(world) == (1, 0)
    else:
        assert done.returncode == 1 and "       1 lines added" in done.stderr, done.stderr
        assert branch == "main"


@pytest.mark.parametrize("named", [True, False], ids=["as written", "line removed"])
@pytest.mark.parametrize("stop", ["merge refuses", "branch name taken"])
def test_a_stop_the_block_has_no_message_for_still_names_the_new_bead(world, stop, named):
    before = db_ids(world)
    code = block("File or note a bead")
    if stop == "merge refuses":  # a line in main's file that is not JSON
        code = planted(code, EXPORT, 'echo broken >> "$T/main.jsonl"\n')
        said = "beads_merge: refused"
    else:  # `git switch -c` on a branch that is already there
        git(world.container, world.home, "branch", "claude/demo-beads")
        said = "already exists"
    if not named:
        code = without(code, "if this block stops after this")
    done = bash(code, world.container, bead_env(world))
    assert done.returncode != 0 and said in done.stderr, done.stderr
    assert git(world.container, world.home, "branch", "--show-current") == "main"
    (new,) = db_ids(world) - before
    # the sentence, not the bare id: the merge script prints the id too where it ran
    assert (f"{new} is left in the local database" in done.stderr) is named


@pytest.mark.parametrize("staged", [False, True], ids=["unstaged", "staged"])
@pytest.mark.parametrize("guarded", [True, False], ids=["as written", "guard removed"])
def test_a_changed_bead_file_stops_the_block_before_it_creates_anything(world, staged, guarded):
    tracked = world.container / BEADS
    tracked.write_text(tracked.read_text() + "\n")  # a change that adds no bead
    if staged:
        git(world.container, world.home, "add", BEADS)
    before, held = db_ids(world), tracked.read_bytes()
    index = git(world.container, world.home, "ls-files", "-s", BEADS)
    code = block("File or note a bead")
    if not guarded:
        code = cut(code, 'if [ -n "$DIRTY"', "fi")
    done = bash(code, world.container, bead_env(world))
    assert done.returncode != 0, done.stdout
    assert tracked.read_bytes() == held
    assert git(world.container, world.home, "ls-files", "-s", BEADS) == index
    assert git(world.container, world.home, "branch", "--show-current") == "main"
    if guarded:
        assert "not as the branch has it; no bead was created" in done.stderr, done.stderr
        assert db_ids(world) == before
    else:
        assert len(db_ids(world) - before) == 1  # the stop came after `bd create`


# -- a project whose bd config exports into the tracked file ------------------------------------

EXPORT_ON = "export.auto: true\nexport.git-add: true\n"
EXPORT_OFF = "BD_EXPORT_AUTO=false"  # `export`ed in the block, a prefix on the commit
NOTE_EXPORT = 'cp .beads/issues.jsonl "$SEEN/file"; git ls-files -s .beads/issues.jsonl > "$SEEN/index"\n'


def exporting(w: World) -> World:
    """`export.auto` and `export.git-add` on in the project's bd config, on main too, and the
    checkout on a branch whose bead file is older than main's. No export state yet: bd skips an
    export less than a minute after the last one, and a case it skipped would pass for nothing."""
    other = w.tmp / "config"
    git(w.tmp, w.home, "clone", "-q", str(w.forge), str(other))
    for repo in (other, w.container):
        config = repo / ".beads" / "config.yaml"
        config.write_text(config.read_text() + EXPORT_ON)
    git(other, w.home, "commit", "-q", "-am", "beads: export on")
    git(other, w.home, "push", "-q", "origin", "main")
    w.main_text = (other / BEADS).read_text()
    git(w.container, w.home, "switch", "-q", "-c", "claude/work")
    git(w.container, w.home, "commit", "-q", "-am", "beads: export on")
    assert (w.container / BEADS).read_text() != w.main_text
    assert not (w.container / ".beads" / "export-state.json").exists()
    return w


def export_env(w: World) -> dict[str, str]:
    env = bead_env(w)
    env.pop("BD_EXPORT_AUTO", None)  # the developer's own shell must not supply the guard
    env.update(SEEN=str(w.tmp), GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.invalid",
               GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.invalid")
    return env


def noting(code: str) -> str:
    """The block, also writing down the tracked file and its index entry just before the switch."""
    assert code.count("git switch -q -c") == 1
    return code.replace("git switch -q -c", NOTE_EXPORT + "git switch -q -c")


def added_and_removed(w: World) -> tuple[int, int]:
    before, after = set(w.main_text.splitlines()), set((w.container / BEADS).read_text().splitlines())
    return len(after - before), len(before - after)


def test_the_bead_block_leaves_the_tracked_file_alone_where_bd_exports_into_it(world):
    w = exporting(world)
    tracked = (w.container / BEADS).read_bytes()
    index = git(w.container, w.home, "ls-files", "-s", BEADS)
    done = bash(noting(block("File or note a bead")), w.container, export_env(w))
    assert done.returncode == 0, done.stderr
    assert (w.tmp / "file").read_bytes() == tracked  # untouched by bd create, before the copy
    assert (w.tmp / "index").read_text().strip() == index
    new = re.search(r"bead: (\S+) is the one line added on claude/demo-beads", done.stdout).group(1)
    assert git(w.container, w.home, "branch", "--show-current") == "claude/demo-beads"
    assert added_and_removed(w) == (1, 0) and new in ids((w.container / BEADS).read_text())


def test_without_the_export_setting_the_bead_block_stops_at_git_switch(world):
    w = exporting(world)
    code = block("File or note a bead")
    bare = without(code, EXPORT_OFF)
    tracked = (w.container / BEADS).read_bytes()
    done = bash(noting(bare), w.container, export_env(w))
    assert done.returncode != 0 and "would be overwritten" in done.stderr, done.stderr
    assert BEADS in done.stderr
    assert (w.tmp / "file").read_bytes() != tracked  # bd really wrote it, and staged it
    assert git(w.container, w.home, "diff", "--cached", "--name-only") == BEADS
    assert git(w.container, w.home, "branch", "--show-current") == "claude/work"


def commit_command() -> str:
    """The commit the section's prose says to run after the block, as written."""
    found = re.findall(r"`([^`]*git commit -m [^`]*)`", section("File or note a bead"))
    assert len(found) == 1, found
    return found[0]


@pytest.mark.parametrize("guarded", [True, False], ids=["as written", "setting removed"])
def test_the_commit_holds_the_one_line_where_bds_git_hooks_are_installed(world, guarded):
    w = exporting(world)
    bd(w.container, w.home, "hooks", "install")
    env = export_env(w)
    done = bash(block("File or note a bead"), w.container, env)
    assert done.returncode == 0, done.stderr
    assert git(w.container, w.home, "diff", "--cached", "--name-only") == ""  # no hook staged it
    copied = (w.container / BEADS).read_text()
    command = commit_command() if guarded else commit_command().replace(f"{EXPORT_OFF} ", "")
    assert guarded or command != commit_command()
    (w.container / ".beads" / "export-state.json").unlink(missing_ok=True)  # past the minute
    done = bash(f"git add {BEADS}\n{command}", w.container, env)
    assert done.returncode == 0, done.stderr
    held = git(w.container, w.home, "show", f"HEAD:{BEADS}")
    removed = set(w.main_text.splitlines()) - set(held.splitlines())
    if guarded:
        assert held == copied.strip() and not removed
    else:
        assert removed  # bd's whole export, over lines main holds


# -- the file lists and the checks, against a stand-in gh --------------------------------------

GH = r"""#!/bin/sh
case "$*" in
  *"/pulls/"*"/files"*)
    # a page of the list the way the API cuts it: 30 to a page unless per_page says more,
    # and `--paginate` changes nothing (a cloud session's can stop after the first page)
    pp=$(printf '%s' "$*" | sed -n 's/.*per_page=\([0-9]*\).*/\1/p'); pp=${pp:-30}
    pg=$(printf '%s' "$*" | sed -n 's/.*[?&]page=\([0-9]*\).*/\1/p'); pg=${pg:-1}
    sed -n "$(( (pg - 1) * pp + 1 )),$(( pg * pp ))p" "$STUB/files" ;;
  *"/pulls/"*) cat "$STUB/head" ;;
  *"/check-runs"*) case "$*" in *select*) cat "$STUB/failing" ;; *) cat "$STUB/runs" ;; esac ;;
  *) echo "unexpected gh call: $*" >&2; exit 2 ;;
esac
"""


def gh_env(tmp: Path, files="", head="a1b2c3", runs="", failing="", **extra) -> dict[str, str]:
    stub = tmp / "stub"
    stub.mkdir(exist_ok=True)
    (stub / "files").write_text(files)
    (stub / "head").write_text(head + "\n")
    (stub / "runs").write_text(runs)
    (stub / "failing").write_text(failing)
    bin_ = tmp / "bin"
    bin_.mkdir(exist_ok=True)
    (bin_ / "gh").write_text(GH)
    (bin_ / "gh").chmod(0o755)
    return {"PATH": f"{bin_}{os.pathsep}{os.environ['PATH']}", "STUB": str(stub), "HOME": str(tmp),
            "SLUG": "o/r", "N": "7", "REL": "HANDOFF-mill", **extra}


NOTES = "HANDOFF-mill/27h.md\nknowledge/agent-runs/sluice-x.jsonl\n"


def test_the_handoff_block_accepts_only_notes_and_run_records(tmp_path):
    code = block("Merge a handoff-only pull request")
    ok = bash(code, tmp_path, gh_env(tmp_path, files=NOTES))
    assert ok.returncode == 0 and "only notes and run records" in ok.stdout, ok.stderr
    for bad in ("watermill/engine.py", "HANDOFF-mill/sub/x.md", "knowledge/findings.jsonl",
                "docs/HANDOFF-mill/x.md", "HANDOFF-mill/x.txt.py/y/z"):
        done = bash(code, tmp_path, gh_env(tmp_path, files=NOTES + bad + "\n"))
        assert done.returncode == 1 and bad in done.stderr, (bad, done.stderr)
    # planted: the loop's refusal removed lets a stray code file through
    loose = cut(code, 'if [ -n "$bad" ]', "fi")
    assert bash(loose, tmp_path, gh_env(tmp_path, files=NOTES + "watermill/engine.py\n")).returncode == 0


def test_the_handoff_block_reads_one_path_per_line_never_split_or_globbed(tmp_path):
    code = block("Merge a handoff-only pull request")
    spaced = NOTES + "HANDOFF-mill/a b.md\n"
    ok = bash(code, tmp_path, gh_env(tmp_path, files=spaced))
    assert ok.returncode == 0, ok.stderr
    done = bash(code, tmp_path, gh_env(tmp_path, files=NOTES + "watermill/x y.py\n"))
    assert done.returncode == 1 and "watermill/x y.py" in done.stderr
    # planted: the word-splitting loop it replaced refuses a note whose name has a space
    split = code.replace("""printf '%s\\n' "$FILES" | while IFS= read -r f; do""", "for f in $FILES; do")
    assert split != code
    assert bash(split, tmp_path, gh_env(tmp_path, files=spaced)).returncode == 1


def unpaged(code: str) -> str:
    """The block with its paging taken out: the one call that read a single page."""
    lines = code.splitlines(True)
    first = next(i for i, ln in enumerate(lines) if ln.strip() == "FILES=")
    last = next(i for i in range(first, len(lines)) if lines[i].strip() == "done")
    one = ("FILES=$(gh api \"repos/$SLUG/pulls/$N/files?per_page=100\" --paginate "
           "--jq '.[].filename')\n")
    return "".join(lines[:first] + [one] + lines[last + 1:])


def many_notes(n: int) -> str:
    return "".join(f"HANDOFF-mill/n{i}.md\n" for i in range(n))


def test_the_handoff_block_reads_every_page_so_a_stray_file_on_page_two_is_seen(tmp_path):
    code = block("Merge a handoff-only pull request")
    stray = many_notes(100) + "watermill/engine.py\n"          # the 101st file: page two
    done = bash(code, tmp_path, gh_env(tmp_path, files=stray))
    assert done.returncode == 1 and "watermill/engine.py" in done.stderr, done.stderr
    # planted: the paging removed reads page one only and says the pull request is only notes
    page_one_only = bash(unpaged(code), tmp_path, gh_env(tmp_path, files=stray))
    assert page_one_only.returncode == 0 and "only notes and run records" in page_one_only.stdout
    # a stray past the default page of 30 is seen too (the form before per_page=100 never got there)
    assert bash(code, tmp_path, gh_env(tmp_path, files=many_notes(40) + "x.py\n")).returncode == 1
    # exactly a hundred notes: the empty page after it ends the loop, and adds no blank path
    full = bash(code, tmp_path, gh_env(tmp_path, files=many_notes(100)))
    assert full.returncode == 0 and "only notes" in full.stdout, full.stderr
    # planted: a blank path from the empty page would be refused as a stray, so the guard stays
    keeps_blank_path = code.replace('if [ -n "$PART" ]; then', "if true; then")
    assert keeps_blank_path != code
    assert bash(keeps_blank_path, tmp_path, gh_env(tmp_path, files=many_notes(100))).returncode == 1
    # planted: stopping after one page whatever its length is the unpaged block again
    stop_after_one_page = code.replace('if [ "$COUNT" -lt 100 ]; then break; fi', "break")
    assert stop_after_one_page != code
    assert bash(stop_after_one_page, tmp_path, gh_env(tmp_path, files=stray)).returncode == 0


def test_an_empty_file_list_is_not_a_handoff_pull_request(tmp_path):
    code = block("Merge a handoff-only pull request")
    done = bash(code, tmp_path, gh_env(tmp_path, files=""))
    assert done.returncode == 1 and "lists no files" in done.stderr
    # planted: without the guard the loop still refuses, but on an empty path with no reason given
    loose = bash(cut(code, 'if [ -z "$FILES" ]', "fi"), tmp_path, gh_env(tmp_path, files=""))
    assert "lists no files" not in loose.stderr


DRY = "    new      .claude/a.md\n    changed  docs/b.md\n    removed  c.md\n    exempt   x -- why\n"


def sync_env(tmp: Path, files: str, dry: str = DRY) -> dict[str, str]:
    (tmp / "dry.txt").write_text(dry)
    return gh_env(tmp, files=files, DRY=str(tmp / "dry.txt"))


def test_the_sync_block_merges_only_the_dry_runs_exact_files(tmp_path):
    code = block("A project sync")
    exact = ".claude/a.md\ndocs/b.md\nc.md\n"
    ok = bash(code, tmp_path, sync_env(tmp_path, exact))
    assert ok.returncode == 0 and "exactly the dry run's" in ok.stdout, ok.stderr
    for files in (exact + "extra.py\n", ".claude/a.md\ndocs/b.md\n", exact + "x\n"):
        done = bash(code, tmp_path, sync_env(tmp_path, files))
        assert done.returncode == 1 and "not the dry run's" in done.stderr
    # an up-to-date project has nothing to merge: no wanted files stops it
    assert bash(code, tmp_path, sync_env(tmp_path, "", "project: up-to-date\n")).returncode == 1
    loose = cut(code, "if ! diff", "fi")
    assert bash(loose, tmp_path, sync_env(tmp_path, exact + "extra.py\n")).returncode == 0


def paging_loop(code: str) -> str:
    """The lines from `FILES=` to the loop's `done`."""
    lines = code.splitlines(True)
    first = next(i for i, ln in enumerate(lines) if ln.strip() == "FILES=")
    last = next(i for i in range(first, len(lines)) if lines[i].strip() == "done")
    return "".join(lines[first:last + 1])


def test_the_two_paging_loops_are_the_same_bytes_so_a_fix_to_one_reaches_the_other():
    # each block is copied and run on its own, so the loop is written twice, never shared
    sync, handoff = block("A project sync"), block("Merge a handoff-only pull request")
    assert "per_page=100" in paging_loop(sync)
    assert paging_loop(sync) == paging_loop(handoff)


def test_the_sync_block_reads_every_page_so_a_first_sync_of_77_files_is_not_refused(tmp_path):
    code = block("A project sync")
    names = [f"d/f{i}.md" for i in range(77)]
    dry = "".join(f"    new      {n}\n" for n in names)
    files = "".join(n + "\n" for n in names)
    ok = bash(code, tmp_path, sync_env(tmp_path, files, dry))
    assert ok.returncode == 0 and "exactly the dry run's" in ok.stdout, ok.stderr
    # one more than the dry run's, on page two of 100 files
    wide = [f"d/g{i}.md" for i in range(150)]
    dry150 = "".join(f"    new      {n}\n" for n in wide)
    assert bash(code, tmp_path, sync_env(tmp_path, "".join(n + "\n" for n in wide), dry150)).returncode == 0
    extra = "".join(n + "\n" for n in wide) + "stray.py\n"
    assert bash(code, tmp_path, sync_env(tmp_path, extra, dry150)).returncode == 1
    # planted: the paging removed refuses a good sync of more than a page, with no word of why
    page_one_only = bash(unpaged(code), tmp_path, sync_env(tmp_path, "".join(n + "\n" for n in wide), dry150))
    assert page_one_only.returncode == 1 and "not the dry run's" in page_one_only.stderr
    # planted: and lets a stray file past page one through when the dry run was cut the same way
    cutdry = "".join(f"    new      {n}\n" for n in wide[:100])
    assert bash(unpaged(code), tmp_path, sync_env(tmp_path, extra, cutdry)).returncode == 0


RUNS_OK = "verify\tcompleted\tsuccess\nsync\tcompleted\tsuccess\n"


def test_the_green_block_prints_the_head_only_when_verify_and_every_run_succeeded(tmp_path):
    code = block("Green checks at a pinned head")
    ok = bash(code, tmp_path, gh_env(tmp_path, runs=RUNS_OK))
    assert ok.returncode == 0 and ok.stdout.strip() == "a1b2c3", ok.stderr
    for runs in (RUNS_OK + "lint\tin_progress\t\n", RUNS_OK + "x\tcompleted\tfailure\n",
                 "sync\tcompleted\tsuccess\n", "verify\tqueued\t\n", ""):
        assert bash(code, tmp_path, gh_env(tmp_path, runs=runs)).returncode != 0, runs
    no_bad = without(code, '$2!="completed"')
    assert bash(no_bad, tmp_path, gh_env(tmp_path, runs=RUNS_OK + "x\tcompleted\tfailure\n")).returncode == 0
    no_seen = code.replace("(bad || !seen)", "(bad)")
    assert no_seen != code
    assert bash(no_seen, tmp_path, gh_env(tmp_path, runs="sync\tcompleted\tsuccess\n")).returncode == 0


def test_who_closes_a_bead_is_tailrace_for_crew_work_and_the_master_for_its_own_pull_request():
    flat = " ".join(section("File or note a bead").split())
    assert "The master never closes a bead" not in flat
    assert "closed by tailrace" in flat and "closes it as one bead line" in flat
    assert "close reason that names the pull request" in flat and "pull request 234" in flat


def test_a_session_docs_pull_request_that_lists_the_bead_file_is_fixed_by_merging_main_in():
    flat = " ".join(section("Merge a handoff-only pull request").split())
    assert ".beads/issues.jsonl" in flat and "changes nothing there against main" in flat
    assert "merge main into the session branch" in flat and "no force-push" in flat
    assert "only the handoff and the run records" in flat


def test_a_refused_tailrace_launch_has_one_path_and_states_the_cause_as_not_established():
    flat = " ".join(section("A tailrace launch that is refused").split())
    for fact in ('"Destructive or Unwanted Actions"', '"Undermining Oversight"',
                 "not established", '"I\'ll leave it as is"', "2026-12-11",
                 "does not reword the launch and does not retry it",
                 "does not propose new wording", "pinned head", "`success`",
                 "shown the exact command", "the two blocks of \"Closing the bead\"",
                 "says plainly that tailrace did not run"):
        assert fact in flat, fact


def test_a_refused_tailrace_launch_gives_the_master_no_standing_leave_to_merge():
    flat = " ".join(section("A tailrace launch that is refused").split())
    # the master's practice, labelled so, and the ruleset answer grants nothing here
    assert flat.startswith("The master's own practice, not an owner's ruling")
    assert "answer the ruleset question only, and grant nothing on this page" in flat
    # a code merge waits on the owner's leave for that one pull request, or the PR stays open
    for fact in ("only with the owner's leave for that one pull request",
                 "Without that leave the pull request stays open",
                 "There is no standing leave from the owner", "ADR-0011",
                 '"A permission refusal in a session"', "one case at a time",
                 '"Merge a handoff-only pull request"'):
        assert fact in flat, fact
    # the owner's words before pull request 239 are the master's reading, never a ruling
    words = '"Why can\'t you?? Please figure it out"'
    assert words in flat and "the master's reading, not an owner's ruling" in flat
    first = " ".join(section("What a master is, and is not").split())
    assert "exception" not in first.split("Merge a handoff-only")[0]
    assert "only with the owner's leave for that one pull request" in first
    context = " ".join((ROOT / "CONTEXT.md").read_text().split())
    assert "makes the merge call itself" not in context
    assert "only with the owner's leave for that one pull request" in context
    assert "without it the pull request stays open" in context
    assert not re.search(r"water-mill-[a-z0-9]{3}\b", flat.replace("water-mill-781", ""))
    assert "still open" not in " ".join(section("Merge a handoff-only pull request").split())


def test_the_red_check_block_lists_the_runs_that_are_not_a_success(tmp_path):
    code = block("A red check")
    done = bash(code, tmp_path, gh_env(tmp_path, failing="991\tverify\tcompleted\tfailure\n"))
    assert done.returncode == 0 and "991\tverify\tcompleted\tfailure" in done.stdout
    assert "select(.conclusion != \"success\")" in code


# -- the supersede check -----------------------------------------------------------------------

def shipped_id() -> str:
    for ln in (ROOT / "starter" / "inherited-findings.txt").read_text().splitlines():
        if ln.strip() and not ln.startswith("#"):
            return ln.split()[0]
    raise AssertionError("the list is empty")


def test_the_supersede_check_stops_on_a_shipped_finding_only(tmp_path):
    code = block("Superseding a finding the starter ships")
    env = {**os.environ, "WM": str(ROOT)}
    listed = bash(code, tmp_path, {**env, "ID": shipped_id()})
    assert listed.returncode == 1 and "take it off" in listed.stderr
    assert bash(code, tmp_path, {**env, "ID": "f-20990101-00000000"}).returncode == 0
    assert bash(code, tmp_path, {**env, "ID": "f-2026"}).returncode == 0  # a prefix is not a match
    loose = cut(code, "if grep", "fi")
    assert bash(loose, tmp_path, {**env, "ID": shipped_id()}).returncode == 0


# -- the findings refresh ----------------------------------------------------------------------

def finding(i: str, text: str, by: str = "millstone", cause: str = "pending") -> str:
    return json.dumps({"kind_of_line": "finding", "id": i, "kind": "lesson", "text": text,
                       "recorded_by": by, "root_cause": cause, "observed_at": "2026-12-10",
                       "refs": {"tasks": ["b-1"]}})


class Findings:
    """A bare forge, a main that moves, and the findings worktree on its own branch."""

    def __init__(self, tmp: Path):
        self.tmp, self.home = tmp, tmp / "home"
        self.home.mkdir(parents=True)
        self.forge = tmp / "forge.git"
        git(tmp, self.home, "init", "-q", "--bare", "-b", "main", str(self.forge))
        seed = tmp / "seed"
        git(tmp, self.home, "clone", "-q", str(self.forge), str(seed))
        (seed / "knowledge").mkdir()
        (seed / "knowledge" / "findings.jsonl").write_text(finding("f-1", "old one") + "\n")
        shutil.copy(ROOT / ".gitattributes", seed / ".gitattributes")
        git(seed, self.home, "add", "-A")
        git(seed, self.home, "commit", "-q", "-m", "base")
        git(seed, self.home, "push", "-q", "origin", "HEAD:refs/heads/main")
        self.fw = tmp / "fw"
        git(tmp, self.home, "clone", "-q", str(self.forge), str(self.fw))
        git(self.fw, self.home, "switch", "-q", "-c", "claude/x-findings")
        self.seed = seed

    def main_appends(self, line: str) -> None:
        f = self.seed / "knowledge" / "findings.jsonl"
        f.write_text(f.read_text() + line + "\n")
        git(self.seed, self.home, "commit", "-q", "-am", "another session")
        git(self.seed, self.home, "push", "-q", "origin", "HEAD:refs/heads/main")

    def branch_writes(self, text: str, stray: bool = False) -> None:
        (self.fw / "knowledge" / "findings.jsonl").write_text(text)
        if stray:
            (self.fw / "stray.py").write_text("x = 1\n")
            git(self.fw, self.home, "add", "stray.py")
        git(self.fw, self.home, "commit", "-q", "-am", "findings")

    def env(self) -> dict[str, str]:
        # CI's runner has a python3 without PyYAML first on PATH; so does every run here
        return bd_env(self.home, FW=str(self.fw), WM=str(ROOT), GIT_AUTHOR_NAME="T",
                      GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="T",
                      GIT_COMMITTER_EMAIL="t@example.invalid",
                      PATH=f"{bare_python3(self.tmp)}{os.pathsep}{os.environ['PATH']}")


def bare_python3(tmp: Path) -> Path:
    """A folder whose `python3` has no site-packages, so no PyYAML, as on CI's runner."""
    return bare_python3_in(os.environ["PATH"], tmp)


def test_findings_pr_runs_through_the_venv_because_a_bare_python3_has_no_yaml(tmp_path):
    w = Findings(tmp_path)
    w.branch_writes(finding("f-1", "old one") + "\n" + finding("f-2", "mine") + "\n")
    code = block("Refresh a findings branch GitHub reports as conflicting")
    assert bash(code, w.fw, w.env()).returncode == 0
    # planted: bin/watermill started by its own first line takes the bare python3 and fails
    bare = code.replace('"$WM/.venv/bin/python" "$WM/bin/watermill"', '"$WM/bin/watermill"')
    assert bare != code
    done = bash(bare, w.fw, w.env())
    assert done.returncode != 0 and "yaml" in done.stderr


def test_a_findings_branch_takes_main_in_and_still_reports_appended_lines_only(tmp_path):
    w = Findings(tmp_path)
    old = finding("f-1", "old one") + "\n"
    w.branch_writes(old + finding("f-2", "mine") + "\n")
    w.main_appends(finding("f-3", "theirs"))
    code = block("Refresh a findings branch GitHub reports as conflicting")
    done = bash(code, w.fw, w.env())
    assert done.returncode == 0, done.stdout + done.stderr
    text = (tmp_path / "findings-pr.txt").read_text()
    assert "1 finding(s) appended" in text and "### f-2" in text and "f-3" not in text
    assert git(w.fw, w.home, "log", "-1", "--format=%p").count(" ") == 1  # a merge, no rebase


def test_an_edited_old_line_is_refused_with_main_still_and_as_a_repeated_id_once_it_moved(tmp_path):
    code = block("Refresh a findings branch GitHub reports as conflicting")
    still = Findings(tmp_path / "a")
    still.branch_writes(finding("f-1", "old one, edited") + "\n")
    done = bash(code, still.fw, still.env())
    assert done.returncode != 0 and "refused" in done.stdout and "changes line 1" in done.stdout
    moved = Findings(tmp_path / "b")
    moved.branch_writes(finding("f-1", "old one, edited") + "\n")
    moved.main_appends(finding("f-3", "theirs"))
    done = bash(code, moved.fw, moved.env())
    assert done.returncode != 0 and "twice" in done.stdout and "f-1" in done.stdout
    assert "### " not in (tmp_path / "b" / "findings-pr.txt").read_text()   # no description


def test_a_branch_that_touches_code_is_refused_and_findings_pr_is_the_guard(tmp_path):
    code = block("Refresh a findings branch GitHub reports as conflicting")
    stray = Findings(tmp_path / "c")
    stray.branch_writes(finding("f-1", "old one") + "\n" + finding("f-2", "mine") + "\n", stray=True)
    done = bash(code, stray.fw, stray.env())
    assert done.returncode != 0 and "stray.py" in done.stdout
    loose = without(code, "findings-pr")
    assert bash(loose, stray.fw, stray.env()).returncode == 0


# -- the session docs pull request is tailrace's, run once more; and the factory is always attached --

OWNER_TAILRACE = '"Oke should be tailrace."'
OWNER_ATTACH = '"ok please always attach the factory"'
CREW_TAILRACE = ROOT / "canon" / "common" / ".claude" / "agents" / "tailrace.md"


def test_the_rules_file_holds_both_2026_12_11_sentences_with_their_dates():
    said = " ".join(section_of(RULES.read_text(), "## What the owner said").split())
    assert "2026-12-11, asked which of two ways to carry that rule out" in said
    assert OWNER_TAILRACE in said
    assert "2026-12-11, about a crew session on a project other than the factory" in said
    assert OWNER_ATTACH in said


def test_the_launch_prompt_for_the_docs_pull_request_carries_the_whole_brief_and_the_limits():
    rules = RULES.read_text()
    block = rules.split("### The launch prompt for tailrace at a session's end", 1)[1]
    block = " ".join(block.split("```text", 1)[1].split("```", 1)[0].split())
    for fact in (OWNER_TAILRACE, '"Have tailrace merge the handoff-only PR itself"', "2026-12-11",
                 "no bead to close", "a hundred files to a page, no --paginate", "verify",
                 "merge only that verified head (squash)", "Never a findings pull request",
                 "never a code pull request", "stop and report the exact call and the refusal text"):
        assert fact in block, fact
    # the existing code-PR prompt is unchanged
    assert "tailrace runs as the fourth step and lands the code pull request" in rules


def test_the_brief_always_attaches_the_factory_and_none_is_only_a_refused_attach():
    rules = " ".join(RULES.read_text().split())
    assert "attach it with push access before the first agent" in rules
    assert 'the add_repo tool with access "push"' in rules and OWNER_ATTACH in rules
    assert "never a choice the master makes" in rules
    assert "with none, the crew skips" not in rules
    runbook = " ".join(section("Starting a crew session").split())
    assert OWNER_ATTACH in runbook and "`add_repo` tool with access `push`" in runbook
    brief = " ".join(section_of(RULES.read_text(), "## The brief").split())
    # the owner's words further down the rules file carry the same date, so look only in the brief
    for page in (brief, runbook):
        assert "has not been tried" not in page
        for fact in ("sometimes been refused by the permission system and sometimes not, for the "
                     "same request (as the master recorded it: refused in a Claudiverse session on "
                     "2026-12-23, made in a Zimmy session the same day)",
                     "the session says so", "its lessons come in its report",
                     "records them on the factory itself and opens the findings pull request"):
            assert fact in page, fact
    row = next(line for line in (ROOT / "docs" / "STATUS.md").read_text().splitlines()
               if line.startswith("| A master session's runbook |"))
    assert "permission prompt in an unattended session is untried" not in row
    assert "sometimes been refused by the permission system and sometimes not" in row
    for fact in ("findings graph lives only in the factory", "no project carries a copy of it",
                 "can neither ask the graph nor feed it"):
        assert fact in brief, fact


def test_the_2026_12_23_words_are_the_owners_and_the_masters_graph_practice_is_not():
    said = " ".join(section_of(RULES.read_text(), "## What the owner said").split())
    assert ("on a proposal to copy each project's findings into that project so that recall "
            "works without the factory attached") in said
    assert said.count("2026-12-23") == 3
    assert ('"I disagree with 4 since it\'s a direct contradiction to water mill being the source '
            'of truth, instead ensure the master session doc is updated to reflect that water '
            'mill should always be attached."') in said
    assert ('asked by the master "Should I file a bead so graph usage is recorded where it survives '
            'a cloud session?", the owner answered: "Yes, also the knowledge graph is for you and '
            'for subagents so think of ways to make the graph more feasible."') in said
    for quoted in ('The master asked: "May crew agents propose a supersede on the findings branch, '
                   'taking effect only when you merge?" The owner: "Yes I agree to idea 3".',
                   'The owner: "Build the usage one through the mill (or queue it) along with 1, '
                   '2, and 3."', "is the master's choice, not the owner's"):
        assert quoted in said, quoted
    recorded = " ".join(section_of(RULES.read_text(), "## What the master recorded").split())
    for fact in ("the master's practice, not a wish the owner stated",
                 "Before handing a findings pull request to the owner",
                 "reports any that contradict, repeat or are out of date, beside the findings themselves",
                 "asks the graph about the files the bead names",
                 "puts the ids of the findings that bear on it in the bead",
                 "copies no finding's text into a brief",
                 "asks the graph itself before ruling on a question a session sends it"):
        assert fact in recorded, fact


def test_tailrace_cloud_mode_states_the_once_more_run_and_its_limits_and_nothing_else_is_said_in_canon():
    text = CREW_TAILRACE.read_text()
    cloud = " ".join(text.split("## Cloud mode", 1)[1].split("\n## ", 1)[0].split())
    for fact in ("Run once more, at a session's end, for the session docs pull request",
                 "never `--paginate`", "the list is not empty", "and nothing else",
                 "no subfolder", "Green means step 1 above: the list holds the contract's verify check", "Merge only that verified head",
                 "Never a findings pull request, and never a code pull request in this launch",
                 "nothing to close", "stop and report the exact call and the refusal text"):
        assert fact in cloud, fact
    assert not re.search(r"water-mill-[a-z0-9]{3}\b", text)
    assert "Oke should" not in text


def test_the_rendered_copies_equal_canon_plus_their_managed_header():
    pairs = ((CREW_TAILRACE, ROOT / ".claude" / "agents" / "tailrace.md"),
             (CANON_SKILL, ROOT / ".claude" / "skills" / "mill" / "SKILL.md"),
             (CANON_SKILL, ROOT / ".agents" / "skills" / "mill" / "SKILL.md"))
    for canon, rendered in pairs:
        header = f"<!-- managed by water-mill ({canon.relative_to(ROOT)}); edit it there, then run `watermill sync` -->"
        got = [ln for ln in rendered.read_text().split("\n") if ln != header]
        assert got == canon.read_text().split("\n"), rendered


def test_every_blank_in_the_tailrace_launch_prompts_is_defined():
    rules = RULES.read_text()
    tail = rules.split("### The launch prompt for tailrace", 1)[1].split("\n## ", 1)[0]
    used = set(re.findall(r"<[A-Z_]+>", "".join(b.split("```", 1)[0] for b in tail.split("```text")[1:])))
    defined = set(re.findall(r"`(<[A-Z_]+>)`", rules))
    assert used and used <= defined, used - defined
