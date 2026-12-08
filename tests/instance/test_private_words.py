"""The private-word half of the canon name check (water-mill-r3j.2, split by r3j.1).

`starter/private-words.txt` is the owner's own list and the `starter/` folder is never
part of a built starter, so every test that needs the list lives here, in
`tests/instance/`. The scanner itself and the registry-driven cases stay in
`tests/test_canon_names.py`, which ships.
"""
from __future__ import annotations

from test_canon_names import PRIVATE_WORDS, ROOT, _tree, offenders

from watermill.registry import Registry


def test_this_factory_keeps_its_private_word_list():
    # The starter ships an empty registry and need not carry the list; the owner's
    # factory registers projects and must.
    if Registry.load(ROOT).projects:
        assert (ROOT / PRIVATE_WORDS).is_file()


def test_a_private_word_is_caught_inside_a_longer_word(tmp_path):
    root = _tree(tmp_path, "version: 1\nprojects: []\n", "zimmy\n", "a Zimmy-life thing")
    assert offenders(root) == ["canon/common/.claude/agents/a.md:2: private word 'zimmy'"]


def test_a_private_word_must_start_a_word(tmp_path):
    root = _tree(tmp_path, "version: 1\nprojects: []\n", "cheme\n",
                 "the URL scheme, and schemes")
    assert offenders(root) == []
