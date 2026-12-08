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

This is not the starter's leak check (which builds a different file set and
holds rules about project names). It only counts these two token kinds here.

The fake tokens in the tests below are assembled at run time so this file does
not trip itself.
"""

import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Today's known occurrences, per (file, kind). Prefer counts to repeating the
# details. Lower a number (or delete the line) when the ratchet says to.
BASELINE = {
    # permission entry naming the owner's laptop checkout; kept because the
    # owner's laptop runs the command by that absolute path (HANDOFF-mill/r3j-9.md).
    (".claude/settings.json", "path"): 1,
    # an old handoff's Raspberry Pi path (its default user, `pi`)
    ("HANDOFF-mill/m2r.md", "path"): 1,
    # bolter's section, quoted verbatim, names a placeholder user at github.com
    ("HANDOFF-mill/r3j-9.md", "email"): 1,
}

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
# A home directory, with or without a separator after the user name, so a path
# ending in a quote or at the end of a line still counts. Matches are
# normalised to `/Users/<name>` before the allow-list is consulted.
HOME_PATH = re.compile(
    r"(?:/Users/|/home/|[A-Za-z]:[\\/]Users[\\/])([A-Za-z0-9._-]+)(?![A-Za-z0-9._-])"
)

# Well-known non-personal addresses, each for a stated reason.
ALLOWED_EMAILS = {
    "noreply@anthropic.com",  # the co-author trailer of every crew commit
    "git@github.com",  # the ssh user of every GitHub remote
}
ALLOWED_EMAIL_DOMAINS = (
    "users.noreply.github.com",  # GitHub's own no-reply form
)
# example.com / .org / .net and any `.example`, `.invalid`, `.test` host are
# reserved by RFC 2606 and cannot belong to a person.
RESERVED = re.compile(
    r"(^|\.)example(\.(com|org|net))?$|\.(invalid|test|example)$"
)
# Generic home paths: the cloud container user and the made-up "x" user of the
# session-log fixtures.
ALLOWED_PATHS = {"/home/user", "/Users/x"}


def _email_ok(addr: str) -> bool:
    domain = addr.rsplit("@", 1)[1].lower()
    return (
        addr.lower() in ALLOWED_EMAILS
        or domain in ALLOWED_EMAIL_DOMAINS
        or domain.endswith(".users.noreply.github.com")
        or bool(RESERVED.search(domain))
    )


def scan_text(text: str) -> Counter:
    """Count personal-looking tokens in one file's text, by kind."""
    found: Counter = Counter()
    for m in EMAIL.findall(text):
        if not _email_ok(m):
            found["email"] += 1
    for m in HOME_PATH.finditer(text):
        root = "/home/" if m.group(0).startswith("/home/") else "/Users/"
        if root + m.group(1) not in ALLOWED_PATHS:
            found["path"] += 1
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
                f"lower BASELINE in tests/test_personal_details.py to {now}"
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
