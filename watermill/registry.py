"""The project registry: which repositories this factory drives.

A contract describes a project; the registry describes the *factory's*
relationship to it -- where it is checked out, whether it is currently enabled,
and where to find its contract if the project does not yet carry one.

That split is the whole reason there are two files. A contract belongs in the
target repository, so it travels with the code it describes and a change to the
project's gate arrives in the same commit as the change to its Makefile. The
registry belongs here, because which machine has which checkout is not a
property of the project at all.

Until a project carries its own `watermill.yaml`, the registry may point at a
contract vendored under `projects/`. That is how a repository gets driven before
anyone has changed a line in it -- the factory adapts to the project first, and
the contract migrates into the project once it has proven right.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .contract import CONTRACT_FILENAME, NOT_YAML_ERRORS, Contract, whole_number
from .errors import RegistryError

REGISTRY_FILENAME = "projects.yaml"
REGISTRY_VERSION = 1


def yaml_value(text: str) -> str:
    """`text` as the value of a registry key: as it is, or quoted when that is needed.

    As it is means that YAML, then `str()` as `Registry.parse` applies it, gives `text`
    back. A JSON string is a YAML double-quoted one. Not a promise that every `text` can
    be held: a caller that writes it loads the result and compares.
    """
    try:
        read = yaml.safe_load(f"key: {text}")
    except (yaml.YAMLError, *NOT_YAML_ERRORS):
        read = None
    if isinstance(read, dict) and str(read.get("key") or "") == text:
        return text
    return json.dumps(text, ensure_ascii=False)


def _sync_exempt(path, name, raw) -> dict:
    if raw is None:
        return {}
    if not isinstance(raw, dict) or not all(
        isinstance(k, str) and isinstance(v, str) and v.strip() for k, v in raw.items()
    ):
        raise RegistryError(
            f"{path}: {name}: sync_exempt must map a canon path glob to a non-empty reason"
        )
    return {k: v.strip() for k, v in raw.items()}


def _session_start_hook(path, name, raw) -> bool:
    if raw is None:
        return False
    if not isinstance(raw, bool):
        raise RegistryError(f"{path}: {name}: session_start_hook must be true or false")
    return raw


@dataclass(frozen=True)
class Project:
    """One registered target."""

    name: str
    path: Path
    contract_path: Path | None
    enabled: bool
    root: Path
    #: canon path glob -> reason; `watermill sync` skips these and validate reports them
    sync_exempt: dict = field(default_factory=dict)
    #: opt-in (default off): `watermill sync` also installs the session-start hook
    session_start_hook: bool = False

    @property
    def exists(self) -> bool:
        return self.path.is_dir()

    @property
    def is_git_repo(self) -> bool:
        return (self.path / ".git").exists()

    def resolve_contract_path(self) -> Path:
        """Where this project's contract lives.

        The project's own file wins over the vendored one. A repository that has
        adopted a contract is the authority on its own gate, and a stale copy
        under `projects/` silently overriding it is exactly the drift this
        precedence exists to prevent.
        """
        in_project = self.path / CONTRACT_FILENAME
        if in_project.is_file():
            return in_project
        if self.contract_path and self.contract_path.is_file():
            return self.contract_path
        raise RegistryError(
            f"{self.name}: no contract. Expected one at {in_project}, or a "
            f"vendored one named by the registry's `contract:` key."
        )

    def load_contract(self) -> Contract:
        contract = Contract.load(self.resolve_contract_path())
        if contract.name != self.name:
            raise RegistryError(
                f"registry calls this project {self.name!r} but its contract at "
                f"{contract.source} says {contract.name!r}. Refusing: the name is "
                "how a run, a log directory and a ledger entry are attributed."
            )
        return contract


@dataclass(frozen=True)
class Registry:
    """Every project this factory knows about."""

    projects: tuple[Project, ...]
    source: Path

    @classmethod
    def load(cls, root: Path) -> Registry:
        root = Path(root).resolve()
        path = root / REGISTRY_FILENAME
        if not path.is_file():
            raise RegistryError(
                f"no registry at {path}. Create one with: watermill add <name> <path>"
            )
        try:
            text = path.read_text(encoding="utf-8")
        except ValueError as exc:
            raise RegistryError(f"{path}: cannot be read as YAML: {exc}") from exc
        return cls.parse(text, root)

    @classmethod
    def parse(cls, text: str, root: Path) -> Registry:
        """What `text` loads as, were it the registry of the factory at `root`."""
        root = Path(root).resolve()
        path = root / REGISTRY_FILENAME
        try:
            raw = yaml.safe_load(text) or {}
        except yaml.YAMLError as exc:
            raise RegistryError(f"{path}: {exc}") from exc
        except NOT_YAML_ERRORS as exc:
            raise RegistryError(f"{path}: cannot be read as YAML: {exc}") from exc
        if not isinstance(raw, dict):
            raise RegistryError(f"{path}: expected a mapping at the top level")

        unknown = sorted(map(str, set(raw) - {"version", "projects"}))
        if unknown:
            raise RegistryError(f"{path}: unknown key(s) {', '.join(unknown)}")

        declared = raw.get("version", REGISTRY_VERSION)
        version = whole_number(declared)
        if version is None:
            raise RegistryError(f"{path}: version must be a whole number, got {declared!r}")
        if version != REGISTRY_VERSION:
            raise RegistryError(f"{path}: unsupported registry version {version}")

        entries = raw.get("projects") or []
        if not isinstance(entries, list):
            raise RegistryError(f"{path}: `projects` must be a list")

        projects: list[Project] = []
        seen: set[str] = set()
        for index, entry in enumerate(entries):
            if not isinstance(entry, dict):
                raise RegistryError(f"{path}: projects[{index}] must be a mapping")
            allowed = {"name", "path", "contract", "enabled", "sync_exempt",
                       "session_start_hook"}
            entry_unknown = sorted(map(str, set(entry) - allowed))
            if entry_unknown:
                raise RegistryError(
                    f"{path}: projects[{index}] unknown key(s) {', '.join(entry_unknown)}"
                )
            name = str(entry.get("name") or "").strip()
            if not name:
                raise RegistryError(f"{path}: projects[{index}] has no name")
            if name in seen:
                raise RegistryError(f"{path}: duplicate project {name!r}")
            seen.add(name)
            raw_path = str(entry.get("path") or "").strip()
            if not raw_path:
                raise RegistryError(f"{path}: {name} has no path")
            # Registry paths are relative to the factory root, so a checkout can
            # move as a unit without every entry needing an absolute rewrite.
            project_path = (root / raw_path).resolve() if not Path(raw_path).is_absolute() \
                else Path(raw_path).resolve()
            contract_raw = str(entry.get("contract") or "").strip()
            contract_path = (root / contract_raw).resolve() if contract_raw else None
            projects.append(
                Project(
                    name=name,
                    path=project_path,
                    contract_path=contract_path,
                    enabled=bool(entry.get("enabled", True)),
                    sync_exempt=_sync_exempt(path, name, entry.get("sync_exempt")),
                    session_start_hook=_session_start_hook(
                        path, name, entry.get("session_start_hook")),
                    root=root,
                )
            )
        return cls(projects=tuple(projects), source=path)

    def get(self, name: str) -> Project:
        for project in self.projects:
            if project.name == name:
                return project
        known = ", ".join(p.name for p in self.projects) or "none registered"
        raise RegistryError(f"unknown project {name!r}. Registered: {known}")

    @property
    def active(self) -> tuple[Project, ...]:
        return tuple(p for p in self.projects if p.enabled)
