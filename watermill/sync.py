"""Canon: the one copy of what every project shares, and how it reaches them.

`canon/` in water-mill holds the files that are kept identical everywhere (today
the four crew agents; later skills, a git guardrail hook, a workshop
CLAUDE.md). `watermill sync <project>` distributes them; `watermill validate`
checks they have not drifted. Layout, chosen over making `.claude/agents` the
canon because the canon must also hold things that are not agents (skills,
hook scripts, managed settings entries, the workshop's files), and a separate
folder says "edit here" without that folder also being water-mill's own
configuration:

    canon/common/<path>            -> <target>/<path>, every target
    canon/project/<path>           -> <target>/<path>, git projects only
    canon/workshop/<path>          -> <workshop>/<path>, the workshop only
    canon/settings.managed.json    -> merged into <target>/.claude/settings.json
    canon/settings.session-start.json -> the same merge, only for a project that opted in

Skills under `canon/common/.claude/skills/` are delivered twice, to `.claude/skills/`
(Claude Code) and to `.agents/skills/` (the folder Codex's own answer names; untried,
docs/CODEX.md row T11), identical bytes.

Water-mill is a target of its own canon (its `.claude/agents` are rendered
copies), so a copy that was edited in place is drift like any other.

Rules that came out of the design and are pinned by tests:

- A copied file carries a "managed by water-mill, edit there" header, placed
  after front matter or a shebang so the file still parses. A file type that
  cannot carry a comment (JSON) is copied as is.
- `.claude/settings.json` is never overwritten. Only entries listed in
  `canon/settings.managed.json` are merged in; the repo's own entries are left
  alone. What was merged is recorded in `.claude/watermill-managed.json`, so an
  entry dropped from canon is removed next time and nothing else is.
- Git projects receive a pull request, never a push to their base branch. The
  PR branch is named from a digest of the content, so running sync twice
  proposes once. Nothing here merges.
- The session-start hook is opt-in (registry `session_start_hook: true`, off by default): a
  project that did not ask gets exactly the bytes it got before the hook existed. One that
  asked gets the entry in `canon/settings.session-start.json` unless its settings already
  carry a SessionStart hook of its own, which is left alone and said so in the dry run.
- Sync refuses (SyncRefusal, no new branch, no PR) when the target's .gitignore would
  keep a file it writes out of the commit, naming the rule; a half-synced PR once
  shipped a settings hook without its script (fwm.9). The managed hook command
  fails open when its script is missing, and `validate` flags any settings hook
  that names a missing file under $CLAUDE_PROJECT_DIR.
- A project may opt out of paths with `sync_exempt:` (glob -> reason) in the
  registry; an exemption is reported by validate and does not fail it.
- The workshop folder is not a git repository and is written directly, on the
  laptop only.
- A project with no remote cannot take a pull request: `sync_local` (`watermill sync
  <project> --local`) writes the same files into its checkout and makes one local
  commit, and never touches a remote. A checkout that has a remote is refused: its
  canon goes by pull request. A rerun over files that were written and never committed
  names them and commits nothing.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import shutil
import tempfile
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from . import proc
from .errors import WatermillError

CANON_DIR = "canon"
SETTINGS_REL = ".claude/settings.json"
MANIFEST_REL = ".claude/watermill-managed.json"
SKILLS_REL = ".claude/skills/"
AGENTS_SKILLS_REL = ".agents/skills/"
MANAGED_SETTINGS = "settings.managed.json"
#: managed entries only a project that asked for them (registry `session_start_hook: true`) gets
SESSION_START_SETTINGS = "settings.session-start.json"
WORKSHOP_DEFAULT = "~/Documents/code"
# The names `sync` gives a meaning of its own, so `add` registers no project under them.
OWN_NAMES = ("workshop", "water-mill")

HEADER_TEXT = "managed by water-mill ({rel}); edit it there, then run `watermill sync`"
PERMISSION_KEYS = ("allow", "deny", "ask")


class SyncError(WatermillError):
    exit_code = 1


class SyncRefusal(WatermillError):
    exit_code = 3


Reader = Callable[[str], "bytes | None"]


# -- canon ------------------------------------------------------------------


def _layer(root: Path, name: str) -> dict[str, bytes]:
    base = Path(root) / CANON_DIR / name
    out: dict[str, bytes] = {}
    if base.is_dir():
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            if path.name == ".gitkeep":
                continue
            out[path.relative_to(base).as_posix()] = path.read_bytes()
    return out


def canon_files(root: Path, kind: str) -> dict[str, bytes]:
    """Canon files for a target kind ('project' or 'workshop'), rendered.

    Every `.claude/skills/<rest>` is also emitted as `.agents/skills/<rest>` (the
    folder Codex's own answer names for a repository's skills; whether Codex reads
    it is untried, docs/CODEX.md row T11), from the same master and with
    the same header, so the two copies are byte for byte equal and both are covered
    by `validate` and `drift`. Only canon's own paths are written there: bd's
    `.agents/skills/beads/` is the target's and is never touched.
    """
    out: dict[str, bytes] = {}
    for layer in ("common", kind):
        for rel, data in _layer(root, layer).items():
            rendered = render(f"{CANON_DIR}/{layer}/{rel}", rel, data)
            out[rel] = rendered
            if rel.startswith(SKILLS_REL):
                out[AGENTS_SKILLS_REL + rel.removeprefix(SKILLS_REL)] = rendered
    return out


def managed_settings(root: Path, name: str = MANAGED_SETTINGS) -> dict:
    path = Path(root) / CANON_DIR / name
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise SyncError(f"{path}: not valid JSON: {exc}") from exc
    extra = sorted(set(data) - {"hooks", "permissions"})
    if extra:
        raise SyncError(f"{path}: only `hooks` and `permissions` can be managed, not {extra}")
    return data


def _own_session_start(existing: dict, previous: dict) -> bool:
    """Whether `existing` carries a SessionStart hook group that is the repo's own, not one an
    earlier sync wrote (a malformed settings file is left to `merge_settings` to refuse)."""
    hooks = existing.get("hooks") if isinstance(existing, dict) else None
    groups = hooks.get("SessionStart") if isinstance(hooks, dict) else None
    if not isinstance(groups, list):
        return False
    gone = previous.get("hooks", {}).get("SessionStart", [])
    return any(g not in gone for g in groups)


def render(source: str, rel: str, data: bytes) -> bytes:
    """The file as a target receives it: canon plus the managed header."""
    header = HEADER_TEXT.format(rel=source)
    suffix = Path(rel).suffix
    text = data.decode("utf-8")
    if suffix == ".md":
        comment = f"<!-- {header} -->\n"
        match = re.match(r"---\n.*?\n---\n", text, re.S)
        if match:
            end = match.end()
            return (text[:end] + comment + text[end:]).encode("utf-8")
        return (comment + text).encode("utf-8")
    if suffix in {".sh", ".py", ".yaml", ".yml"}:
        comment = f"# {header}\n"
        if text.startswith("#!"):
            first, _, rest = text.partition("\n")
            return (first + "\n" + comment + rest).encode("utf-8")
        return (comment + text).encode("utf-8")
    return data


# -- settings merge ----------------------------------------------------------


def merge_settings(existing: dict, managed: dict, previous: dict) -> dict:
    """`existing` with the previously managed entries removed and `managed` added.

    Anything not equal to an entry in `previous` is the repo's own and is kept
    in place. Hook entries are whole matcher groups, compared by value.
    """
    if not isinstance(existing, dict):
        raise SyncError("settings.json: not a JSON object, refusing to touch it")
    out = json.loads(json.dumps(existing))

    hooks = out.get("hooks")
    if hooks is not None and not isinstance(hooks, dict):
        raise SyncError("settings.json: `hooks` is not an object")
    hooks = hooks or {}
    events = set(hooks) | set(managed.get("hooks", {})) | set(previous.get("hooks", {}))
    for event in sorted(events):
        groups = hooks.get(event, [])
        if not isinstance(groups, list):
            raise SyncError(f"settings.json: `hooks.{event}` is not a list")
        groups = list(groups)
        gone = previous.get("hooks", {}).get(event, [])
        groups = [g for g in groups if g not in gone]
        for group in managed.get("hooks", {}).get(event, []):
            if group not in groups:
                groups.append(group)
        if groups:
            hooks[event] = groups
        else:
            hooks.pop(event, None)
    if hooks:
        out["hooks"] = hooks
    else:
        out.pop("hooks", None)

    perms = out.get("permissions")
    if perms is not None and not isinstance(perms, dict):
        raise SyncError("settings.json: `permissions` is not an object")
    perms = perms or {}
    for key in PERMISSION_KEYS:
        items = perms.get(key, [])
        if not isinstance(items, list):
            raise SyncError(f"settings.json: `permissions.{key}` is not a list")
        items = list(items)
        gone = previous.get("permissions", {}).get(key, [])
        items = [i for i in items if i not in gone]
        for item in managed.get("permissions", {}).get(key, []):
            if item not in items:
                items.append(item)
        if items:
            perms[key] = items
        else:
            perms.pop(key, None)
    if perms:
        out["permissions"] = perms
    else:
        out.pop("permissions", None)
    return out


def _settings_is_empty(managed: dict) -> bool:
    return not any(managed.get("hooks", {}).values()) and not any(
        managed.get("permissions", {}).values()
    )


# -- the plan ----------------------------------------------------------------


@dataclass
class Change:
    rel: str
    status: str  # new | changed | removed
    content: bytes | None  # None for removed


@dataclass
class Plan:
    changes: list[Change] = field(default_factory=list)
    exempt: list[tuple[str, str]] = field(default_factory=list)  # (rel, reason)
    notes: list[str] = field(default_factory=list)  # said in the dry run; never part of the digest
    # the files the target's manifest says an earlier sync wrote (parsed once, by make_plan)
    managed_files: frozenset[str] = frozenset()

    @property
    def clean(self) -> bool:
        return not self.changes

    def digest(self) -> str:
        h = hashlib.sha256()
        for c in sorted(self.changes, key=lambda c: c.rel):
            h.update(c.rel.encode())
            h.update(c.content if c.content is not None else b"\0removed")
        return h.hexdigest()[:8]


def _exemption(rel: str, exempt: dict[str, str]) -> str | None:
    for pattern, reason in exempt.items():
        if fnmatch.fnmatch(rel, pattern):
            return reason or "exempt"
    return None


def _read_settings(read: Reader) -> tuple[bytes | None, object]:
    """The target's settings.json as read, and parsed ({} when absent); refuses bad JSON."""
    raw = read(SETTINGS_REL)
    try:
        return raw, (json.loads(raw) if raw else {})
    except ValueError as exc:
        raise SyncError(f"{SETTINGS_REL}: not valid JSON, refusing to touch it: {exc}") from exc


def make_plan(root: Path, read: Reader, kind: str, exempt: dict[str, str] | None = None,
              session_start: bool = False) -> Plan:
    """What would change in a target whose files `read` returns (None = absent).

    `session_start` is the project's opt-in to the session-start hook; False adds nothing."""
    exempt = exempt or {}
    plan = Plan()
    wanted = canon_files(root, kind)

    def note(rel: str, reason: str) -> None:
        plan.exempt.append((rel, reason))

    for rel, data in sorted(wanted.items()):
        reason = _exemption(rel, exempt)
        if reason is not None:
            note(rel, reason)
            continue
        have = read(rel)
        if have != data:
            plan.changes.append(Change(rel, "new" if have is None else "changed", data))

    manifest_raw = read(MANIFEST_REL)
    try:
        manifest = json.loads(manifest_raw) if manifest_raw else {}
    except ValueError as exc:
        raise SyncError(f"{MANIFEST_REL}: not valid JSON: {exc}") from exc
    files = manifest.get("files", [])
    plan.managed_files = frozenset(files)
    # A file that left canon is removed, but only if we put it there.
    for rel in files:
        if rel not in wanted and _exemption(rel, exempt) is None and read(rel) is not None:
            plan.changes.append(Change(rel, "removed", None))

    managed = managed_settings(root)
    previous = manifest.get("settings", {})
    settings_reason = _exemption(SETTINGS_REL, exempt)
    offered = managed_settings(root, SESSION_START_SETTINGS) if session_start else {}
    if offered and settings_reason is None:
        _, existing = _read_settings(read)
        if _own_session_start(existing, previous):
            plan.notes.append(
                f"the project's {SETTINGS_REL} has a SessionStart hook of its own; "
                "the session-start hook is not installed")
        else:
            managed = json.loads(json.dumps(managed))
            for event, groups in offered.get("hooks", {}).items():
                managed.setdefault("hooks", {}).setdefault(event, []).extend(groups)
    if settings_reason is not None:
        note(SETTINGS_REL, settings_reason)
    elif not _settings_is_empty(managed) or not _settings_is_empty(previous):
        raw, existing = _read_settings(read)
        merged = merge_settings(existing, managed, previous)
        if merged != existing:
            plan.changes.append(
                Change(SETTINGS_REL, "new" if raw is None else "changed",
                       (json.dumps(merged, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
            )
    if not _settings_is_empty(managed) or manifest_raw is not None:
        new_manifest = {
            "managed_by": "water-mill",
            "files": sorted(r for r in wanted if _exemption(r, exempt) is None),
            "settings": managed,
        }
        data = (json.dumps(new_manifest, indent=2) + "\n").encode("utf-8")
        if manifest_raw != data:
            plan.changes.append(
                Change(MANIFEST_REL, "new" if manifest_raw is None else "changed", data)
            )
    return plan


def fs_reader(base: Path) -> Reader:
    def read(rel: str) -> bytes | None:
        try:
            return (Path(base) / rel).read_bytes()
        except OSError:
            return None

    return read


def git_reader(repo: Path, ref: str) -> Reader:
    def read(rel: str) -> bytes | None:
        res = _git(repo, "show", f"{ref}:{rel}", check=False, text=False)
        return res if res is not None else None

    return read


def apply_plan(base: Path, plan: Plan) -> None:
    for change in plan.changes:
        path = Path(base) / change.rel
        if change.status == "removed":
            path.unlink(missing_ok=True)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(change.content)
        if change.rel.endswith(".sh"):
            path.chmod(0o755)


# -- git ---------------------------------------------------------------------


def _git(repo: Path, *args: str, check: bool = True, text: bool = True,
         input: str | None = None, ok: tuple[int, ...] = (0,)):
    """Run git; stdout as str (bytes with text=False).

    `input` is fed on stdin (none otherwise). Exit codes in `ok` count as success;
    any other returns None when check=False and raises SyncError when it is True.
    """
    import subprocess

    done = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True, text=False,
        input=None if input is None else input.encode(),
        stdin=subprocess.DEVNULL if input is None else None,
    )
    if done.returncode not in ok:
        if not check:
            return None
        err = (done.stderr.decode("utf-8", "replace").strip()
               or done.stdout.decode("utf-8", "replace").strip()
               or f"it exited {done.returncode} and printed nothing")
        # a commit message is many lines, and would bury the reason
        shown = " ".join(a.split("\n", 1)[0] + (" [...]" if "\n" in a else "") for a in args)
        raise SyncError(f"git {shown} failed in {repo}: {err}")
    return done.stdout.decode("utf-8", "replace") if text else done.stdout


def gitignored(repo: Path, rels: list[str]) -> list[tuple[str, str]]:
    """(path, `.gitignore:line:pattern`) for each of `rels` that git would not add.

    A path another rule re-includes (`!pattern`) is not ignored. Asked of the
    worktree the PR is built in, so it sees the project's own .gitignore.
    """
    if not rels:
        return []
    # exit 1 means "none ignored"; anything else but 0 is a real failure
    stdout = _git(repo, "check-ignore", "-v", "--stdin", input="\n".join(rels), ok=(0, 1))
    out = []
    for line in stdout.splitlines():
        rule, _, rel = line.partition("\t")
        if rule.split(":", 2)[-1].startswith("!"):
            continue
        out.append((rel, rule))
    return out


def repo_slug(url: str) -> str:
    """`owner/name` from a remote URL (https, ssh, or the cloud proxy's path form)."""
    cleaned = url.strip().removesuffix("/").removesuffix(".git")
    parts = re.split(r"[/:]", cleaned)
    if len(parts) < 2 or not parts[-1] or not parts[-2]:
        raise SyncError(f"cannot read an owner/name from remote url {url!r}")
    return f"{parts[-2]}/{parts[-1]}"


def find_pull_request(slug: str, branch: str) -> str:
    """The URL of a PR (any state) whose head is `branch`, or "" if there is none. REST."""
    owner = slug.split("/", 1)[0]
    res = proc.run(
        ["gh", "api", "-X", "GET", f"repos/{slug}/pulls",
         "-f", f"head={owner}:{branch}", "-f", "state=all", "--jq", ".[0].html_url // \"\""],
        cwd=Path.cwd(), tail_lines=0,
    )
    if not res.ok:
        raise SyncError(f"looking up the pull request for {branch} failed: {res.tail.strip()}")
    return res.tail.strip()


def open_pull_request(slug: str, branch: str, base: str, title: str, body: str) -> str:
    """Open the PR over REST (`gh pr create` is GraphQL, which the cloud proxy refuses)."""
    res = proc.run(
        ["gh", "api", "-X", "POST", f"repos/{slug}/pulls",
         "-f", f"title={title}", "-f", f"head={branch}", "-f", f"base={base}",
         "-f", f"body={body}", "--jq", ".html_url"],
        cwd=Path.cwd(), tail_lines=0,
    )
    if not res.ok:
        raise SyncError(f"opening the pull request failed: {res.tail.strip()}")
    return res.tail.strip()


@dataclass
class Outcome:
    target: str
    state: str  # up-to-date | would-change | proposed | already-proposed | skipped | written
    lines: list[str] = field(default_factory=list)
    url: str = ""
    note: str = ""  # a few words printed beside the state


def _describe(plan: Plan) -> list[str]:
    out = [f"    {c.status:8} {c.rel}" for c in plan.changes]
    out += [f"    exempt   {rel} -- {why}" for rel, why in plan.exempt]
    out += [f"    note     {line}" for line in plan.notes]
    return out


def sync_project(
    root: Path,
    name: str,
    path: Path,
    base_branch: str,
    remote: str = "origin",
    exempt: dict[str, str] | None = None,
    dry_run: bool = False,
    open_pr: Callable[..., str] | None = None,
    find_pr: Callable[[str, str], str] | None = None,
    session_start: bool = False,
) -> Outcome:
    """Plan against the project's remote base, then (unless dry) open a PR."""
    path = Path(path)
    if not (path / ".git").exists():
        raise SyncRefusal(f"{name}: {path} is not a git checkout")
    _git(path, "fetch", "--quiet", remote, base_branch)
    ref = f"{remote}/{base_branch}"
    plan = make_plan(root, git_reader(path, ref), "project", exempt, session_start)
    out = Outcome(name, "up-to-date", _describe(plan))
    if plan.clean:
        return out
    branch = f"sync/water-mill-{plan.digest()}"
    if dry_run:
        out.state = "would-change"
        out.lines.append(f"    would open a PR from {branch} onto {base_branch}")
        return out
    slug = repo_slug(_git(path, "remote", "get-url", remote).strip())
    title = "chore(sync): water-mill canon"
    body = (
        "Files managed by water-mill (`watermill sync`). Edit the master in "
        "water-mill's `canon/`, not here.\n\n"
        + "\n".join(f"- {c.status} `{c.rel}`" for c in plan.changes)
        + "\n\nThis PR is CI-gated like any other; sync never merges it."
    )
    if _git(path, "ls-remote", "--heads", remote, branch).strip():
        # Pushed before. If the PR was never opened (it failed after the
        # push), open it now rather than reporting a proposal nobody can see.
        existing = (find_pr or find_pull_request)(slug, branch)
        if existing:
            out.state = "already-proposed"
            out.url = existing
            out.lines.append(f"    {branch} is already proposed: {existing}")
            return out
        out.url = (open_pr or open_pull_request)(slug, branch, base_branch, title, body)
        out.state = "proposed"
        out.lines.append(f"    {branch} was pushed but had no PR; opened {out.url}")
        return out

    scratch = Path(tempfile.mkdtemp(prefix="wm-sync-"))
    wt = scratch / "wt"
    refused = False
    # A refusal removes only a branch this call created; one left by an earlier
    # run whose push failed is reset by -B below but kept.
    had_branch = _git(path, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}",
                      check=False) is not None
    try:
        # -B: a local branch left by a run whose push failed is reset, not an error.
        _git(path, "worktree", "add", "-B", branch, str(wt), ref)
        apply_plan(wt, plan)
        ignored = gitignored(wt, [c.rel for c in plan.changes if c.status != "removed"])
        if ignored:
            refused = True
            raise SyncRefusal(
                f"{name}: .gitignore would keep sync's own files out of the PR, leaving the "
                "project half-synced (a settings hook can end up pointing at a script that "
                "was never committed). Re-include them in the project's .gitignore, then "
                "sync again:\n" + "\n".join(f"    {rel}  <- {rule}" for rel, rule in ignored))
        _git(wt, "add", "-A")
        _git(wt, "commit", "-q", "-m",
             f"chore(sync): water-mill canon ({len(plan.changes)} file(s))\n\n"
             "Managed by water-mill. Edit the canon copy in water-mill, not these files.")
        _git(wt, "push", "-q", "-u", remote, branch)
        out.url = (open_pr or open_pull_request)(slug, branch, base_branch, title, body)
        out.state = "proposed"
        out.lines.append(f"    opened {out.url}")
    finally:
        _git(path, "worktree", "remove", "--force", str(wt), check=False)
        if refused and not had_branch:
            _git(path, "branch", "-D", branch, check=False)
        shutil.rmtree(scratch, ignore_errors=True)
    return out


def _status_lines(path: Path, *args: str) -> list[str]:
    return _git(path, "status", "--porcelain", "--untracked-files=all", *args).splitlines()


def _json_object(raw: bytes | None) -> dict:
    """`raw` parsed; {} when it is absent or is not a JSON object."""
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


def _uncommitted(root: Path, path: Path, exempt: dict[str, str] | None) -> list[str]:
    """`git status` lines of the files whose canon content HEAD does not hold.

    Only for a working tree that already matches canon. What canon put there is read from
    the tree (its manifest names the settings entries), never planned again for HEAD: the
    plan depends on the person's own SessionStart hook, which one side may have and the
    other not. So a change of the person's own to a file that HEAD holds canon's content
    in (their entry in settings.json, say) is not listed. A file git ignores is (`!!`).
    """
    exempt = exempt or {}
    head = git_reader(path, "HEAD")
    wanted = canon_files(root, "project")
    manifest, committed = fs_reader(path)(MANIFEST_REL), head(MANIFEST_REL)
    was = _json_object(committed)
    rels = [rel for rel, data in wanted.items()
            if _exemption(rel, exempt) is None and head(rel) != data]
    rels += [rel for rel in was.get("files", [])  # left canon, so sync removed it
             if rel not in wanted and _exemption(rel, exempt) is None]
    if _exemption(SETTINGS_REL, exempt) is None:
        have = _json_object(head(SETTINGS_REL))
        try:
            held = have == merge_settings(have, _json_object(manifest).get("settings", {}),
                                          was.get("settings", {}))
        except SyncError:  # committed in a shape that can hold nothing of canon's
            held = False
        if not held:
            rels.append(SETTINGS_REL)
    if committed != manifest:
        rels.append(MANIFEST_REL)
    return _status_lines(path, "--no-renames", "--ignored", "--", *rels) if rels else []


def sync_local(
    root: Path,
    name: str,
    path: Path,
    exempt: dict[str, str] | None = None,
    dry_run: bool = False,
    commit: bool = True,
    session_start: bool = False,
) -> Outcome:
    """Write canon into a project's own working tree: no fetch, no push, no PR.

    For a project that has no GitHub repository yet (the practice project), where
    `sync_project` cannot work because it opens a pull request. It plans with the
    same `make_plan` and writes with the same `apply_plan`, so the bytes are the ones
    a pull request would carry. It never runs a git command that talks to a remote.

    Refused (SyncRefusal, nothing written) when the checkout is not git, it has a
    git remote (plain `sync` opens the pull request there), its tree is not clean,
    HEAD is detached (when committing), a file canon would replace is not
    one an earlier sync wrote (the person's own file), `.gitignore` would keep a
    written file out of the commit, or git has no name and email (when committing).
    A project that already matches canon is not asked any of that. It is reported up to
    date, unless it has no remote and canon's content in some files is not committed
    (a commit that failed, or an earlier `commit=False`): with `commit` those are named
    and refused (SyncRefusal), and nothing is committed, because what else those files
    hold cannot be told apart; without, the outcome's note says so. With `commit` a write
    makes one local commit of exactly the files it wrote on the current branch; without,
    it leaves them for the person.
    """
    path = Path(path)
    if not (path / ".git").exists():
        raise SyncRefusal(f"{name}: {path} is not a git checkout")
    plan = make_plan(root, fs_reader(path), "project", exempt, session_start)
    out = Outcome(name, "up-to-date", _describe(plan))
    if plan.clean:
        # with a remote, what is committed there is the pull request's business
        left = [] if has_remote(path) else _uncommitted(root, path, exempt)
        if left and commit:
            ignored = any(line.startswith("!!") for line in left)
            raise SyncRefusal(
                f"{name}: canon is written here and is not committed, so this is not up to "
                "date. Nothing was written or committed now, since these files may hold "
                "changes of your own too. Check them, commit them there yourself, then run "
                "it again"
                + (" (git ignores the files marked !!: re-include them in .gitignore first)"
                   if ignored else "")
                + ":\n" + "\n".join(f"    {line}" for line in left))
        if left:
            out.note = "some of canon's files here are not committed"
        return out

    if has_remote(path):
        raise SyncRefusal(
            f"{name}: this checkout has a git remote, so canon reaches it by pull request: "
            f"run `watermill sync {name}`. --local is for a project with no remote; on a "
            "real project it would put a canon commit on your branch that no pull request "
            "and no CI ever checked.")
    dirty = _status_lines(path)
    if dirty:
        raise SyncRefusal(
            f"{name}: the working tree is not clean, so what this writes could not be told "
            "apart from your own changes. Commit or discard them, then run it again:\n"
            + "\n".join(f"    {line}" for line in dirty[:10])
            + ("\n    ..." if len(dirty) > 10 else ""))
    ours = plan.managed_files
    theirs = [c.rel for c in plan.changes
              if c.status == "changed" and c.rel not in ours
              and c.rel not in (SETTINGS_REL, MANIFEST_REL)]
    if theirs:
        raise SyncRefusal(
            f"{name}: these files exist and are not ones a sync wrote, so writing canon would "
            "overwrite your own work. Move or rename them, then run it again:\n"
            + "\n".join(f"    {rel}" for rel in theirs))
    ignored = gitignored(path, [c.rel for c in plan.changes if c.status != "removed"])
    if ignored:
        raise SyncRefusal(
            f"{name}: .gitignore would keep sync's own files out of the commit, leaving the "
            "project half-synced. Re-include them in the project's .gitignore, then run it "
            "again:\n" + "\n".join(f"    {rel}  <- {rule}" for rel, rule in ignored))
    if commit:
        if _git(path, "symbolic-ref", "--quiet", "HEAD", check=False) is None:
            raise SyncRefusal(
                f"{name}: HEAD is detached, so a commit would belong to no branch. Check out a "
                "branch, or pass --no-commit and commit the files yourself.")
        if _git(path, "var", "GIT_COMMITTER_IDENT", check=False) is None:
            raise SyncRefusal(
                f"{name}: git has no name and email here, so it cannot commit. Set them "
                "(git config user.name, git config user.email), or pass --no-commit and "
                "commit the files yourself.")
    if dry_run:
        out.state = "would-change"
        out.lines.append(
            "    would write these files into the working tree; no push, no pull request; "
            + ("one local commit" if commit else "no commit"))
        return out

    apply_plan(path, plan)
    out.state = "written"
    rels = [c.rel for c in plan.changes]
    if not commit:
        out.lines.append(f"    wrote {len(rels)} file(s), not committed: review `git status`, then "
                         "`git add` and `git commit` them. Nothing was pushed.")
        return out
    _git(path, "add", "-A", "--", *rels)
    _git(path, "commit", "-q", "-m",
         f"chore(sync): water-mill canon, local ({len(rels)} file(s))\n\n"
         "Written by `watermill sync --local`; no pull request. Edit the canon copy "
         "in water-mill, not these files.")
    branch = _git(path, "symbolic-ref", "--short", "HEAD").strip()
    sha = _git(path, "rev-parse", "--short", "HEAD").strip()
    out.lines.append(f"    committed {len(rels)} file(s) on {branch} as {sha}: one local commit. "
                     "Nothing was pushed and no pull request was opened.")
    return out


def has_remote(path: Path) -> bool:
    """True when `path` is a git checkout with at least one remote."""
    if not (Path(path) / ".git").exists():
        return False
    return bool((_git(Path(path), "remote", check=False) or "").strip())


def workshop_root() -> Path:
    return Path(os.environ.get("WATERMILL_WORKSHOP") or WORKSHOP_DEFAULT).expanduser()


def sync_workshop(root: Path, dry_run: bool = False) -> Outcome:
    """Write canon into the workshop folder directly. Laptop only."""
    if os.environ.get("CLAUDE_CODE_REMOTE") == "true":
        return Outcome("workshop", "skipped", [
            "    skipped: a cloud session cannot reach the workshop folder; "
            "run `watermill sync workshop` on the laptop"])
    ws = workshop_root()
    if not (ws / ".claude").is_dir():
        return Outcome("workshop", "skipped", [
            f"    skipped: {ws}/.claude does not exist on this machine; set "
            "WATERMILL_WORKSHOP if the workshop lives elsewhere"])
    plan = make_plan(root, fs_reader(ws), "workshop")
    out = Outcome("workshop", "up-to-date", _describe(plan))
    if plan.clean:
        return out
    if dry_run:
        out.state = "would-change"
        return out
    apply_plan(ws, plan)
    out.state = "written"
    return out


# -- drift (validate) --------------------------------------------------------


@dataclass(frozen=True)
class Drift:
    label: str
    differing: tuple[str, ...]
    exempt: tuple[tuple[str, str], ...] = ()
    missing: tuple[str, ...] = ()  # plain paths, the ones `differing` marks (missing)

    @property
    def clean(self) -> bool:
        return not self.differing


HOOK_FILE_RE = re.compile(r"\$\{?CLAUDE_PROJECT_DIR\}?/([^\s\"';&|<>()$]+)")


def missing_hook_files(target: Path) -> list[str]:
    """Files a hook command in the target's settings.json names under
    $CLAUDE_PROJECT_DIR that are not on disk (a hook on a missing script either
    blocks every call, exit 2, or silently guards nothing)."""
    raw = fs_reader(target)(SETTINGS_REL)
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        return []
    hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(hooks, dict):
        return []
    found: list[str] = []
    for groups in hooks.values():
        for group in groups if isinstance(groups, list) else []:
            entries = group.get("hooks") if isinstance(group, dict) else None
            for entry in entries if isinstance(entries, list) else []:
                command = entry.get("command") if isinstance(entry, dict) else None
                for rel in HOOK_FILE_RE.findall(command if isinstance(command, str) else ""):
                    if not (Path(target) / rel).exists() and rel not in found:
                        found.append(rel)
    return found


def check(root: Path, target: Path, label: str, kind: str = "project",
          exempt: dict[str, str] | None = None, session_start: bool = False) -> Drift:
    """Drift of a checked-out target against canon (the working tree, not a remote)."""
    plan = make_plan(root, fs_reader(target), kind, exempt, session_start)
    differing = tuple(
        c.rel if c.status != "new" else f"{c.rel} (missing)" for c in plan.changes
    )
    missing = tuple(c.rel for c in plan.changes if c.status == "new")
    return Drift(label, differing, tuple(plan.exempt), missing)


AI_DOC = "docs/AI.md"


def synced_names(root: Path) -> list[tuple[str, str]]:
    """(kind, name) of every crew agent and skill canon distributes to every target:
    each `canon/common/.claude/agents/<name>.md` and each directory under
    `canon/common/.claude/skills/`."""
    base = Path(root) / CANON_DIR / "common" / ".claude"
    agents = sorted(p.stem for p in (base / "agents").glob("*.md"))
    skills = sorted(p.name for p in (base / "skills").iterdir() if p.is_dir()) \
        if (base / "skills").is_dir() else []
    return [("agent", n) for n in agents] + [("skill", n) for n in skills]


def unmentioned_in_ai_doc(root: Path) -> list[str]:
    """`"<kind> <name>"` for each synced agent or skill that `docs/AI.md` does not mention.

    Mentioned means the name appears in the file as a whole token, case-insensitively: not
    as a piece of a longer name (`tdd` does not count because `tdd-loop` appears; letters,
    digits, `_` and `-` on either side make it part of another word). A missing
    `docs/AI.md` leaves everything unmentioned. Advisory: `watermill validate` prints it as
    a WARNING and its exit code does not change."""
    path = Path(root) / AI_DOC
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    return [
        f"{kind} {name}" for kind, name in synced_names(root)
        if not re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text, re.I)
    ]
