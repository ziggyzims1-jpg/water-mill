#!/usr/bin/env bash
# The SessionStart hook of a water-mill session: setup, then `bd prime`, as ONE
# JSON object on stdout.
#
# Why this exists. The hook used to be `bash cloud-setup.sh; bd prime
# --hook-json`. cloud-setup.sh prints the canon-drift report to stderr, and
# Claude Code never shows the stderr of a hook that exits 0 (to Claude or to the
# owner), so a drifted sibling was reported to nobody. Stdout is context for
# Claude only when it is one JSON object and nothing else, so the report cannot
# simply be echoed beside bd prime's JSON either. This wrapper runs the setup
# once, keeps its `canon drift:` lines and its `session setup:` lines (a failed
# bd install, `session setup: bd NOT INSTALLED (<cause>) ...`), runs bd prime,
# and prints bd prime's own object with those lines appended to
# hookSpecificOutput.additionalContext and, only when a project DIFFERS, the
# report did NOT RUN or bd was NOT INSTALLED, a systemMessage (the warning the
# owner is shown, headed "At session start:").
#
# It degrades to what the old command did, never to less:
#   * no report lines (setup did nothing, e.g. not a cloud session): bd prime's
#     stdout is printed byte for byte;
#   * bd prime fails or prints something that is not a JSON object: one object
#     carrying the report lines, with bd prime's text as context if it printed any;
#   * the merge itself fails (no python, bad bytes): bd prime's stdout, unchanged.
# It always exits 0 and writes nothing to stdout but that one object. Each step
# is bounded (`timeout`, where the machine has it) well inside the hook's 600 s:
# setup SESSION_START_SETUP_TIMEOUT (default 420), bd prime
# SESSION_START_PRIME_TIMEOUT (default 60), the merge SESSION_START_MERGE_TIMEOUT
# (default 10).
#
# A report that could not run says so in a `canon drift: NOT RUN` line (and so
# in the owner's warning), because silence reads exactly like "nothing to
# report": the setup stopped by its bound, the setup exiting non-zero before it
# printed any `canon drift:` line, a setup file that is not there, and arguments
# this script does not understand (a typo in the laptop's hook). A setup that
# exits 0 and prints no line (cloud-setup.sh off the cloud) is not one of them.
#
# Usage: session-start.sh [--setup <script>]
#   default setup: cloud-setup.sh beside this file. The laptop's hook (which
#   lives in the workshop's settings, outside this repo) passes
#   `--setup sync-factory.sh`; a bare name is looked up beside this file.

# The bd this hook starts (bd prime) must not send usage metrics or write
# ~/.config/bd either: the setup's own export dies with the setup process.
# bd's own switch; set for this hook's commands only.
BD_DISABLE_METRICS=1
export BD_DISABLE_METRICS

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" 2>/dev/null && pwd)"
SETUP="cloud-setup.sh"
ARG_NOTE=""
if [ "$#" -eq 2 ] && [ "$1" = "--setup" ] && [ -n "$2" ]; then
  SETUP="$2"
elif [ "$#" -ne 0 ]; then
  # Never silently: the laptop's hook with a typo would otherwise run the default
  # setup (a no-op off the cloud) and say nothing at all.
  ARG_NOTE="canon drift: NOT RUN as asked (session-start.sh takes no arguments or --setup <script>; got: $*); ran cloud-setup.sh instead"
fi
case "$SETUP" in /*) ;; *) SETUP="$HERE/$SETUP" ;; esac
SETUP_LIMIT="${SESSION_START_SETUP_TIMEOUT:-420}"
PRIME_LIMIT="${SESSION_START_PRIME_TIMEOUT:-60}"
MERGE_LIMIT="${SESSION_START_MERGE_TIMEOUT:-10}"

bounded() {
  local secs="$1"; shift
  if command -v timeout >/dev/null 2>&1; then timeout -k 5 "$secs" "$@"; else "$@"; fi
}

tmp="$(mktemp -d "${TMPDIR:-/tmp}/session-start.XXXXXX" 2>/dev/null)" \
  || tmp="$(mktemp -d /tmp/session-start.XXXXXX 2>/dev/null)" || tmp=""

if [ -z "$tmp" ]; then
  # No scratch space: the old command, exactly (setup's stdout kept off ours).
  bounded "$SETUP_LIMIT" bash "$SETUP" </dev/null >&2 2>&1
  bounded "$PRIME_LIMIT" bd prime --hook-json
  exit 0
fi
trap 'rm -rf "$tmp"' EXIT

# 1. Setup, once. Its stdout and stderr both go to stderr afterwards (stdout is
# ours), and its `canon drift:` and `session setup:` lines are kept for the merge.
bounded "$SETUP_LIMIT" bash "$SETUP" </dev/null >"$tmp/setup.out" 2>&1
setup_rc=$?
[ -s "$tmp/setup.out" ] && cat "$tmp/setup.out" >&2
grep -E '^(canon drift|session setup):' "$tmp/setup.out" >"$tmp/report.txt" 2>/dev/null || : >"$tmp/report.txt"
# A setup stopped by the bound may never have reached its report; silence there
# would read as "nothing to report", so say it did not run.
if [ "$setup_rc" -eq 124 ] || [ "$setup_rc" -eq 137 ]; then
  echo "canon drift: NOT RUN (session setup stopped after ${SETUP_LIMIT}s)" >>"$tmp/report.txt"
elif [ ! -f "$SETUP" ]; then
  echo "canon drift: NOT RUN (no session setup at $SETUP)" >>"$tmp/report.txt"
elif [ "$setup_rc" -ne 0 ] && ! grep -q '^canon drift:' "$tmp/report.txt"; then
  echo "canon drift: NOT RUN (session setup $(basename "$SETUP") exited $setup_rc before its report)" >>"$tmp/report.txt"
fi
[ -z "$ARG_NOTE" ] || echo "$ARG_NOTE" >>"$tmp/report.txt"

# 2. bd prime, as the old command ran it (stdin is the hook's own).
bounded "$PRIME_LIMIT" bd prime --hook-json >"$tmp/prime.out" 2>"$tmp/prime.err"
[ -s "$tmp/prime.err" ] && cat "$tmp/prime.err" >&2

# 3. Merge. Anything wrong here prints bd prime's output unchanged.
py=""
for cand in "$HERE/../.venv/bin/python" python3 python; do
  if command -v "$cand" >/dev/null 2>&1; then py="$cand"; break; fi
done
if [ -n "$py" ] && [ -s "$tmp/report.txt" ] \
   && bounded "$MERGE_LIMIT" "$py" "$HERE/session_start_merge.py" "$tmp/prime.out" "$tmp/report.txt" \
        >"$tmp/merged.out" 2>/dev/null \
   && [ -s "$tmp/merged.out" ]; then
  cat "$tmp/merged.out"
else
  cat "$tmp/prime.out" 2>/dev/null
fi
exit 0
