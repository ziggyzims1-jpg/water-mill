#!/usr/bin/env bash
# Keep the water-mill checkout fresh at session start.
#
# The context graph (knowledge/findings.jsonl), the crew agent definitions and
# these scripts all live in water-mill, and every other repo's agents read them
# through a sibling checkout. A checkout that is days behind means agents
# recall a stale graph and append to a file that will conflict on push.
#
# Fast-forward only, and only when it is safe: on main, clean tree, not
# mid-merge. Anything else is left exactly as it is.
#
# After the fast-forward it also prints `watermill review --lag` (landed beads
# with no finding) to stderr, so a stale graph is visible at session start. A
# refusal (exit 3, no findings file it can read) is printed too; if the command
# fails any other way, one `lag report: NOT RUN` line says so. It then prints
# `watermill drift` (canon drift per sibling checkout, and which registered
# projects were not checked), or one `canon drift: NOT RUN` line if it could not.
#
# This runs inside a SessionStart hook, so it must NEVER fail and NEVER print to
# stdout: `bd prime --hook-json` runs after it and its JSON must be the whole of
# stdout. Every exit is 0, stdout is discarded, and the one line it may write
# (on a successful update) goes to stderr. The pull is bounded by a timeout so a
# dead network or a slow iCloud-synced .git cannot hold the session.
#
# Usage: sync-factory.sh [water-mill dir]   (default: the checkout this lives in)

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." 2>/dev/null && pwd)" || exit 0
DIR="${1:-$HERE}"
LIMIT="${SYNC_FACTORY_TIMEOUT:-20}"

main() {
  [ -d "$DIR/.git" ] || return 0
  export GIT_TERMINAL_PROMPT=0
  local branch before after
  branch="$(git -C "$DIR" symbolic-ref --short -q HEAD)" || return 0
  [ "$branch" = "main" ] || return 0
  [ -z "$(git -C "$DIR" status --porcelain --untracked-files=no)" ] || return 0
  [ ! -e "$DIR/.git/MERGE_HEAD" ] && [ ! -d "$DIR/.git/rebase-merge" ] \
    && [ ! -d "$DIR/.git/rebase-apply" ] || return 0
  before="$(git -C "$DIR" rev-parse HEAD)" || return 0
  git -C "$DIR" pull --ff-only --quiet origin main 2>/dev/null || return 0
  after="$(git -C "$DIR" rev-parse HEAD)" || return 0
  [ "$before" = "$after" ] || echo "sync-factory: water-mill ${before:0:7} -> ${after:0:7}" >&2
}

# bin/watermill is `#!/usr/bin/env python3`, so on its own it runs under whatever
# python3 is first on PATH, which need not have the dependencies (CI's runner
# outside .venv, a machine whose system python never got PyYAML): every report
# here would then fail at each session start. Put the interpreter `make install`
# populates first, as the gate does; without a .venv the entry is inert.
wm() { PATH="$DIR/.venv/bin:$PATH" "$DIR/bin/watermill" "$@"; }

lag() {
  [ -x "$DIR/bin/watermill" ] || return 0
  local out rc=0
  out="$(wm review --lag 2>&1)" || rc=$?
  if [ "$rc" -ne 0 ] && [ "$rc" -ne 3 ]; then
    echo "lag report: NOT RUN (watermill review --lag exited $rc); run $DIR/bin/watermill review --lag by hand" >&2
    return 0
  fi
  [ -z "$out" ] || printf '%s\n' "$out" >&2
}

# Canon drift: `watermill drift` is local and quiet; one line per
# project whose synced files differ from canon, then one summary line saying how
# many checkouts were checked and which were absent. stderr, like the lag report.
# A report that could not run says so (`canon drift: NOT RUN`), because silence
# here reads exactly like "nothing to report".
drift() {
  if [ ! -x "$DIR/bin/watermill" ]; then
    echo "canon drift: NOT RUN (no $DIR/bin/watermill)" >&2
    return 0
  fi
  local out rc=0
  out="$(wm drift 2>/dev/null)" || rc=$?
  [ -z "$out" ] || printf '%s\n' "$out" >&2
  [ "$rc" -eq 0 ] || echo "canon drift: NOT RUN to the end (watermill drift exited $rc); run $DIR/bin/watermill drift by hand" >&2
  return 0
}

# bash has no portable `timeout` (macOS lacks it), so bound main with a watchdog.
# The worker runs in its own process group (set -m) so the watchdog kills git and
# its ssh/credential helpers with it; killing only the subshell orphans them. Its
# stderr goes to a file, not the hook's pipe, because an orphan holding that pipe
# open keeps the hook waiting however early this script exits.
log="$(mktemp "${TMPDIR:-/tmp}/sync-factory.XXXXXX" 2>/dev/null)" || log=/dev/null
set -m
{ main; lag; drift; } </dev/null >/dev/null 2>"$log" &
worker=$!
( sleep "$LIMIT"; kill -TERM -- "-$worker" ) </dev/null >/dev/null 2>&1 &
watchdog=$!
set +m
wait "$worker" >/dev/null 2>&1
{ kill -TERM -- "-$watchdog"; wait "$watchdog"; } >/dev/null 2>&1
if [ "$log" != /dev/null ]; then
  cat "$log" >&2 2>/dev/null
  # The watchdog may have stopped the worker before drift() said anything (a
  # hanging pull, lag or drift): say that the report did not run, never nothing.
  grep -q '^canon drift' "$log" 2>/dev/null \
    || echo "canon drift: NOT RUN (no report within sync-factory's ${LIMIT}s)" >&2
  rm -f "$log"
fi
exit 0
