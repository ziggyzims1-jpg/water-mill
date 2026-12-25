"""Which beads the mill has landed, read from the handoffs the lander marked.

The knowledge graph is only as current as the last time somebody wrote down
what a landed bead taught. Whether that happened is a question about two
files in two repositories -- the handoff that says **LANDED** and the finding
that cites the bead -- and nothing joins them unless this module does.

It is a **reader**: it opens the factory's own `HANDOFF-mill/*.md` and each
registered checkout's `brain/handoffs/mill/*.md` (and the `.beads/issues.jsonl`
beside them, to resolve a role-prefixed title to the bead id) and writes nothing.
A checkout that is not on this machine is reported, never raised on, because a
lag list that crashes on one missing sibling would be switched off by the first
laptop without it. So is a checkout that is here and has no handoff folder. The
factory's folder is not a checkout: without it there is nothing to read and
nothing to report.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .registry import Registry, RegistryError

HANDOFF_DIR = Path("brain") / "handoffs" / "mill"
# The factory keeps its own notes elsewhere and is not in its own registry.
FACTORY_PROJECT = "water-mill"
FACTORY_HANDOFFS = Path("HANDOFF-mill")
BEADS_FILE = Path(".beads") / "issues.jsonl"

# The one LANDED rule, shared with crewlog.py. In the body a marker opens a line
# (optionally as a bullet) and is bold: `**LANDED**`, `**LANDED.** PR #1 merged`.
# Prose that merely mentions the word ("not LANDED", "will be **LANDED** once") is
# not one.
# `[ \t]` and not `\s`, which would let the marker start on a later line.
_LANDED = re.compile(r"^[ \t]*(?:[-*][ \t]+)?\*\*LANDED\b", re.MULTILINE)
# The other place a marker counts: the note's own title, straight after the bead
# id (`# Handoff — demo-266.1 **LANDED** (#122, d1c4dbc, 2026-10-26)`), written by
# hand with no `## Tailrace` section. "Straight after" means only punctuation sits
# between the marker and a token with a hyphen in it, so `not **LANDED** yet` and
# a plain LANDED do not count.
_TITLE_MARK = re.compile(
    r"#[ \t]+Handoff\b[^\n]*?[\w.]+-[\w.]+[ \t]*[—–,:-]*[ \t]*(?P<marker>\*\*LANDED)\b"
)
# The date of a title marker stands alone in its own tail: straight after the
# marker, or a whole item of the bracket that follows. A date among words
# (`(fixes the 2026-09-01 bug)`) is about something else, and reading it as the
# landing could date a bead before `--lag-since` and hide it. Unknown never hides.
_TITLE_DATE = re.compile(
    r"\*\*LANDED\b[ \t.,:*—–-]*(?:\((?:[^()\n]*[,;])?[ \t]*)?"
    r"(\d{4}-\d{2}-\d{2})(?=[ \t]*(?:[.,;:()*—–-]|$))"
)
# The subject stops before a marker and before a closing bracket (`(second half)`),
# kept as `aside`: `bead_of` reads it only when the subject names no known bead.
_TITLE = re.compile(
    r"^#\s+Handoff\s*[—–:-]+\s*(.+?)(?P<aside>[ \t]+\([^()\n]*\))?"
    r"(?:[ \t]*[—–,:-]*[ \t]*\*\*LANDED\b.*)?\s*$",
    re.MULTILINE,
)
_HEADING1 = re.compile(r"^#[ \t].*$", re.MULTILINE)
_TAILRACE = re.compile(r"^##\s+Tailrace\s*\((\d{4}-\d{2}-\d{2})", re.MULTILINE)
_NONE = re.compile(
    # One line only: `\s` would cross the newline and read the next bullet's
    # dash as the separator, so a bare `none` above a list counted as covered.
    r"^[ \t]*[-*]?[ \t]*\*\*Findings:\*\*[ \t]*none[ \t]*(--|\u2014|\u2013|-)"
    r"[ \t]*[^\s\u2014\u2013-]",
    re.MULTILINE | re.IGNORECASE,
)
# Any line that says something about findings, waiver or not: `**Findings:**`,
# `**Findings**:`, `Findings:`, bulleted or not. Only the start of a line counts.
_FINDINGS_LINE = re.compile(
    r"^[ \t]*(?:[-*][ \t]*)?"
    r"(?:\*\*Findings(?:[:.]\*\*|\*\*[ \t]*(?::|—|–|--))|Findings[ \t]*:)",
    re.IGNORECASE,
)
_SECTION = re.compile(r"^#{1,2}[ \t]+(.*)$", re.MULTILINE)
_LANDER = re.compile(r"Tailrace\b", re.IGNORECASE)
# Anywhere in the heading: `Re-review (sluice)` is a reviewer's section too, and a
# lander's heading that names one only lists its bead.
_NOT_LANDER = re.compile(r"\b(?:Millstone|Bolter|Sluice)\b", re.IGNORECASE)
# A fence opener or closer. A backtick fence cannot have a backtick after it
# (CommonMark), so a line that only starts with inline code is not one.
_FENCE = re.compile(r"^[ \t]*(`{3,}(?=[^`]*$)|~{3,})(.*)$")


@dataclass(frozen=True)
class Landed:
    """One bead the mill landed, and the handoff that says so."""

    bead: str  # normalised, so it compares equal to a finding's ref
    project: str
    landed_on: date | None  # None: marked LANDED, and no `landing_date`
    path: Path
    waived: bool  # the lander wrote `**Findings:** none -- why` (findings_waived)


def normalise(bead_id: str) -> str:
    """`Zimmy Life Tracker-092` and `zimmy-life-tracker-092` are one bead.

    bd prints the project as written in its config and older findings spelled
    it with hyphens; both are the same id and a join that treats them as two
    reports every old bead as lag.
    """
    return re.sub(r"[^a-z0-9.]+", "-", (bead_id or "").lower()).strip("-")


def _title_line(text: str) -> str:
    """The note's first `# ` heading: a title quoted further down is not the title."""
    found = _HEADING1.search(text)
    return found.group(0) if found else ""


def is_landed(text: str) -> bool:
    """Whether a handoff note carries the LANDED marker, in its body or its title."""
    return bool(_LANDED.search(text) or _TITLE_MARK.match(_title_line(text)))


def landing_date(text: str) -> str | None:
    """The `YYYY-MM-DD` a landed note was landed on, or None when it says none.

    The last `## Tailrace (date)` heading; with no heading at all, the date in
    the title marker's tail. An invalid date from either is None.
    """
    dates = tailrace_dates(text)
    if dates:
        when = dates[-1]
    else:
        title = _title_line(text)
        mark = _TITLE_MARK.match(title)
        found = _TITLE_DATE.match(title, mark.start("marker")) if mark else None
        if not found:
            return None
        when = found.group(1)
    try:
        date.fromisoformat(when)
    except ValueError:
        return None
    return when


def tailrace_dates(text: str) -> list[str]:
    """Every `## Tailrace (YYYY-MM-DD` heading date in a handoff, in file order."""
    return _TAILRACE.findall(text)


def _unfenced(text: str) -> str | None:
    """The note with fenced blocks blanked (they quote); None if one never closes."""
    out, fence = [], ""
    for line in text.splitlines():
        found = _FENCE.match(line)
        if fence:
            if found and found.group(1).startswith(fence) and not found.group(2).strip():
                fence = ""
            out.append("")
        elif found:
            fence = found.group(1)
            out.append("")
        else:
            out.append(line)
    return None if fence else "\n".join(out)


def _is_waiver(line: str) -> bool:
    """`**Findings:** none -- why` on one line, and no NEEDS_MANUAL in it."""
    return bool(_NONE.match(line)) and "NEEDS_MANUAL" not in line.upper()


def findings_waived(text: str) -> bool:
    """Whether the lander waived the findings; a reviewer's `none` line does not.

    With a `## Tailrace` section, the last one decides: it has a Findings line
    and every one in it is a waiver. With none, the last Findings line of the
    note decides, unless its section heading names Millstone, Bolter or Sluice. Every
    doubt reads as not waived, so the bead is listed rather than hidden.
    """
    body = _unfenced(text)
    if body is None:
        return False
    parts = _SECTION.split(body)
    sections = [("", parts[0]), *zip(parts[1::2], parts[2::2], strict=True)]
    found = [
        (heading, [line for line in chunk.splitlines() if _FINDINGS_LINE.match(line)])
        for heading, chunk in sections
    ]
    lander = [lines for heading, lines in found if _LANDER.match(heading)]
    if lander:
        return bool(lander[-1]) and all(map(_is_waiver, lander[-1]))
    said = [(heading, line) for heading, lines in found for line in lines]
    if not said:
        return False
    heading, line = said[-1]
    return not _NOT_LANDER.search(heading) and _is_waiver(line)


def known_bead(bead: str, beads: dict[str, dict]) -> str:
    """The bead id inside a title like `Millstone, Zimmy Life Tracker-9i7.1`.

    Normalising that title gives `millstone-zimmy-life-tracker-9i7.1`, which
    matches no bead; when the repo's JSONL holds an id the title ends with,
    that id is the subject.
    """
    if bead in beads:
        return bead
    tails = [k for k in beads if bead.endswith("-" + k)]
    return max(tails, key=len) if tails else bead


def load_beads(checkout: Path) -> dict[str, dict]:
    """The checkout's `.beads/issues.jsonl` rows keyed by normalised id."""
    path = checkout / BEADS_FILE
    out: dict[str, dict] = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and row.get("id"):
            out[normalise(str(row["id"]))] = row
    return out


def bead_of(text: str, path: Path, project: str, beads: dict[str, dict]) -> str:
    """The bead a handoff note is about: its title, else `{project}-{stem}`.

    The one derivation, shared with crewlog.py, resolved through `known_bead`. A
    title whose id is in its closing bracket (`Fix the till (demo-abc)`) is read
    with the bracket, but only when the words before it name no known bead.
    """
    title = _TITLE.search(_title_line(text))
    if not title:
        return known_bead(normalise(f"{project}-{path.stem}"), beads)
    bead = known_bead(normalise(title.group(1)), beads)
    if bead in beads or not title["aside"]:
        return bead
    whole = known_bead(normalise(title.group(1) + title["aside"]), beads)
    return whole if whole in beads else bead


def parse(path: Path, project: str, beads: dict[str, dict] | None = None) -> Landed | None:
    """One handoff file, or None when it was never landed.

    The landing date is `landing_date`'s: the last `## Tailrace (date)` heading
    (a later section for a follow-up merge step is when the bead actually
    landed), else the title marker's date. A handoff marked **LANDED** with
    neither keeps `landed_on=None` rather than being dropped: this module exists
    to notice absences, and skipping the files it cannot date would be one.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    if not is_landed(text):
        return None
    when = landing_date(text)
    return Landed(
        bead=bead_of(text, path, project, beads or {}),
        project=project,
        landed_on=date.fromisoformat(when) if when else None,
        path=path,
        waived=findings_waived(text),
    )


def registry_problem(root: Path) -> str | None:
    """Why no registered checkout could be read, on one line, or None."""
    try:
        Registry.load(root)
    except RegistryError as exc:
        return " ".join(str(exc).split())  # a YAML error spans several lines
    return None


def without_handoff_folder(root: Path) -> list[str]:
    """Registered projects whose checkout is here and has no HANDOFF_DIR.

    A registry that cannot be read names none.
    """
    try:
        projects = Registry.load(root).active
    except RegistryError:
        return []
    return [
        p.name for p in projects
        if p.path.is_dir() and not (p.path / HANDOFF_DIR).is_dir()
    ]


def sources(root: Path) -> tuple[list[tuple[str, Path, Path]], list[str]]:
    """(name, checkout, handoff directory) for each directory here, plus the names not.

    The factory's own is first, under FACTORY_PROJECT, and is never reported as
    missing. A registry that cannot be read leaves only the factory.
    """
    own = Path(root) / FACTORY_HANDOFFS
    listed = [(FACTORY_PROJECT, Path(root), own)]
    try:
        for project in Registry.load(root).active:
            listed.append((project.name, project.path, project.path / HANDOFF_DIR))
    except RegistryError:
        pass
    readable: list[tuple[str, Path, Path]] = []
    missing: list[str] = []
    for name, checkout, directory in listed:
        if directory.is_dir():
            readable.append((name, checkout, directory))
        elif directory != own:  # by folder: a project may be called water-mill too
            missing.append(name)
    return readable, missing


def read(root: Path) -> tuple[list[Landed], list[str]]:
    """Every landed bead, the factory's own first, plus the checkouts not reached."""
    readable, missing = sources(root)
    landed: list[Landed] = []
    for name, checkout, directory in readable:
        beads = load_beads(checkout)
        for path in sorted(directory.glob("*.md")):
            found = parse(path, name, beads)
            if found is not None:
                landed.append(found)
    return landed, missing
