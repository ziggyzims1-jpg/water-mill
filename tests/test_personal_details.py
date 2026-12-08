"""Ratchet: this repository's tracked files stop gaining personal details.

History is not rewritten, so the owner's details already in tracked files stay.
What stops is the adding. Two kinds of token are counted per file: an email
address and a home-directory path. A count above BASELINE fails, a new file
with one fails, and a count below BASELINE also fails, telling the developer to
lower it, so the number only goes down.

Seams: `scan_text` and `compare` are pure and tested with made-up text; the one
repository test feeds them `git ls-files`. `.beads/` is not read: it carries the
owner field of every bead and is the subject of a different fix (docs/AI.md).
Binary files are decoded with errors="replace", so they are scanned, not skipped.
`knowledge/findings.jsonl` is tracked and scanned like any other file.

This is not the starter's leak check (watermill/leakcheck.py, which scans the built
starter and allows none of these). The two share the patterns and the allow-lists of
these two token kinds (`leakcheck.personal_hits`) and nothing else: this file keeps
its own baseline and counts this repository's tracked files.

The fake tokens in the tests below are assembled at run time so this file does
not trip itself.
"""

import json
import subprocess
from collections import Counter
from pathlib import Path

from watermill import leakcheck

ROOT = Path(__file__).resolve().parent.parent

# Today's known occurrences, per (file, kind), with why each is kept, live in
# BASELINE_FILE (a built starter ships an empty one). Prefer counts to repeating
# the details. Lower a number (or delete the entry) when the ratchet says to.
BASELINE_FILE = ROOT / "tests" / "personal_details_baseline.json"
BASELINE = {(e["file"], e["kind"]): e["count"]
            for e in json.loads(BASELINE_FILE.read_text())}


def scan_text(text: str) -> Counter:
    """Count personal-looking tokens in one file's text, by kind."""
    found: Counter = Counter()
    for line in text.splitlines():
        for kind, _ in leakcheck.personal_hits(line):
            found[kind] += 1
    return found


def scan_files(files: dict[str, str]) -> dict[tuple[str, str], int]:
    out = {}
    for name, text in files.items():
        if name.startswith(".beads/"):
            continue
        for kind, n in scan_text(text).items():
            out[(name, kind)] = n
    return out


def compare(found: dict, baseline: dict) -> list[str]:
    """Problems: anything above baseline, and anything below it (tighten)."""
    problems = []
    for key in sorted(set(found) | set(baseline)):
        name, kind = key
        now, was = found.get(key, 0), baseline.get(key, 0)
        if now > was:
            problems.append(f"{name}: {now} {kind} token(s), baseline allows {was}")
        elif now < was:
            problems.append(
                f"{name}: {now} {kind} token(s), baseline says {was}; "
                f"lower BASELINE (tests/personal_details_baseline.json) to {now}"
            )
    return problems


def tracked_files() -> list[str]:
    done = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
    )
    names = [n for n in done.stdout.decode().split("\0") if n]
    assert names, "git ls-files returned nothing; the ratchet would pass on nothing"
    return names


# Fake personal tokens, assembled so this file stays clean.
FAKE_EMAIL = "pat" + "@" + "school" + ".edu"
FAKE_PATH = "/Users" + "/pat/" + "code"


def test_a_new_email_fails():
    found = scan_files({"docs/x.md": f"contact {FAKE_EMAIL}"})
    assert compare(found, {}) == ["docs/x.md: 1 email token(s), baseline allows 0"]


def test_a_new_home_path_fails():
    found = scan_files({"a.py": f"p = '{FAKE_PATH}'"})
    assert compare(found, {}) == ["a.py: 1 path token(s), baseline allows 0"]


def test_windows_and_linux_home_paths_count():
    text = "C:" + "\\Users" + "\\pat\\x and /home" + "/pat/y"
    assert scan_text(text)["path"] == 2


def test_a_file_gaining_an_occurrence_fails():
    base = {("a.py", "email"): 1}
    found = scan_files({"a.py": f"{FAKE_EMAIL} {FAKE_EMAIL}"})
    assert compare(found, base) == ["a.py: 2 email token(s), baseline allows 1"]


def test_a_count_that_drops_says_to_lower_the_baseline():
    problems = compare(scan_files({"a.py": "clean"}), {("a.py", "path"): 1})
    assert len(problems) == 1 and "lower BASELINE" in problems[0]


def test_matching_the_baseline_is_clean():
    found = scan_files({"a.py": FAKE_PATH})
    assert compare(found, {("a.py", "path"): 1}) == []


def test_beads_files_are_not_read():
    assert scan_files({".beads/issues.jsonl": FAKE_EMAIL}) == {}


def test_the_allow_list_is_not_personal():
    ok = [
        "noreply@anthropic.com",
        "git@github.com",
        "1234+pat@users.noreply.github.com",
        "ci@example.invalid",
        "a@db.example.com",
        "a@example.org",
    ]
    assert scan_text(" ".join(ok) + " /home/user/x /Users/x/y") == Counter()


def test_only_the_github_remote_user_is_allowed_at_github_com():
    assert scan_text("git@" + "github.com") == Counter()
    assert scan_text("someone@" + "github.com")["email"] == 1


def test_a_home_path_without_a_trailing_separator_counts():
    home, user = "/home", "/Users"
    text = f"'{user}/pat' and {home}/pat\nC:{user}/pat\n{user}/x"
    assert scan_text(text)["path"] == 3


def test_a_version_string_is_not_an_email():
    assert scan_text("bd@1.3.4") == Counter()


def test_a_lookalike_domain_is_not_allowed():
    assert scan_text("a@" + "notexample.com")["email"] == 1
    assert scan_text("a@" + "gmail.com")["email"] == 1


def test_the_repository_has_no_new_personal_details():
    files = {}
    for name in tracked_files():
        p = ROOT / name
        if p.is_file():
            files[name] = p.read_bytes().decode("utf-8", errors="replace")
    assert compare(scan_files(files), BASELINE) == []
