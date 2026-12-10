# Water Mill starter

A clean copy of Water Mill that you can run on your own projects. It takes one
task at a time from a project's task list, has agents make and review the change,
checks the result itself, and merges it. It holds the engine, the agents, the
skills and the docs. It holds no projects yet. The only lessons it holds are about
running Water Mill itself, inherited from the copy it was built from.

## What is proven

- The route where Claude Code agents take a task through make, review and merge,
  with a person (or one session acting for a person) doing the merge, has landed
  several hundred tasks on the author's own projects.
- One practice task has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. The guide has a Codex line wherever
  the two agents differ, each labelled with what it rests on, and the
  checklist in `docs/CODEX.md` has not been done.
- The command that works a queue with nobody watching (`watermill run`) has only
  been proven with stand-in agents and two supervised runs. It has never run a
  night. Nothing here approves it for one.
- Nobody but the author had used either route before this starter. Expect rough
  edges, and say where you hit them.

## What you need

`git`, GNU Make 3.82 or newer, Python 3.11 or newer, `gh` signed in, `bd` (the
task list tool) at version 1.3.4, an agent signed in (Claude Code or Codex), and
a GitHub repository for each project. macOS ships make 3.81, which the Makefile
refuses: on a Mac run `brew install make`, then type `gmake` wherever these docs
say `make` (`docs/START-HERE.md`, "What you need", says what to do about the
`make` the factory runs for you).
Either agent needs a paid plan or API credit, so check the current prices first.
`docs/START-HERE.md` says what each one is for and what it costs.

## Make your own copy

Work in a copy of this repository that you own, never in the original. Water Mill
keeps your projects, what it has learned and your task list in its own folder
(`projects.yaml`, `knowledge/`, and the task list's folder once you have made
one), so the folder has to be a repository you can push to. A clone of the
original points at a repository you cannot push to, and a fork stays tied to the
original, so make a copy of your own. Three ways, in this order. Whichever you
use, end with the copy in a folder named `water-mill`.

1. **"Use this template"**, only if you were given access to this repository and
   the button is there. You need access from the person who sent it to you, and
   this page cannot promise the button. On the repository's GitHub page choose
   "Use this template", then "Create a new repository". One click, and the copy
   starts with a fresh history. Then clone your new repository:
   `git clone <your-copy> water-mill`.
2. **Duplicate it**, which works whether or not the button is there and copies
   the history. Make a new empty repository of your own on GitHub (add no README
   and no licence), then run these, with `<starter-url>` the address of this
   repository and `<your-copy>` the address of your new one:

```bash
git clone --bare <starter-url> water-mill-original.git
git -C water-mill-original.git push --mirror <your-copy>
rm -rf water-mill-original.git
git clone <your-copy> water-mill
cd water-mill
```

3. **A plain download** of the files, which has no history. `scripts/init.sh` makes
   the folder a git repository (`docs/START-HERE.md`, 3.1).

`docs/START-HERE.md`, section 3.1, has each route in full, and "Taking a later
release" below says how to bring a later release of the starter into your copy.

## The first run

```bash
scripts/init.sh --example
```

One command, run once in your own copy, in a folder named `water-mill`. It
checks what you have and says what is missing (it installs nothing), makes the
folder a git repository if it is a plain download, builds the environment, runs
the factory's own checks, and with `--example` writes a small practice project
beside the factory, registers it, writes its agent and skill files into it
(one local commit, no GitHub needed) and runs its checks. It is not `watermill init`, which writes a
starter contract into a project. A second run changes nothing that git tracks.
It prints `gmake` where you must type it. Outside the folder it writes only the
example and, in your home folder, pip's cache and bd's `~/.dolt` settings file.
`--agent codex` also prints the Codex steps `docs/CODEX.md` describes, each with
its evidence label; it only prints them, and performs none. To have bd's Codex
files written, add `--codex-setup` (see `docs/START-HERE.md`, section 3): it is
off by default, runs `bd init --prefix water-mill --skip-hooks --skip-agents`
and then `bd setup codex`, and nobody has run Codex on the result. The example's last
check, `watermill doctor`, looks for the command named by `--agent` (`claude`
unless you say otherwise) and never runs it: with only Codex installed, run
`scripts/init.sh --agent codex --example`, and use the second
`watermill doctor` line below. It proves only that the `codex` command was
found; the check itself runs nothing in Codex.
`make doctor`, which checks every registered project, takes the same choice:
`make doctor AGENT=codex` (plain `make doctor` looks for `claude`).

To see each step, here they are one at a time. On a Mac, macOS's own make (3.81)
is refused: type `gmake` wherever this page says `make` (`brew install make`;
`docs/START-HERE.md`, "What you need", has the whole explanation).

```bash
make install
make verify
./bin/watermill projects
scripts/make-example.sh ../example
./bin/watermill add example ../example --no-sync
./bin/watermill sync example --local
./bin/watermill validate example
./bin/watermill doctor example --gate
# with only Codex installed, that last line is instead:
./bin/watermill doctor example --gate --agent codex
```

That is section 3 of `docs/START-HERE.md`, which explains each step. Nothing on
the way is red.

## Taking a later release

When the person who sent you the starter sends a later release, take it into your own
copy with the script in the LATER release's folder, `water-mill-release` below, and
never with one in your copy: your copy may be on a release that had no such script, and
the later release's script is the one that knows what changed. It is the same for all
three ways of making a copy, because it needs no shared history with the original: your
copy's `STARTER.md` names the release you are on, and every release lists the checksum
of each file it ships, so the script can tell which files you changed. Commit your own
work first, then run these in the folder that holds your `water-mill` folder:

```bash
git clone <starter-url> water-mill-release &&
python3 water-mill-release/scripts/take_release.py water-mill
```

With a plain download of the later release, unpack it as `water-mill-release` and run
the second line. That run only shows what would change and writes nothing; its first
line says from which release to which, as "from <yours> to <the later one>". Add
`--apply` before `water-mill` to make the change.

- **What it never touches:** `projects.yaml`, `projects/`, `knowledge/agent-runs/`,
  your task list's folder, `runs/` and `.venv/`. Your own lessons, in `knowledge/`, are
  never edited and never lose a line: lessons that the later release ships and your copy lacks are added
  after your last line, and a lesson you hold that the release dropped stays and is named.
- **What it replaces:** the files you did not change, with the release's version. A file
  you did not change that the release removed is removed.
- **A file you changed:** if the release did not change it, yours stays. If both did,
  yours stays and the release's version is written beside it as `<file>.release-new`.
  Compare the two, keep what you want, and delete the `.release-new` file.
- **It stops and writes nothing** if your copy has uncommitted changes, is not a git
  repository, or the release folder is incomplete or older than your copy.
- **If it cannot tell which files you changed** (neither your copy nor the later release
  holds the checksum list of the release you are on), it says which list is missing and
  how the sender makes it, and does not guess: every file that differs from the release
  stays as it is, and the release's version is written beside it as `<file>.release-new`.
- **What you still do:** nothing is committed, staged or pushed. Look at `git diff`, run
  `make install` and `make verify`, then commit. If the output says to, run
  `./bin/watermill sync <project> --local` for each project in your factory. The output
  ends with the commands that undo exactly this change before you commit: a
  `git restore` of each file it changed and an `rm` of each file it made.

## Where to go next

Read [docs/START-HERE.md](docs/START-HERE.md). It is written for someone who has
never seen this repository, in the order you will need things.

`STARTER.md` records which commit of Water Mill this copy was built from.
