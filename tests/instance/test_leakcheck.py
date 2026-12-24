"""The starter's leak check (water-mill-r3j.4): "safe to send" as a gate.

Seams, one line each:
- `leakcheck.check` on a starter BUILT from this checkout (`starter.build`): the public face
  of rules 1 to 4. Each rule has a test that plants one offending line in a copy of the
  built starter and requires the check to name that file and that line, and nothing else
  new: a rule that cannot fail is not a rule.
- `leakcheck.line_hits` / `name_hits`: the whole-token allowance and the word-start match.
- `leakcheck.built_help_texts`: the help text as the BUILT starter's own code prints it.

Where it lives: here, in tests/instance/, because it needs `starter/` and a git checkout
(the builder), which a built starter does not have. The scanner it drives
(`watermill/leakcheck.py`) ships; this file does not, so a starter's own `make verify`
never holds the owner's private words in a test of the leak check.

The seven `test_*real*` tests at the top assert on the real tree and are the gate. The
planted tests compare leaks before and after planting, so they hold whatever the real
tree holds. Offending strings (addresses, home paths) are assembled at run time:
tests/test_personal_details.py counts this repository's tracked files.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from watermill import leakcheck, starter
from watermill.leakcheck import Leak

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> Path:
    dest = tmp_path_factory.mktemp("leak") / "out"
    starter.build(REPO_ROOT, dest)
    return dest


@pytest.fixture(scope="module")
def shipped() -> set[str]:
    return set(starter.select(REPO_ROOT)) | set(starter.generated(REPO_ROOT))


@pytest.fixture(scope="module")
def helps(built) -> dict[str, str]:
    return leakcheck.built_help_texts(built)


@pytest.fixture(scope="module")
def baseline() -> dict[str, int]:
    return leakcheck.read_baseline(REPO_ROOT)


@pytest.fixture(scope="module")
def clean(built, shipped, helps, baseline) -> list[Leak]:
    return leakcheck.check(REPO_ROOT, built, shipped, helps, baseline)


def keys(leaks) -> set[tuple[int, str, int]]:
    return {(f.rule, f.path, f.line) for f in leaks}


class Plant:
    """A copy of the built starter with lines planted in it."""

    def __init__(self, built, shipped, helps, baseline, tmp_path, clean):
        self.root = tmp_path / "copy"
        shutil.copytree(built, self.root)
        self.shipped, self.helps, self.baseline = set(shipped), helps, dict(baseline)
        self.before = clean

    def line(self, path: str, text: str) -> int:
        """Append `text` as a new last line of `path`; return its line number."""
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        old = target.read_text(encoding="utf-8") if target.exists() else ""
        if old and not old.endswith("\n"):
            old += "\n"
        target.write_text(old + text + "\n", encoding="utf-8")
        return len(old.splitlines()) + 1

    def _check(self, source: Path = REPO_ROOT) -> list[Leak]:
        return leakcheck.check(source, self.root, self.shipped, self.helps, self.baseline)

    def new(self, source: Path = REPO_ROOT) -> set[tuple[int, str, int]]:
        return keys(self._check(source)) - keys(self.before)

    def said(self, path: str, line: int) -> set[str]:
        """What the check says about that line."""
        return {f.why for f in self._check() if (f.path, f.line) == (path, line)}


@pytest.fixture
def plant(built, shipped, helps, baseline, tmp_path, clean) -> Plant:
    return Plant(built, shipped, helps, baseline, tmp_path, clean)


# -- the gate: the real built starter ---------------------------------------------------------

def _real(clean, rule, part="") -> str:
    found = [str(f) for f in clean if f.rule == rule and f.why.startswith(part)]
    return f"{len(found)} leak(s):\n" + "\n".join(found)


def _part(clean, part):
    return [f for f in clean if f.rule == 2 and f.why.startswith(part)]


def test_the_real_starter_holds_no_personal_detail(clean):
    assert not [f for f in clean if f.rule == 1], _real(clean, 1)


def test_2a_the_real_starter_holds_no_file_outside_the_manifest_and_no_owner_data(clean):
    assert not _part(clean, "2a"), _real(clean, 2, "2a")


def test_2b_the_real_starter_holds_no_bead_id_of_another_project(clean):
    assert not _part(clean, "2b"), _real(clean, 2, "2b")


def test_2c_the_real_starter_holds_no_more_ids_than_the_baseline_in_what_a_newcomer_reads(clean):
    assert not [f for f in _part(clean, "2c") if "baseline" in f.why], _real(clean, 2, "2c")


def test_2c_the_real_crew_and_scripts_hold_no_bead_or_finding_id(clean):
    assert not [f for f in _part(clean, "2c") if "allowed: none" in f.why], _real(clean, 2, "2c")


def test_the_real_starter_names_no_private_project_where_a_newcomer_reads(clean):
    assert not [f for f in clean if f.rule == 3], _real(clean, 3)


def test_the_real_starter_names_private_projects_no_more_than_the_baseline_elsewhere(clean):
    assert not [f for f in clean if f.rule == 4], _real(clean, 4)


def test_the_files_the_check_reads_exist_in_this_factory():
    assert (REPO_ROOT / leakcheck.PRIVATE_WORDS).is_file()
    assert (REPO_ROOT / leakcheck.ALLOWED_TOKENS).is_file()
    assert (REPO_ROOT / leakcheck.BEAD_PREFIXES).is_file()
    assert leakcheck.allowed_tokens(REPO_ROOT) == {"ZIMMY_URL", "ZIMMY_API_KEY"}
    assert leakcheck.owner_names(REPO_ROOT), "no copyright line in LICENSE"
    assert "hpt" in (REPO_ROOT / leakcheck.BEAD_PREFIXES).read_text()
    assert leakcheck.forbidden(REPO_ROOT), "no names to look for"


def test_ai_md_says_what_the_check_cannot_see_in_the_words_of_the_scanner():
    ai = " ".join((REPO_ROOT / "docs/AI.md").read_text(encoding="utf-8").split())
    assert leakcheck.CANNOT_SEE in ai
    assert "private project's internals without naming it" in " ".join(
        leakcheck.__doc__.split())


def test_the_scanner_ships_and_its_test_does_not(built):
    assert (built / "watermill/leakcheck.py").is_file()
    assert not (built / "tests/instance").exists()
    assert not (built / "starter").exists()


def test_the_help_walk_reads_every_subcommand_of_the_built_starter(helps):
    assert "watermill sync --help" in helps and "watermill starter --help" in helps
    assert len(helps) > 25


# -- rule 1: personal details ------------------------------------------------------------------

EMAIL = "pat" + "@" + "school" + ".edu"
HOME = "/Users" + "/pat/" + "code"
WORKSHOP = "~/" + "Docu" + "ments/" + "code"
IP = ".".join(("192", "168", "1", "20"))


@pytest.mark.parametrize("text, what", [
    (f"mail {EMAIL}", "personal detail (email)"),
    (f"cd {HOME}", "personal detail (path)"),
    (f"cd {WORKSHOP}", "personal detail (the workshop folder)"),
    (f"host {IP}", "personal detail (private-range IP)"),
])
def test_rule1_names_a_planted_personal_detail_by_file_and_line(plant, text, what):
    n = plant.line("docs/ONBOARDING.md", text)
    assert plant.new() == {(1, "docs/ONBOARDING.md", n)}
    assert what in {f.why for f in leakcheck.check(
        REPO_ROOT, plant.root, plant.shipped, plant.helps, plant.baseline)
        if (f.path, f.line) == ("docs/ONBOARDING.md", n)}


@pytest.mark.parametrize("drive, users", [("C", "Users"), ("c", "users"), ("C", "USERS"),
                                          ("d", "uSeRs")])
def test_rule1_a_windows_home_path_in_any_letter_case(plant, drive, users):
    # A file holding nothing else, so the whole-file pre-filter has to let it through too.
    path = "tests/test_windows_home.py"
    plant.shipped.add(path)
    n = plant.line(path, "# " + drive + ":" + "\\" + users + "\\" + "pat" + "\\" + "code")
    assert plant.new() == {(1, path, n)}


def test_rule1_catches_a_detail_in_a_file_that_is_not_documentation(plant):
    n = plant.line("scripts/session-start.sh", f"# {EMAIL}")
    assert plant.new() == {(1, "scripts/session-start.sh", n)}


def test_rule1_does_not_fire_on_a_bare_claude_projects_path(plant):
    plant.line("docs/OBSERVABILITY.md", "logs live under ~/.claude/projects/ and $HOME/.claude")
    assert plant.new() == set()


def test_rule1_allows_the_generic_forms(plant):
    plant.line("docs/ONBOARDING.md",
               "noreply@anthropic.com ci@example.invalid 1234+pat@users.noreply.github.com "
               "/home/user/x 172.32.0.1 8.8.8.8")
    assert plant.new() == set()


def test_rule1_owner_name_is_allowed_on_the_licence_copyright_line_only(plant):
    name = leakcheck.owner_names(REPO_ROOT)[0]
    assert plant.new() == set()  # the copyright line of LICENSE, as built
    n = plant.line("LICENSE", f"Written by {name}")
    m = plant.line("docs/ONBOARDING.md", f"by {name.upper()}, who")
    assert plant.new() == {(1, "LICENSE", n), (1, "docs/ONBOARDING.md", m)}


def test_rule1_owner_name_includes_the_surname_alone(plant):
    surname = leakcheck.owner_names(REPO_ROOT)[-1]
    n = plant.line("README.md", f"thanks, Mr {surname}.")
    assert plant.new() == {(1, "README.md", n)}


def test_rule1_without_a_copyright_line_the_check_says_so(tmp_path):
    (tmp_path / "LICENSE").write_text("MIT\n")
    (tmp_path / "out").mkdir()
    found = leakcheck.check(tmp_path, tmp_path / "out", set(), {}, {})
    assert [(f.rule, f.path) for f in found] == [(1, "LICENSE")]


# -- rule 2: the owner's data (2a hard, 2b hard, 2c ratchet) ----------------------------------

def test_2a_names_a_file_the_manifest_did_not_select(plant):
    plant.line("docs/notes-nobody-listed.md", "x")
    assert plant.new() == {(2, "docs/notes-nobody-listed.md", 0)}


def test_2a_owner_data_is_refused_even_if_the_manifest_were_to_list_it(plant):
    for path in ("docs/calibration/some-project.md", ".beads/issues.jsonl",
                 "HANDOFF-mill/x.md", "knowledge/trial/ledger.jsonl", "runs/a.log"):
        plant.line(path, "x")
        plant.shipped.add(path)
    assert plant.new() == {(2, p, 0) for p in (
        "docs/calibration/some-project.md", ".beads/issues.jsonl", "HANDOFF-mill/x.md",
        "knowledge/trial/ledger.jsonl", "runs/a.log")}


@pytest.mark.parametrize("path", [
    "canon/workshop/brain/notes.md", "docs/HANDOFF-mill/x.md", "tests/fixtures/runs/a.log",
    "docs/more/docs/calibration/some-project.md",
    # the two exempt files are exempt at their own paths only, and a graph file anywhere
    # must be empty
    "docs/more/docs/calibration/TEMPLATE.md", "tests/fixtures/knowledge/README.md",
    "tests/fixtures/knowledge/findings.jsonl",
])
def test_2a_owner_data_is_refused_below_any_folder_too(plant, path):
    plant.line(path, "x")
    plant.shipped.add(path)
    assert plant.new() == {(2, path, 0)}


def test_2a_tells_the_empty_template_from_a_calibration_record(built, clean):
    assert (built / "docs/calibration/TEMPLATE.md").is_file()
    assert [f for f in clean if f.path == "docs/calibration/TEMPLATE.md"] == []


def test_2a_the_owners_workshop_file_is_refused_but_the_placeholder_is_not(plant, clean):
    assert not [f for f in clean if f.path == "canon/workshop/CLAUDE.md"]
    plant.shipped.add("canon/workshop/CLAUDE.md")
    own = (REPO_ROOT / "canon/workshop/CLAUDE.md").read_bytes()
    (plant.root / "canon/workshop/CLAUDE.md").write_bytes(own)
    assert {k for k in plant.new() if k[0] == 2} == {(2, "canon/workshop/CLAUDE.md", 0)}


def test_2a_the_starter_folder_and_the_private_word_list_never_ship(plant):
    words = (REPO_ROOT / leakcheck.PRIVATE_WORDS).read_text(encoding="utf-8")
    plant.shipped |= {"starter/private-words.txt", "docs/more-words.txt", "docs/readme-ish.md"}
    plant.line("starter/private-words.txt", "x")
    plant.line("docs/more-words.txt", words.strip())
    # the list among other lines, one word per line, still is the list
    plant.line("docs/readme-ish.md", "intro\n" + words.upper() + "outro")
    assert {k for k in plant.new() if k[0] == 2} == {
        (2, "starter/private-words.txt", 0), (2, "docs/more-words.txt", 0),
        (2, "docs/readme-ish.md", 0)}


def test_2a_one_private_word_on_a_line_of_its_own_is_not_the_list(plant):
    word = (REPO_ROOT / leakcheck.PRIVATE_WORDS).read_text(encoding="utf-8").split()[0]
    plant.shipped.add("docs/one.txt")
    plant.line("docs/one.txt", word)
    assert (2, "docs/one.txt", 0) not in plant.new()


def test_2a_a_graph_line_that_is_not_a_finding_line_is_refused(plant):
    n = plant.line("knowledge/findings.jsonl", "{}")
    assert plant.new() == {(2, "knowledge/findings.jsonl", n)}


GRAPH_PATH = "knowledge/findings.jsonl"


def _graph_rows(plant) -> list[dict]:
    return [json.loads(x) for x in (plant.root / GRAPH_PATH).read_text().splitlines()]


def _plant_row(plant, row: dict) -> int:
    return plant.line(GRAPH_PATH, json.dumps(row, sort_keys=True))


def test_2a_the_real_graph_holds_exactly_the_listed_findings(clean, built):
    assert [f for f in clean if f.path == GRAPH_PATH] == []
    listed = {i for _, i, _, _ in leakcheck.inherited_list(REPO_ROOT)}
    assert {r["id"] for r in _graph_rows(Plant(built, set(), {}, {}, built.parent / "p", []))
            } == listed


def test_2a_a_finding_line_that_is_not_on_the_list_is_refused(plant):
    row = {**_graph_rows(plant)[0], "id": "f-20261231-ffffff"}
    n = _plant_row(plant, row)
    assert plant.new() == {(2, GRAPH_PATH, n)}
    assert plant.said(GRAPH_PATH, n) == {
        "2a: this line's id 'f-20261231-ffffff' is not on starter/inherited-findings.txt, "
        "the list of findings a starter may ship, so remove the line or add the id to that "
        "list and build the starter again"}


def test_2a_a_line_without_the_label_is_refused(plant):
    rows = _graph_rows(plant)
    text = (plant.root / GRAPH_PATH).read_text().splitlines()
    rows[0]["tags"] = [t for t in rows[0]["tags"] if t != "inherited"]
    text[0] = json.dumps(rows[0], sort_keys=True)
    (plant.root / GRAPH_PATH).write_text("\n".join(text) + "\n")
    assert plant.new() == {(2, GRAPH_PATH, 1)}
    assert plant.said(GRAPH_PATH, 1) == {
        "2a: this line is not tagged 'inherited', the tag every finding a starter ships "
        "must carry, so build the starter again, which adds the tag"}


@pytest.mark.parametrize("kind", ["annotation", "supersede", "confirm", "promote", "review"])
def test_2a_a_line_that_is_not_a_finding_line_is_refused(plant, kind):
    n = _plant_row(plant, {"kind_of_line": kind, "id": _graph_rows(plant)[0]["id"]})
    assert (2, GRAPH_PATH, n) in plant.new()
    assert (f"2a: this line's kind_of_line is '{kind}' instead of 'finding', and a starter "
            "may ship only finding lines, so remove the line") in plant.said(GRAPH_PATH, n)


def test_2a_a_line_from_another_cell_is_refused(plant):
    rows = _graph_rows(plant)
    rows[0]["cell"] = "some-cell"
    (plant.root / GRAPH_PATH).write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    assert plant.new() == {(2, GRAPH_PATH, 1)}


def test_2a_a_listed_id_missing_from_the_graph_is_refused(plant):
    rows = _graph_rows(plant)[1:]
    (plant.root / GRAPH_PATH).write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    assert plant.new() == {(2, GRAPH_PATH, 0)}


def test_2a_the_same_finding_twice_is_refused(plant):
    n = _plant_row(plant, _graph_rows(plant)[0])
    assert plant.new() == {(2, GRAPH_PATH, n)}


def test_2a_a_shipped_line_is_scanned_as_shipped_for_names_ids_and_details(plant):
    registered = leakcheck._registered_labels(REPO_ROOT)[0]
    rows = _graph_rows(plant)
    rows[0]["detail"] = f"This came from {registered}."
    rows[1]["text"] = "See " + "water-mill-" + "abc for it."
    rows[2]["refs"] = {"tasks": ["a" + "@" + "corp" + ".org"]}
    (plant.root / GRAPH_PATH).write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
    # the name is also counted by rule 4 (the file is not one a newcomer reads as a file)
    assert plant.new() == {(3, GRAPH_PATH, 1), (4, GRAPH_PATH, 1), (2, GRAPH_PATH, 2),
                           (1, GRAPH_PATH, 3)}


def test_2a_a_second_graph_file_must_still_be_empty(plant):
    n = plant.line("knowledge/other.jsonl", "{}")
    plant.shipped.add("knowledge/other.jsonl")
    assert (2, "knowledge/other.jsonl", 0) in plant.new() and n


def test_2a_a_registered_project_in_the_built_registry_is_refused(plant):
    (plant.root / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: acme\n    path: ../acme\n")
    assert plant.new() == {(2, "projects.yaml", 0)}


def test_2a_a_handoff_file_named_in_a_newcomer_file_is_refused(plant):
    n = plant.line("docs/ONBOARDING.md", "see HANDOFF-mill/some-slug.md")
    assert plant.new() == {(2, "docs/ONBOARDING.md", n)}


def _idless_doc(baseline) -> str:
    """A newcomer-read file with no id in the baseline, so a planted id is its first."""
    held = {p for p, k in baseline if k == "ids"}
    return next(p for p in ("docs/SAFETY.md", "docs/CONTRACT.md", "README.md") if p not in held)


@pytest.mark.parametrize("text", [
    "closed in hpt-abc",
    "closed in hpt-abc.12",
    "see HPT-ABC",
    # a suffix as wide as this factory's shape rule allows, and a dotted child of one
    "closed in hpt-a1b2",
    "closed in hpt-abcd.1",
    "closed in hpt-a1b2c3.2",
])
def test_2b_a_bead_id_of_another_project_is_named_by_file_and_line(plant, text):
    n = plant.line("docs/ONBOARDING.md", text)
    assert plant.new() == {(2, "docs/ONBOARDING.md", n)}


def test_2b_leaves_other_projects_ids_alone_where_a_newcomer_does_not_read(plant):
    plant.line("tests/conftest.py", "# hpt-abc")
    assert plant.new() == set()


@pytest.mark.parametrize("text", [
    "see f-20990101-abcdef12 for why",
    "closed in water-mill-abc",
    "closed in water-mill-abc.12",
])
def test_2c_a_new_id_in_a_doc_is_named_by_file_and_line(plant, text):
    path = _idless_doc(plant.baseline)
    n = plant.line(path, text)
    assert plant.new() == {(2, path, n)}


def test_2c_an_id_already_counted_in_the_baseline_is_not_new(plant):
    path = _idless_doc(plant.baseline)
    plant.line(path, "closed in water-mill-abc")
    plant.baseline[(path, "ids")] = 1
    assert plant.new() == set()


def test_2c_a_fallen_count_says_to_lower_the_baseline(plant):
    key = next(k for k in plant.baseline if k[1] == "ids")
    plant.baseline[key] += 1
    after = leakcheck.check(REPO_ROOT, plant.root, plant.shipped, plant.helps, plant.baseline)
    fell = [f for f in after if f.path == key[0] and "lower it" in f.why and f.rule == 2]
    assert len(fell) == 1


@pytest.mark.parametrize("path", [
    ".claude/agents/millstone.md", "canon/common/.claude/agents/bolter.md",
    "scripts/cloud-setup.sh", "canon/project/scripts/x.sh",
])
@pytest.mark.parametrize("text", ["learned in water-mill-abc", "# f-20990101-abcdef12"])
def test_2c_no_id_at_all_in_the_crew_and_scripts(plant, path, text):
    plant.shipped.add(path)
    plant.baseline[(path, "ids")] = 99  # no baseline entry can allow an id here
    n = plant.line(path, text)
    assert (2, path, n) in plant.new()


def test_2c_leaves_ids_alone_in_files_a_newcomer_does_not_read(plant):
    plant.line("tests/conftest.py", "# water-mill-abc and f-20990101-abcdef12")
    assert plant.new() == set()


def test_2c_a_word_that_only_starts_like_an_id_is_not_one(plant):
    plant.line("docs/ONBOARDING.md", "the water-mill-managed block, water-mill-cell, f-string")
    assert plant.new() == set()


def test_2b_a_registered_project_prefix_is_covered_without_editing_the_check(tmp_path):
    src, out = tmp_path / "src", tmp_path / "out"
    src.mkdir()
    out.mkdir()
    (src / "LICENSE").write_text("Copyright (c) 2026 Pat Example\n")
    (src / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: acme-widgets\n    path: ../acme-widgets\n")
    (out / "README.md").write_text("fine\nsee acme-widgets-x1z.3\n")
    found = leakcheck.check(src, out, {"README.md"}, {}, {})
    assert {(f.rule, f.path, f.line) for f in found} == {(2, "README.md", 2), (3, "README.md", 2)}


# -- rule 3: project names where a newcomer reads -----------------------------------------------

def test_rule3_the_word_scheme_passes_and_the_project_name_fails(plant):
    plant.line("docs/ONBOARDING.md", "a naming scheme, and URL schemes")
    assert plant.new() == set()
    n = plant.line("docs/ONBOARDING.md", "run it on " + "cheme" + "-solver")
    assert plant.new() == {(3, "docs/ONBOARDING.md", n)}


@pytest.mark.parametrize("path", [
    "README.md", "CLAUDE.md", "AGENTS.md", "docs/SAFETY.md", "docs/CODEX.md",
    ".claude/agents/sluice.md",
    ".claude/skills/tdd/SKILL.md", ".agents/skills/tdd/SKILL.md", "canon/common/.claude/agents/bolter.md",
    "scripts/cloud-setup.sh", "knowledge/README.md",
])
def test_rule3_names_the_planted_line_in_every_kind_of_newcomer_file(plant, path):
    n = plant.line(path, "Hillel Programming is the example")
    assert plant.new() == {(3, path, n)}


def test_rule3_the_two_allowed_tokens_are_whole_tokens_only(plant):
    plant.line("docs/ONBOARDING.md", "export ZIMMY_URL=x ZIMMY_API_KEY=y")
    assert plant.new() == set()
    a = plant.line("docs/ONBOARDING.md", "export ZIMMY_URL_OLD=x")
    b = plant.line("docs/ONBOARDING.md", "export MY_ZIMMY_URL=x")
    c = plant.line("docs/ONBOARDING.md", "ZIMMY_URL and the Zimmy app")
    assert plant.new() == {(3, "docs/ONBOARDING.md", a), (3, "docs/ONBOARDING.md", b),
                           (3, "docs/ONBOARDING.md", c)}


def test_rule3_reads_the_registry_so_a_project_added_later_is_covered(tmp_path):
    src, out = tmp_path / "src", tmp_path / "out"
    src.mkdir()
    out.mkdir()
    (src / "LICENSE").write_text("Copyright (c) 2026 Pat Example\n")
    (src / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: acme-widgets\n    path: ../Acme-Widgets\n")
    (out / "README.md").write_text("fine\nwe run Acme Widgets nightly\nan acmeless line\n")
    assert [(f.rule, f.line) for f in leakcheck.check(src, out, {"README.md"}, {}, {})] == [(3, 2)]


@pytest.mark.parametrize("text", ["two acme-widgetses", "the Acme Widgetsmith", "acme_widgets2"])
def test_rule3_a_registered_name_is_a_word_start_with_an_open_end(tmp_path, text):
    src, out = tmp_path / "src", tmp_path / "out"
    src.mkdir()
    out.mkdir()
    (src / "LICENSE").write_text("Copyright (c) 2026 Pat Example\n")
    (src / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: acme-widgets\n    path: ../acme-widgets\n")
    (out / "README.md").write_text(f"fine\n{text}\nwidgets of acme\n")
    assert [(f.rule, f.line) for f in leakcheck.check(src, out, {"README.md"}, {}, {})] == [(3, 2)]


def test_rule3_names_a_planted_name_in_the_help_text_of_the_built_starter(built, tmp_path):
    copy = tmp_path / "copy"
    shutil.copytree(built, copy)
    cli = copy / "watermill/cli.py"
    marker = 'help="build the clean starter copy of this factory"'
    text = cli.read_text(encoding="utf-8")
    assert marker in text
    cli.write_text(text.replace(marker, 'help="run it on ' + "cheme" + '-solver"'),
                   encoding="utf-8")
    helps = leakcheck.built_help_texts(copy)
    found = leakcheck.check(REPO_ROOT, copy, set(starter.select(REPO_ROOT)) | set(starter.generated(REPO_ROOT)),
                            helps, leakcheck.read_baseline(REPO_ROOT))
    planted = [f for f in found if f.path.startswith("watermill --help")]
    # the top-level list of commands, as the built code prints it
    assert {f.path for f in planted} == {"watermill --help"}
    assert {f.rule for f in planted} == {3}


# -- rule 4: elsewhere, the count may only fall ---------------------------------------------------

def test_rule4_a_new_line_in_a_test_names_the_file_and_line(plant):
    n = plant.line("tests/conftest.py", "# for Hillel")
    assert plant.new() == {(4, "tests/conftest.py", n)}


def test_rule4_counts_the_workshop_folder_in_code_and_tests(plant):
    n = plant.line("tests/conftest.py", f"# default {WORKSHOP}")
    assert plant.new() == {(4, "tests/conftest.py", n)}


def test_rule4_a_new_file_with_a_name_names_the_file_and_line(plant):
    plant.shipped.add("tests/test_new.py")
    n = plant.line("tests/test_new.py", "x = 'zim-dashboard'")
    assert plant.new() == {(4, "tests/test_new.py", n)}


def test_rule4_a_line_already_in_the_baseline_is_not_new(plant):
    plant.line("tests/conftest.py", "# for Hillel")
    key = ("tests/conftest.py", "names")
    plant.baseline[key] = plant.baseline.get(key, 0) + 1
    assert plant.new() == set()


def test_rule4_a_count_that_fell_says_to_lower_the_baseline(plant):
    key = next(k for k in plant.baseline if k[1] == "names")
    plant.baseline[key] += 1
    after = leakcheck.check(REPO_ROOT, plant.root, plant.shipped, plant.helps, plant.baseline)
    fell = [f for f in after if f.rule == 4 and f.path == key[0]]
    assert len(fell) == 1 and "lower it" in fell[0].why


def test_rule4_the_allowed_tokens_are_not_counted(plant):
    plant.line("tests/conftest.py", "os.environ['ZIMMY_URL']")
    assert plant.new() == set()


def test_rule4_names_in_a_newcomer_file_are_rule_3_not_a_count(plant):
    n = plant.line("docs/SAFETY.md", "Hillel")
    assert plant.new() == {(3, "docs/SAFETY.md", n)}


# -- the whole-token allowance and the word start, without a tree -------------------------------------

PATTERNS = [leakcheck.word_pattern("zimmy", "word"), leakcheck.word_pattern("cheme", "word")]
TOKENS = frozenset({"ZIMMY_URL"})


def test_line_hits_never_edit_the_line_before_matching():
    assert leakcheck.line_hits("ZIMMY_URL=x", PATTERNS, TOKENS) == []
    assert leakcheck.line_hits("ZIMMY_URLX", PATTERNS, TOKENS) == ["word"]
    assert leakcheck.line_hits("ZIMMY_UR", PATTERNS, TOKENS) == ["word"]
    assert leakcheck.line_hits("zimmy_url", PATTERNS, TOKENS) == ["word"]  # case matters
    assert leakcheck.line_hits("(ZIMMY_URL) zimmy", PATTERNS, TOKENS) == ["word"]


def test_a_word_start_matches_cheme_solver_but_not_scheme():
    assert leakcheck.name_hits("a scheme", PATTERNS) == []
    assert leakcheck.name_hits("x\ncheme-solver", PATTERNS) == [(2, "cheme-solver", "word")]


def _lists(tmp_path, tokens: str, words: str = "acme\n") -> Path:
    (tmp_path / "starter").mkdir(exist_ok=True)
    (tmp_path / leakcheck.PRIVATE_WORDS).write_text(words)
    (tmp_path / "projects.yaml").write_text(
        "version: 1\nprojects:\n  - name: big-widgets\n    path: ../big-widgets\n")
    (tmp_path / leakcheck.ALLOWED_TOKENS).write_text(tokens)
    return tmp_path


@pytest.mark.parametrize("token, why", [
    ("acme", "on its own"), ("Acme", "on its own"), ("ACMES", "on its own"),
    ("acme_", "on its own"), ("big_widgets", "on its own"), ("BIG_WIDGETS2", "on its own"),
    ("MY-ACME", "not one token"), ("UNRELATED_URL", "names nothing private"),
])
def test_an_allowed_token_that_would_switch_rule3_off_is_refused(tmp_path, token, why):
    root = _lists(tmp_path, f"ACME_URL  reason\n{token}  reason\n")
    with pytest.raises(ValueError, match=f"allowed-tokens.txt:2: '{token}' .*{why}"):
        leakcheck.allowed_tokens(root)


def test_an_allowed_token_joins_a_name_to_more_with_an_underscore(tmp_path):
    root = _lists(tmp_path, "ACME_URL  r\nBIG_WIDGETS_KEY  r\nMY_ACME  r\n")
    assert leakcheck.allowed_tokens(root) == {"ACME_URL", "BIG_WIDGETS_KEY", "MY_ACME"}


def test_a_check_with_an_allowed_token_equal_to_a_private_word_refuses_to_run(tmp_path):
    (tmp_path / "src").mkdir()
    src = _lists(tmp_path / "src", "acme  r\n")
    (src / "LICENSE").write_text("Copyright (c) 2026 Pat Example\n")
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "README.md").write_text("acme\n")
    with pytest.raises(ValueError, match="on its own"):
        leakcheck.check(src, tmp_path / "out", {"README.md"}, {}, {})


@pytest.mark.parametrize("rel, text, message", [
    (leakcheck.PRIVATE_WORDS, "acme extra\n", "one entry per line"),
    (leakcheck.PRIVATE_WORDS, "acme\nAcme\n", "listed twice"),
    (leakcheck.BEAD_PREFIXES, "hpt the old tracker\n", "one entry per line"),
    (leakcheck.ALLOWED_TOKENS, "ACME_URL\n", "no reason"),
])
def test_the_three_list_files_refuse_a_malformed_line(tmp_path, rel, text, message):
    (tmp_path / "starter").mkdir()
    (tmp_path / rel).write_text("# a comment line is skipped\n\n" + text)
    with pytest.raises(ValueError, match=f"{rel}:[34]: .*{message}"):
        leakcheck.list_file(tmp_path, rel, reason=rel == leakcheck.ALLOWED_TOKENS)


def test_a_comment_in_the_word_list_is_not_a_word(tmp_path):
    (tmp_path / "starter").mkdir()
    (tmp_path / leakcheck.PRIVATE_WORDS).write_text("# words\nacme\n")
    assert leakcheck.private_words(tmp_path) == ["acme"]


def test_an_allowed_token_with_no_reason_is_refused(tmp_path):
    (tmp_path / "starter").mkdir()
    (tmp_path / leakcheck.ALLOWED_TOKENS).write_text("A_TOKEN\n")
    with pytest.raises(ValueError, match="no reason"):
        leakcheck.allowed_tokens(tmp_path)


def test_a_malformed_baseline_is_refused(tmp_path):
    (tmp_path / "starter").mkdir()
    (tmp_path / leakcheck.BASELINE).write_text("two a.py\n")
    with pytest.raises(ValueError, match="expected"):
        leakcheck.read_baseline(tmp_path)
    (tmp_path / leakcheck.BASELINE).write_text("1 a.py\n2 a.py\n")
    with pytest.raises(ValueError, match="once per path"):
        leakcheck.read_baseline(tmp_path)
