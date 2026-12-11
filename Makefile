# Water Mill's own gate.
#
# The factory holds its targets to a gate, so it holds itself to one. Two rules
# are inherited deliberately from the first project it drives, and both exist
# because breaking them produces a green result that means nothing:
#
#   A step that cannot fail must not be part of a green result. No `|| true`,
#   no `-` prefixes, no `continue-on-error`. `typecheck` prints why there is no
#   type checker and exits non-zero, so it can never contribute to a pass.
#
#   Without `pipefail`, `cmd | tail` reports tail's status. A broken install
#   measured while building the first version of this gate was recorded as a
#   success for exactly that reason.
#
#   `--norc`: bash reads /etc/bash.bashrc even for a non-interactive shell
#   when stdin is a socket and SHLVL is unset (how an agent's tool shell can
#   look), and a bashrc that expands an unset $PS1 then fails every recipe
#   under -u. tests/test_makefile_shell.py.

#   GNU Make older than 3.82 (macOS ships 3.81) does not have .SHELLFLAGS, so
#   the flags set below are an ordinary variable there. Measured 2026-12-08 on
#   a Mac's stock make 3.81: a recipe `false | cat` ran on past the failure
#   (pipefail was not in effect). A weaker gate that still prints green is the
#   worst outcome, so such a make is refused before any recipe can run. The
#   test is for a feature 3.82 added (`undefine`, listed in .FEATURES), written
#   in syntax 3.81 itself parses (nested conditionals, `override`, `$(error)`).
#   The check's own variable is `override`, so neither the command line,
#   MAKEFLAGS, `make -e` nor the environment can set it. FAKE_OLD_MAKE_VERSION
#   exists only so tests/test_makefile_shell.py can drive the refusal: it can
#   make the check refuse, never pass.
override WATERMILL_OLD_MAKE :=
ifeq ($(filter undefine,$(.FEATURES)),)
  override WATERMILL_OLD_MAKE := $(MAKE_VERSION)
endif
ifneq ($(FAKE_OLD_MAKE_VERSION),)
  override WATERMILL_OLD_MAKE := $(FAKE_OLD_MAKE_VERSION)
endif
ifneq ($(WATERMILL_OLD_MAKE),)
$(error This Makefile needs GNU Make 3.82 or newer and this is $(WATERMILL_OLD_MAKE). On a Mac run: brew install make, then use gmake in place of make, for example gmake verify)
endif

#   The tests that run make run this one, not whatever `make` is first on PATH:
#   under `gmake verify` on a Mac that is still the refused 3.81. `$(MAKE)` is
#   the name this make was started by (`gmake`), or an absolute path. Not MAKE
#   itself: exported, it would replace `$(MAKE)` in every make a test starts.
#   `override`, so the command line and `make -e` cannot point the tests at
#   another make. tests/gate_make.py reads it.
override WATERMILL_MAKE := $(MAKE)
export WATERMILL_MAKE

SHELL := /bin/bash
.SHELLFLAGS := --norc -eu -o pipefail -c
.DEFAULT_GOAL := help

PYTHON ?= python3
VENV := .venv
VENV_PY := $(VENV)/bin/python
# The command `make doctor` looks for on PATH (its tooling check; it never runs
# it). Plain `=`, not `?=`: a shell variable named AGENT must not change what
# doctor checks, only `make doctor AGENT=codex` on the command line does. Never
# guessed from what is installed.
AGENT = claude

.PHONY: help
help:  ## List every target
	@grep -hE '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  %-14s %s\n", $$1, $$2}'

.PHONY: install
install:  ## Create .venv and install dependencies
	$(PYTHON) -m venv $(VENV)
	$(VENV_PY) -m pip install --upgrade pip
	$(VENV_PY) -m pip install -r requirements.txt
	@echo "Installed. Next:  $(WATERMILL_MAKE) verify"

.PHONY: verify
verify: guard lint test  ## THE MERGE GATE. Everything below, in order
	@echo
	@echo "verify: passed"

.PHONY: guard
guard:  ## Refuse to run the suite anywhere near a real run's artifacts
	@# The suite drives real git repositories in temp directories. This proves
	@# it is not about to do that inside this checkout, where `runs/` holds the
	@# only record of every night the factory has worked.
	@test -d tests || { echo "guard: no tests/ directory"; exit 1; }
	@test -x $(VENV_PY) || { \
		echo "guard: $(VENV_PY) does not exist."; \
		echo "guard: the gate runs the interpreter \`make install\` populates,"; \
		echo "guard: so that a green run here and a green run in CI are the"; \
		echo "guard: same run. Run: $(WATERMILL_MAKE) install"; \
		exit 1; \
	}
	@if [ -n "$${WATERMILL_ROOT:-}" ]; then \
		echo "guard: WATERMILL_ROOT is set to '$$WATERMILL_ROOT'."; \
		echo "guard: the suite must not be pointed at a real factory root."; \
		exit 1; \
	fi
	@$(VENV_PY) scripts/check_session_hook.py
	@echo "guard: ok"

.PHONY: lint
lint:  ## ruff over the package and the suite
	$(VENV_PY) -m ruff check .

.PHONY: format
format:  ## Apply the fixes ruff can make itself
	$(VENV_PY) -m ruff check --fix .

.PHONY: test
test:  ## The full suite
	$(VENV_PY) -m pytest tests/ -q

.PHONY: test-fast
test-fast:  ## Everything except the tests that drive real subprocesses
	$(VENV_PY) -m pytest tests/ -q --ignore=tests/test_engine.py

.PHONY: typecheck
typecheck:  ## Explains that there is no type checker, and fails
	@echo "No type checker is configured for this project."
	@echo
	@echo "This target exists so that absence is stated rather than assumed, and"
	@echo "it exits non-zero so it can never contribute to a green result. A"
	@echo "no-op that succeeds is indistinguishable from a check that ran."
	@exit 1

.PHONY: doctor
doctor:  ## Preflight every registered project, without running its gate
	$(VENV_PY) bin/watermill doctor --agent $(AGENT)

.PHONY: clean
clean:  ## Remove build artifacts and .venv (never runs/)
	rm -rf $(VENV) .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	@echo "clean: runs/ was left alone -- it is the only record of past nights"
