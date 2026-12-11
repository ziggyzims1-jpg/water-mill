#!/usr/bin/env bash
# Make beads work, in EVERY sibling checkout, in a Claude Code cloud container.
#
# A cloud session starts from a clean clone: no `bd`, no beads database (it
# lives in Dolt, not in the clone), no .venv, and a GitHub proxy that rejects
# any push that is not a branch, so a `bd dolt push` (or a Dolt auto-push) to
# refs/dolt/data fails with 403.
#
# So here: install bd (pinned), and for water-mill and every sibling checkout
# that carries a .beads/ (your own projects, the cell template, a stamped
# cell...) build the local database from the
# tracked .beads/issues.jsonl (never from refs/dolt/data) with no Dolt remote,
# and force Dolt auto-push off for this container (BD_DOLT_AUTO_PUSH=false). No
# tracked file is changed or committed. Bead changes then travel as
# .beads/issues.jsonl commits on the session branch
# (`bd export -o .beads/issues.jsonl`), and the beads-sync workflow merges
# them into main. Finally `make install` for water-mill itself.
#
# Idempotent. Does nothing unless CLAUDE_CODE_REMOTE=true (or --force), so the
# SessionStart hook never touches a laptop's setup or sync config. Never pass
# --force on a laptop checkout: the script works on every sibling of the
# checkout it lives in (the workshop folder there) and imports each jsonl into
# that repo's live db. --force is for tests, which copy the script into a temp
# <parent>/water-mill/scripts/ first (tests/test_cloud_setup.py).
#
# The SessionStart hook only fires when the session's cwd is inside a repo that
# carries it. A routine's orchestrator starts in /home/user (not a repo), so
# the hook does NOT fire there: a routine orchestrator must run
# `bash <checkout>/water-mill/scripts/cloud-setup.sh` by hand, first.
#
# Each repo's bd prefix is derived from its own issue ids, never hard-coded.

set -euo pipefail

if [[ "${CLAUDE_CODE_REMOTE:-}" != "true" && "${1:-}" != "--force" ]]; then
  exit 0
fi

log() { echo "cloud-setup: $*" >&2; }

# Where water-mill and its siblings are. Normally this script runs from
# <checkout>/scripts/, so the checkout is one level up and the siblings are
# beside it. An environment's setup script may instead run a copy from anywhere
# (pasted into the setup box, or fetched to /tmp): there is then no checkout to
# derive from, and treating the copy's directory as water-mill made the first
# such session run `make -C / install` and die before Claude Code started
# (2026-10-27). So a copy that is not at <dir>/scripts/cloud-setup.sh scans
# CLOUD_SETUP_ROOT (default /home/user, where cloud sessions clone their repos).
SELF="${BASH_SOURCE[0]:-}"
HERE=""
if [[ -n "$SELF" && -f "$SELF" && "$(basename "$(dirname "$SELF")")" == scripts ]]; then
  HERE="$(cd "$(dirname "$SELF")/.." && pwd)"
fi
if [[ -n "$HERE" && -f "$HERE/scripts/cloud-setup.sh" ]]; then
  PARENT="$(dirname "$HERE")"
else
  PARENT="${CLOUD_SETUP_ROOT:-/home/user}"
  HERE=""
  # The factory is found by what it holds, not by what its folder is called: a
  # folder with both scripts/cloud-setup.sh and bin/watermill. A folder named
  # water-mill is tried first, on the one file it was always judged by, so a
  # setup that works today is unchanged; any other folder under the root that
  # holds both is taken when there is none (the first by name, and the log line
  # says which).
  is_factory() { [[ -f "$1/scripts/cloud-setup.sh" && -f "$1/bin/watermill" ]]; }
  if [[ -f "$PARENT/water-mill/scripts/cloud-setup.sh" ]]; then
    HERE="$PARENT/water-mill"
  else
    for cand in "$PARENT"/*/; do
      cand="${cand%/}"
      if is_factory "$cand"; then HERE="$cand"; break; fi
    done
  fi
  [[ -z "$HERE" || "$HERE" == "$PARENT/water-mill" ]] || log "found the factory by its files, in $HERE (its folder is not named water-mill)"
  log "not run from a water-mill checkout; scanning $PARENT for repos"
fi

# Pinned to the laptop's bd so the database schema and issues.jsonl format
# match; bd >= 1.2 also leaves Dolt auto-push off unless dolt.auto-push=true.
# 1.3 exports an issue's dependencies in another order than 1.2 and rekeys
# comment ids, so a pin behind the laptop makes each side rewrite the lines
# the other exported: move it in the same change that moves the laptop's bd.
BD_VERSION=1.3.4

# Container-only, and never written to a tracked config.yaml: the env var
# overrides that file. CLAUDE_ENV_FILE carries it into the session's later
# Bash commands.
export BD_DOLT_AUTO_PUSH=false
# bd 1.3.4 posts anonymous usage metrics to a third-party host by default and
# records the choice in ~/.config/bd/config.yaml (plus a metrics queue and a
# machine-id under ~/.beads). BD_DISABLE_METRICS=1 is bd's own switch: it stops
# both and writes nothing. Off for every bd this script starts AND, through
# CLAUDE_ENV_FILE, for every bd the session starts later (same file, same reason
# as BD_DOLT_AUTO_PUSH: a cloud container is this session's own; nobody's laptop
# settings are written).
# Not covered: a person's own bd outside such a session.
export BD_DISABLE_METRICS=1
if [[ -n "${CLAUDE_ENV_FILE:-}" ]]; then
  grep -qs '^export BD_DOLT_AUTO_PUSH=false$' "$CLAUDE_ENV_FILE" \
    || echo 'export BD_DOLT_AUTO_PUSH=false' >> "$CLAUDE_ENV_FILE"
  grep -qs '^export BD_DISABLE_METRICS=1$' "$CLAUDE_ENV_FILE" \
    || echo 'export BD_DISABLE_METRICS=1' >> "$CLAUDE_ENV_FILE"
else
  # Seen empty in a cloud Bash tool call: the setting then does not outlive
  # this script, so every later bd command needs it set on the command itself.
  log "CLAUDE_ENV_FILE is empty: BD_DOLT_AUTO_PUSH=false and BD_DISABLE_METRICS=1 are not carried into later commands; set them on every bd command (BD_DOLT_AUTO_PUSH=false BD_DISABLE_METRICS=1 bd ...)"
fi

bd_ok=true
if ! command -v bd >/dev/null 2>&1; then
  log "installing bd (@beads/bd@$BD_VERSION)"
  # The one install command (tests/test_bd_install_command.py pins it to the
  # workflow's), built once so the command run and the command printed for a
  # person cannot differ. --allow-scripts: a recent npm skips bd's postinstall,
  # which downloads the binary, unless allowed. env -u CI: that postinstall
  # downloads nothing when CI is set, and npm still exits 0.
  bd_install=(env -u CI npm install -g --allow-scripts=@beads/bd)
  bd_spec="@beads/bd@$BD_VERSION"
  # Quiet on success; on failure the cause is one log line AND one
  # `session setup:` line, because session-start.sh copies only lines with that
  # prefix or `canon drift:` into the session's context (stderr alone is never
  # seen from a hook that exits 0, and that includes `bd prime`'s own "command
  # not found"). The exit stays 0 and the steps that need no bd still run
  # (make install, the canon-drift report): a missing bd must not kill the
  # session's start, hide the reason, or silence the drift report.
  # The first or last non-blank line of a command's output, or "no output". A
  # bare `grep -v` exits 1 on empty input, which under pipefail and errexit
  # ended this script with exit 1 and no cause when npm failed silently.
  out_line() { local l; l="$(printf '%s\n' "$2" | sed '/^[[:space:]]*$/d' | "$1" -n 1)"; echo "${l:-no output}"; }
  bd_cause=""
  if ! command -v npm >/dev/null 2>&1; then
    bd_cause="npm is not installed"
  elif ! install_out="$("${bd_install[@]}" "$bd_spec" 2>&1)"; then
    bd_cause="npm install exited non-zero: $(out_line tail "$install_out")"
  else
    hash -r
    if ! got_out="$(bd --version 2>&1)"; then
      bd_cause="npm exited 0 but bd does not run ($(out_line head "$got_out")); its postinstall downloads the binary"
    else
      got="$(printf '%s\n' "$got_out" | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1 || true)"
      [[ "$got" == "$BD_VERSION" ]] \
        || log "installed bd ${got:-of unknown version}, pin is $BD_VERSION; using it as is"
    fi
  fi
  if [[ -n "$bd_cause" ]]; then
    bd_ok=false
    log "bd install failed: $bd_cause"
    echo "session setup: bd NOT INSTALLED ($bd_cause); bd prime and the crew need it; install it by hand: ${bd_install[*]} \"$bd_spec\"" >&2
  fi
else
  # Policy: a bd already on PATH is used as is, even when it is not the pin.
  # The container's existing database was built by that bd, and installing the
  # pin over it could strand that database on a schema the pin cannot read
  # (the first cloud run had bd 1.3.1 and a db it had built); the import below
  # reads JSONL either way. We say so on stderr instead of replacing it.
  have_bd="$(bd --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -1 || true)"
  [[ "$have_bd" == "$BD_VERSION" ]] \
    || log "using bd ${have_bd:-of unknown version} already on PATH (pin is $BD_VERSION); not reinstalling"
fi
# No `bd metrics off` here: it WRITES ~/.config/bd/config.yaml and a machine-id
# under ~/.beads (measured, bd 1.3.4), the very files the switch above keeps
# bd from writing, and `|| true` made it a step that cannot fail.

# The bd prefix of a repo: its issue ids are <prefix>-<suffix> where the suffix
# has no '-' (my-project-6wo.1 -> my-project). The most common
# prefix wins, so one stray id cannot move it. Falls back to the directory name
# when the jsonl has no issues yet. Only prefixes bd init accepts as a database
# name count (a letter or _, then letters, digits, _ or -): one project carried
# 103 my-project-* ids and 101 newer "My Project-*" ones (its laptop db's
# prefix), and bd init --prefix "My Project" fails, so without the filter two
# more laptop beads would leave its cloud db unbuilt.
derive_prefix() {
  local jsonl="$1/.beads/issues.jsonl" prefix=""
  if [[ -s "$jsonl" ]]; then
    prefix="$(sed -nE 's/^\{("_type":"issue",)?"id":"([^"]+)".*/\2/p' "$jsonl" \
      | sed -E 's/-[^-]*$//' | { grep -E '^[A-Za-z_][A-Za-z0-9_-]*$' || true; } | sort | uniq -c | sort -rn | head -1 \
      | sed -E 's/^[[:space:]]*[0-9]+ //')"
  fi
  echo "${prefix:-$(basename "$1")}"
}

setup_repo() {
  local repo="$1" name prefix head saved init_commit exclude path
  name="$(basename "$repo")"
  cd "$repo"
  prefix="$(derive_prefix "$repo")"

  chmod 700 .beads
  git config beads.role >/dev/null 2>&1 || git config beads.role maintainer

  if bd ready >/dev/null 2>&1; then
    log "$name: beads database present"
  else
    log "$name: building beads database from .beads/issues.jsonl (prefix $prefix)"
    # bd init bootstraps from refs/dolt/data when config.yaml has a sync.remote
    # or the git origin carries that ref, and wires that URL in as the
    # database's Dolt remote. So for the init only: hide sync.remote, blank the
    # origin URL for bd's git calls (GIT_CONFIG_* env, git >= 2.31; nothing is
    # written), and set dolt.local-only so no remote is wired. The database then
    # comes from issues.jsonl alone and has no Dolt remote to push to. The
    # tracked config.yaml is put back byte for byte. Both spellings are dropped,
    # nested (`sync:` then `  remote:`) and flat (`sync.remote:`), so the same
    # script serves either config.yaml.
    head="$(git rev-parse HEAD)"
    saved="$(mktemp)"
    cp .beads/config.yaml "$saved"
    sed -E -e '/^[[:space:]]+remote:/d' -e '/^sync\.remote:/d' "$saved" > .beads/config.yaml
    BD_DOLT_LOCAL_ONLY=true GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=remote.origin.url GIT_CONFIG_VALUE_0= \
      bd init --prefix "$prefix" --non-interactive --skip-hooks --skip-agents --quiet >/dev/null 2>&1 \
      || log "$name: bd init failed"
    cp "$saved" .beads/config.yaml
    rm -f "$saved"
    # bd init also commits onto the current branch (.gitignore lines, an empty
    # .beads/interactions.jsonl, its config.yaml rewrite), which would ride
    # along on the session's pushes. Drop exactly that commit: paths it changed
    # go back to their committed state; paths it added stay on disk, excluded
    # from git.
    if [[ "$(git rev-parse HEAD)" != "$head" ]]; then
      if [[ "$(git rev-parse HEAD~1)" == "$head" && "$(git log -1 --format=%s)" == "bd init:"* ]]; then
        init_commit="$(git rev-parse HEAD)"
        git reset -q "$head"
        exclude="$(git rev-parse --git-path info/exclude)"
        mkdir -p "$(dirname "$exclude")"
        while IFS= read -r path; do
          if git cat-file -e "$head:$path" 2>/dev/null; then
            git checkout -q "$head" -- "$path"
          else
            grep -qsxF "/$path" "$exclude" || echo "/$path" >> "$exclude"
          fi
        done < <(git diff --name-only "$head" "$init_commit")
      else
        log "$name: HEAD moved during bd init and it is not bd init's own commit; check git log"
      fi
    fi
  fi

  # Always (db built above or already present): make the database match the
  # checked-out .beads/issues.jsonl. A container can ship a database older than
  # HEAD's jsonl (first cloud run: 27 issues vs 29, and `bd show` said "not
  # found"). Import is an upsert, so running it every time is idempotent. The
  # explicit path matters: a bare `bd import` reads the configurable import
  # location, not necessarily this file.
  if [[ -f .beads/issues.jsonl ]]; then
    bd import .beads/issues.jsonl >/dev/null 2>&1 || log "$name: bd import failed"
  fi
}

# Without bd there is no database to build: say so once instead of a failure per repo.
[[ "$bd_ok" == true ]] || log "no bd: beads databases not built; run this again once bd is installed"
for repo in "$PARENT"/*/; do
  [[ "$bd_ok" == true ]] || break
  repo="${repo%/}"
  [[ -d "$repo/.beads" && -e "$repo/.git" ]] || continue
  # One repo failing must not leave the others without beads. errexit is
  # switched off around the subshell and back on inside it: bash ignores set -e
  # in anything run under || or if, so `( setup_repo ) || log` would carry on
  # past a failed step and never report the failure.
  set +e
  ( set -e; setup_repo "$repo" )
  rc=$?
  set -e
  (( rc == 0 )) || log "$(basename "$repo"): setup failed; run it by hand in $repo"
done

# A failure here is reported, not fatal: the environment runs this before Claude
# Code starts, and a non-zero exit kills the whole session over a venv that
# `make verify`'s guard will name anyway, exactly as a failed bd install does
# (which skips only the beads databases above).
if [[ -z "$HERE" ]]; then
  log "no water-mill checkout under $PARENT; skipping its make install"
elif [[ ! -x "$HERE/.venv/bin/python" ]]; then
  log "water-mill: make install"
  make -C "$HERE" install >/dev/null || log "water-mill: make install failed; run it by hand in $HERE"
fi

# Canon drift, the last thing before "done": nothing else says
# a sibling's synced files fell behind canon until somebody runs validate by hand.
# Local and quiet (`watermill drift`), to stderr like every line here (stdout
# belongs to `bd prime --hook-json`), bounded, and never allowed to fail the
# setup. A report that could not run says so in one `canon drift: NOT RUN` line,
# because silence here reads exactly like "nothing to report".
if [[ -n "$HERE" ]]; then
  if [[ -x "$HERE/bin/watermill" ]]; then
    limit=()
    command -v timeout >/dev/null 2>&1 && limit=(timeout "${CLOUD_SETUP_DRIFT_TIMEOUT:-30}")
    drift_rc=0
    # ${limit[@]+...}: an empty array is unbound under `set -u` in bash < 4.4.
    # .venv/bin first on PATH: bin/watermill is `#!/usr/bin/env python3`, and the
    # python3 that comes first otherwise need not have PyYAML; the venv made just
    # above does (the same launch as sync-factory.sh's wm()).
    drift_out="$(PATH="$HERE/.venv/bin:$PATH" ${limit[@]+"${limit[@]}"} "$HERE/bin/watermill" drift 2>/dev/null </dev/null)" \
      || drift_rc=$?
    [[ -z "$drift_out" ]] || printf '%s\n' "$drift_out" >&2
    (( drift_rc == 0 )) || echo "canon drift: NOT RUN to the end (watermill drift exited $drift_rc); run $HERE/bin/watermill drift by hand" >&2
  else
    echo "canon drift: NOT RUN (no $HERE/bin/watermill)" >&2
  fi
fi

log "done (after bead writes: bd export -o .beads/issues.jsonl, commit, push the session branch)"
