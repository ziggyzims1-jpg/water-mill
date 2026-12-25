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
#      `watermill add example ../example --no-sync`, `watermill sync example
#      --local` (the crew and the skills written into the example, one local
#      commit, no remote, no pull request), `watermill validate example` and
#      `watermill doctor example --gate`, all of which must then pass,
#   5. with --codex-setup only, performs bd's Codex setup in this folder (see
#      below),
#   6. prints what to do next, in three lines.
#
# Exit codes: 0 everything passed; 3 a prerequisite is missing and NOTHING was
# changed (a refusal); 1 a step failed part-way (work was attempted); 2 bad
# arguments (nothing changed). A cron wrapper can tell 3 from 1.
#
# Safe to run twice: each step checks before it acts, and a second run changes
# nothing that git tracks (`watermill doctor --gate` rewrites its log of the
# example's gate under runs/, which git ignores). It never runs plain `bd init`
# in the factory, and runs the two bd commands of --codex-setup only when asked.
#
# --codex-setup is the one flag that performs bd's Codex setup here, after the
# gate has passed: `bd init --prefix water-mill --skip-hooks --skip-agents`, then
# `bd setup codex`, both with BD_DISABLE_METRICS=1. Never plain `bd init`: it
# adds a second session-start hook and the gate goes red (observed). Everything
# it needs is checked in step 1 (a .beads that is not a folder: exit 3); a
# .beads/ folder already here is a task list, and bd init is not run over it.
# What bd writes and what a second run changes, measured with bd 1.3.4, are in
# --help and docs/CODEX.md section 2.1, the one place they are kept. This
# script commits nothing itself, and trusting the project stays the person's.
#
# What it writes outside this folder, measured with bd 1.3.4 and an empty home
# folder (tests/instance/test_init_script.py pins it): the practice project at
# ../example when asked; in the home folder, pip's download cache (~/.cache/pip,
# written by `make install`) and bd's ~/.dolt/config_global.json (written by the
# `bd init` that make-example.sh runs in the example, and by the one that
# --codex-setup runs here: the same file); and a temporary log it removes.
# Nothing else.
#
# Network: `make install` is the only step that uses it, and it is skipped when
# the environment is already there. bd sends usage metrics by default, so this
# script sets BD_DISABLE_METRICS=1 for every command it runs (bd's own switch,
# named in its changelog). Without it, a first bd command posts to bd's metrics
# host and records the choice in ~/.config/bd/config.yaml; with it, measured, it
# does neither. It changes nothing in bd's settings for later commands.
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
usage: scripts/init.sh [--example | --no-example] [--agent NAME] [--codex-setup]

First-run setup of this factory folder. Not `watermill init`, which writes a
starter contract into a project. Run it once, from a fresh copy; running it
again changes nothing.

Run it in your own copy of the starter, in a folder named water-mill, not in
the original: README.md, "Make your own copy", says how to make one.

  --example      make the practice project at ../example and register it.
                 Needs the --agent command on PATH (claude unless you say
                 otherwise): the project's last check, watermill doctor,
                 looks for it and refuses without it (exit 3 here, nothing
                 changed). With only Codex installed, use
                 `--agent codex --example`
  --no-example   do not; with neither flag it asks when a person is at the
                 keyboard and the --agent command is on PATH, and skips it
                 otherwise
  --agent NAME   the command of the agent you will use: claude (the
                 default), codex, or any other command name. It is the
                 command the practice project's check looks for on PATH (that
                 check never runs it). For codex it also PRINTS the Codex
                 steps docs/CODEX.md describes, each with that page's
                 evidence label. It performs none of them (--codex-setup
                 does): nobody has run them in Codex, `bd setup codex` edits
                 AGENTS.md, and trust is a choice Codex asks you for. Any
                 other NAME is only looked for on PATH.
  --codex-setup  after the gate has passed, run bd's Codex setup in this
                 folder: `bd init --prefix water-mill --skip-hooks
                 --skip-agents`, then `bd setup codex`. Off by default; never
                 plain `bd init`. It writes .beads/ and lines in .gitignore,
                 .codex/ and .agents/skills/beads/ (generated by bd) and
                 changes one line of AGENTS.md; bd commits its own files when
                 git has a name and email, this script commits nothing. If
                 .beads/ is already a folder, `bd init` is not run over it.
                 Trusting the project in Codex stays yours. Run again, it
                 changes nothing more. Nobody has run Codex on the result.

Exit 0: everything passed. 3: a prerequisite is missing, nothing was changed.
1: a step failed part-way. 2: bad arguments.

Outside this folder it writes ../example (when asked) and, in your home
folder, pip's cache and bd's ~/.dolt/config_global.json (also with
--codex-setup). bd's usage metrics are off for the commands it runs
(BD_DISABLE_METRICS=1).
EOF
}

WANT_EXAMPLE=ask
AGENT=claude
AGENT_GIVEN=no
CODEX_SETUP=no
while [ "$#" -gt 0 ]; do
  case "$1" in
    --example) WANT_EXAMPLE=yes ;;
    --no-example) WANT_EXAMPLE=no ;;
    --agent)
      if [ "$#" -lt 2 ]; then usage >&2; exit 2; fi
      AGENT="$2"; AGENT_GIVEN=yes; shift ;;
    --agent=*) AGENT="${1#--agent=}"; AGENT_GIVEN=yes ;;
    --codex-setup) CODEX_SETUP=yes ;;
    -h|--help) usage; exit 0 ;;
    *) err "unknown argument: $1"; usage >&2; exit 2 ;;
  esac
  shift
done
case "$AGENT" in
  ''|*[!A-Za-z0-9._-]*) err "--agent takes a command name such as claude or codex, not '$AGENT'"; exit 2 ;;
esac

# -- where the factory is ------------------------------------------------------

here="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)" || { err "cannot find the factory folder"; exit 3; }
cd "$here" || exit 3
for f in bin/watermill Makefile requirements.txt scripts/make-example.sh; do
  if [ ! -f "$f" ]; then
    err "refused: $here does not look like the factory (no $f); nothing was changed"
    exit 3
  fi
done

BD="${INIT_BD:-bd}"
PY="${PYTHON:-python3}"
# bd's own switch for its usage metrics (see the header): no network call from
# bd, and nothing recorded in ~/.config/bd, for any command this script starts.
BD_DISABLE_METRICS=1
export BD_DISABLE_METRICS
EXAMPLE="../example"
VENV_PY=".venv/bin/python"

LOG="$(mktemp "${TMPDIR:-/tmp}/init.XXXXXX")" || { err "cannot make a temporary file"; exit 3; }
trap 'rm -f "$LOG"' EXIT

problems=""        # a line per missing prerequisite, with the fix
add_problem() { problems="${problems}  - $1
"; }
say "first run in $here"
say "work in your own copy of the starter, not the original: README.md, \"Make your own copy\""

# -- 1. prerequisites: look at everything, change nothing ------------------------

say "checking what is needed:"

# A tool counts as present only when it runs: on a Mac without the Command Line
# Tools, /usr/bin/git and /usr/bin/python3 are stubs that are on PATH and fail.
STUB_FIX="On a Mac, /usr/bin/git and /usr/bin/python3 are placeholders until the Command Line Tools are installed: run xcode-select --install"

# git
if git --version >/dev/null 2>&1; then
  say "  ok    git $(git --version 2>/dev/null | sed -n '1s/^git version //p')"
elif command -v git >/dev/null 2>&1; then
  say "  MISSING  git (it is on PATH and does not run)"
  add_problem "git is on PATH but 'git --version' fails. $STUB_FIX. Elsewhere, reinstall git. Then run this again."
else
  say "  MISSING  git"
  add_problem "git is not installed. Install it from your system's package manager, then run this again."
fi

# python 3.11 or newer
if command -v "$PY" >/dev/null 2>&1 && ! "$PY" -c 'import sys' >/dev/null 2>&1; then
  say "  MISSING  $PY (it is on PATH and does not run)"
  add_problem "$PY is on PATH but does not run. $STUB_FIX, or install Python 3.11 or newer (brew install python). Then run this again."
elif command -v "$PY" >/dev/null 2>&1; then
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
  pin="$(sed -n 's/^BD_VERSION=\([0-9][0-9.]*\).*/\1/p' scripts/cloud-setup.sh | head -n 1)"
fi
if command -v "$BD" >/dev/null 2>&1; then
  have_bd="$("$BD" --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1)"
  if [ -z "$pin" ]; then
    say "  ok    bd ${have_bd:-of unknown version} (the pinned version could not be read from scripts/cloud-setup.sh)"
  elif [ "$have_bd" = "$pin" ]; then
    say "  ok    bd $have_bd (the pinned version)"
  else
    say "  warn  bd ${have_bd:-of unknown version}; this starter pins $pin. It is used as it is, not replaced."
  fi
else
  say "  MISSING  bd (the task list tool)"
  add_problem "bd is not installed. Without it the factory's own tests skip and a green result would not mean they passed. Install it yourself, for example: env -u CI npm install -g --allow-scripts=@beads/bd \"@beads/bd@${pin:-<pinned version>}\" (this script never installs it; env -u CI because bd downloads nothing when CI is set, and --allow-scripts because a recent npm skips the download step otherwise). Check it with bd --version, which should print the pinned version; \"bd binary not found\" means the install ran without that download, so run the command again exactly as written. Then run this again."
fi

# --codex-setup: what bd will write must be placeable. A folder .beads/ is a task
# list that is already here (bd init is then skipped, said later); anything else
# at .beads is a refusal now, before a thing is changed.
if [ "$CODEX_SETUP" = yes ]; then
  if [ -e .beads ] && [ ! -d .beads ]; then
    add_problem "--codex-setup: .beads exists here and is not a folder, so bd cannot make its task list there. Move it, or run without --codex-setup."
  elif [ -d .beads ]; then
    say "  note  --codex-setup: .beads/ is already here; bd init will not be run over it, only bd setup codex"
  fi
  if [ -e .codex ] || [ -e .agents/skills/beads ]; then
    say "  note  --codex-setup: .codex or .agents/skills/beads is already here; bd setup codex rewrites bd's own files there (measured: identical when unedited; a hand edit to SKILL.md is overwritten)"
  fi
fi

# Not needed by this script's own steps: reported, never fatal.
# gh is looked for, never run: even `gh auth token` writes ~/.local/state/gh/device-id
# into a home folder that has none (seen on a CI runner), and `gh auth status`
# uses the network.
if command -v gh >/dev/null 2>&1; then
  say "  ok    gh is installed. Its login was NOT checked; to check it, run: gh auth status. The crew needs it; this script does not."
else
  say "  warn  gh is not installed. The crew needs it for pull requests; this script does not."
fi
# Looked for once, used by the report below and by the practice project's decision.
have_agent=no
if command -v "$AGENT" >/dev/null 2>&1; then have_agent=yes; fi
codex_hint=no   # no --agent given, and codex is there: name the flag, never switch over
if [ "$AGENT_GIVEN" = no ] && command -v codex >/dev/null 2>&1; then codex_hint=yes; fi
if [ "$have_agent" = yes ]; then
  say "  ok    $AGENT is on PATH"
else
  if [ "$AGENT" = claude ]; then
    say "  warn  claude is not on PATH. The crew runs in Claude Code, and the practice project's check (watermill doctor) looks for it."
    if [ "$codex_hint" = yes ]; then
      say "  note  codex is on PATH. If Codex is the agent you work in, run this with --agent codex (add --example for the practice project)."
    fi
  else
    say "  warn  $AGENT is not on PATH. It is the agent you work in; this script only looks for it."
  fi
fi
case "$(basename "$here")" in
  water-mill) ;;
  *) say "  warn  this folder is named $(basename "$here"), not water-mill. The crew's agents look for the factory at ../water-mill beside each project." ;;
esac

# The practice project: decide now, so that a refusal changes nothing.
# Its last step, `watermill doctor example --gate --agent "$AGENT"`, refuses when
# the command named by --agent (claude unless given) is not on PATH: doctor looks
# for the command's first word and never runs it. So without it the practice
# project cannot pass its check. The agent is never guessed: a person with only
# `codex` and no --agent is told the flag, not switched over.
AGENT_FOR_DOCTOR="the practice project's last check, watermill doctor, refuses without the $AGENT command on PATH: it only looks for the command named by --agent (claude unless you pass --agent) and never runs it"
AGENT_NOTE="$AGENT_FOR_DOCTOR"
if [ "$codex_hint" = yes ]; then
  AGENT_NOTE="$AGENT_FOR_DOCTOR. codex is on PATH: if Codex is the agent you work in, run with --agent codex --example"
  AGENT_FIX="Run with --agent codex --example (Codex is on PATH), or install Claude Code (docs/START-HERE.md section 2)"
elif [ "$AGENT" = claude ]; then
  AGENT_FIX="Install Claude Code (docs/START-HERE.md section 2), or with only Codex installed run with --agent codex --example"
else
  AGENT_FIX="Put $AGENT on PATH"
fi
if [ "$WANT_EXAMPLE" = ask ] && [ "$have_agent" = no ]; then
  WANT_EXAMPLE=no
  say "  note  no practice project offered: $AGENT_NOTE. Everything else runs."
fi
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
if [ "$WANT_EXAMPLE" = yes ] && [ "$have_agent" = no ]; then
  add_problem "--example: $AGENT_FOR_DOCTOR. $AGENT_FIX, or run with --no-example, which runs everything else."
fi
if [ "$WANT_EXAMPLE" = yes ]; then
  if [ -e "$EXAMPLE" ] && [ ! -d "$EXAMPLE" ]; then
    add_problem "$EXAMPLE exists and is not a directory. Move it, or run with --no-example."
  elif [ -d "$EXAMPLE" ] && [ -n "$(ls -A "$EXAMPLE" 2>/dev/null)" ]; then
    if [ -f "$EXAMPLE/watermill.yaml" ] && grep -q '^name: example$' "$EXAMPLE/watermill.yaml" 2>/dev/null; then
      # make-example.sh commits last, so a finished example's first commit is its
      # own; without it, an earlier run stopped part-way and left a partial one.
      first="$(git -C "$EXAMPLE" log --reverse --format=%s 2>/dev/null | head -n 1)"
      if [ "$first" = "Practice project from scripts/make-example.sh" ]; then
        example_state=made
      else
        add_problem "$EXAMPLE holds a partial practice project (an earlier run stopped part-way: it has no commit from make-example.sh). Delete $EXAMPLE and run this again."
      fi
    else
      add_problem "$EXAMPLE is not empty and is not the practice project. Name nothing there, or run with --no-example."
    fi
  else
    example_state=new
  fi
  # A project already registered as `example` must be this one, at ../example.
  # Read from projects.yaml as `watermill add` writes it (an entry per "- name:").
  regpath="$(awk '
    /^[[:space:]]*-[[:space:]]/ { inex = 0; p = "" }
    /^[[:space:]]*-?[[:space:]]*path:/ {
      v = $0; sub(/^[[:space:]]*-?[[:space:]]*path:[[:space:]]*/, "", v); sub(/[[:space:]]+$/, "", v); gsub(/["'\'']/, "", v)
      if (inex) { print v; exit }
      p = v
    }
    /^[[:space:]]*-?[[:space:]]*name:[[:space:]]*["'\'']?example["'\'']?[[:space:]]*$/ {
      if (p != "") { print p; exit }
      inex = 1
    }
  ' projects.yaml 2>/dev/null)"
  if [ -n "$regpath" ] && [ "$regpath" != "$EXAMPLE" ]; then
    if [ ! -d "$regpath" ] || [ ! -d "$EXAMPLE" ] || [ "$(CDPATH= cd -- "$regpath" && pwd -P)" != "$(CDPATH= cd -- "$EXAMPLE" && pwd -P)" ]; then
      add_problem "a project named example is already registered, at $regpath, not $EXAMPLE. Remove its entry from projects.yaml, or run with --no-example."
    fi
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
  outer="$(git rev-parse --show-toplevel 2>/dev/null)"   # empty outside any repository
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

wm() { "$VENV_PY" bin/watermill "$@"; }
# The path was checked in step 1: an `example` registered elsewhere was refused.
registered() { wm projects 2>/dev/null | grep -qx 'example'; }

if [ "$WANT_EXAMPLE" = yes ]; then
  if [ "$example_state" = new ]; then
    say "example: scripts/make-example.sh $EXAMPLE"
    if MAKE_EXAMPLE_BD="$BD" MAKE_EXAMPLE_MAKE="$MK" bash scripts/make-example.sh "$EXAMPLE" >"$LOG" 2>&1; then
      # Its closing "next:" line is left out: the example is not registered or
      # synced yet, and this script's own "next:" lines at the end say what to do.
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
    run_logged "registering the practice project" wm add example "$EXAMPLE" --no-sync || exit 1
    say "example: registered (watermill add example $EXAMPLE --no-sync)"
  fi
  # The example has no GitHub repository, so `watermill sync example` (a pull
  # request) cannot work for it. --local writes the same files, makes one local
  # commit in the example, and touches no remote. A second run finds nothing to write.
  if wm sync example --local >"$LOG" 2>&1; then
    say "example: watermill sync example --local (the crew, the skills and the git guard, written into the example):"
    grep -E '^(example: |    committed|    wrote)' "$LOG" | sed 's/^/init:   /'
  else
    cat "$LOG"
    err "failed part-way at: watermill sync example --local. Its output is above; nothing was pushed."
    exit 1
  fi
  if wm validate example >"$LOG" 2>&1; then
    say "example: watermill validate example says:"
    sed 's/^/init:   /' "$LOG"
    say "example: validate is green: the example's crew files match canon."
  else
    cat "$LOG"
    err "failed part-way at: watermill validate example. Its output is above; every line of it should be green now."
    exit 1
  fi
  say "example: the check that matters on a first run is the next one, watermill doctor example --gate --agent $AGENT:"
  if wm doctor example --gate --agent "$AGENT" >"$LOG" 2>&1; then
    sed '/^[[:space:]]*$/d; s/^/init:   /' "$LOG"
    say "example: doctor passed"
    if [ "$AGENT" != claude ]; then
      say "example: note: doctor only looked for $AGENT on PATH; it did not run it. The unattended engine (watermill run) has no adapter for $AGENT (docs/CODEX.md section 5): you run the crew's roles in $AGENT yourself."
    fi
    pathmake="$(make_version make)"
    if [ "$MK" != make ] && ! make_is_new_enough "${pathmake:-0}"; then
      say "example: note: that check ran the example's \`make verify\` with the make on your PATH (${pathmake:-not GNU Make}), not $MK."
      say "example: note: it passed, but each project's gate runs with the make its watermill.yaml names: docs/START-HERE.md section 2, \"What you need\"."
    fi
  else
    cat "$LOG"
    err "failed part-way at: watermill doctor example --gate --agent $AGENT. Its REFUSE line above says which check."
    # Only a refused gate can be about make: the factory runs the example's
    # `make verify` with the make on PATH, which need not be the one chosen here.
    if [ "$MK" != make ] && grep -Eq '\[ *REFUSE\] baseline gate' "$LOG"; then
      pathmake="$(make_version make)"
      err "the example's gate ran with the make on your PATH, ${pathmake:-not GNU Make}, not $MK. The example's Makefile has no version refusal, but that was not measured on a real 3.81; if make is missing from PATH, put the folder \`brew info make\` names first on it."
    fi
    exit 1
  fi
fi

# -- Codex setup, when asked: the one place bd's Codex commands are performed ------

# codex_setup runs the two commands of --codex-setup and nothing else, and is
# called only under `[ "$CODEX_SETUP" = yes ]`; tests/test_init_script_static.py
# lets this function, and no other code, name `bd init` and `bd setup`. The first
# command always carries both skip flags: plain `bd init` is never run here.
codex_setup() {
  if [ -d .beads ]; then
    say "codex-setup: .beads/ is already here (a task list exists); bd init was NOT run over it"
  else
    say "codex-setup: bd init --prefix water-mill --skip-hooks --skip-agents"
    run_logged "bd init" "$BD" init --prefix water-mill --skip-hooks --skip-agents || exit 1
  fi
  say "codex-setup: bd setup codex"
  run_logged "bd setup codex" "$BD" setup codex || exit 1
}

if [ "$CODEX_SETUP" = yes ]; then
  # What this run did, not what HEAD happens to say: bd commits only from its init.
  head_before=$(git rev-parse -q --verify HEAD 2>/dev/null || echo none)
  beads_before=no; [ -d .beads ] && beads_before=yes
  codex_setup
  head_after=$(git rev-parse -q --verify HEAD 2>/dev/null || echo none)
  if [ "$beads_before" = no ]; then
    say "codex-setup: done. What bd wrote (generated by bd, read it before you rely on it; docs/CODEX.md section 2.1, observed with bd 1.3.4 on 2026-12-09):"
    say "codex-setup:   .beads/ and a few lines in .gitignore (bd init); .codex/hooks.json, .codex/config.toml, .agents/skills/beads/SKILL.md,"
    say "codex-setup:   .agents/skills/beads/agents/openai.yaml, and one link line of AGENTS.md (bd setup codex)."
  else
    say "codex-setup: done. bd init did not run in this folder this time, so nothing it writes here was written. What bd setup codex writes (generated by bd, read it before you rely on it; docs/CODEX.md section 2.1, observed with bd 1.3.4 on 2026-12-09):"
    say "codex-setup:   .codex/hooks.json, .codex/config.toml, .agents/skills/beads/SKILL.md,"
    say "codex-setup:   .agents/skills/beads/agents/openai.yaml, and one link line of AGENTS.md; any already there and unedited keeps the same content."
  fi
  if [ "$head_after" != "$head_before" ]; then
    say "codex-setup: git: bd (not this script) made a commit just now: $(git log -1 --format=%s 2>/dev/null); nothing else is committed."
  elif [ "$beads_before" = no ]; then
    say "codex-setup: git: nothing is committed by this script; bd staged .beads/ and .gitignore when it ran bd init, and AGENTS.md and the Codex files are not staged."
  else
    say "codex-setup: git: this step committed nothing and staged nothing; the list below shows how these files stand."
  fi
  if [ "$beads_before" = no ]; then
    say "codex-setup: git status of the paths bd touched (A: staged, ?? untracked, a second column M: edited since staged):"
  else
    say "codex-setup: git status of the paths bd's two commands write (A: staged, ?? untracked, a second column M: edited since staged):"
  fi
  git status --short -- .beads .gitignore AGENTS.md .codex .agents/skills/beads 2>/dev/null | sed 's/^/init:     /'
  if [ "$beads_before" = no ]; then
    if [ "$example_state" = new ]; then
      # make-example.sh ran a bd init of its own in this run, so the example is left out by name.
      # bd init leaves a config_global.json that is already there alone (measured, bd 1.3.4).
      say "codex-setup: outside this folder and $EXAMPLE, bd wrote only ~/.dolt/config_global.json, and only if that file was not there yet (bd's usage metrics are off for this command). The bd init in $EXAMPLE was a separate one, scripts/make-example.sh's own: it ran first and wrote that project's .beads/."
    else
      say "codex-setup: outside this folder bd wrote only ~/.dolt/config_global.json (its usage metrics are off for this command)."
    fi
    say "codex-setup: the gate above ran BEFORE these files were written: run $MK verify to run it after them."
  else
    say "codex-setup: outside this folder: bd setup codex was observed to write nothing (bd 1.3.4); bd init, which writes ~/.dolt/config_global.json, did not run in this folder this time."
    say "codex-setup: the gate above ran BEFORE bd setup codex: if that added or changed a file, run $MK verify to run the gate after it."
  fi
  say "codex-setup: trusting the project is Codex's own prompt and stays yours. Nobody has run Codex on these files: whether it loads them is to be tried (docs/CODEX.md section 7)."
fi

# -- Codex, when asked: print, with the evidence labels of docs/CODEX.md ----------

# Printed, never performed (the performing is --codex-setup, above). Why: `bd setup codex`
# edits AGENTS.md, a tracked file of this folder; trust is state Codex keeps for you and
# asks for itself; and nobody has run any of these steps in Codex (docs/CODEX.md).
if [ "$AGENT" = codex ]; then
  if [ "$CODEX_SETUP" = yes ]; then
    say "codex: bd's Codex files were written by --codex-setup, above; docs/CODEX.md section 2.1 says what they are."
  else
    say "codex: printed only: this script performs none of these steps, and nobody has run any of them in Codex (docs/CODEX.md)."
    say "codex: why only printed: bd setup codex edits AGENTS.md, a tracked file here, and trust is a choice Codex asks you for. To have them performed, run again with --codex-setup."
    say "codex: bd's Codex files (docs/CODEX.md section 2.1, observed with bd 1.3.4 on 2026-12-08; whether Codex then loads them: to be tried):"
    say "codex:   bd init --prefix water-mill --skip-hooks --skip-agents     (only if you want a task list for the factory; never plain bd init here)"
    say "codex:   bd setup codex     (then read what it wrote: Codex files under .codex/ and .agents/skills/beads/, and one line of AGENTS.md)"
  fi
  say "codex: trust (docs/CODEX.md section 4, the help text of codex exec --trust [help]; to be tried): it saves trust for"
  say "codex:   a project, and more than hooks depend on it. Do it yourself, in Codex, and read the prompt first."
  say "codex: then docs/CODEX.md section 7, the checklist: every step is unrun. Say what you saw."
  # Name `doctor example` only when `example` is registered, by this run or an earlier
  # one. `projects` writes flags after the name ("example  [disabled]"): a flagged
  # project is registered too.
  if ! listed="$(wm projects 2>/dev/null)"; then
    say "codex: ./bin/watermill projects could not list the registered projects (run it to see why), so no practice project check is named here."
    practice=no
  elif printf '%s\n' "$listed" | grep -Eqx 'example(  \[.*\])?'; then
    practice=yes
  else
    say "codex: no practice project is registered here (./bin/watermill projects lists none named example), so there is no practice project to check yet."
    practice=no
  fi
  if [ "$practice" = yes ]; then
    say "codex: the practice project's check, watermill doctor, looks for the command named by --agent. With only Codex, type it as"
    say "codex:   ./bin/watermill doctor example --gate --agent codex (without --agent it looks for claude). It only looks for codex on PATH; it does not run it."
  else
    say "codex: watermill doctor looks for the command named by --agent. For a project of your own, once watermill add has registered it, with only Codex type:"
    say "codex:   ./bin/watermill doctor <name> --gate --agent codex (without --agent it looks for claude). It only looks for codex on PATH; it does not run it."
  fi
  say "codex:   $MK doctor AGENT=codex (that check for every registered project, without the gate; with none registered it checks nothing)."
fi

# -- 5. what next ----------------------------------------------------------------

say "done."
say "next: read docs/START-HERE.md, from section 4 (your first bead through the crew); section 3 explains each step above."
if [ "$WANT_EXAMPLE" = yes ]; then
  say "next: the example already holds the crew files (one local commit). A crew run opens pull requests, so it needs a GitHub repository for the example (gh repo create is yours to run) and main pushed to it."
else
  say "next: for a project of your own, docs/START-HERE.md section 7; to practise first, run this again with --example."
fi
say "next: after any change to the factory itself, run $MK verify."
exit 0
