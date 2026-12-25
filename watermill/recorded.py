"""An agent's own sign-off facts, kept in the repo it worked in.

`runs/` is gitignored, and a cloud session's transcripts die with its
container, so neither `agents sweep` nor `runs/agents.jsonl` can learn what a
cloud run cost. `watermill agents record` therefore writes ONE line, in the
`agentlog` schema with `source: "recorded"`, to a TRACKED file the agent commits
with its other sign-off work:

    <repo>/knowledge/agent-runs/<run>.jsonl

One file per run, not one shared file: two concurrent PRs each adding a line to
a shared file conflict at its tail every time; two new files never do. The file
is append-only by convention (a correction is a new line in the same file). One
key can hold several lines, in one file or in several; `collect` keeps one, so
that a sweep does not append the others to the log again every time it runs.
`agents sweep` ingests the directory from the factory and every registered
checkout, and the recorded line outranks any parsed or transcript line for the
same key (see agentlog).

Privacy: the transcript part is `sessionlog`'s whitelist (counters, timestamps,
ids). The flags are the only other input, and none is free text: the bead id is
validated, role/verdict/arm/outcome are enums, PR and rounds are integers.
`recall_use` also reads commands and their output, and returns integers only.

How often this agent asked the context graph (`recall_use`, counts only) comes
from the same transcript. It is the one source that says which agent made a
call: `runs/recall.jsonl` holds only MCP calls, is not tracked, and nothing in
the environment tells the CLI which subagent is running it. A call is a `Bash`
tool call whose command runs `watermill recall` (or the MCP `recall` / `detail`
tool); its text is parsed only far enough to see that, and the answer only far
enough to count lines of recall's own shapes. Neither is kept.

* `recall_calls`: searches, by words or by file (`--path`, `--diff`).
  `recall_detail_opens`: `--detail` calls, not in `recall_calls`. `--usage` and
  `--help` are not questions and count as neither.
* `recall_no_hit`: empty answers seen. `recall_hits_shown`: hit lines that
  reached the agent (what `head` cut off was not shown).
* `recall_failed`: a `watermill: error:`, recall's own refusal of an argument, a
  missing script, a traceback, or a refused or failed tool call with no answer in
  it; never more than the calls whose answer is not in the output, so another
  command's traceback does not fail an answered call (it does fail one whose
  answer was hidden).
* `recall_unread`: calls in a Bash call whose output shows no answer and no
  error (redirected, filtered). `recall_no_hit` is a lower bound when output is
  cut, or when several calls share one Bash call and only some answers show.
* A `for` over a literal word list is multiplied out. A call in any other loop,
  or in a command that defines a function, counts once, raised to the number of
  answers the output shows.
* An answer cannot be told from the same text printed by another command in the
  same Bash call (a `cat` of saved recall output beside a real search).

Not counted: recall run from a script file, a heredoc fed to a shell or `bash -c
'...'`, through `xargs`, inside a quoted `"$(...)"`, through an array, through a
variable set by an earlier Bash call, or behind a wrapper option that takes its
value as a separate word (`env -u NAME`); calls made by this session's subagents
(each records its own); calls made after this record was taken. A call skipped
because the factory was absent leaves no trace, and with no factory there is no
record at all. A record with no readable transcript carries none of these fields:
unknown is omitted, not zero.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import re
from pathlib import Path

from . import agentlog, landed, recall, sessionlog
from .registry import Registry, RegistryError

RECORDED_DIR = "knowledge/agent-runs"
CREW_ROLES = agentlog.CREW_ROLES  # see there; ROLES adds the two session roles
ROLES = (*CREW_ROLES, "solo", "orchestrator")
#: Roles that are a top-level session, not a crew subagent: one session = one record.
SESSION_ROLES = ("solo", "orchestrator")
VERDICTS = ("approve", "approve_after_fixes", "do_not_merge", "reject", "landed",
            "blocked", "verify_failed", "needs_manual")
OUTCOMES = ("landed", "unlanded", "blocked")
ARMS = ("A", "B")
_BEAD = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,78}$")


class RecordError(ValueError):
    """Bad input to `agents record`; nothing was written."""


# -- recall use, from the agent's own transcript -----------------------------

_WORD = r"""(?:\\.|'[^']*'|"(?:\\.|[^"\\])*"|[^ \t\r\n;|&()<>'"\\])+"""
_TOKEN = re.compile(
    r"(?:[ \t\r]|\\\n)+|\#[^\n]*"  # a gap or a comment: no group
    r"|<<-?[ \t]*(?P<heredoc>" + _WORD + r")"
    r"|\d*[<>]+[&|]?[ \t]*(?:" + _WORD + r")?"  # a redirection and its target: no group
    r"|(?P<end>[;|&()\n])|(?P<word>" + _WORD + r")", re.DOTALL)
_QUOTED = re.compile(r"""\\(.)|'([^']*)'|"((?:\\.|[^"\\])*)\"""", re.DOTALL)
_VARIABLE = re.compile(r"\$\{?(\w+)\}?")
_FUNCTION = re.compile(r"\w[ \t]*\(\)\s*\{")
_ASSIGN = re.compile(r"^([A-Za-z_]\w*)=(.*)$", re.DOTALL)
_KEYWORDS = ("do", "then", "else", "elif", "if", "while", "until", "!", "{", "time")
_WRAPPERS = ("timeout", "env", "nice", "nohup", "command", "exec")
_MCP = {"mcp__watermill__recall": (1, 0), "mcp__watermill__detail": (0, 1)}

# The shapes `recall` prints: `recall.Hit.line`, `Answer.render`, `detail` and
# the CLI's footer. A hit line has text after its date; a detail header does not.
_HIT = re.compile(
    r"^\S+  \[[^\]\n]+\](?: \S+)?(?: " + re.escape(recall.INHERITED_LABEL)
    + r")? \d{4}-\d{2}-\d{2}  \S", re.MULTILINE)
_EMPTY = re.compile(
    r"^(?:No match in \d+ recorded items\.|Nothing recorded for this scope"
    r"|Nothing has been recorded yet\.|Nothing of your own has been recorded yet"
    r"|No finding about these files)", re.MULTILINE)
_FOOTER = re.compile(r"^Open one:  watermill recall --detail", re.MULTILINE)
_OPENED = re.compile(
    r"^(?:provenance: (?:judged|observed|proposed|rejected)$|No such id: )", re.MULTILINE)
_ERROR = re.compile(
    r"^(?:watermill[\w -]*: error:|Traceback \(most recent call last\):)"
    # `recall` refusing its arguments (exit 3): not an answer, however the call was run.
    r"|^watermill: refused: --(?:cell|path|diff|repo):"
    r"|watermill: (?:No such file or directory|command not found)", re.MULTILINE)
_JSON_HIT = re.compile(r'^\s+"id": ', re.MULTILINE)
_JSON_EMPTY = re.compile(r'"hits": \[\]')


def _unquote(word: str) -> str:
    return _QUOTED.sub(lambda m: "" if m[1] == "\n" else m[1] or m[2] or m[3] or "", word)


def _simple_commands(command: str) -> list[list[str]]:
    """The words of each simple command: quotes removed; comments, heredoc bodies
    and redirections dropped. A quoted string stays one word, so a mention of a
    command inside one is never a command. Reading stops at an unclosed quote."""
    commands: list[list[str]] = [[]]
    heredocs: list[str] = []
    at = 0
    while found := _TOKEN.match(command, at):
        at = found.end()
        if found["word"]:
            commands[-1].append(_unquote(found["word"]))
        elif found["heredoc"]:
            heredocs.append(_unquote(found["heredoc"]))
        elif found["end"]:
            commands.append([])
            while found["end"] == "\n" and heredocs and at < len(command):
                line, newline, _ = command[at:].partition("\n")
                at += len(line + newline)
                if line.strip() == heredocs[0]:
                    heredocs.pop(0)
    return [words for words in commands if words]


def _expand(word: str, env: dict[str, str]) -> str:
    return _VARIABLE.sub(lambda m: env.get(m[1], m[0]), word)


def _recall_args(words: list[str], env: dict[str, str]) -> list[str] | None:
    """The arguments after `recall` if this simple command asks the graph."""
    words = list(words)
    if words[:1] == ["export"]:
        words.pop(0)
    while words and (found := _ASSIGN.match(words[0])):
        env[found.group(1)] = _expand(found.group(2), env)
        words.pop(0)
    while words and words[0] in _WRAPPERS:
        wrapper = words.pop(0)
        while words and (words[0].startswith("-") or _ASSIGN.match(words[0])):
            words.pop(0)
        if wrapper == "timeout" and words:
            words.pop(0)  # the duration
    words[:1] = _expand(words[0], env).split() if words else []
    if not words:
        return None
    head = words.pop(0).rsplit("/", 1)[-1]
    if re.fullmatch(r"python[\d.]*", head):
        while words and words[0].startswith("-") and words[0] != "-m":
            words.pop(0)
        if words[:1] == ["-m"]:
            words.pop(0)
        head = words.pop(0).rsplit("/", 1)[-1].removesuffix(".cli") if words else ""
    if head != "watermill":
        return None
    while words and words[0].startswith("--root"):
        del words[: 1 if "=" in words[0] else 2]
    if words[:1] != ["recall"] or {"--usage", "--help", "-h"} & set(words):
        return None
    return words[1:]


def _asked(command: str) -> tuple[int, int, bool, bool]:
    """(searches, --detail opens, --json, repeated) that the command's text spells
    out; `repeated` when a call may run more often than the text says."""
    env: dict[str, str] = {}
    loops: list[int] = []  # how often each open loop runs; 0 when the text does not say
    pending, searches, opens, as_json = 0, 0, 0, False
    repeated = bool(_FUNCTION.search(command))
    for words in _simple_commands(command):
        if words[0] == "for" and words[2:3] == ["in"]:
            items = words[3:]
            pending = 0 if any(set("$*?`{") & set(item) for item in items) else len(items)
            continue
        while words and words[0] in _KEYWORDS:
            if words[0] == "do":
                loops.append(pending)
                pending = 0
            words = words[1:]
        if words[:1] == ["done"]:
            if loops:
                loops.pop()
            continue
        args = _recall_args(words, env)
        if args is None:
            continue
        times = 1
        for factor in loops:
            times *= factor or 1
        repeated = repeated or 0 in loops
        as_json = as_json or "--json" in args
        if any(a == "--detail" or a.startswith("--detail=") for a in args):
            opens += times
        else:
            searches += times
    return searches, opens, as_json, repeated


def _text(content) -> str:
    if isinstance(content, list):
        return "\n".join(str(b.get("text", "")) for b in content if isinstance(b, dict))
    return content if isinstance(content, str) else ""


def _answers(searches: int, opens: int, as_json: bool, repeated: bool,
             output: str, is_error: bool) -> dict:
    """One Bash call's counts: what its command asked, and what its output shows."""
    hits = len(_HIT.findall(output))
    empty = len(_EMPTY.findall(output))
    if as_json:
        hits += len(_JSON_HIT.findall(output))
        empty += len(_JSON_EMPTY.findall(output))
    footers = len(_FOOTER.findall(output))
    opened = len(_OPENED.findall(output))
    if repeated and searches:
        searches = max(searches, empty + footers)
    if repeated and opens:
        opens = max(opens, opened)
    total = searches + opens
    answered = max(empty + footers, bool(hits)) + opened
    failed = min(len(_ERROR.findall(output)), max(0, total - answered))
    if is_error and not answered and not failed:
        failed = total
    return {
        "recall_calls": searches, "recall_no_hit": min(empty, searches),
        "recall_hits_shown": hits if searches else 0, "recall_detail_opens": opens,
        "recall_failed": failed, "recall_unread": 0 if answered or failed else total,
    }


RECALL_FIELDS = tuple(_answers(0, 0, False, False, "", False))


def recall_use(path: Path) -> dict | None:
    """Counts of this transcript's recall calls; None when there is no transcript
    to read (no assistant line), which is not the same as zero."""
    calls: dict[str, tuple[int, int, bool, bool]] = {}  # by tool_use id: repeats are one call
    results: dict[str, tuple[str, bool]] = {}
    spoke = False
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    for raw in lines:
        try:
            row = json.loads(raw)
        except ValueError:
            continue
        message = row.get("message") if isinstance(row, dict) else None
        if not isinstance(message, dict):
            continue
        spoke = spoke or row.get("type") == "assistant"
        content = message.get("content")
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use" and row.get("type") == "assistant":
                name = block.get("name")
                if name == "Bash":
                    command = (block.get("input") or {}).get("command")
                    asked = _asked(command) if isinstance(command, str) else (0, 0, False, False)
                elif name in _MCP:
                    asked = (*_MCP[name], False, False)
                else:
                    continue
                if asked[0] or asked[1]:
                    calls[str(block.get("id"))] = asked
            elif block.get("type") == "tool_result":
                results[str(block.get("tool_use_id"))] = (
                    _text(block.get("content")), bool(block.get("is_error")))
    if not spoke:
        return None
    totals = dict.fromkeys(RECALL_FIELDS, 0)
    for key, asked in calls.items():
        for field, value in _answers(*asked, *results.get(key, ("", False))).items():
            totals[field] += value
    return totals


def bead_subject(bead: str | None) -> str | None:
    if bead is None:
        return None
    if not _BEAD.match(bead):
        raise RecordError(f"--bead {bead!r} is not a bead id")
    return landed.normalise(bead)


def build(
    base: dict | None, *, role: str, project: str, bead: str | None = None,
    pr: int | None = None, verdict: str | None = None, sluice_rounds: int | None = None,
    arm: str | None = None, outcome: str | None = None, tag: str | None = None,
    transcript_located: bool = True, recall_counts: dict | None = None,
) -> dict:
    """The recorded line: `base` (a sessionlog record, or None) plus the flags."""
    subject = bead_subject(bead)
    facts = {
        "role": role, "bead": subject, "pr_number": pr, "verdict": verdict,
        "sluice_rounds": sluice_rounds, "arm": arm,
        "transcript_located": transcript_located, **(recall_counts or {}),
    }
    if base is None:
        key = f"recorded:{project}:{role}:{subject or 'none'}:{tag or agentlog._now()}"
        record = agentlog.make_record(
            key=key, agent_kind="session" if role in SESSION_ROLES else "mill-crew",
            source=agentlog.RECORDED, project=project, subject=subject, outcome=outcome,
            detail=facts)
    else:
        record = dict(base)
        record.update(
            source=agentlog.RECORDED, recorded_at=agentlog._now(), project=project,
            subject=subject or base.get("subject"), outcome=outcome, title=None,
            agent_kind=base["agent_kind"] if role in SESSION_ROLES else "mill-crew",
            # the flags replace prose guesses, but a floor stays a floor
            # (water-mill-658): `agents compare` must still exclude it
            fields_inferred=list(sessionlog.FLOOR_FIELDS)
            if (base.get("detail") or {}).get("output_tokens_floor") else [])
        record["detail"] = {**base["detail"], **facts}
    if subject and role not in SESSION_ROLES:
        record["detail"]["crew_key"] = f"crew:{subject}"
    return record


def path_for(directory: Path, record: dict) -> Path:
    d = record["detail"]
    # flags only: hash the whole key; its tail alone was often just minute, second and offset
    ident = (d.get("agent_id") or d.get("session_id")
             or hashlib.sha256(record["key"].encode()).hexdigest())
    name = "-".join(x for x in (d["role"], d.get("bead"), str(ident)[:12]) if x)
    return Path(directory) / (re.sub(r"[^A-Za-z0-9._-]+", "-", name) + ".jsonl")


def line_for(record: dict) -> str:
    """The line `write` appends, without its newline; `record --dry-run` prints it."""
    return json.dumps(record, sort_keys=True)


def write(directory: Path, record: dict) -> Path:
    """Append the record's line to its run file (created if new)."""
    path = path_for(directory, record)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line_for(record) + "\n")
    return path


def read_dir(directory: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(Path(directory).glob("*.jsonl")):
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict) and row.get("key") and row.get("source") == agentlog.RECORDED:
                rows.append(row)
    return rows


def _when(row: dict) -> str:
    """The line's `recorded_at` (ISO-8601 UTC, so text order is time order); ""
    when it is missing or not text, which sorts before every date."""
    stamp = row.get("recorded_at")
    return stamp if isinstance(stamp, str) else ""


def collect(root: Path) -> dict[str, list[dict]]:
    """Recorded lines per project name (the factory and each registered project).

    One line per key over every folder read: the one with the latest
    `recorded_at`, listed under the name of the checkout that holds it. File
    names do not decide. When the stamps are equal, or no line has one, the line
    read last wins (the factory, then the projects in registry order; files by
    name; lines in file order). A line without a stamp loses to any line with one.
    """
    checkouts = [("water-mill", Path(root))]
    with contextlib.suppress(RegistryError):
        checkouts += [(p.name, p.path) for p in Registry.load(root).active]
    found: dict[str, list[dict]] = {}
    for name, checkout in checkouts:
        directory = checkout / RECORDED_DIR
        if directory.is_dir():
            # extended, not replaced: a project may be called water-mill too
            found.setdefault(name, []).extend(read_dir(directory))
    # Keys stay in first-seen order; the name is that of the winning line's checkout.
    winners: dict[str, tuple[str, dict]] = {}
    for name, rows in found.items():
        for row in rows:
            held = winners.get(row["key"])
            if held is None or _when(row) >= _when(held[1]):
                winners[row["key"]] = (name, row)
    kept: dict[str, list[dict]] = {name: [] for name in found}
    for name, row in winners.values():
        kept[name].append(row)
    return kept
