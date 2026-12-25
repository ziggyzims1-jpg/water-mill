"""The registry, and the precedence rule between a vendored contract and a real one."""

from __future__ import annotations

import pytest

from watermill.cli import main
from watermill.contract import Contract
from watermill.errors import ContractError, RegistryError
from watermill.registry import Registry

CONTRACT = """\
version: 1
name: {name}
commands:
  gate: {gate}
git:
  base_branch: main
"""


def _factory(tmp_path, registry_body: str):
    (tmp_path / "projects.yaml").write_text("version: 1\n" + registry_body)
    return tmp_path


def test_loads_a_project(tmp_path):
    target = tmp_path / "app"
    target.mkdir()
    (target / "watermill.yaml").write_text(CONTRACT.format(name="app", gate="make test"))
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: app\n")

    registry = Registry.load(root)

    assert [p.name for p in registry.projects] == ["app"]
    assert registry.get("app").load_contract().commands.gate == "make test"


def test_a_projects_own_contract_wins_over_a_vendored_one(tmp_path):
    """A repository that has adopted a contract is the authority on its own gate.

    The vendored copy exists so a project can be driven before anyone changes a
    line in it. Once the project carries its own, a stale vendored copy
    silently overriding it is exactly the drift this precedence prevents.
    """
    target = tmp_path / "app"
    target.mkdir()
    (target / "watermill.yaml").write_text(CONTRACT.format(name="app", gate="make real"))
    (tmp_path / "vendored.yaml").write_text(CONTRACT.format(name="app", gate="make stale"))
    root = _factory(
        tmp_path,
        "projects:\n  - name: app\n    path: app\n    contract: vendored.yaml\n",
    )

    assert Registry.load(root).get("app").load_contract().commands.gate == "make real"


def test_a_vendored_contract_is_used_when_the_project_has_none(tmp_path):
    (tmp_path / "app").mkdir()
    (tmp_path / "vendored.yaml").write_text(CONTRACT.format(name="app", gate="make v"))
    root = _factory(
        tmp_path,
        "projects:\n  - name: app\n    path: app\n    contract: vendored.yaml\n",
    )

    assert Registry.load(root).get("app").load_contract().commands.gate == "make v"


def test_a_name_mismatch_is_refused(tmp_path):
    """The name attributes a run, a log directory and a ledger entry."""
    target = tmp_path / "app"
    target.mkdir()
    (target / "watermill.yaml").write_text(CONTRACT.format(name="other", gate="make t"))
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: app\n")

    with pytest.raises(RegistryError, match="contract at .* says"):
        Registry.load(root).get("app").load_contract()


def test_a_missing_contract_is_refused_with_both_places_it_looked(tmp_path):
    """A file under `projects/` that no `contract:` key names is not a contract.

    The one planted here is valid and carries the entry's name, so a fallback to
    it would load it instead of refusing.
    """
    (tmp_path / "app").mkdir()
    (tmp_path / "projects").mkdir()
    (tmp_path / "projects" / "app.yaml").write_text(
        CONTRACT.format(name="app", gate="make unnamed")
    )
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: app\n")

    with pytest.raises(RegistryError, match="no contract") as refusal:
        Registry.load(root).get("app").load_contract()

    assert str(tmp_path / "app" / "watermill.yaml") in str(refusal.value)
    assert "`contract:` key" in str(refusal.value)


def test_a_duplicate_project_is_refused(tmp_path):
    root = _factory(
        tmp_path,
        "projects:\n  - name: app\n    path: a\n  - name: app\n    path: b\n",
    )
    with pytest.raises(RegistryError, match="duplicate"):
        Registry.load(root)


def test_an_unknown_registry_key_is_refused(tmp_path):
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: a\n    pathh: b\n")
    with pytest.raises(RegistryError, match="unknown key"):
        Registry.load(root)


def test_an_unknown_project_names_the_ones_that_exist(tmp_path):
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: a\n")
    with pytest.raises(RegistryError, match="Registered: app"):
        Registry.load(root).get("nope")


def test_a_disabled_project_is_listed_but_not_active(tmp_path):
    root = _factory(
        tmp_path,
        "projects:\n  - name: app\n    path: a\n    enabled: false\n",
    )
    registry = Registry.load(root)
    assert len(registry.projects) == 1
    assert registry.active == ()


def test_a_missing_registry_says_how_to_make_one(tmp_path):
    with pytest.raises(RegistryError, match="watermill add"):
        Registry.load(tmp_path)


def test_a_broken_contract_refuses_at_load_rather_than_partly_applying(tmp_path):
    """A half-read contract is how a fence ends up empty."""
    target = tmp_path / "app"
    target.mkdir()
    (target / "watermill.yaml").write_text("version: 1\nname: app\ncommands: {}\n")
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: app\n")

    with pytest.raises(ContractError):
        Registry.load(root).get("app").load_contract()


def test_validate_reads_a_projects_own_file_and_nothing_under_projects(tmp_path, capsys):
    """Two projects, neither with a `contract:` key; both carry their own file.

    A file under `projects/` that would break validate if it were read sits there
    to show it is not: the output names a path inside each project.
    """
    for name in ("alpha", "beta"):
        target = tmp_path / name
        target.mkdir()
        (target / "watermill.yaml").write_text(CONTRACT.format(name=name, gate="make verify"))
    (tmp_path / "projects").mkdir()
    (tmp_path / "projects" / "alpha.yaml").write_text("not: [a contract\n")
    _factory(
        tmp_path,
        "projects:\n  - name: alpha\n    path: alpha\n  - name: beta\n    path: beta\n",
    )

    main(["--root", str(tmp_path), "validate"])

    out = capsys.readouterr().out
    assert f"alpha: ok ({tmp_path / 'alpha' / 'watermill.yaml'})" in out
    assert f"beta: ok ({tmp_path / 'beta' / 'watermill.yaml'})" in out
    assert "REFUSED" not in out


# Each is a YAML value that is not a whole number, with how the refusal shows it. int()
# raises on the first five and silently reads the last two as 1.
NOT_WHOLE = [("one", "'one'"), ("[1]", "[1]"), ("", "None"), (".inf", "inf"), (".nan", "nan"),
             ("true", "True"), ("1.9", "1.9")]


@pytest.mark.parametrize("value,shown", NOT_WHOLE)
def test_a_registry_version_that_is_not_a_whole_number_is_refused(tmp_path, capsys, value, shown):
    registry = tmp_path / "projects.yaml"
    registry.write_text(f"version: {value}\nprojects: []\n")
    before = registry.read_bytes()

    code = main(["--root", str(tmp_path), "validate"])

    assert code == 2
    assert capsys.readouterr().err == (
        f"watermill: {registry}: version must be a whole number, got {shown}\n"
    )
    assert registry.read_bytes() == before
    assert list(tmp_path.iterdir()) == [registry]


@pytest.mark.parametrize("value,shown", NOT_WHOLE)
def test_a_contract_version_that_is_not_a_whole_number_is_refused(tmp_path, capsys, value, shown):
    target = tmp_path / "app"
    target.mkdir()
    contract = target / "watermill.yaml"
    contract.write_text(
        CONTRACT.format(name="app", gate="make t").replace("version: 1", f"version: {value}")
    )
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: app\n")

    code = main(["--root", str(root), "doctor", "app"])

    assert code == 2
    assert capsys.readouterr().out.startswith(
        f"\napp\n  contract: REFUSED -- {contract}: version must be a whole number, got {shown}\n"
    )
    assert sorted(p.name for p in tmp_path.iterdir()) == ["app", "projects.yaml"]


@pytest.mark.parametrize("value", ["1", "1.0", '"1"'])
def test_a_version_that_holds_the_whole_number_1_loads_however_it_is_written(tmp_path, value):
    target = tmp_path / "app"
    target.mkdir()
    (target / "watermill.yaml").write_text(
        CONTRACT.format(name="app", gate="make t").replace("version: 1", f"version: {value}")
    )
    (tmp_path / "projects.yaml").write_text(
        f"version: {value}\nprojects:\n  - name: app\n    path: app\n"
    )

    assert Registry.load(tmp_path).get("app").load_contract().name == "app"


def test_an_unsupported_contract_version_names_the_file(tmp_path):
    contract = tmp_path / "watermill.yaml"
    contract.write_text(
        CONTRACT.format(name="app", gate="make t").replace("version: 1", "version: 2")
    )

    with pytest.raises(ContractError) as refusal:
        Contract.load(contract)

    assert str(refusal.value).startswith(f"{contract}: version 2 is not supported")


# Each makes yaml.safe_load, or the read before it, raise something that is not a
# YAMLError. A date that does not exist is the one people type. The reason after the
# prefix is Python's own wording, which changes between versions, so only its
# presence is asserted.
UNREADABLE = [
    b"2024-13-01",
    b"2024-02-30",
    b"!!int abc",
    b"!!float ''",
    b"!!bool maybe",
    b"!!timestamp soon",
    b"\xff",
]


@pytest.mark.parametrize("value", UNREADABLE)
def test_a_registry_yaml_cannot_read_is_refused(tmp_path, capsys, value):
    registry = tmp_path / "projects.yaml"
    registry.write_bytes(b"version: " + value + b"\nprojects: []\n")
    before = registry.read_bytes()

    code = main(["--root", str(tmp_path), "validate"])

    assert code == 2
    err = capsys.readouterr().err
    prefix = f"watermill: {registry}: cannot be read as YAML: "
    assert err.startswith(prefix)
    assert err.removeprefix(prefix).strip()
    assert err.count("\n") == 1
    assert registry.read_bytes() == before
    assert list(tmp_path.iterdir()) == [registry]


@pytest.mark.parametrize("value", UNREADABLE)
def test_a_contract_yaml_cannot_read_is_refused(tmp_path, capsys, value):
    target = tmp_path / "app"
    target.mkdir()
    contract = target / "watermill.yaml"
    contract.write_bytes(
        CONTRACT.format(name="app", gate="make t").encode().replace(
            b"version: 1", b"version: " + value
        )
    )
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: app\n")

    code = main(["--root", str(root), "doctor", "app"])

    assert code == 2
    out = capsys.readouterr().out
    refused = out.splitlines()[2]
    prefix = f"  contract: REFUSED -- {contract}: cannot be read as YAML: "
    assert refused.startswith(prefix)
    assert refused.removeprefix(prefix).strip()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["app", "projects.yaml"]


def test_a_date_that_does_exist_still_loads(tmp_path):
    target = tmp_path / "app"
    target.mkdir()
    (target / "watermill.yaml").write_text(
        CONTRACT.format(name="app", gate="make t") + "description: 2024-02-29\n"
    )
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: app\n")

    assert Registry.load(root).get("app").load_contract().description == "2024-02-29"


# A key YAML reads as a number (or nothing) sits beside text keys, or alone. Both
# the sort and the join used to raise TypeError on it.
# The six-key cases, here and below, hold the sort: a set of one or two keys often
# comes out in order by chance, six do so about once in 720 hash seeds.
@pytest.mark.parametrize("body,where,shown", [
    ("1: a\nb: c\nprojects: []\n", "", "1, b"),
    ("2: a\nprojects: []\n", "", "2"),
    ("zz: a\naa: c\nprojects: []\n", "", "aa, zz"),
    ("projects:\n  - name: app\n    path: app\n    1: a\n    b: c\n", "projects[0] ", "1, b"),
    ("projects:\n  - name: app\n    path: app\n    ~: a\n", "projects[0] ", "None"),
    (
        "delta: 1\nbravo: 1\nfoxtrot: 1\nalpha: 1\necho: 1\ncharlie: 1\nprojects: []\n",
        "",
        "alpha, bravo, charlie, delta, echo, foxtrot",
    ),
    (
        "projects:\n  - name: app\n    path: app\n    delta: 1\n    bravo: 1\n"
        "    foxtrot: 1\n    alpha: 1\n    echo: 1\n    charlie: 1\n",
        "projects[0] ",
        "alpha, bravo, charlie, delta, echo, foxtrot",
    ),
])
def test_unknown_registry_keys_that_are_not_text_are_refused(tmp_path, capsys, body, where, shown):
    registry = tmp_path / "projects.yaml"
    registry.write_text(body)
    before = registry.read_bytes()

    code = main(["--root", str(tmp_path), "validate"])

    assert code == 2
    assert capsys.readouterr().err == f"watermill: {registry}: {where}unknown key(s) {shown}\n"
    assert registry.read_bytes() == before
    assert list(tmp_path.iterdir()) == [registry]


@pytest.mark.parametrize("added,where,shown", [
    ("1: a\nb: c\n", "contract", "1, b"),
    ("2: a\n", "contract", "2"),
    ("zz: a\naa: c\n", "contract", "aa, zz"),
    ("review:\n  3: a\n", "review", "3"),
    (
        "delta: 1\nbravo: 1\nfoxtrot: 1\nalpha: 1\necho: 1\ncharlie: 1\n",
        "contract",
        "alpha, bravo, charlie, delta, echo, foxtrot",
    ),
])
def test_unknown_contract_keys_that_are_not_text_are_refused(tmp_path, capsys, added, where, shown):
    target = tmp_path / "app"
    target.mkdir()
    contract = target / "watermill.yaml"
    contract.write_text(CONTRACT.format(name="app", gate="make t") + added)
    before = contract.read_bytes()
    root = _factory(tmp_path, "projects:\n  - name: app\n    path: app\n")

    code = main(["--root", str(root), "doctor", "app"])

    assert code == 2
    assert capsys.readouterr().out.splitlines()[2].startswith(
        f"  contract: REFUSED -- {where}: unknown key(s) {shown}. Allowed: "
    )
    assert contract.read_bytes() == before
    assert sorted(p.name for p in tmp_path.iterdir()) == ["app", "projects.yaml"]


# `add` writes the registry as text, so it has to load it first. The last entry
# already names the project being added: the file cannot say whether it does.
UNLOADABLE = [
    b"version: 1\nadded: 2024-13-01\nprojects: {}\n",
    b"version: 2\nprojects: []\n",
    b"version: 1\nprojects: [\n",
    b"version: 1\nzz: a\nprojects: []\n",
    b"version: 1\nprojects: []\n# \xff\n",
    b"version: 2\nprojects:\n  - name: p\n    path: p\n",
]


@pytest.mark.parametrize("flags", [["--no-sync"], []], ids=["no-sync", "sync"])
@pytest.mark.parametrize("body", UNLOADABLE)
def test_add_refuses_a_registry_it_cannot_load(tmp_path, capsys, body, flags):
    registry = tmp_path / "projects.yaml"
    registry.write_bytes(body)

    code = main(["--root", str(tmp_path), "add", "p", str(tmp_path / "p"), *flags])

    assert code == 2
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith(f"watermill: {registry}: ")
    assert registry.read_bytes() == body
    assert list(tmp_path.iterdir()) == [registry]


@pytest.mark.parametrize("body", [None, b"", b" \n\n\t\n"],
                         ids=["absent", "empty", "whitespace"])
def test_add_takes_the_first_entry_of_a_registry_with_nothing_in_it(tmp_path, body):
    if body is not None:
        (tmp_path / "projects.yaml").write_bytes(body)

    code = main(["--root", str(tmp_path), "add", "p", str(tmp_path / "p"), "--no-sync"])

    assert code == 0
    assert [p.name for p in Registry.load(tmp_path).projects] == ["p"]


# `add` appends its entry as text, so it loads the result and writes only when that holds
# the old projects plus exactly the one asked for. Each of these loads before the run.
NOT_APPENDABLE = {
    "comments-only": b"# nothing yet\n",
    "no-projects-key": b"version: 1\n",
    "empty-map": b"version: 1\nprojects: {}\n",
    "spaced-empty-list": b"version: 1\nprojects: [ ]\n",
    "flow-list": b"version: 1\nprojects: [{name: a, path: a}]\n",
    "document-start": b"---\n",
    "byte-order-mark": b"\xef\xbb\xbf",
    "document-end": b"version: 1\nprojects:\n  - name: a\n    path: a\n...\n",
    "version-last": b"projects:\n  - name: a\n    path: a\nversion: 1\n",
    "indented-by-four": b"version: 1\nprojects:\n    - name: a\n      path: a\n",
    "not-indented": b"version: 1\nprojects:\n- name: a\n  path: a\n",
    # Appending there would change the reason of a project already registered.
    "empty-list-in-a-block-of-text": (
        b"version: 1\nprojects:\n  - name: a\n    path: a\n    sync_exempt:\n      x/*: |\n"
        b"        projects: []\n"
    ),
    "empty-list-no-newline": b"version: 1\nprojects: []",
    "empty-list-then-comment": b"version: 1\nprojects: []  # none yet\n",
}


@pytest.mark.parametrize("flags", [["--no-sync"], []], ids=["no-sync", "sync"])
@pytest.mark.parametrize("body", NOT_APPENDABLE.values(), ids=NOT_APPENDABLE.keys())
def test_add_refuses_when_appending_would_not_register_the_project(tmp_path, capsys, body, flags):
    registry = tmp_path / "projects.yaml"
    registry.write_bytes(body)

    code = main(["--root", str(tmp_path), "add", "p", str(tmp_path / "p"), *flags])

    assert registry.read_bytes() == body
    assert list(tmp_path.iterdir()) == [registry]
    assert code == 3
    out, err = capsys.readouterr()
    assert out == ""
    assert err == (
        f"watermill: {registry}: not written: appending this entry would not give a registry "
        "that loads with exactly it added. Add it by hand to the `projects:` list:\n"
        "  - name: p\n    path: p\n\n"
    )


# `p` is there already, spelled so that the text `name: p` plus a newline is not in the file.
ALREADY_THERE = {
    "double-quoted": b'version: 1\nprojects:\n  - name: "p"\n    path: p\n',
    "single-quoted": b"version: 1\nprojects:\n  - name: 'p'\n    path: p\n",
    "comment-after": b"version: 1\nprojects:\n  - name: p # note\n    path: p\n",
    "last-line-no-newline": b"version: 1\nprojects:\n  - path: p\n    name: p",
    "flow-list": b"version: 1\nprojects: [{name: p, path: p}]\n",
}


@pytest.mark.parametrize("body", ALREADY_THERE.values(), ids=ALREADY_THERE.keys())
def test_add_sees_a_registered_project_however_its_name_is_spelled(tmp_path, capsys, body):
    registry = tmp_path / "projects.yaml"
    registry.write_bytes(body)

    code = main(["--root", str(tmp_path), "add", "p", str(tmp_path / "p"), "--no-sync"])

    assert registry.read_bytes() == body
    assert code == 3
    assert capsys.readouterr() == ("p is already registered\n", "")


def test_add_is_not_fooled_by_the_name_in_a_comment(tmp_path):
    registry = tmp_path / "projects.yaml"
    registry.write_bytes(b"# name: p\nversion: 1\nprojects:\n  - name: a\n    path: a\n")

    code = main(["--root", str(tmp_path), "add", "p", str(tmp_path / "p"), "--no-sync"])

    assert code == 0
    assert [p.name for p in Registry.load(tmp_path).projects] == ["a", "p"]


# (name, directory, --contract or None, the entry's lines as written)
NEEDS_QUOTES = {
    "name-colon": ("a: b", "p", None, '  - name: "a: b"\n    path: p\n'),
    "name-hash": ("#x", "p", None, '  - name: "#x"\n    path: p\n'),
    "name-comment": ("p #1", "p", None, '  - name: "p #1"\n    path: p\n'),
    "name-null": ("null", "p", None, '  - name: "null"\n    path: p\n'),
    "name-true": ("true", "p", None, '  - name: "true"\n    path: p\n'),
    "name-zero": ("0", "p", None, '  - name: "0"\n    path: p\n'),
    "name-octal": ("007", "p", None, '  - name: "007"\n    path: p\n'),
    "name-no-such-date": ("2024-13-01", "p", None, '  - name: "2024-13-01"\n    path: p\n'),
    "name-line-break": ("a\nb", "p", None, '  - name: "a\\nb"\n    path: p\n'),
    "name-not-ascii": ("é: 🎯", "p", None, '  - name: "é: 🎯"\n    path: p\n'),
    "path-colon": ("p", "a: b", None, '  - name: p\n    path: "a: b"\n'),
    "path-hash": ("p", "a #b", None, '  - name: p\n    path: "a #b"\n'),
    "path-null": ("p", "null", None, '  - name: p\n    path: "null"\n'),
    "contract-hash": (
        "p", "p", "c #1.yaml", '  - name: p\n    path: p\n    contract: "c #1.yaml"\n'
    ),
    "contract-null": ("p", "p", "null", '  - name: p\n    path: p\n    contract: "null"\n'),
}


@pytest.mark.parametrize("name,directory,contract,entry", NEEDS_QUOTES.values(),
                         ids=NEEDS_QUOTES.keys())
def test_add_quotes_what_yaml_would_read_as_something_else(
        tmp_path, name, directory, contract, entry):
    registry = tmp_path / "projects.yaml"
    registry.write_bytes(b"version: 1\nprojects:\n  - name: a\n    path: a\n")
    flags = ["--contract", contract] if contract else []

    code = main(["--root", str(tmp_path), "add", name, str(tmp_path / directory),
                 "--no-sync", *flags])

    assert code == 0
    assert registry.read_bytes() == (
        "version: 1\nprojects:\n  - name: a\n    path: a\n" + entry
    ).encode()
    added = Registry.load(tmp_path).projects[-1]
    assert (added.name, added.path) == (name, tmp_path / directory)
    assert added.contract_path == (tmp_path / contract if contract else None)


# (registry before, or None for no file; name; directory; --contract or None)
CANNOT_BE_HELD = {
    "empty-name": (None, "", "p", None),
    "name-trailing-space": (None, "p ", "p", None),
    "name-leading-space": (b"version: 1\nprojects: []\n", " p", "p", None),
    "spaced-name-of-a-registered-one": (
        b"version: 1\nprojects:\n  - name: p\n    path: p\n", "p ", "q", None
    ),
    "path-trailing-space": (None, "p", "p ", None),
    "contract-trailing-space": (None, "p", "p", "c.yaml "),
    "unprintable-name": (None, "a\x7fb", "p", None),
    "and-the-registry-is-not-appendable": (b"version: 1\nprojects: {}\n", "p ", "p", None),
}


@pytest.mark.parametrize("body,name,directory,contract", CANNOT_BE_HELD.values(),
                         ids=CANNOT_BE_HELD.keys())
def test_add_refuses_what_no_entry_would_load_back(
        tmp_path, capsys, body, name, directory, contract):
    registry = tmp_path / "projects.yaml"
    if body is not None:
        registry.write_bytes(body)
    flags = ["--contract", contract] if contract else []

    code = main(["--root", str(tmp_path), "add", name, str(tmp_path / directory),
                 "--no-sync", *flags])

    assert (registry.read_bytes() if registry.exists() else None) == body
    assert list(tmp_path.iterdir()) == ([] if body is None else [registry])
    assert code == 3
    # Nothing to add by hand: that entry would not load either.
    assert capsys.readouterr() == ("", (
        f"watermill: {registry}: not written: no entry with this name, path and contract would "
        "load back as given. The usual causes are an empty name, a space at either end, or a "
        "character that cannot be printed. Change the one that has it.\n"
    ))


# What a registry that already worked gets: these bytes, the same as before `add` loaded
# its own result. CRLF comes out as LF, as it always has on Linux.
FRESH = "version: 1\nprojects:\n  - name: p\n    path: p\n"
ONE = "version: 1\nprojects:\n  - name: a\n    path: a\n"
ENTRY = "  - name: p\n    path: p\n"
KEPT = (
    "# mine\nversion: 1\nprojects:\n  # the first\n  - name: a\n    path: a  # here\n"
    "    enabled: false\n    session_start_hook: true\n    sync_exempt:\n"
    "      x/*: because\n\n# after the list\n"
)
STARTER = "# None yet.\n#\n# Register one with:  bin/watermill add <name> <path>\n\nversion: 1\n"
SAME_BYTES = {
    "absent": (None, FRESH),
    "empty": (b"", FRESH),
    "whitespace": (b" \n\n\t\n", FRESH),
    "empty-list": (b"version: 1\nprojects: []\n", FRESH),
    "commented-empty-list": (
        (STARTER + "projects: []\n").encode(), STARTER + "projects:\n" + ENTRY
    ),
    "indented-empty-list": (
        b"  version: 1\n  projects: []\n", "  version: 1\n  projects:\n" + ENTRY
    ),
    "ordinary": (ONE.encode(), ONE + ENTRY),
    "no-final-newline": (ONE.rstrip("\n").encode(), ONE + ENTRY),
    "blank-lines-at-the-end": ((ONE + "\n\n").encode(), ONE + ENTRY),
    "crlf": (ONE.replace("\n", "\r\n").encode(), ONE + ENTRY),
    "comments-and-attributes": (KEPT.encode(), KEPT.rstrip("\n") + "\n" + ENTRY),
}


@pytest.mark.parametrize("contract", [None, "vendored.yaml"], ids=["plain", "contract"])
@pytest.mark.parametrize("body,expected", SAME_BYTES.values(), ids=SAME_BYTES.keys())
def test_add_writes_a_working_registry_the_bytes_it_always_did(tmp_path, body, expected, contract):
    registry = tmp_path / "projects.yaml"
    if body is not None:
        registry.write_bytes(body)
    flags = ["--contract", contract] if contract else []

    code = main(["--root", str(tmp_path), "add", "p", str(tmp_path / "p"), "--no-sync", *flags])

    assert code == 0
    line = "    contract: vendored.yaml\n" if contract else ""
    assert registry.read_bytes() == (expected + line).encode()


# The person's comments, each holding the text of an empty list, are never the list.
IN_A_COMMENT = {
    "before-the-list": ("# was projects: []\n" + ONE, "# was projects: []\n" + ONE + ENTRY),
    "after-the-list": (ONE + "# projects: []\n", ONE + "# projects: []\n" + ENTRY),
    "after-the-list-no-newline": (ONE + "# projects: []", ONE + "# projects: []\n" + ENTRY),
    "in-the-list": (
        ONE.replace("  - name", "  # projects: []\n  - name"),
        ONE.replace("  - name", "  # projects: []\n  - name") + ENTRY,
    ),
    "beside-an-entry": (
        ONE.rstrip("\n") + "  # projects: []\n",
        ONE.rstrip("\n") + "  # projects: []\n" + ENTRY,
    ),
    "with-a-real-empty-list": (
        "# projects: []\nversion: 1\nprojects: []\n# projects: []\n",
        "# projects: []\n" + FRESH + "# projects: []\n",
    ),
}


@pytest.mark.parametrize("body,expected", IN_A_COMMENT.values(), ids=IN_A_COMMENT.keys())
def test_add_leaves_an_empty_list_in_a_comment_as_it_is(tmp_path, body, expected):
    registry = tmp_path / "projects.yaml"
    registry.write_bytes(body.encode())
    before = Registry.load(tmp_path).projects

    code = main(["--root", str(tmp_path), "add", "p", str(tmp_path / "p"), "--no-sync"])

    assert code == 0
    assert registry.read_bytes() == expected.encode()
    after = Registry.load(tmp_path).projects
    assert after[:-1] == before
    assert (after[-1].name, after[-1].path) == ("p", tmp_path / "p")


@pytest.mark.parametrize("name", ["123", "1.0", "2024-02-29", "a:b", "a#b"])
def test_add_leaves_unquoted_a_name_that_reads_back_as_itself(tmp_path, name):
    registry = tmp_path / "projects.yaml"

    code = main(["--root", str(tmp_path), "add", name, str(tmp_path / "p"), "--no-sync"])

    assert code == 0
    assert registry.read_bytes() == f"version: 1\nprojects:\n  - name: {name}\n    path: p\n".encode()


# `watermill sync` gives these two names a meaning of their own, so a project registered
# under one could never be synced by it.
SYNC_NAMES = ["workshop", "water-mill"]


@pytest.mark.parametrize("flags", [["--no-sync"], []], ids=["no-sync", "sync"])
@pytest.mark.parametrize("body", [None, b"version: 1\nprojects: []\n",
                                  b"version: 1\nprojects:\n  - name: a\n    path: a\n"],
                         ids=["absent", "empty-list", "one-project"])
@pytest.mark.parametrize("name", SYNC_NAMES)
def test_add_refuses_a_name_sync_keeps_for_itself(tmp_path, capsys, name, body, flags):
    registry = tmp_path / "projects.yaml"
    if body is not None:
        registry.write_bytes(body)

    code = main(["--root", str(tmp_path), "add", name, str(tmp_path / "p"), *flags])

    assert code == 3
    out, err = capsys.readouterr()
    assert out == ""
    assert err == (f"watermill: {registry}: not written: `{name}` is a name `watermill sync` "
                   "keeps for itself, so register the project under another name.\n")
    if body is None:
        assert list(tmp_path.iterdir()) == []
    else:
        assert registry.read_bytes() == body
        assert list(tmp_path.iterdir()) == [registry]


# Only `add` refuses: a registry that already holds such a name is still a working one.
def test_a_registry_that_already_holds_those_names_still_takes_a_project(tmp_path, capsys):
    registry = tmp_path / "projects.yaml"
    registry.write_bytes(b"version: 1\nprojects:\n  - name: workshop\n    path: a\n"
                         b"  - name: water-mill\n    path: b\n")

    code = main(["--root", str(tmp_path), "add", "p", str(tmp_path / "p"), "--no-sync"])

    assert code == 0
    assert [p.name for p in Registry.load(tmp_path).projects] == ["workshop", "water-mill", "p"]
    capsys.readouterr()
    assert main(["--root", str(tmp_path), "add", "water-mill", str(tmp_path / "b"),
                 "--no-sync"]) == 3
    assert capsys.readouterr().out == "water-mill is already registered\n"

