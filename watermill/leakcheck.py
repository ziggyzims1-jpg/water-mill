"""The scanner behind "safe to send" (water-mill-r3j.4): what a built starter must not hold.

One module, three callers: the gate's leak check (`tests/instance/test_leakcheck.py`, which
builds the starter and runs `check` on it), `tests/test_canon_names.py` and
`tests/test_newcomer_docs.py`. They share the name matching below; none keeps its own copy.
It reads files and prints nothing; it is never part of a run.

Four rules, each returning `Finding`s that name the file and the line:

1. **Personal details, in every file.** An email address; a home-directory path; a private-range
   IP address (RFC 1918); the owner's name (derived from the copyright line of `LICENSE`, full
   name and surname; it may appear on that one line and nowhere else); and, in a file a
   newcomer reads, the workshop folder under the home Documents directory (in code and tests
   it is counted by rule 4 instead). The FULL allowed list, which supersedes the bead's
   shorter one: the crew's co-author address at the model vendor's no-reply domain; the git
   SSH user at github.com; GitHub's own no-reply form; any address on a domain RFC 2606
   reserves (`example` as a name, `example.com`, `.org`, `.net`, and the `.invalid`, `.test`
   and `.example` top levels); the home path of the cloud container's user (`user`); and the
   placeholder home of the user named `x` that the session-log fixtures use. A bare
   `~/.claude/...` path names nobody and is not matched.
2. **The owner's data**, in three parts (each finding says which, `2a`, `2b`, `2c`):
   2a, a hard fail: a file the manifest did not select, and a shipped file that is the
   owner's data whatever the manifest says (a `starter/` folder, any file that holds the
   private-word list, a workshop file identical to the owner's own (the overlay's placeholder
   is fine), `.beads/`, a handoff, `runs/`, `docs/calibration/`
   except its empty TEMPLATE.md, `knowledge/` except its README and empty `.jsonl` files), a
   registered project or a non-empty graph in the built tree. 2b, a hard fail: a bead id of
   another project (a prefix that is not this factory's) in a file a newcomer reads. 2c: a
   `water-mill-xxx` bead id or an `f-YYYYMMDD-` finding id in a file a newcomer reads is
   counted per file against the baseline and may only fall; in the crew definitions and in
   `scripts/` the allowed count is zero.
3. **Project names in what a newcomer reads.** The registered projects of the SOURCE
   repository (read from `projects.yaml`, so a project added later is covered) and
   `starter/private-words.txt`, in the README, CLAUDE.md, docs/, the crew, the skills,
   `scripts/`, `knowledge/README.md` and the `--help` text of every subcommand. Exactly the
   tokens in `starter/allowed-tokens.txt` are exempt, whole tokens only.
4. **The same names anywhere else** (tests, code comments), and the workshop folder there,
   are counted per file against `starter/name-baseline.txt`, the file that also holds the 2c
   counts; the count may only fall.

A name is a word start with an open end: `acme` matches `acme-widgets` and `Acmes`, never
`lacme`.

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

from . import starter
from .registry import Registry

# Said in docs/AI.md in these words; tests/instance/test_leakcheck.py keeps them in step.
CANNOT_SEE = ("The check cannot tell that a sentence describes a private project's internals "
              "without naming it.")

PRIVATE_WORDS = "starter/private-words.txt"
BEAD_PREFIXES = "starter/bead-prefixes.txt"
ALLOWED_TOKENS = "starter/allowed-tokens.txt"
BASELINE = "starter/name-baseline.txt"

# -- rule 1 ------------------------------------------------------------------------------

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
# A home directory, with or without a separator after the user name, so a path ending in a
# quote or at the end of a line still counts. Matches are normalised to `/Users/<name>`.
HOME_PATH = re.compile(
    r"(?:/Users/|/home/|[A-Za-z]:[\\/]Users[\\/])([A-Za-z0-9._-]+)(?![A-Za-z0-9._-])"
)
# Written in two halves so this file does not match its own rule.
WORKSHOP_PATH = re.compile("~/" + "Documents|" + "Documents/" + "code")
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
    for m in (HOME_PATH.finditer(line) if "sers" in line or "home" in line else ()):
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
_MAYBE_PERSONAL = re.compile(r"@|sers|home|[0-9]\.[0-9]")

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

Pattern = tuple[str, "re.Pattern[str]"]
_TOKEN_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_")


# The first literal piece of each pattern made below: a file whose lower-cased text holds
# none of them cannot match, which skips the regex for almost every file of the gate.
_NEEDLE: dict[re.Pattern[str], str] = {}


def name_pattern(name: str) -> re.Pattern[str]:
    """`acme-widgets` also matches `Acme Widgets` and `acme_widgets`, but only as whole
    words, so a project called `app` does not match `happen`."""
    tokens = [t for t in re.split(r"[-_\s]+", name.strip()) if t]
    body = r"[-_\s]+".join(re.escape(t) for t in tokens)
    rx = re.compile(rf"(?<![A-Za-z0-9]){body}(?![A-Za-z0-9])", re.IGNORECASE)
    if tokens:
        _NEEDLE[rx] = tokens[0].lower()
    return rx


def word_pattern(word: str) -> re.Pattern[str]:
    """A word start, end open: `acme` catches `acme-widgets` and `Acmes`, never `lacme`."""
    rx = re.compile(rf"(?<![A-Za-z0-9]){re.escape(word.strip())}", re.IGNORECASE)
    _NEEDLE[rx] = word.strip().lower()
    return rx


def forbidden(root: Path) -> list[Pattern]:
    """Every name `root` keeps private: its registered projects, then its private words."""
    found: list[Pattern] = []
    if (root / "projects.yaml").is_file():
        for project in Registry.load(root).projects:
            labels: dict[str, str] = {}
            for label in (project.name, project.path.name):
                if label.strip():
                    labels.setdefault(label.strip().lower(), label.strip())
            for label in labels.values():
                found.append((f"registered project {label!r}", name_pattern(label)))
    words = root / PRIVATE_WORDS
    if words.is_file():
        for word in words.read_text(encoding="utf-8").splitlines():
            if word.strip():
                found.append((f"private word {word.strip()!r}", word_pattern(word)))
    return found


def _read_lines(path: Path) -> list[str]:
    if not path.is_file():
        return []
    return [x for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def allowed_tokens(root: Path) -> frozenset[str]:
    """The tokens `root/starter/allowed-tokens.txt` exempts: `TOKEN reason` per line, `#`
    comments and blank lines ignored. A line with no reason is refused."""
    path = root / ALLOWED_TOKENS
    if not path.is_file():
        return frozenset()
    tokens = set()
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        token, _, reason = line.partition(" ")
        if not reason.strip():
            raise ValueError(f"{ALLOWED_TOKENS}:{number}: '{token}' has no reason")
        tokens.add(token)
    return frozenset(tokens)


def line_hits(line: str, patterns: Iterable[Pattern],
              allowed: frozenset[str] = frozenset()) -> list[str]:
    """The labels of the private names in one line. A match inside a whole token that is
    in `allowed` (`ZIMMY_URL`, never a prefix, never `ZIMMY_URL_X`) does not count; the line
    is not edited before matching, so a neighbouring name still does."""
    labels = []
    lowered = line.lower()
    for label, pattern in patterns:
        needle = _NEEDLE.get(pattern)
        if needle is not None and needle not in lowered:
            continue
        for m in pattern.finditer(line):
            left, right = m.start(), m.end()
            while left > 0 and line[left - 1] in _TOKEN_CHARS:
                left -= 1
            while right < len(line) and line[right] in _TOKEN_CHARS:
                right += 1
            if line[left:right] not in allowed:
                labels.append(label)
                break
    return labels


def name_hits(text: str, patterns: Iterable[Pattern],
              allowed: frozenset[str] = frozenset()) -> list[tuple[int, str, str]]:
    """(line number, line, label) for every private name in `text`."""
    patterns = list(patterns)
    if not patterns:
        return []
    needles = [_NEEDLE.get(p) for _, p in patterns]
    if None not in needles:
        lowered = text.lower()
        if not any(n in lowered for n in needles):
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
# BEAD_SUFFIX, the shape rule's width. Every id this factory has had is three characters
# with optional `.N` parts; bd lengthens new ids as a database grows. Caught: any three
# characters (`1oi`, `qdh`; so a three-letter word after the name, `water-mill-dev`, is a
# hit too, and is reworded); four to seven holding a digit (`a1b2`); three to seven
# with `.N` parts (`abcd.1`). Missed, unless the id is in `.beads/issues.jsonl`: a four- to
# seven-character suffix of letters only with no `.N` (`water-mill-abcd`, which cannot be
# told from `water-mill-owned` by shape), any suffix of eight or more (a sync branch's
# digest is eight hex characters), an id in capitals or broken across a line, and the ids
# of any other project.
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

# Owner data wherever it turns up, whatever the manifest says (a manifest line could ship it).
_OWNER_DATA = tuple(re.compile(p) for p in (
    r"starter/", r"\.beads/", r"HANDOFF", r"brain/", r"projects/", r"runs/",
    r"docs/calibration/(?!TEMPLATE\.md\Z)",
    r"knowledge/(?!README\.md\Z)(?!.*\.jsonl\Z)",
))

def bead_id_pattern(root: Path) -> re.Pattern[str] | None:
    """A bead id of a project that is not this factory: `<prefix>-xxx` or `<prefix>-xxx.N`,
    for every prefix in `starter/bead-prefixes.txt` and every registered project name."""
    prefixes: set[str] = set()
    listed = root / BEAD_PREFIXES
    if listed.is_file():
        for raw in listed.read_text(encoding="utf-8").splitlines():
            if raw.strip() and not raw.lstrip().startswith("#"):
                prefixes.add(raw.split()[0].lower())
    if (root / "projects.yaml").is_file():
        for project in Registry.load(root).projects:
            prefixes.update(x.strip().lower() for x in (project.name, project.path.name)
                            if x.strip())
    prefixes.discard("water-mill")
    if not prefixes:
        return None
    body = "|".join(re.escape(p) for p in sorted(prefixes))
    return re.compile(rf"(?<![A-Za-z0-9-])(?:{body})-[a-z0-9]{{3}}(?:\.[0-9]+)*(?![A-Za-z0-9-])",
                      re.IGNORECASE)


NEWCOMER = tuple(starter.pattern_regex(g) for g in (
    "README.md", "CLAUDE.md", "STARTER.md", "docs/**", ".claude/agents/**", ".claude/skills/**",
    "canon/README.md", "canon/common/.claude/agents/**", "canon/common/.claude/skills/**",
    "canon/project/**", "scripts/**", "knowledge/README.md",
))


def newcomer_reads(path: str) -> bool:
    return any(rx.match(path) for rx in NEWCOMER)


# -- findings ------------------------------------------------------------------------------

@dataclass(frozen=True, order=True)
class Finding:
    rule: int
    path: str
    line: int  # 0 when the finding is about the file, not a line of it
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


def check(source: Path, built: Path, shipped: Iterable[str], helps: dict[str, str],
          baseline: dict[tuple[str, str], int]) -> list[Finding]:
    """Every finding for the starter written to `built` from `source`.

    `shipped` is what the build selected (plus STARTER.md); `helps` the built starter's help
    texts; `baseline` the rule 4 counts. Nothing is read from `source` but its registry,
    word list, allowed tokens and LICENSE."""
    shipped = set(shipped)
    files = _files(built)
    words = {w.strip().lower() for w in _read_lines(source / PRIVATE_WORDS)}
    patterns = forbidden(source)
    allowed = allowed_tokens(source)
    other_bead = bead_id_pattern(source)
    id_rx = id_patterns(source)
    id_lines: dict[str, list[tuple[int, str]]] = {}
    owner = [(f"the owner's name {n!r}", name_pattern(n)) for n in owner_names(source)]
    found: list[Finding] = []

    if not owner:
        found.append(Finding(1, "LICENSE", 0, "",
                             "no copyright line to derive the owner's name from"))
    for path, text in files.items():
        reads, zero = newcomer_reads(path), any(rx.match(path) for rx in ZERO_IDS)
        if path not in shipped:
            found.append(Finding(2, path, 0, "", "2a: not selected by the manifest"))
        elif any(rx.match(path) for rx in _OWNER_DATA):
            found.append(Finding(2, path, 0, "", "2a: owner data, whatever the manifest says"))
        if path.startswith("canon/workshop/") and (source / path).is_file() and \
                (source / path).read_bytes().decode("utf-8", errors="replace") == text:
            found.append(Finding(2, path, 0, "", "2a: the owner's own workshop file"))
        if words and words <= {line.strip().lower() for line in text.splitlines()}:
            found.append(Finding(2, path, 0, "", "2a: holds the private-word list"))
        if path.startswith("knowledge/") and path.endswith(".jsonl") and text.strip():
            found.append(Finding(2, path, 0, "", "2a: the context graph must ship empty"))
        # a whole-file look first: almost every file holds none of these
        has_owner = any(pattern.search(text) for _, pattern in owner)
        has_workshop = reads and bool(WORKSHOP_PATH.search(text))
        if not (reads or has_owner or has_workshop or _MAYBE_PERSONAL.search(text)):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for kind, token in personal_hits(line):
                found.append(Finding(1, path, number, token, f"personal detail ({kind})"))
            for ip in _private_ips(line):
                found.append(Finding(1, path, number, ip, "personal detail (private-range IP)"))
            if has_workshop and WORKSHOP_PATH.search(line):
                found.append(Finding(1, path, number, line.strip(),
                                     "personal detail (the workshop folder)"))
            if has_owner and not (path == "LICENSE" and _is_copyright_line(line)):
                for label, pattern in owner:
                    if pattern.search(line):
                        found.append(Finding(1, path, number, line.strip(), label))
            if reads:
                if other_bead:
                    for m in other_bead.finditer(line):
                        found.append(Finding(2, path, number, line.strip(),
                                             f"2b: a bead id of another project ({m.group(0)})"))
                for m in HANDOFF_FILE.finditer(line):
                    found.append(Finding(2, path, number, line.strip(),
                                         f"2a: a handoff of this factory ({m.group(0)})"))
                if any(rx.search(line) for _, rx in id_rx):
                    if zero:
                        found.append(Finding(2, path, number, line.strip(),
                                             "2c: a bead or finding id in a crew definition or "
                                             "script (allowed: none)"))
                    else:
                        id_lines.setdefault(path, []).append((number, line.strip()))
    if "projects.yaml" in files and Registry.load(built).projects:
        found.append(Finding(2, "projects.yaml", 0, "", "2a: a registered project"))

    lines_by_file: dict[str, list[tuple[int, str]]] = {}
    for path, text in files.items():
        seen: set[int] = set()
        for number, line, label in name_hits(text, patterns, allowed):
            if newcomer_reads(path):
                found.append(Finding(3, path, number, line.strip(), label))
            elif number not in seen:
                seen.add(number)
                lines_by_file.setdefault(path, []).append((number, line.strip()))
    for name, text in helps.items():
        for number, line, label in name_hits(text, patterns, allowed):
            found.append(Finding(3, name, number, line.strip(), label))

    workshop_lines: dict[str, list[tuple[int, str]]] = {}
    for path, text in files.items():
        if not newcomer_reads(path) and WORKSHOP_PATH.search(text):
            workshop_lines[path] = [(n, line.strip()) for n, line in
                                    enumerate(text.splitlines(), 1) if WORKSHOP_PATH.search(line)]
    for rule, kind, lines, what in (
            (4, "names", lines_by_file, "name a private project"),
            (4, "workshop", workshop_lines, "spell the workshop folder"),
            (2, "ids", id_lines, "hold a bead or finding id of this factory")):
        prefix = "2c: " if rule == 2 else ""
        for path in sorted({p for p, k in baseline if k == kind} | set(lines)):
            now, was = len(lines.get(path, ())), baseline.get((path, kind), 0)
            if now > was:
                for number, text in lines[path]:
                    found.append(Finding(rule, path, number, text,
                                         f"{prefix}{now} line(s) {what}, baseline allows {was}"))
            elif now < was:
                found.append(Finding(rule, path, 0, "",
                                     f"{prefix}{now} line(s) {what}, {BASELINE} says {was}: "
                                     f"lower it to {now}"))
    return sorted(found)


def check_built(source: Path, built: Path) -> list[Finding]:
    """`check` for a starter that `starter.build(source, built)` just wrote."""
    shipped = set(starter.select(source)) | {starter.RECORD}
    return check(source, built, shipped, built_help_texts(built), read_baseline(source))
