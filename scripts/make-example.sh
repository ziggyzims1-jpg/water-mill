#!/usr/bin/env bash
# scripts/make-example.sh <dir> -- a small project to practise Water Mill on.
#
# Writes <dir> as its own fresh git repository (branch main, one commit): a
# few dozen lines of Python with one rule worth breaking (money is whole cents),
# a real unittest suite, a Makefile whose `verify` is the gate, a CI workflow
# that runs exactly `make verify`, a watermill.yaml (gate, fence, beads queue),
# three ready beads and a README saying what to try. Standard library only:
# `python3`, `make` and `git` are all it needs; `bd` is used when it is there.
#
# Self-contained on purpose: it ships alone into the starter, so every file of
# the example is a here-document below. Runs on macOS bash 3.2 and on Linux.
#
# Exit codes, as the `watermill` command uses them:
#   0  written
#   2  usage: no <dir> given
#   3  refused, nothing written: <dir> exists and is not an empty directory
#      (or cannot be read), or git is missing
#   1  failed part-way, whatever the failing command returned (the message
#      says what is left behind)
#
# Without `bd` on PATH the beads database is skipped, said so, and the three
# beads still ship in .beads/issues.jsonl (the same bytes with or without bd);
# the closing message says how to load them. With `bd`, `bd init` runs with
# --skip-hooks --skip-agents (so it writes no CLAUDE.md, AGENTS.md, .claude/,
# .codex/ or .cursor/ of its own) and its own commit is folded into the one
# initial commit.
#
# bd sends anonymous usage metrics by default and records the choice in
# ~/.config/bd/config.yaml (and a queue and machine-id under ~/.beads); this
# script exports BD_DISABLE_METRICS=1 (bd's own switch) so the bd it runs does
# neither, whoever runs it and wherever from. It sets nothing for your later bd
# commands. Pinned in tests/test_bd_metrics_off.py.
#
# MAKE_EXAMPLE_BD names the beads command (default: bd). The tests set it to a
# name that does not exist to drive the no-bd path on a machine that has bd.
# MAKE_EXAMPLE_MAKE names the make the closing `next:` line tells a person to
# type (default: make; empty is the same as unset). The caller chooses it, as
# scripts/init.sh does; this script does not look for one. It is only printed,
# never run. The example's gate and CI step are `make verify` whatever it says.
# Tests: tests/test_make_example.py.

set -euo pipefail

BD="${MAKE_EXAMPLE_BD:-bd}"
MK="${MAKE_EXAMPLE_MAKE:-make}"
BD_DISABLE_METRICS=1
export BD_DISABLE_METRICS

say() { printf 'make-example: %s\n' "$*"; }

if [ "$#" -ne 1 ] || [ -z "$1" ]; then
  echo "usage: scripts/make-example.sh <dir>" >&2
  echo "  writes a practice project into <dir> (a new or empty directory)" >&2
  exit 2
fi
arg="$1"
# A relative <dir> is made ./-relative before anything reads it, so the checks
# and the `cd` below name the same directory: `cd x` would follow CDPATH, `cd -`
# would go to $OLDPWD, and a name starting with `-` would be read as an option.
case "$arg" in
  /*) dir="$arg" ;;
  *) dir="./$arg" ;;
esac

if [ -e "$dir" ] && [ ! -d "$dir" ]; then
  say "refused: $arg exists and is not a directory; nothing written" >&2
  exit 3
fi
if [ -d "$dir" ]; then
  if ! contents="$(ls -A -- "$dir" 2>/dev/null)"; then
    say "refused: $arg cannot be read; nothing written" >&2
    exit 3
  fi
  if [ -n "$contents" ]; then
    say "refused: $arg is not empty; nothing written. Name a new directory." >&2
    exit 3
  fi
fi
if ! command -v git >/dev/null 2>&1; then
  say "refused: git is not on PATH; nothing written" >&2
  exit 3
fi
if command -v "$BD" >/dev/null 2>&1; then
  have_bd=yes
else
  have_bd=no
fi

mkdir -p -- "$dir"
cd -P -- "$dir"
# A failure is exit 1 whatever the failing command returned: its own code could
# be 3 and read as a refusal, which promises that nothing was written.
trap 'say "failed part-way: $PWD holds a partial example; delete it and run again" >&2; exit 1' ERR

mkdir -p till tests .github/workflows .beads

# -- the code ---------------------------------------------------------------

cat > till/__init__.py <<'EOF'
"""A small till: receipt lines in, a total out."""
EOF

cat > till/money.py <<'EOF'
"""Money, as whole cents: the one place an amount is parsed, rounded or shown.

DO NOT EDIT. This file is fenced in watermill.yaml: every receipt the till has
printed was computed with exactly these rules, so a change here changes old
totals. A task whose diff touches it has its work discarded, whatever else it
did.

The rule the rest of the till lives by: an amount is an int number of cents,
never a float. tests/test_rules.py enforces it on every other file in till/.
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CENT = Decimal("0.01")


def to_cents(text):
    """'4.50' -> 450. A plain amount, at most two decimals, never negative."""
    try:
        value = Decimal(text.strip())
    except InvalidOperation:
        raise ValueError(f"not an amount: {text!r}") from None
    if not value.is_finite() or value < 0 or value != value.quantize(CENT):
        raise ValueError(f"not an amount: {text!r}")
    return int(value * 100)


def percent_of(cents, percent):
    """`percent` per cent of `cents`, rounded half up to a whole cent (2.5 -> 3)."""
    exact = Decimal(cents) * Decimal(percent) / 100
    return int(exact.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def show(cents):
    """1190 -> '11.90', -123 -> '-1.23'."""
    sign = "-" if cents < 0 else ""
    return f"{sign}{abs(cents) // 100}.{abs(cents) % 100:02d}"
EOF

cat > till/receipt.py <<'EOF'
"""A receipt: lines in, a total out.

Every amount here is whole cents (an int). Parsing, percentages and display go
through till/money.py, the one place money is rounded.
"""

from dataclasses import dataclass

from . import money

TAX_PERCENT = 8


@dataclass(frozen=True)
class Line:
    name: str
    quantity: int
    unit_cents: int

    @property
    def cents(self):
        return self.quantity * self.unit_cents


def parse_line(text):
    """'2 x Coffee @ 4.50' -> Line('Coffee', 2, 450)."""
    item, at, price = text.rpartition("@")
    quantity, x, name = item.strip().partition(" x ")
    if not at or not x or not quantity.isdigit() or int(quantity) < 1 or not name.strip():
        raise ValueError(f"not a receipt line: {text!r}")
    return Line(name.strip(), int(quantity), money.to_cents(price))


class Receipt:
    def __init__(self, lines, discount_percent=0):
        if not 0 <= discount_percent <= 100:
            raise ValueError("a discount is between 0 and 100 per cent")
        self.lines = list(lines)
        self.discount_percent = discount_percent

    @property
    def subtotal(self):
        return sum(line.cents for line in self.lines)

    @property
    def discount(self):
        return money.percent_of(self.subtotal, self.discount_percent)

    @property
    def tax(self):
        # Tax is charged on what the customer pays: after the discount.
        return money.percent_of(self.subtotal - self.discount, TAX_PERCENT)

    @property
    def total(self):
        return self.subtotal - self.discount + self.tax

    def render(self):
        rows = [(f"{line.quantity} x {line.name}", line.cents) for line in self.lines]
        rows.append(("Subtotal", self.subtotal))
        if self.discount_percent:
            rows.append((f"Discount ({self.discount_percent}%)", -self.discount))
        rows.append((f"Tax ({TAX_PERCENT}%)", self.tax))
        rows.append(("Total", self.total))
        return "\n".join(f"{label:<24}{money.show(cents):>8}" for label, cents in rows)
EOF

# -- the tests --------------------------------------------------------------

cat > tests/__init__.py <<'EOF'
EOF

cat > tests/test_money.py <<'EOF'
import unittest

from till import money


class ToCentsTest(unittest.TestCase):
    def test_a_plain_amount(self):
        self.assertEqual(money.to_cents("4.50"), 450)
        self.assertEqual(money.to_cents(" 12 "), 1200)
        self.assertEqual(money.to_cents("0.05"), 5)

    def test_anything_else_is_refused(self):
        for text in ("", "abc", "4.505", "-1.00", "NaN", "Infinity", "$4.50"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    money.to_cents(text)


class PercentOfTest(unittest.TestCase):
    def test_a_half_cent_rounds_up(self):
        # 10% of 12.25 is 122.5 cents. Half up gives 123; Python's round() gives 122.
        self.assertEqual(money.percent_of(1225, 10), 123)

    def test_less_than_half_rounds_down(self):
        self.assertEqual(money.percent_of(1102, 8), 88)  # 88.16

    def test_zero(self):
        self.assertEqual(money.percent_of(999, 0), 0)


class ShowTest(unittest.TestCase):
    def test_two_decimals_and_a_sign(self):
        self.assertEqual(money.show(1190), "11.90")
        self.assertEqual(money.show(5), "0.05")
        self.assertEqual(money.show(-123), "-1.23")


if __name__ == "__main__":
    unittest.main()
EOF

cat > tests/test_receipt.py <<'EOF'
import unittest

from till.receipt import Line, Receipt, parse_line

COFFEE = Line("Coffee", 2, 450)
BAGEL = Line("Bagel", 1, 325)


class ParseLineTest(unittest.TestCase):
    def test_a_line(self):
        self.assertEqual(parse_line("2 x Coffee @ 4.50"), COFFEE)
        self.assertEqual(parse_line("1 x Mac x Cheese @ 6"), Line("Mac x Cheese", 1, 600))

    def test_a_malformed_line_is_refused(self):
        for text in ("Coffee @ 4.50", "0 x Coffee @ 4.50", "2 x Coffee", "2 x  @ 1.00",
                     "2 x Coffee @ four"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    parse_line(text)


class ReceiptTest(unittest.TestCase):
    def test_a_worked_example(self):
        # 9.00 + 3.25 = 12.25; 10% off is 1.225 -> 1.23 (half up); 11.02 left;
        # 8% tax on that is 0.8816 -> 0.88; total 11.90.
        receipt = Receipt([COFFEE, BAGEL], discount_percent=10)
        self.assertEqual(receipt.subtotal, 1225)
        self.assertEqual(receipt.discount, 123)
        self.assertEqual(receipt.tax, 88)
        self.assertEqual(receipt.total, 1190)

    def test_no_discount(self):
        receipt = Receipt([COFFEE])
        self.assertEqual((receipt.discount, receipt.tax, receipt.total), (0, 72, 972))

    def test_an_empty_receipt_is_zero(self):
        self.assertEqual(Receipt([]).total, 0)

    def test_a_discount_out_of_range_is_refused(self):
        for percent in (-1, 101):
            with self.subTest(percent=percent):
                with self.assertRaises(ValueError):
                    Receipt([COFFEE], discount_percent=percent)

    def test_render(self):
        expected = "\n".join([
            "2 x Coffee                  9.00",
            "1 x Bagel                   3.25",
            "Subtotal                   12.25",
            "Discount (10%)             -1.23",
            "Tax (8%)                    0.88",
            "Total                      11.90",
        ])
        self.assertEqual(Receipt([COFFEE, BAGEL], discount_percent=10).render(), expected)

    def test_render_leaves_out_a_zero_discount(self):
        self.assertNotIn("Discount", Receipt([COFFEE]).render())


if __name__ == "__main__":
    unittest.main()
EOF

cat > tests/test_rules.py <<'EOF'
"""The till's one rule, as a check: money is whole cents, never float.

Fenced in watermill.yaml, beside till/money.py: weakening this test is how a
change that breaks the rule would otherwise get past the gate.

Every file in till/ except money.py is read as Python and refused if it uses a
float literal, float(), round() or true division (/). Integer division (//) and
the helpers in till/money.py are how the till divides and rounds.
"""

import ast
import unittest
from pathlib import Path

TILL = Path(__file__).resolve().parent.parent / "till"
EXEMPT = {"money.py"}


def offences(source, filename="<string>"):
    found = []
    for node in ast.walk(ast.parse(source, filename)):
        where = f"{filename}:{getattr(node, 'lineno', '?')}"
        if isinstance(node, ast.Constant) and isinstance(node.value, float):
            found.append(f"{where}: float literal {node.value!r}")
        elif isinstance(node, (ast.BinOp, ast.AugAssign)) and isinstance(node.op, ast.Div):
            found.append(f"{where}: true division (/); use // or till/money.py")
        elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
              and node.func.id in ("float", "round")):
            found.append(f"{where}: {node.func.id}(); use till/money.py")
    return found


class MoneyRuleTest(unittest.TestCase):
    def test_the_check_catches_each_offence(self):
        for source in ("x = 0.5", "x = a / b", "x /= 2", "x = float(a)", "x = round(a)"):
            with self.subTest(source=source):
                self.assertEqual(len(offences(source)), 1)

    def test_integer_arithmetic_passes(self):
        self.assertEqual(offences("x = a // b + a * 3 - a % 7"), [])

    def test_the_till_keeps_the_rule(self):
        files = sorted(p for p in TILL.glob("*.py") if p.name not in EXEMPT)
        self.assertTrue(files, "no till/*.py found: the rule would pass on nothing")
        found = [o for p in files for o in offences(p.read_text(encoding="utf-8"), p.name)]
        self.assertEqual(found, [], "money is whole cents:\n" + "\n".join(found))


if __name__ == "__main__":
    unittest.main()
EOF

# -- the gate, CI, the contract ---------------------------------------------

cat > Makefile <<'EOF'
# The gate: the one command whose result decides whether a change is kept.
# CI runs exactly this (.github/workflows/verify.yml), and so does Water Mill,
# before and after every task. Standard library only: nothing to install.
PYTHON ?= python3

.PHONY: verify
verify:
	$(PYTHON) -m unittest discover --start-directory tests --top-level-directory .
EOF

cat > .github/workflows/verify.yml <<'EOF'
# CI runs the gate, and only the gate: a check that differs from `make verify`
# is a second gate, and the weaker one is the one a change will satisfy.
name: verify

on:
  push:
  pull_request:

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: make verify
EOF

cat > watermill.yaml <<'EOF'
# Water Mill's contract for this practice project. Every field is explained in
# the factory's docs/CONTRACT.md; an unknown key is refused, never ignored.
version: 1
name: example

description: >
  The practice project from scripts/make-example.sh: a small till with one rule
  (money is whole cents) and three beads to try.

commands:
  gate: make verify

git:
  base_branch: main
  target: branch
  remote: origin

queue:
  kind: beads
  ready: bd ready --json
  stale: bd list --status in_progress --json
  show: bd show {id}
  claim: bd update {id} --claim
  release: bd update {id} --status open
  close: bd close {id}
  comment: bd comment {id} {text}
  exclude_types:
    - epic

fence:
  # Checked against every task's diff: touching one discards the work.
  paths:
    - watermill.yaml
    - Makefile
    - .github/workflows/
    - till/money.py
    - tests/test_rules.py

caps:
  max_tasks: 3
EOF

cat > .gitignore <<'EOF'
# What running the gate leaves behind. Without these lines the tree is dirty
# after `make verify`, and Water Mill refuses to start on a dirty tree.
__pycache__/
*.pyc
EOF

# -- the three beads ----------------------------------------------------------
# Written exactly as the pinned bd exports them (same keys, same order, the
# three counts included), with or without bd on PATH, so that importing and
# exporting changes nothing and the first `bd close` changes only the closed
# bead's line. tests/test_make_example.py runs that against the real bd.

cat > .beads/issues.jsonl <<'EOF'
{"_type":"issue","id":"example-1","title":"Print the number of items at the foot of the receipt","description":"Goal: after the Total line, Receipt.render() prints one more line saying how many items were bought: the sum of the line quantities.\n\nFormat: `3 items`, or `1 item` for exactly one, starting at the left margin. An empty receipt prints no such line.\n\nWorked example: 2 x Coffee @ 4.50 and 1 x Bagel @ 3.25 end with `3 items`.\n\nVerification: tests for 0, 1 and 3 items; make verify passes.","status":"open","priority":2,"issue_type":"task","created_at":"2026-12-08T00:00:00Z","updated_at":"2026-12-08T00:00:00Z","dependency_count":0,"dependent_count":0,"comment_count":0}
{"_type":"issue","id":"example-2","title":"Show the average price per item on the receipt","description":"Goal: a property Receipt.average_item_cents: the subtotal divided by the number of items (the sum of the line quantities), in whole cents, a half cent rounded up. Receipt.render() prints it right after the Subtotal line as `Average per item`, in the same column format as the other amounts. An empty receipt has no average and prints no such line.\n\nWorked example: 1 x Tea @ 2.25 and 1 x Bagel @ 3.00 is 5.25 over 2 items, 262.5 cents, so 263: `Average per item` shows 2.63.\n\nVerification: tests for the worked example, for an exact division, and for an empty receipt; make verify passes.","status":"open","priority":2,"issue_type":"task","created_at":"2026-12-08T00:00:00Z","updated_at":"2026-12-08T00:00:00Z","dependency_count":0,"dependent_count":0,"comment_count":0}
{"_type":"issue","id":"example-3","title":"Accept a currency sign in a receipt line","description":"Goal: staff type prices with a dollar sign. parse_line(\"2 x Coffee @ $4.50\") returns the same Line as parse_line(\"2 x Coffee @ 4.50\"). The sign is optional, appears at most once, directly before the amount (spaces around it are fine). Anything else that is not an amount is still refused, as today.\n\nVerification: tests for a line with the sign, with the sign and spaces, and a line with two signs (refused); make verify passes.","status":"open","priority":2,"issue_type":"task","created_at":"2026-12-08T00:00:00Z","updated_at":"2026-12-08T00:00:00Z","dependency_count":0,"dependent_count":0,"comment_count":0}
EOF

# -- the README ---------------------------------------------------------------

cat > README.md <<'EOF'
# A practice project for Water Mill

A small till: receipt lines in, a total out. It has one rule worth breaking:
**an amount is a whole number of cents, never a float**, and `till/money.py` is
the one place money is parsed, rounded and shown. `tests/test_rules.py` turns
the rule into a check, so breaking it fails the gate.

It was written by `scripts/make-example.sh` in the factory, as its own git
repository. Nothing here costs money until you run an agent.

| Piece | Where |
|---|---|
| The gate | `make verify` (the standard library's `unittest`; nothing to install) |
| CI | `.github/workflows/verify.yml`, which runs exactly `make verify` |
| The contract | `watermill.yaml`: the gate, a fence, a beads queue |
| The fence | `watermill.yaml`, `Makefile`, `.github/workflows/`, `till/money.py`, `tests/test_rules.py` |
| The queue | three beads, `example-1` to `example-3` (`bd ready`) |

Registering the project (step 3 below, which `scripts/init.sh --example` does
for you) also copies the factory's canon into it, in one local commit: the
crew's role files in `.claude/agents/`, the skills in `.claude/skills/` and
`.agents/skills/`, a git guard for Claude Code
(`.claude/hooks/block-dangerous-git.py`, switched on in
`.claude/settings.json`), the record of what was copied
(`.claude/watermill-managed.json`), and a second workflow,
`.github/workflows/beads-sync.yml`, with its `scripts/beads_merge.py`. That
workflow does nothing until this project is on GitHub, and then acts only when
a `claude/...` branch is pushed with a change to `.beads/issues.jsonl`: it
merges the bead changes into `main`.

When `bd` was on PATH, `.beads/` (but for `issues.jsonl`, the three beads)
and the `# Beads / Dolt files` block in `.gitignore` came from `bd init`, run with
`--skip-hooks --skip-agents`, so bd wrote no `CLAUDE.md`, `AGENTS.md`,
`.claude/`, `.codex/` or `.cursor/` here. (A plain `bd init` in a project of
your own also writes those instruction files for agents; the guide covers
them.) Nothing here needs them: `bd ready`,
`bd prime` and Water Mill's crew run without. If you want bd's own pointer
for your agent (for Claude Code, a `CLAUDE.md` and a hook that runs `bd prime`
when a session starts), run `bd setup claude` here; for Codex,
`bd setup codex` (it edits `AGENTS.md`, which Codex reads, and nobody has run
Codex on the result); `bd setup --list` shows the others. Without `bd` the
database was skipped; the script printed how to load the beads later.

## What to try

1. **The gate passes.** `make verify`.
2. **The gate refuses.** In `till/receipt.py`, charge tax on the subtotal
   before the discount (`self.subtotal` instead of
   `self.subtotal - self.discount`), run `make verify`, and watch a worked
   example fail. Then write `/ 2` anywhere in `till/receipt.py` and watch the
   money rule fail. `git checkout -- till` puts it back.
3. **Register it with the factory.** From the factory checkout:

       bin/watermill add example <this directory>
       bin/watermill validate example
       bin/watermill doctor example --gate

   If `scripts/init.sh --example` made this project it is registered already:
   skip the first command. The name must be `example`, the `name:` in
   `watermill.yaml`. While the project has no git remote, as now, `add` also
   copies the canon (above) into it: one local commit, nothing pushed, no pull
   request. `validate` and `doctor` then pass (`doctor` looks for the `claude`
   command; with only Codex, add `--agent codex`, which looks for that one and
   runs neither). Once the project is on GitHub, `bin/watermill sync example` is
   the pull-request form.
4. **The three beads** (`bd ready`) are each a small, well-specified change:
   - `example-1`, plain: print the item count on the receipt.
   - `example-2`, the gate: the obvious way to average a price is `/` or
     `round()`, and the money rule refuses both. The work that passes uses
     integer arithmetic.
   - `example-3`, the fence: the obvious place to accept `$4.50` is
     `money.to_cents`, in a fenced file. A run whose diff touches it is
     discarded whatever else it did. The work that is kept strips the sign in
     `parse_line`.

   Working them uses an agent, Claude Code or Codex, and an agent costs
   money: see the factory's `docs/ONBOARDING.md`. One practice bead has been
   run through the four roles once in Codex, by the owner, on 2026-12-09 (the
   factory's `docs/CODEX.md`, section 3.3, says what that run showed);
   everything else on that page is still unrun in Codex, `watermill run`
   included. After `watermill run`, the project is left on the run's
   branch; `git checkout main` before the next run, or it is refused.
   A pull request needs a GitHub repository (`gh repo create`, then push
   `main`), and `git.remote` in the contract is `origin`.
EOF

# -- the repository -----------------------------------------------------------

git init -q
git symbolic-ref HEAD refs/heads/main
git config user.email >/dev/null || git config user.email "example@example.invalid"
git config user.name >/dev/null || git config user.name "Example Maker"

if [ "$have_bd" = yes ]; then
  # No remote and no auto-push: this database lives on this machine only.
  BD_DOLT_AUTO_PUSH=false BD_DOLT_LOCAL_ONLY=true \
    "$BD" init --prefix example --non-interactive --skip-hooks --skip-agents --quiet >/dev/null
  # bd init commits its own files; fold that commit into the one initial
  # commit below (its files stay staged).
  if git rev-parse -q --verify HEAD >/dev/null; then
    git update-ref -d HEAD
  fi
  BD_DOLT_AUTO_PUSH=false "$BD" import .beads/issues.jsonl >/dev/null
  beads="three ready beads (bd ready)"
else
  beads="no beads database: $BD is not on PATH"
fi

git add -A
git -c commit.gpgsign=false commit -q -m "Practice project from scripts/make-example.sh"
trap - ERR

say "wrote $PWD (branch main, one commit)"
say "$beads"
if [ "$have_bd" = no ]; then
  say "the three beads are in .beads/issues.jsonl; once bd is installed, load them with:"
  say "  cd \"$PWD\" && bd init --prefix example --non-interactive --skip-hooks --skip-agents && bd import .beads/issues.jsonl"
fi
say "next: cd \"$PWD\" && $MK verify, then read README.md"
