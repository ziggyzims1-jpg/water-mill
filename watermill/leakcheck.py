"""The scanner behind "safe to send" (water-mill-r3j.4): what a built starter must not hold.

One module, three callers: the gate's leak check (`tests/instance/test_leakcheck.py`, which
builds the starter and runs `check` on it), `tests/test_canon_names.py` and
`tests/instance/test_newcomer_docs.py`. They share the name matching below; none keeps its
own copy. It reads files and prints nothing; it is never part of a run.

Four rules, each returning `Leak`s that name the file and the line (a `Leak` is one result of
this scan, not a finding of the context graph):

1. **Personal details, in every file.** An email address; a home-directory path (`/Users/`,
   `/home/`, and the Windows form `C:\\Users\\` in any letter case); a private-range IP address
   (RFC 1918); the owner's name (derived from the copyright line of `LICENSE`, full name and
   surname; it may appear on that one line and nowhere else); and, in a file a newcomer reads,
   the workshop folder under the home Documents directory (in code and tests it is counted by
   rule 4 instead). The FULL allowed list, which supersedes the bead's shorter one: the crew's
   co-author address at the model vendor's no-reply domain; the git SSH user at github.com;
   GitHub's own no-reply form; any address on a domain RFC 2606 reserves (`example` as a name,
   `example.com`, `.org`, `.net`, and the `.invalid`, `.test` and `.example` top levels; this
   is stricter than the bead's `*@example.*`: `example.de` is somebody's domain and fails); the
   home path of the cloud container's user (`user`); and the placeholder home of the user
   named `x` that the session-log fixtures use. A bare `~/.claude/...` path names nobody and is
   not matched.
2. **The owner's data**, in three parts (each leak says which, `2a`, `2b`, `2c`):
   2a, a hard fail: a file the manifest did not select, and a shipped file that is the
   owner's data whatever the manifest says and wherever in the tree it turns up (a `starter/`
   folder, any file that holds the private-word list, a workshop file identical to the
   owner's own (the overlay's placeholder is fine), `.beads/`, a handoff, `brain/`,
   `projects/`, `runs/`, `docs/calibration/` except its empty TEMPLATE.md, `knowledge/` except
   its README, empty `.jsonl` files and the one graph below), a registered project in the
   built tree, a graph that is not exactly what `starter/inherited-findings.txt` lists, and a
   handoff file of this factory named in a file a newcomer reads. The one graph that may hold
   lines is `knowledge/findings.jsonl`, and each line must be a finding line (no annotation,
   supersede or confirm), on the tracked list, in the factory-wide cell, tagged `inherited`,
   not superseded in the source, and must itself pass rules 1 to 3 in full as it ships
   (`finding_line_leaks`: no bead or finding id of this factory in it, no other project's,
   no private name, no personal detail; the line's own `id` is the one thing not
   scanned). 2b, a hard
   fail: a bead id of another project (a prefix that is not this factory's, with a suffix of
   the same width as this factory's shape rule, `BEAD_SUFFIX`) in a file a newcomer reads.
   2c: a `water-mill-xxx` bead id or an `f-YYYYMMDD-` finding id in a file a newcomer reads is
   counted per file against the baseline and may only fall; in the crew definitions and in
   `scripts/` the allowed count is zero and no baseline entry changes that.
3. **Project names in what a newcomer reads.** The registered projects of the SOURCE
   repository (read from `projects.yaml`, so a project added later is covered) and
   `starter/private-words.txt`, in the README, CLAUDE.md, AGENTS.md, docs/, the crew, the skills,
   `scripts/`, `knowledge/README.md` and the `--help` text of every subcommand. Exactly the
   tokens in `starter/allowed-tokens.txt` are exempt, whole tokens only; `allowed_tokens`
   refuses a token that is a private name on its own.
4. **The same names anywhere else** (tests, code comments), and the workshop folder there,
   are counted per file against `starter/name-baseline.txt`, the file that also holds the 2c
   counts; the count may only fall.

A name is a word start with an open end: `acme` matches `acme-widgets` and `Acmes`, never
`lacme`; a registered `acme-widgets` matches `Acme Widgets`, `acme_widgets` and
`acme-widgetses`. The owner's name alone is matched as a whole word.

The list files under `starter/` share one strict reader (`list_file`): blank lines and
`#` comments are skipped, and a malformed line is refused, never ignored. The fourth,
`starter/inherited-findings.txt`, is read by `inherited_list` (its id, a topic and a reason).

What this cannot see: a sentence that describes a private project's internals without naming
it (`CANNOT_SEE`). That is why the manifest is an allow-list and why the owner reads the
first release.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple

from . import knowledge, starter
from .registry import Registry

# Said in docs/AI.md in these words; tests/instance/test_leakcheck.py keeps them in step.
CANNOT_SEE = ("The check cannot tell that a sentence describes a private project's internals "
              "without naming it.")

PRIVATE_WORDS = "starter/private-words.txt"
BEAD_PREFIXES = "starter/bead-prefixes.txt"
ALLOWED_TOKENS = "starter/allowed-tokens.txt"
BASELINE = "starter/name-baseline.txt"


def list_file(root: Path, rel: str, *, reason: bool) -> list[tuple[int, str, str]]:
    """(line number, entry, reason) for every entry of `root/rel`; none when there is no file.

    Blank lines and `#` comment lines are skipped. With `reason=False` a line is one entry
    and nothing else; with `reason=True` it is an entry, whitespace, then why it is there. A
    line that is neither, and an entry listed twice, is refused (ValueError naming the file
    and line), never ignored."""
    path = root / rel
    if not path.is_file():
        return []
    out: list[tuple[int, str, str]] = []
    seen: set[str] = set()
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        entry, why = parts[0], (parts[1].strip() if len(parts) > 1 else "")
        if reason and not why:
            raise ValueError(f"{rel}:{number}: '{entry}' has no reason")
        if not reason and why:
            raise ValueError(f"{rel}:{number}: one entry per line and nothing after it: {line}")
        if entry.lower() in seen:
            raise ValueError(f"{rel}:{number}: '{entry}' is listed twice")
        seen.add(entry.lower())
        out.append((number, entry, why))
    return out


INHERITED_LIST = "starter/inherited-findings.txt"
GRAPH_FILE = knowledge.KNOWLEDGE_FILENAME
#: The topics the owner reads the list under, in reading order. A listed id names one.
TOPICS = ("Crew", "Git and landing", "Cloud sessions", "Beads", "Testing", "Knowledge",
          "Measurement")
_FINDING_ID_SHAPE = re.compile(r"f-20[0-9]{6}-[0-9a-f]{6,8}")


class Listed(NamedTuple):
    """One line of `starter/inherited-findings.txt`."""

    number: int
    fid: str
    topic: str
    why: str


def inherited_list(root: Path) -> list[Listed]:
    """One `Listed` (line number, finding id, topic, why) per line of the inherited list.

    A line is `<id>  <Topic>: <why it ships>`; `list_file` refuses a missing reason or an id
    listed twice, and this refuses an id that is not a finding id's shape and a topic that is
    not one of `TOPICS`. No file is no entries, as for the other list files; the BUILD refuses
    a missing list (`inherited.ship`)."""
    out = []
    for number, entry, reason in list_file(root, INHERITED_LIST, reason=True):
        where = f"{INHERITED_LIST}:{number}: '{entry}'"
        if not _FINDING_ID_SHAPE.fullmatch(entry):
            raise ValueError(f"{where} is not a finding id (f-YYYYMMDD- and 6 to 8 hex)")
        topic, colon, why = reason.partition(":")
        if not colon or topic.strip() not in TOPICS or not why.strip():
            raise ValueError(f"{where}: after the id write '<Topic>: <why>', Topic one of "
                             + ", ".join(TOPICS))
        out.append(Listed(number, entry, topic.strip(), why.strip()))
    return out


# -- rule 1 ------------------------------------------------------------------------------

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
# A home directory, with or without a separator after the user name, so a path ending in a
# quote or at the end of a line still counts. Windows does not care about letter case, so
# its form is matched in any case; `/Users/` and `/home/` are not (a URL path like
# `/users/<name>` of a web API is not a home). Matches are normalised to `/Users/<name>`.
HOME_PATH = re.compile(
    r"(?:/Users/|/home/|[A-Za-z]:[\\/](?i:users)[\\/])([A-Za-z0-9._-]+)(?![A-Za-z0-9._-])"
)
# The workshop folder, wanted in both forms: the home-relative `~/` + Documents (any folder
# under it) and the absolute path's tail Documents + `/code`. Written in pieces so this file
# does not match its own rule.
WORKSHOP_PATH = re.compile("(?:~/" + "Documents" + "|Documents/" + "code)")
_DOTTED_QUAD = re.compile(r"(?<![0-9.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9.])")
# RFC 1918, as integers so this file holds no address of its own.
_PRIVATE_NETS = tuple(
    ipaddress.ip_network(n)
    for n in ((10 << 24, 8), ((172 << 24) | (16 << 16), 12), ((192 << 24) | (168 << 16), 16)))

# Well-known non-personal addresses, each for a stated reason.
ALLOWED_EMAILS = {
    "noreply@anthropic.com",  # the co-author trailer of every crew commit
    "git@github.com",  # the ssh user of every GitHub remote
}
ALLOWED_EMAIL_DOMAINS = (
    "users.noreply.github.com",  # GitHub's own no-reply form
)
# example.com / .org / .net and any `.example`, `.invalid`, `.test` host are reserved by
# RFC 2606 and cannot belong to a person.
RESERVED = re.compile(r"(^|\.)example(\.(com|org|net))?$|\.(invalid|test|example)$")
# Generic home paths: the cloud container user and the made-up "x" user of the session-log
# fixtures.
ALLOWED_PATHS = {"/home/user", "/Users/x"}


def email_ok(addr: str) -> bool:
    domain = addr.rsplit("@", 1)[1].lower()
    return (
        addr.lower() in ALLOWED_EMAILS
        or domain in ALLOWED_EMAIL_DOMAINS
        or domain.endswith(".users.noreply.github.com")
        or bool(RESERVED.search(domain))
    )


def personal_hits(line: str) -> list[tuple[str, str]]:
    """(kind, text) for the emails and home paths in one line (`email`, `path`)."""
    found = [("email", m) for m in (EMAIL.findall(line) if "@" in line else ())
             if not email_ok(m)]
    for m in (HOME_PATH.finditer(line) if "sers" in line.lower() or "home" in line else ()):
        root = "/home/" if m.group(0).startswith("/home/") else "/Users/"
        if root + m.group(1) not in ALLOWED_PATHS:
            found.append(("path", m.group(0)))
    return found


def _private_ips(line: str) -> list[str]:
    out = []
    for m in (_DOTTED_QUAD.findall(line) if "." in line else ()):
        try:
            ip = ipaddress.ip_address(m)
        except ValueError:
            continue
        if any(ip in net for net in _PRIVATE_NETS):
            out.append(m)
    return out


# Any file without one of these has nothing for the line-by-line rule 1 scan to find.
_MAYBE_PERSONAL = re.compile(r"@|(?i:sers)|home|[0-9]\.[0-9]")

_COPYRIGHT = re.compile(r"^\s*Copyright\b\s*(?:\(c\)|©)?\s*[0-9][0-9,\- ]*\s+(?P<who>\S.*?)\s*$",
                        re.IGNORECASE)


def owner_names(root: Path) -> list[str]:
    """The owner's full name and surname, from the copyright line of `root/LICENSE`."""
    try:
        text = (root / "LICENSE").read_text(encoding="utf-8")
    except OSError:
        return []
    for line in text.splitlines():
        m = _COPYRIGHT.match(line)
        if m:
            who = m.group("who")
            parts = who.split()
            names = [who]
            if len(parts) > 1 and len(parts[-1]) > 2:
                names.append(parts[-1])
            return names
    return []


def _is_copyright_line(line: str) -> bool:
    return bool(_COPYRIGHT.match(line))


# -- names (rules 3 and 4) -----------------------------------------------------------------

_TOKEN_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_")
_START = r"(?<![A-Za-z0-9])"


@dataclass(frozen=True)
class NamePattern:
    """One private name: what a hit is labelled, its regex, and `needle`, its first literal
    piece in lower case (a text whose lower-cased form lacks it cannot match, which skips
    the regex for almost every file of the gate)."""
    label: str
    rx: re.Pattern[str]
    needle: str


def name_pattern(name: str, label: str = "", *, whole_word: bool = False) -> NamePattern:
    """`acme-widgets` also matches `Acme Widgets`, `acme_widgets` and `acme-widgetses`: a
    word start, end open, so a project called `app` does not match `happen`. With
    `whole_word` the end is closed too (the owner's name: `Lee` is not `Leeds`)."""
    tokens = [t for t in re.split(r"[-_\s]+", name.strip()) if t]
    body = r"[-_\s]+".join(re.escape(t) for t in tokens)
    end = r"(?![A-Za-z0-9])" if whole_word else ""
    rx = re.compile(rf"{_START}{body}{end}", re.IGNORECASE)
    return NamePattern(label or name.strip(), rx, tokens[0].lower() if tokens else "")


def word_pattern(word: str, label: str = "") -> NamePattern:
    """A word start, end open: `acme` catches `acme-widgets` and `Acmes`, never `lacme`."""
    rx = re.compile(rf"{_START}{re.escape(word.strip())}", re.IGNORECASE)
    return NamePattern(label or word.strip(), rx, word.strip().lower())


def private_words(root: Path) -> list[str]:
    """`root/starter/private-words.txt`, one word per line (`list_file`)."""
    return [word for _, word, _ in list_file(root, PRIVATE_WORDS, reason=False)]


def _registered_labels(root: Path) -> list[str]:
    """Each registered project's name and folder name, once each ignoring case."""
    labels: dict[str, str] = {}
    if (root / "projects.yaml").is_file():
        for project in Registry.load(root).projects:
            for label in (project.name, project.path.name):
                if label.strip():
                    labels.setdefault(label.strip().lower(), label.strip())
    return list(labels.values())


def forbidden(root: Path) -> list[NamePattern]:
    """Every name `root` keeps private: its registered projects, then its private words."""
    found = [name_pattern(label, f"registered project {label!r}")
             for label in _registered_labels(root)]
    found += [word_pattern(word, f"private word {word!r}") for word in private_words(root)]
    return found


_TOKEN = re.compile(r"[A-Za-z0-9_]+")
# What must follow a private name inside an allowed token: `_` and more (`ACME_URL`).
_JOINED = re.compile(r"_[A-Za-z0-9_]*[A-Za-z0-9]")


def allowed_tokens(root: Path) -> frozenset[str]:
    """The tokens `root/starter/allowed-tokens.txt` exempts: `TOKEN reason` per line
    (`list_file`). Refused, naming the line: a line with no reason; an entry that is not
    one token (letters, digits, `_`), which could never match; an entry that names nothing
    private, which exempts nothing; and an entry that is a private name on its own, which
    would switch rule 3 off for that name. "On its own" means a private name matches from
    the token's first character and is not followed by `_` and more, so `acme`, `Acme`,
    `ACMES` and `acme_` are refused and `ACME_URL` is allowed. A name inside a longer token
    (`MY_ACME`) exempts only that whole token."""
    names = forbidden(root)
    tokens = set()
    for number, token, _ in list_file(root, ALLOWED_TOKENS, reason=True):
        where = f"{ALLOWED_TOKENS}:{number}: '{token}'"
        if not _TOKEN.fullmatch(token):
            raise ValueError(f"{where} is not one token (letters, digits, _): it never matches")
        if not any(p.rx.search(token) for p in names):
            raise ValueError(f"{where} names nothing private, so it exempts nothing")
        for p in names:
            m = p.rx.match(token)
            if m and not _JOINED.fullmatch(token[m.end():]):
                raise ValueError(f"{where} is the {p.label} on its own; an allowed token "
                                 f"joins a name to more with _ (like ACME_URL)")
        tokens.add(token)
    return frozenset(tokens)


def line_hits(line: str, patterns: Iterable[NamePattern],
              allowed: frozenset[str] = frozenset()) -> list[str]:
    """The labels of the private names in one line. A match inside a whole token that is
    in `allowed` (`ACME_URL`, never a prefix, never `ACME_URL_X`) does not count; the line
    is not edited before matching, so a neighbouring name still does."""
    labels = []
    lowered = line.lower()
    for p in patterns:
        if p.needle not in lowered:
            continue
        for m in p.rx.finditer(line):
            left, right = m.start(), m.end()
            while left > 0 and line[left - 1] in _TOKEN_CHARS:
                left -= 1
            while right < len(line) and line[right] in _TOKEN_CHARS:
                right += 1
            if line[left:right] not in allowed:
                labels.append(p.label)
                break
    return labels


def name_hits(text: str, patterns: Iterable[NamePattern],
              allowed: frozenset[str] = frozenset()) -> list[tuple[int, str, str]]:
    """(line number, line, label) for every private name in `text`."""
    patterns = list(patterns)
    lowered = text.lower()
    if not any(p.needle in lowered for p in patterns):
        return []
    return [(number, line, label)
            for number, line in enumerate(text.splitlines(), 1)
            for label in line_hits(line, patterns, allowed)]


# -- rule 2 -------------------------------------------------------------------------------

BEADS = ".beads/issues.jsonl"

# A bead id of this factory, in three parts so a test can say which part rejects what.
# BEFORE: not inside a longer name (`old-water-mill-...`, `x_water-mill-...`). A `/` is
# allowed, so an id in a URL or a path is caught.
BEAD_BEFORE = r"(?<![A-Za-z0-9_-])"
# BEAD_SUFFIX, the shape rule's width, shared by rule 2b. Every id this factory has had is
# three characters with optional `.N` parts; bd lengthens new ids as a database grows.
# Caught: any three characters (`1oi`, `qdh`; so a three-letter word after the name,
# `water-mill-dev`, is a hit too, and is reworded); four to seven holding a digit (`a1b2`);
# three to seven with `.N` parts (`abcd.1`). Missed, unless the id is in
# `.beads/issues.jsonl`: a four- to seven-character suffix of letters only with no `.N`
# (`water-mill-abcd`, which cannot be told from `water-mill-owned` by shape), any suffix of
# eight or more (a sync branch's digest is eight hex characters), an id in capitals or
# broken across a line. Another project's ids are rule 2b's.
BEAD_SUFFIX = (r"(?:[0-9a-z]{3,7}(?:\.[0-9]+)+"
               r"|(?=[a-z]*[0-9])[0-9a-z]{4,7}"
               r"|[0-9a-z]{3})")
# AFTER: the suffix ends there. `.` may follow (end of a sentence), a letter, digit, `_`
# or `-` may not, which is what stops a longer word or digest matching its first part.
BEAD_AFTER = r"(?![A-Za-z0-9_-])"
BEAD_SHAPE = re.compile(BEAD_BEFORE + r"water-mill-" + BEAD_SUFFIX + BEAD_AFTER)
FINDING_ID = re.compile(r"(?<![A-Za-z0-9])f-20[0-9]{6}-")


def known_bead_ids(root: Path) -> list[str]:
    """The ids in the checkout's `.beads/issues.jsonl`; none when it has no such file."""
    path = root / BEADS
    if not path.is_file():
        return []
    ids = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            ids.append(json.loads(line)["id"])
    return ids


def id_patterns(root: Path) -> list[tuple[str, re.Pattern[str]]]:
    """Bead ids (the shape rule, plus every id listed in `root`'s beads file, literally)
    and finding ids of this factory."""
    patterns = [("bead id", BEAD_SHAPE)]
    ids = known_bead_ids(root)
    if ids:
        # Longest first, so `r3j.12` is not read as `r3j.1` plus a digit. A child that is
        # not listed (`r3j.99`) still matches through its listed parent: `.` may follow.
        body = "|".join(re.escape(i) for i in sorted(ids, key=len, reverse=True))
        patterns.append(("bead id", re.compile(BEAD_BEFORE + f"(?:{body})" + BEAD_AFTER)))
    patterns.append(("finding id", FINDING_ID))
    return patterns


HANDOFF_FILE = re.compile(r"HANDOFF[-A-Za-z0-9_]*/[A-Za-z0-9._-]+\.md")
# Crew definitions and scripts: no bead or finding id of this factory at all.
ZERO_IDS = tuple(starter.pattern_regex(g) for g in (
    ".claude/agents/**", "canon/common/.claude/agents/**", "scripts/**",
    "canon/project/scripts/**"))

# Owner data wherever in the tree it turns up (at the root or below any folder), whatever
# the manifest says (a manifest line could ship it).
_OWNER_DATA = tuple(re.compile(r"(?:^|/)" + p) for p in (
    r"starter/", r"\.beads/", r"HANDOFF", r"brain/", r"projects/", r"runs/",
    r"docs/calibration/", r"knowledge/(?!.*\.jsonl\Z)",
))
# The two files below those folders that ship, at these exact paths only (a copy of either
# anywhere else is refused like the rest).
_NOT_OWNER_DATA = frozenset({"docs/calibration/TEMPLATE.md", "knowledge/README.md"})
# A graph file, wherever it turns up: it ships empty, or (at GRAPH_FILE) as the tracked list says.
_GRAPH = re.compile(r"(?:^|/)knowledge/.*\.jsonl\Z")


def bead_id_pattern(root: Path) -> re.Pattern[str] | None:
    """A bead id of a project that is not this factory: `<prefix>-<suffix>`, the suffix of
    `BEAD_SUFFIX`'s width (so `-a1b2` and `-abcd.1` as well as `-abc`), in any case, for
    every prefix in `starter/bead-prefixes.txt` and every registered project name."""
    prefixes = {p.lower() for _, p, _ in list_file(root, BEAD_PREFIXES, reason=False)}
    prefixes.update(label.lower() for label in _registered_labels(root))
    prefixes.discard("water-mill")
    if not prefixes:
        return None
    body = "|".join(re.escape(p) for p in sorted(prefixes))
    return re.compile(rf"(?<![A-Za-z0-9-])(?:{body})-{BEAD_SUFFIX}(?![A-Za-z0-9-])",
                      re.IGNORECASE)


NEWCOMER = tuple(starter.pattern_regex(g) for g in (
    "README.md", "CLAUDE.md", "AGENTS.md", "STARTER.md", "docs/**", ".claude/agents/**",
    ".claude/skills/**", ".agents/skills/**",
    "canon/README.md", "canon/common/.claude/agents/**", "canon/common/.claude/skills/**",
    "canon/project/**", "scripts/**", "knowledge/README.md",
))


# The path a finding's strings are scanned as: a file a newcomer reads, outside the crew and
# scripts (so ids are counted by the rule that has no baseline here, not by the zero rule).
NEWCOMER_PATH = "knowledge/README.md"


def newcomer_reads(path: str) -> bool:
    return any(rx.match(path) for rx in NEWCOMER)


# -- leaks ---------------------------------------------------------------------------------

@dataclass(frozen=True, order=True)
class Leak:
    """One thing the scan found in a built starter (not a finding of the context graph)."""
    rule: int
    path: str
    line: int  # 0 when the leak is about the file, not a line of it
    text: str
    why: str

    def __str__(self) -> str:
        where = f"{self.path}:{self.line}" if self.line else self.path
        shown = self.text if len(self.text) <= 160 else self.text[:157] + "..."
        return f"rule {self.rule}: {where}: {self.why}" + (f": {shown}" if shown else "")


def help_texts() -> dict[str, str]:
    """`watermill [<sub>...] --help` -> its text, for the parser and every subcommand."""
    from .cli import build_parser

    texts: dict[str, str] = {}

    def walk(parser: argparse.ArgumentParser, name: str) -> None:
        texts[f"{name} --help"] = parser.format_help()
        for action in parser._actions:  # argparse offers no public way to list them
            if isinstance(action, argparse._SubParsersAction):
                for sub_name, sub in action.choices.items():
                    walk(sub, f"{name} {sub_name}")

    walk(build_parser(), "watermill")
    return texts


def built_help_texts(built: Path) -> dict[str, str]:
    """`help_texts()` as the BUILT starter's own code prints them (one subprocess, whole
    output read as JSON: truncated JSON does not parse as shorter JSON)."""
    code = ("import json, sys; sys.path.insert(0, sys.argv[1]); "
            "from watermill import leakcheck; print(json.dumps(leakcheck.help_texts()))")
    done = subprocess.run([sys.executable, "-c", code, str(built)], cwd=built,
                          capture_output=True, text=True, check=False,
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    if done.returncode != 0:
        raise RuntimeError(f"the built starter cannot print its help text: {done.stderr.strip()}")
    return json.loads(done.stdout)


def read_baseline(root: Path) -> dict[tuple[str, str], int]:
    """`<count> <path>` (names), `<count> <path> workshop` (both rule 4) or `<count> <path> ids`
    (2c) per line of `root/starter/name-baseline.txt`; `#` comments allowed. Keyed by (path,
    kind)."""
    path = root / BASELINE
    out: dict[tuple[str, str], int] = {}
    if not path.is_file():
        return out
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.fullmatch(r"([0-9]+)\s+(\S+)(?:\s+(ids|workshop))?", line)
        key = (m.group(2), m.group(3) or "names") if m else None
        if not m or key in out:
            raise ValueError(f"{BASELINE}:{number}: expected '<count> <path> [ids|workshop]' "
                             f"once per path and kind: {line}")
        out[key] = int(m.group(1))
    return out


def _files(built: Path) -> dict[str, str]:
    out = {}
    for p in sorted(built.rglob("*")):
        if p.is_file():
            out[p.relative_to(built).as_posix()] = p.read_bytes().decode("utf-8", errors="replace")
    return out


Lines = dict[str, list[tuple[int, str]]]


@dataclass(frozen=True)
class _Source:
    """What `check` reads from the SOURCE repository, once."""
    root: Path
    words: frozenset[str]
    names: list[NamePattern]
    allowed: frozenset[str]
    other_bead: re.Pattern[str] | None
    ids: list[tuple[str, re.Pattern[str]]]
    owner: list[NamePattern]
    listed: frozenset[str]  # the ids of `starter/inherited-findings.txt`
    superseded: frozenset[str]  # the ids a supersede line of the source's graph names

    @classmethod
    def read(cls, root: Path) -> _Source:
        return cls(root, frozenset(w.lower() for w in private_words(root)), forbidden(root),
                   allowed_tokens(root), bead_id_pattern(root), id_patterns(root),
                   [name_pattern(n, f"the owner's name {n!r}", whole_word=True)
                    for n in owner_names(root)],
                   frozenset(row.fid for row in inherited_list(root)),
                   frozenset(r.id for r in knowledge.read(root, include_superseded=True)
                             if r.status == knowledge.SUPERSEDED))


def source(root: Path) -> _Source:
    """What the rules read from the source repository: names, ids, the inherited list."""
    return _Source.read(root)


def _rule1(path: str, text: str, src: _Source) -> list[Leak]:
    """Personal details in one file; the workshop folder only where a newcomer reads."""
    has_owner = any(p.rx.search(text) for p in src.owner)
    has_workshop = newcomer_reads(path) and bool(WORKSHOP_PATH.search(text))
    if not (has_owner or has_workshop or _MAYBE_PERSONAL.search(text)):
        return []
    out = []
    for number, line in enumerate(text.splitlines(), 1):
        for kind, token in personal_hits(line):
            out.append(Leak(1, path, number, token, f"personal detail ({kind})"))
        for ip in _private_ips(line):
            out.append(Leak(1, path, number, ip, "personal detail (private-range IP)"))
        if has_workshop and WORKSHOP_PATH.search(line):
            out.append(Leak(1, path, number, line.strip(), "personal detail (the workshop folder)"))
        if has_owner and not (path == "LICENSE" and _is_copyright_line(line)):
            out += [Leak(1, path, number, line.strip(), p.label)
                    for p in src.owner if p.rx.search(line)]
    return out


def _rule2a(path: str, text: str, shipped: set[str], src: _Source) -> list[Leak]:
    """2a for one whole file: not selected, or owner data whatever the manifest says."""
    out = []
    if path not in shipped:
        out.append(Leak(2, path, 0, "", "2a: not selected by the manifest"))
    elif path not in _NOT_OWNER_DATA and any(rx.search(path) for rx in _OWNER_DATA):
        out.append(Leak(2, path, 0, "", "2a: owner data, whatever the manifest says"))
    own = src.root / path
    if path.startswith("canon/workshop/") and own.is_file() and \
            own.read_bytes().decode("utf-8", errors="replace") == text:
        out.append(Leak(2, path, 0, "", "2a: the owner's own workshop file"))
    if src.words and src.words <= {line.strip().lower() for line in text.splitlines()}:
        out.append(Leak(2, path, 0, "", "2a: holds the private-word list"))
    if _GRAPH.search(path) and path != GRAPH_FILE and text.strip():
        out.append(Leak(2, path, 0, "", "2a: the context graph must ship empty"))
    if path == GRAPH_FILE:
        out += _rule2a_graph(path, text, src)
    return out


def _flatten(value, prefix: str = ""):
    """(name, string) for every string in a JSON value, with the path to it."""
    if isinstance(value, str):
        yield prefix, value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _flatten(item, f"{prefix}.{key}" if prefix else str(key))
            if isinstance(key, str):
                yield f"{prefix}.{key}" if prefix else str(key), key
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from _flatten(item, f"{prefix}[{index}]")


def finding_line_leaks(line: dict, src: _Source) -> list[Leak]:
    """Rules 1 to 3 in full on ONE finding line as it ships: each string in it is read as a
    newcomer reads a file (`recall` returns every field), so a personal detail, another
    project's bead id, a bead or finding id of this factory, a private name and a handoff of
    this factory in any of them is a leak, never counted against a baseline. Only the line's
    own `id` is not scanned (it is the finding id by definition; the list names it). The
    leak's path is `<id>.<field>` and its line number 0."""
    own = str(line.get("id", ""))
    out: list[Leak] = []
    for field, text in _flatten({k: v for k, v in line.items() if k != "id"}):
        where = f"{own}.{field}"
        found = _rule1(NEWCOMER_PATH, text, src)
        hard, counted = _rule2_lines(NEWCOMER_PATH, text, src)
        found += hard
        found += [Leak(2, NEWCOMER_PATH, n, t, "2c: a bead or finding id of this factory "
                       "in a finding as shipped (allowed: none)") for n, t in counted]
        found += _rule3_4_names(NEWCOMER_PATH, text, src)[0]
        out += [Leak(f.rule, where, 0, f.text, f.why) for f in found]
    return out


def _rule2a_graph(path: str, text: str, src: _Source) -> list[Leak]:
    """The graph a built starter ships: only what the tracked list says, nothing else."""
    out: list[Leak] = []
    seen: set[str] = set()
    lead_in = "the shipped graph holds"
    for number, raw in enumerate(text.splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except ValueError:
            row = None
        if not isinstance(row, dict):
            out.append(Leak(2, path, number, raw.strip(), "2a: a line of the graph that is "
                            "not a JSON object"))
            continue
        fid = str(row.get("id", ""))
        why = []
        if row.get("kind_of_line") != knowledge.FINDING:
            why.append(f"this line's kind_of_line is {row.get('kind_of_line')!r} instead of "
                       f"{knowledge.FINDING!r}, and a starter may ship only finding lines, "
                       "so remove the line")
        if fid not in src.listed:
            why.append(f"this line's id {fid!r} is not on {INHERITED_LIST}, the list of "
                       "findings a starter may ship, so remove the line or add the id to "
                       "that list and build the starter again")
        if fid in seen:
            why.append(f"{lead_in} {fid!r} twice")
        if row.get("cell", "") != "":
            why.append(f"{lead_in} from cell {row.get('cell')!r}, not the factory-wide one")
        if knowledge.INHERITED not in (row.get("tags") if isinstance(row.get("tags"), list)
                                       else []):
            why.append(f"this line is not tagged {knowledge.INHERITED!r}, the tag every "
                       "finding a starter ships must carry, so build the starter again, "
                       "which adds the tag")
        if fid in src.superseded:
            why.append(f"{lead_in} superseded in the source")
        seen.add(fid)
        out += [Leak(2, path, number, fid, f"2a: {w}") for w in why]
        out += [Leak(f.rule, path, number, f.text, f"{f.why} (in {f.path})")
                for f in finding_line_leaks(row, src)]
    out += [Leak(2, path, 0, fid, f"2a: {fid} is on {INHERITED_LIST} and not in the shipped graph")
            for fid in sorted(src.listed - seen)]
    return out


def _rule2_lines(path: str, text: str, src: _Source) -> tuple[list[Leak], list[tuple[int, str]]]:
    """The line rules of part 2 in a file a newcomer reads: a handoff named (2a), another
    project's bead id (2b), this factory's ids (2c). Returns the hard leaks and the 2c lines
    the ratchet counts (none in a crew definition or script, where each is a hard leak)."""
    if not newcomer_reads(path):
        return [], []
    zero = any(rx.match(path) for rx in ZERO_IDS)
    out, counted = [], []
    for number, line in enumerate(text.splitlines(), 1):
        if src.other_bead:
            out += [Leak(2, path, number, line.strip(), f"2b: a bead id of another project "
                         f"({m.group(0)})") for m in src.other_bead.finditer(line)]
        out += [Leak(2, path, number, line.strip(), f"2a: a handoff of this factory "
                     f"({m.group(0)})") for m in HANDOFF_FILE.finditer(line)]
        if any(rx.search(line) for _, rx in src.ids):
            if zero:
                out.append(Leak(2, path, number, line.strip(), "2c: a bead or finding id in a "
                                "crew definition or script (allowed: none)"))
            else:
                counted.append((number, line.strip()))
    return out, counted


def _rule3_4_names(path: str, text: str, src: _Source) -> tuple[list[Leak], list[tuple[int, str]]]:
    """Private names: a leak per hit where a newcomer reads (rule 3), else each line once
    for the rule 4 count."""
    hits = name_hits(text, src.names, src.allowed)
    if newcomer_reads(path):
        return [Leak(3, path, number, line.strip(), label) for number, line, label in hits], []
    seen: dict[int, str] = {}
    for number, line, _ in hits:
        seen.setdefault(number, line.strip())
    return [], sorted(seen.items())


def _rule4_workshop(path: str, text: str) -> list[tuple[int, str]]:
    """The workshop folder outside what a newcomer reads, each line for the rule 4 count."""
    if newcomer_reads(path) or not WORKSHOP_PATH.search(text):
        return []
    return [(n, line.strip()) for n, line in enumerate(text.splitlines(), 1)
            if WORKSHOP_PATH.search(line)]


def _ratchet(baseline: dict[tuple[str, str], int], counted: dict[str, Lines]) -> list[Leak]:
    """Rule 4 (`names`, `workshop`) and 2c (`ids`): a count above the baseline names each
    line; one below it says to lower the baseline."""
    out = []
    for rule, kind, what in ((4, "names", "name a private project"),
                             (4, "workshop", "spell the workshop folder"),
                             (2, "ids", "hold a bead or finding id of this factory")):
        lines = counted[kind]
        prefix = "2c: " if rule == 2 else ""
        for path in sorted({p for p, k in baseline if k == kind} | set(lines)):
            now, was = len(lines.get(path, ())), baseline.get((path, kind), 0)
            if now > was:
                out += [Leak(rule, path, number, text,
                             f"{prefix}{now} line(s) {what}, baseline allows {was}")
                        for number, text in lines[path]]
            elif now < was:
                out.append(Leak(rule, path, 0, "", f"{prefix}{now} line(s) {what}, {BASELINE} "
                                f"says {was}: lower it to {now}"))
    return out


def check(source: Path, built: Path, shipped: Iterable[str], helps: dict[str, str],
          baseline: dict[tuple[str, str], int]) -> list[Leak]:
    """Every leak in the starter written to `built` from `source`, one rule at a time.

    `shipped` is what the build selected (plus STARTER.md); `helps` the built starter's help
    texts; `baseline` the rule 4 and 2c counts. From `source` it reads (`_Source.read`) the
    registry, the three list files under `starter/`, `LICENSE`, `.beads/issues.jsonl` and,
    for the 2a comparison, the owner's own `canon/workshop/` files."""
    shipped = set(shipped)
    src = _Source.read(source)
    files = _files(built)
    leaks: list[Leak] = []
    counted: dict[str, Lines] = {"names": {}, "workshop": {}, "ids": {}}

    if not src.owner:
        leaks.append(Leak(1, "LICENSE", 0, "", "no copyright line to derive the owner's name from"))
    for path, text in files.items():
        leaks += _rule1(path, text, src)
        leaks += _rule2a(path, text, shipped, src)
        hard, ids = _rule2_lines(path, text, src)
        leaks += hard
        names_leaks, names = _rule3_4_names(path, text, src)
        leaks += names_leaks
        for kind, lines in (("ids", ids), ("names", names),
                            ("workshop", _rule4_workshop(path, text))):
            if lines:
                counted[kind][path] = lines
    if "projects.yaml" in files and Registry.load(built).projects:
        leaks.append(Leak(2, "projects.yaml", 0, "", "2a: a registered project"))
    for name, text in helps.items():
        leaks += [Leak(3, name, number, line.strip(), label)
                  for number, line, label in name_hits(text, src.names, src.allowed)]
    leaks += _ratchet(baseline, counted)
    return sorted(leaks)


def check_built(source: Path, built: Path) -> list[Leak]:
    """`check` for a starter that `starter.build(source, built)` just wrote."""
    shipped = set(starter.select(source)) | set(starter.generated(source))
    return check(source, built, shipped, built_help_texts(built), read_baseline(source))
