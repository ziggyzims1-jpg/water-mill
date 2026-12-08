#!/usr/bin/env bash
# The one command a newcomer runs first, in a fresh copy of the factory.
#
# NOT `watermill init`: that writes a starter contract into a PROJECT. This
# prepares the FACTORY folder it lives in, once, and offers a practice project.
#
#   1. checks what is needed and says plainly what is missing (installs nothing),
#   2. makes the folder a git repository if it is not one (a plain download),
#   3. `make install`, then `make verify`, stopping with the gate's own output
#      when it is red,
#   4. offers the practice project: scripts/make-example.sh ../example, then
#      `watermill add example ../example --no-sync`, `watermill doctor example
#      --gate`, and an explanation of the one red line `watermill validate`
#      shows until the project is synced,
#   5. prints what to do next, in three lines.
#
# Exit codes: 0 everything passed; 3 a prerequisite is missing and NOTHING was
# changed (a refusal); 1 a step failed part-way (work was attempted); 2 bad
# arguments (nothing changed). A cron wrapper can tell 3 from 1.
#
# Safe to run twice: each step checks before it acts, and a second run changes
# nothing that git tracks (`watermill doctor --gate` rewrites its log of the
# example's gate under runs/, which git ignores). It never runs `bd init` in the factory, and it writes nothing outside
# this folder but the practice project it was asked for (and a temporary log it
# removes). It uses no network of its own: `make install` is the only step that
# does, and it is skipped when the environment is already there.
#
# GNU Make: the Makefile refuses a make older than 3.82 (macOS ships 3.81). This
# script takes `gmake` when it is a good GNU Make and `make` otherwise, says
# which, and prints that name wherever it tells a person to type a make command.
#
# Written for macOS's bash 3.2 as well as Linux: no arrays, no associative
# arrays, no mapfile, no case-changing expansions, and only tool flags that BSD
# and GNU tools share. tests/test_init_script_static.py scans for the rest.
#
# Environment (for tests): INIT_BD names the bd command (default `bd`).

set -u

say() { printf 'init: %s\n' "$*"; }
err() { printf 'init: %s\n' "$*" >&2; }

usage() {
  cat <<'EOF'
usage: scripts/init.sh [--example | --no-example] [--agent NAME]

First-run setup of this factory folder. Not `watermill init`, which writes a
starter contract into a project. Run it once, from a fresh copy; running it
again changes nothing.

  --example      make the practice project at ../example and register it
  --no-example   do not; with neither flag it asks when a person is at the
                 keyboard and skips it otherwise
  --agent NAME   the agent you will use: claude (the default) or codex. For
                 codex it also prints the Codex steps docs/CODEX.md describes,
                 each with that page's evidence label, and runs none of them.
                 Any other NAME is only looked for on PATH.

Exit 0: everything passed. 3: a prerequisite is missing, nothing was changed.
1: a step failed part-way. 2: bad arguments.
EOF
}

WANT_EXAMPLE=ask
AGENT=claude
while [ "$#" -gt 0 ]; do
  case "$1" in
    --example) WANT_EXAMPLE=yes ;;
    --no-example) WANT_EXAMPLE=no ;;
    --agent)
      if [ "$#" -lt 2 ]; then usage >&2; exit 2; fi
      AGENT="$2"; shift ;;
    --agent=*) AGENT="${1#--agent=}" ;;
    -h|--help) usage; exit 0 ;;
    *) err "unknown argument: $1"; usage >&2; exit 2 ;;
  esac
  shift
done
case "$AGENT" in
  ''|*[!A-Za-z0-9._-]*) err "--agent takes a command name such as claude or codex, not '$AGENT'"; exit 2 ;;
esac

# -- where the factory is ------------------------------------------------------

here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)" || { err "cannot find the factory folder"; exit 3; }
cd "$here" || exit 3
for f in bin/watermill Makefile requirements.txt scripts/make-example.sh; do
  if [ ! -f "$f" ]; then
    err "refused: $here does not look like the factory (no $f); nothing was changed"
    exit 3
  fi
done

BD="${INIT_BD:-bd}"
PY="${PYTHON:-python3}"
EXAMPLE="../example"
VENV_PY=".venv/bin/python"

LOG="$(mktemp "${TMPDIR:-/tmp}/init.XXXXXX")" || { err "cannot make a temporary file"; exit 3; }
trap 'rm -f "$LOG"' EXIT

problems=""        # a line per missing prerequisite, with the fix
add_problem() { problems="${problems}  - $1
"; }
say "first run in $here"

# -- 1. prerequisites: look at everything, change nothing ------------------------

say "checking what is needed:"

# git
if command -v git >/dev/null 2>&1; then
  say "  ok    git $(git --version 2>/dev/null | sed -n '1s/^git version //p')"
else
  say "  MISSING  git"
  add_problem "git is not installed. Install it from your system's package manager, then run this again."
fi

# python 3.11 or newer
if command -v "$PY" >/dev/null 2>&1; then
  pyver="$("$PY" -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])' 2>/dev/null)"
  if "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' >/dev/null 2>&1; then
    say "  ok    $PY $pyver (needs 3.11 or newer)"
  else
    say "  MISSING  $PY is ${pyver:-of unknown version}, which is too old"
    add_problem "Python 3.11 or newer is needed and $PY is ${pyver:-of unknown version}. Install a newer Python (on a Mac: brew install python), then run this again."
  fi
else
  say "  MISSING  $PY"
  add_problem "$PY is not installed. Install Python 3.11 or newer, then run this again."
fi

# GNU Make 3.82 or newer: the first good one of gmake, make.
make_version() {  # the GNU Make version a command prints, or nothing
  "$1" --version 2>/dev/null | sed -n '1s/^GNU Make \([0-9][0-9.]*\).*/\1/p'
}
make_is_new_enough() {  # 3.82 or newer, compared in portable shell
  local major rest minor
  major="${1%%.*}"
  case "$1" in *.*) rest="${1#*.}" ;; *) rest="" ;; esac
  minor="${rest%%[!0-9]*}"
  case "$major" in ''|*[!0-9]*) return 1 ;; esac
  case "$minor" in ''|*[!0-9]*) minor=0 ;; esac
  [ "$major" -gt 3 ] && return 0
  [ "$major" -eq 3 ] && [ "$minor" -ge 82 ]
}
MK=""
MKVER=""
old_makes=""
for cand in gmake make; do
  if command -v "$cand" >/dev/null 2>&1; then
    v="$(make_version "$cand")"
    if [ -n "$v" ] && make_is_new_enough "$v"; then
      MK="$cand"; MKVER="$v"
      break
    fi
    old_makes="${old_makes} $cand(${v:-not GNU Make})"
  fi
done
if [ -n "$MK" ]; then
  say "  ok    $MK $MKVER (needs GNU Make 3.82 or newer; this is the make it will run)"
else
  say "  MISSING  GNU Make 3.82 or newer${old_makes:+ (found:$old_makes)}"
  add_problem "GNU Make 3.82 or newer is needed${old_makes:+ and what is here is$old_makes}. The Makefile refuses an older one, because it would run the checks without their safety flags. On a Mac run: brew install make"
fi

# bd, against the version this starter pins (one source: scripts/cloud-setup.sh)
pin=""
if [ -f scripts/cloud-setup.sh ]; then
  pin="$(sed -n 's/^BD_VERSION=\([0-9][0-9.]*\).*/\1/p' scripts/cloud-setup.sh | head -1)"
fi
if command -v "$BD" >/dev/null 2>&1; then
  have_bd="$("$BD" --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -1)"
  if [ -z "$pin" ]; then
    say "  ok    bd ${have_bd:-of unknown version} (the pinned version could not be read from scripts/cloud-setup.sh)"
  elif [ "$have_bd" = "$pin" ]; then
    say "  ok    bd $have_bd (the pinned version)"
  else
    say "  warn  bd ${have_bd:-of unknown version}; this starter pins $pin. It is used as it is, not replaced."
  fi
else
  say "  MISSING  bd (the task list tool)"
  add_problem "bd is not installed. Without it the factory's own tests skip and a green result would not mean they passed. Install it yourself, for example: npm install -g \"@beads/bd@${pin:-<pinned version>}\" (this script never installs it), then run this again."
fi

# Not needed by this script's own steps: reported, never fatal.
if command -v gh >/dev/null 2>&1; then
  if gh auth token >/dev/null 2>&1; then
    say "  ok    gh, with a login on this computer (not checked against GitHub: that needs the network)"
  else
    say "  warn  gh is installed and no login was found. Run: gh auth login. The crew needs it; this script does not."
  fi
else
  say "  warn  gh is not installed. The crew needs it for pull requests; this script does not."
fi
if command -v "$AGENT" >/dev/null 2>&1; then
  say "  ok    $AGENT is on PATH"
else
  say "  warn  $AGENT is not on PATH. This script does not need it; the agent you work in does."
fi
case "$(basename "$here")" in
  water-mill) ;;
  *) say "  warn  this folder is named $(basename "$here"), not water-mill. The crew's agents look for the factory at ../water-mill beside each project." ;;
esac

# The practice project: decide now, so that a refusal changes nothing.
if [ "$WANT_EXAMPLE" = ask ]; then
  if [ -t 0 ]; then
    printf 'init: make the practice project at %s and register it? [Y/n] ' "$EXAMPLE"
    read -r answer || answer=n
    case "$answer" in ''|y|Y|yes|Yes|YES) WANT_EXAMPLE=yes ;; *) WANT_EXAMPLE=no ;; esac
  else
    WANT_EXAMPLE=no
    say "  note  no practice project (not at a keyboard); run again with --example to make one"
  fi
fi
example_state=none   # none | new | made (the folder holds the practice project already)
if [ "$WANT_EXAMPLE" = yes ]; then
  if [ -e "$EXAMPLE" ] && [ ! -d "$EXAMPLE" ]; then
    add_problem "$EXAMPLE exists and is not a directory. Move it, or run with --no-example."
  elif [ -d "$EXAMPLE" ] && [ -n "$(ls -A "$EXAMPLE" 2>/dev/null)" ]; then
    if [ -f "$EXAMPLE/watermill.yaml" ] && grep -q '^name: example$' "$EXAMPLE/watermill.yaml" 2>/dev/null; then
      example_state=made
    else
      add_problem "$EXAMPLE is not empty and is not the practice project. Name nothing there, or run with --no-example."
    fi
  else
    example_state=new
  fi
fi

if [ -n "$problems" ]; then
  err "refused: nothing was changed. Fix these, then run this again:"
  printf '%s' "$problems" >&2
  exit 3
fi

# -- 2. a git repository ---------------------------------------------------------

if [ -e .git ]; then
  say "git: this folder is already a repository; left as it is"
else
  outer="$(git rev-parse --show-toplevel 2>/dev/null || true)"
  if [ -n "$outer" ]; then
    say "git: this folder sits inside another repository ($outer); it gets its own"
  fi
  if ! git init -q >"$LOG" 2>&1 || ! git symbolic-ref HEAD refs/heads/main >>"$LOG" 2>&1 || ! git add -A >>"$LOG" 2>&1; then
    cat "$LOG"
    err "failed part-way at: making this folder a git repository"
    exit 1
  fi
  say "git: this was a plain download, not a repository, so it is one now (branch main, every file staged)"
  # Some of the factory's own tests need a repository; none needs a commit. A
  # commit needs a name and an email: use the person's, never invent one.
  if [ -n "$(git config user.name 2>/dev/null)" ] && [ -n "$(git config user.email 2>/dev/null)" ]; then
    if git commit -q -m "Start from the Water Mill starter" >"$LOG" 2>&1; then
      say "git: committed it as \"Start from the Water Mill starter\""
    else
      cat "$LOG"
      err "failed part-way at: the first commit"
      exit 1
    fi
  else
    say "git: not committed, because git has no name and email set here. To commit later: git config user.name ...; git config user.email ...; git commit -m \"Start from the Water Mill starter\""
  fi
fi

# -- 3. install, then the gate ---------------------------------------------------

run_logged() {  # run_logged <label> <command...>: quiet on success, the output on failure
  local label="$1"
  shift
  if "$@" >"$LOG" 2>&1; then
    return 0
  fi
  cat "$LOG"
  err "failed part-way at: $label ($*)"
  return 1
}

if [ -x "$VENV_PY" ] && "$VENV_PY" -c 'import yaml, pytest' >/dev/null 2>&1 && [ -x .venv/bin/ruff ]; then
  say "install: .venv is already there and complete; not reinstalling ($MK install refreshes it)"
else
  say "install: $MK install (builds .venv; this is the one step that uses the network)"
  run_logged "install" "$MK" install || exit 1
  say "install: done"
fi

say "gate: $MK verify (a guard, the linter, then the full suite; a few minutes)"
if "$MK" verify >"$LOG" 2>&1; then
  tail -n 3 "$LOG" | sed '/^[[:space:]]*$/d; s/^/init:   /'
  say "gate: green"
else
  cat "$LOG"
  err "failed part-way at: the gate ($MK verify) is red. Its output is above. Nothing after it was run."
  exit 1
fi

# -- 4. the practice project -----------------------------------------------------

WM="$VENV_PY bin/watermill"
registered() { $WM projects 2>/dev/null | grep -qx 'example'; }

if [ "$WANT_EXAMPLE" = yes ]; then
  if [ "$example_state" = new ]; then
    say "example: scripts/make-example.sh $EXAMPLE"
    if MAKE_EXAMPLE_BD="$BD" bash scripts/make-example.sh "$EXAMPLE" >"$LOG" 2>&1; then
      grep -v 'make-example: next:' "$LOG" | sed '/^[[:space:]]*$/d; s/^/init:   /' | tail -n 3
    else
      cat "$LOG"
      err "failed part-way at: scripts/make-example.sh $EXAMPLE (it may have left a partial $EXAMPLE; delete it and run again)"
      exit 1
    fi
  else
    say "example: $EXAMPLE is already the practice project; not rewritten"
  fi
  if registered; then
    say "example: already registered"
  else
    run_logged "registering the practice project" $WM add example "$EXAMPLE" --no-sync || exit 1
    say "example: registered (watermill add example $EXAMPLE --no-sync)"
  fi
  # validate exits 1 until the project is synced: that is the line explained
  # below, so its exit code is not a failure here.
  $WM validate example >"$LOG" 2>&1
  say "example: watermill validate example says:"
  while IFS= read -r line; do
    case "$line" in
      *"synced files DIFFER"*) printf 'init:   %.110s ...\n' "$line" ;;
      *) printf 'init:   %s\n' "$line" ;;
    esac
  done <"$LOG"
  say "example: the DIFFER line is expected and is the only red one. The example has no crew files yet: they"
  say "example: arrive when it is on GitHub and \`watermill sync example\` has run and its pull request is merged."
  say "example: the check that matters on a first run is the next one, watermill doctor example --gate:"
  if $WM doctor example --gate >"$LOG" 2>&1; then
    sed '/^[[:space:]]*$/d; s/^/init:   /' "$LOG"
    say "example: doctor passed"
  else
    cat "$LOG"
    err "failed part-way at: watermill doctor example --gate. The factory runs \`make verify\` in the example from your PATH."
    if [ "$MK" != make ]; then
      pathmake="$(make_version make)"
      err "the make on your PATH is ${pathmake:-not GNU Make}, not $MK. The example's Makefile has no version refusal, but that was not measured on a real 3.81; if make is missing from PATH, put the folder \`brew info make\` names first on it."
    fi
    exit 1
  fi
fi

# -- Codex, when asked: print, with the evidence labels of docs/CODEX.md ----------

if [ "$AGENT" = codex ]; then
  say "codex: nothing in this starter has been run in Codex (docs/CODEX.md). This script runs none of these steps."
  say "codex: bd's Codex files (docs/CODEX.md section 2.1, observed with bd 1.3.4 on 2026-12-08; whether Codex then loads them: to be tried):"
  say "codex:   $BD init --prefix water-mill --skip-hooks --skip-agents     (never plain bd init in the factory)"
  say "codex:   $BD setup codex"
  say "codex:   not run here: measured on 2026-12-08, bd init created .config and .dolt in the home folder, outside this one."
  say "codex: trust (docs/CODEX.md section 4, the help text of codex exec --trust [help]; to be tried): it saves trust for"
  say "codex:   a project and more than hooks depend on it. Do it yourself, in Codex, and read the prompt first."
  say "codex: then docs/CODEX.md section 7, the checklist: every step is unrun. Say what you saw."
fi

# -- 5. what next ----------------------------------------------------------------

say "done."
say "next: read docs/START-HERE.md, from section 4 (your first bead through the crew); section 3 explains each step above."
if [ "$WANT_EXAMPLE" = yes ]; then
  say "next: a crew run needs a GitHub repository for the example (gh repo create is yours to run), then ./bin/watermill sync example."
else
  say "next: for a project of your own, docs/START-HERE.md section 7; to practise first, run this again with --example."
fi
say "next: after any change to the factory itself, run $MK verify."
exit 0
