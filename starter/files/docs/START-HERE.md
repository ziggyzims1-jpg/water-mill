# Start here

This guide is for someone who has never seen Water Mill. It takes you from an
empty copy to one change landed on a project of your own. It is written for two
readers: one who uses Claude Code and one who uses Codex. A step that is
the same for both is written once. A step that differs gives the Claude Code way
and the Codex way side by side, and each Codex line says what it rests on
(section 1), with the detail in `docs/CODEX.md`. Read it in order the first
time. Every command in it is a real `watermill` command, a `make` target, a
command from a tool you install yourself (`git`, `gh`, `bd`, and `claude` or
`codex`), or a standard shell command.

## 1. What this is and what is proven

Water Mill is a set of agents and checks that take one task at a time from a
project's task list, make the change, have it reviewed, and merge it. A task in
that list is called a **bead**. The list is kept by a command-line tool called
`bd`, from a project called Beads: `bd` is the tool, and one item in its list
is a bead. The **crew** is four agent roles that each do one part of a
bead, in this order: `millstone` writes the change and opens a
pull request, `bolter` reviews it against your written standards, `sluice`
checks it against what the bead asked and fixes what it can, and `tailrace`
merges it. You start each role in the agent you work in, Claude Code or Codex.

Here is what is proven and what is not.

- **The crew route works in Claude Code.** A bead goes through the four agents
  inside Claude Code, and a person, or one master session acting for a person,
  does the merge. Several hundred beads have landed this way on the author's own
  projects.
- **One run in Codex.** The crew's definitions are written for Claude Code.
  One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. `docs/CODEX.md` says what
  would change and ends in a checklist for a first run. Nobody has run that
  checklist, so every Codex step in this guide is unrun. If you use Codex, you
  are the first, and that checklist is where to report what happened.
- **The unattended engine is not proven.** `watermill run` is the command that
  works through a queue by itself, with no one watching. It has only been
  proven with stand-in agents and two supervised runs, where a person watched
  each step. It has never run a whole night. Nothing in this starter approves it
  for one.
- **You are early.** Nobody but the author had used either route before this
  starter existed. When a step here does not work for you, the guide is wrong,
  not you. To say so, open an issue on the repository you copied this from.

So the plan is: use the crew route, supervised, on small beads. Treat
`watermill run` as something to read about, not something to leave alone
overnight.

**How a Codex line is labelled.** Each Codex line in this guide ends in one of
four labels, and they are not equally strong. *Read in Codex's source* means a
file in Codex's own repository says so, and nobody has seen the behaviour.
*Printed by `codex --help`* means a real install printed the text, and no task
was run. *Codex's own account* means Codex's answer about its documentation,
whose pages were not opened by us: the weakest label. *To be tried* means nobody
has tried it. Where the facts could not be found, the line says *cannot tell*.
`docs/CODEX.md`, section 8, lists where each fact comes from.

**Where the two agents differ.** The install, the checks, the example project,
registering a project, every `watermill` command and `bd` are the same in both,
and are written once. These differ, and each has a Claude Code line and a Codex
line: which file holds the instructions, how a role is started and who writes
the commit lines (section 4), the guard on dangerous git commands (section 4),
cloud sessions (section 5), the master session (section 6), and the engine that
runs by itself (section 7).

## 2. What you need

| You need | Why | What it costs |
|---|---|---|
| GNU Make 3.82 or newer | The checks are a Makefile, and an older make would run them without their safety flags, so the Makefile refuses to start. macOS ships 3.81: on a Mac run `brew install make`, then type `gmake` wherever this guide says `make`. The factory also runs `make` itself, from each project's `watermill.yaml`: there write `gmake verify` and `gmake install`, or put the `gnubin` folder that `brew info make` names first on your PATH so that `make` is the new one | Free |
| A computer with `git` and Python 3.11 or newer | The factory is Python. `make install` builds its own virtual environment | Free |
| `bd` at version 1.3.4 | The task list. The starter pins this version so every machine writes the same files | Free to install. Check the install route in the `bd` project's own docs |
| `gh`, signed in (`gh auth status`) | Pull requests, checks and merges | Free |
| A GitHub repository for each project | The crew works through pull requests | A free account is enough to start. Private repositories use GitHub Actions minutes, and a plan includes a fixed number. Check GitHub's current terms |
| An agent, signed in: Claude Code or Codex | It does the work: you start each crew role in it. The crew's definitions are written for Claude Code and have run there. One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. (section 1) | Either needs a paid plan or API credit. Check each vendor's current prices before you start. The crew spends real money on every bead |
| Node and npm | Only if you install `bd` with npm: the command below, which `scripts/init.sh` suggests when `bd` is missing and `scripts/cloud-setup.sh` runs | Free |

`scripts/cloud-setup.sh` is the script the cloud sessions in section 5 run. It
installs `bd` pinned to 1.3.4 with
`env -u CI npm install -g --allow-scripts=@beads/bd "@beads/bd@1.3.4"`. You can
run the same command yourself on your own computer, in bash or zsh. It is
written that way because a recent npm skips the step that downloads `bd`'s
program unless `--allow-scripts` is given, and that step downloads nothing when
`CI` is set (`env -u CI` unsets it for this one command). Check it worked with
`bd --version`, which should print `bd version 1.3.4`; `bd binary not found`
means npm finished without that download: run the command again exactly as
written. Do not run the script with
`--force` on your computer: it is written for containers and it imports every
neighbouring checkout's task list into a live database.

No prices are written here on purpose. They change, and a number printed in a
guide goes stale.

## 3. First run

Goal: a built factory, an example project beside it, and a check that the
factory sees the project and its checks pass.

**The short way: run this one command.** Do 3.1 first, so that you are in a
folder named `water-mill`. Then:

```bash
scripts/init.sh --example
```

It is not `watermill init`, which writes a starter contract into a project of
yours. This one prepares the factory folder, once. It checks what you have and
says plainly what is missing, with the line that fixes each (it installs
nothing for you). It looks for `gh` and does not run it, so it cannot tell
whether you are signed in: run `gh auth status` yourself. If the folder is not
a git repository, it makes it one and
says so. It runs `make install` and then the full checks, and stops with their
own output if they are red. With `--example` it writes the practice project of
3.4 beside the factory, registers it and writes the crew into it as in 3.5, and
runs the preflight of 3.6.
That preflight looks for the agent command on your PATH, and only looks: it
never starts it. The command is `claude` (Claude Code's) unless you pass
`--agent`, so `--example` needs it: without it the script refuses before
changing anything, and `--no-example` runs everything else. **If you use
Codex**, run `scripts/init.sh --agent codex --example`: the preflight then looks
for `codex` instead, and the script prints the exact command to repeat it
(3.6). The script never guesses your agent: with only `codex` installed and no
`--agent`, it refuses `--example` and names that flag. That preflight passing
means only that the `codex` command was found; the check itself runs nothing
in Codex, and the unattended `watermill run` has no Codex adapter, so you run the crew's
roles in Codex yourself. Without a flag the script asks, when you are at the
keyboard and the `--agent` command is there, and skips it otherwise
(`--no-example` says no). It ends with three lines on what to do next. Exit
codes: 0 everything passed; 3 something it needs is missing and it changed
nothing; 1 a step failed part-way; 2 it did not understand its arguments and
changed nothing. Run it again whenever you like: each step checks before it
acts, and a second run changes nothing but the log of the example's preflight
in `runs/`, which git ignores. It never runs plain `bd init` in the factory and never
creates a GitHub repository. Outside the factory folder it writes the example
and, in your home folder, what its tools keep there: pip's download cache
(`~/.cache/pip`, from `make install`) and bd's `~/.dolt/config_global.json`
(from the `bd init` the example gets). bd sends usage metrics by default; the
script switches them off for the commands it runs (`BD_DISABLE_METRICS=1`), so
`make install` is the only step that uses the network.

On a Mac the script uses `gmake` when that is a GNU Make 3.82 or newer and says
which make it ran; it prints `gmake verify` where this guide says `make verify`.
For Codex, `scripts/init.sh --agent codex` also prints the Codex steps that
`docs/CODEX.md` describes, each with that page's evidence label (section 1). It
only prints them and performs none: nobody has run them in Codex, `bd setup
codex` edits `AGENTS.md`, and trusting a project is a choice Codex asks you for.
Section 2's table is what it checks, so you can read it first.

To have the script write bd's Codex files for you, add `--codex-setup`. It is
off by default. After the checks have passed it runs, in the factory folder,
`bd init --prefix water-mill --skip-hooks --skip-agents` and then `bd setup
codex` (never plain `bd init`, which the factory's tests refuse). bd writes
`.beads/` and a few lines of `.gitignore`, then `.codex/`,
`.agents/skills/beads/` and one link line of `AGENTS.md`; all of it is generated
by bd. bd commits `.beads/` itself when git has your name and email; the script
commits nothing. If `.beads/` is already a folder, `bd init` is not run over it;
if `.beads` is a file, the script refuses before changing anything. Run it again
and nothing more changes. In your home folder bd adds `~/.dolt/config_global.json`
(its usage metrics stay off). Trusting the project is still your step, in Codex;
nobody has run Codex on these files, so whether it loads them is to be tried
(`docs/CODEX.md`, section 2.1). The checks ran before bd wrote its files: run
`make verify` (`gmake verify` on a Mac) again afterwards.

3.1 to 3.6 below are the same steps one at a time, for someone who wants to see
each one. If the script ended with `done.`, you can skip to section 4.

**3.1 Get the starter.** Work in a copy of the starter that you own, never in the
original. The factory records your projects (`projects.yaml`), what it has learned
(`knowledge/`) and your task list (the `.beads/` folder, once you have made one)
in the repository itself, so the copy must be a repository you can push to. A
clone of the original points at a repository you cannot push to, and a fork stays
tied to the original, so make a copy of your own. There are three ways, given
here in the order to try them. Whichever you use, end with the copy in a folder
named `water-mill`, next to where your projects will live. Use that name: the
crew's agents look for the factory at `../water-mill` beside each project. (The
cloud setup script does not need the name: when it is run from a copy outside the
checkout it finds the factory by its files, `scripts/cloud-setup.sh` and
`bin/watermill`, and prefers a folder named `water-mill` when there is one.)

*Route 1: "Use this template".* The starter is a private repository, so you need
access first: ask the person who sent it to you to give you access. Then, only if
you were given access and the button is there, choose "Use this template" on the
repository's GitHub page, then "Create a new repository". It is one click, and
the copy starts with a fresh history: none of the original's commits come with
it. This guide cannot promise the button, because it appears only when the
repository's owner has switched the template setting on. If it is not there, use
route 2. Then clone your new repository:

```bash
git clone <your-copy> water-mill
cd water-mill
```

*Route 2: duplicate the repository.* This works whether or not the button is
there, and it copies the history. You need read access to the starter. On GitHub,
make a new empty repository of your own (add no README and no licence). Then run
these, with `<starter-url>` the address of the starter and `<your-copy>` the
address of your new repository. The first line makes a temporary full copy in
`water-mill-original.git`, the second pushes all of it to your repository, the
third deletes the temporary copy, and the last two clone your own repository into
the folder you will work in:

```bash
git clone --bare <starter-url> water-mill-original.git
git -C water-mill-original.git push --mirror <your-copy>
rm -rf water-mill-original.git
git clone <your-copy> water-mill
cd water-mill
```

*Route 3: a plain download.* If you download a zip or run the build command
yourself, you get plain files with no history, and some of the factory's own
tests need git. Without a repository they fail with `fatal: not a git
repository`. Routes 1 and 2 give you a repository already. After a plain
download run these once, in the folder:

```bash
git init -b main
git add -A
git commit -m "Start from the Water Mill starter"
```

*A later release of the starter.* `STARTER.md` in your copy records which commit of
Water Mill it was built from, which is how you tell which release you are on. To take a
later release into your copy, run the script in the LATER release's folder, never one in
your copy (your copy may be on a release that had no such script). It works the
same for a copy made with "Use this template", a duplicate and a plain download,
because it needs no shared history: every release lists the checksum of each file it
ships, your copy holds the list for the release it is on, so the script can tell which
files you changed and which you did not. Commit your own work first, then run these in
the folder that holds your `water-mill` folder (with a plain download of the later
release, unpack it as `water-mill-release` and run the second line):

```bash
git clone <starter-url> water-mill-release &&
python3 water-mill-release/scripts/take_release.py water-mill
```

That run only shows what would change and writes nothing: its first line says from which
release to which ("from <yours> to <the later one>"), then each file. Add `--apply`
before `water-mill` to make the change.

- It never touches `projects.yaml`, `projects/`, `knowledge/agent-runs/`, your task
  list's folder, `runs/` or `.venv/`. Your own lessons, in `knowledge/`, are never edited and
  never lose a line: lessons the later release ships that your copy lacks are added after
  your last line, and one you hold that the release dropped stays and is named.
- A file you did not change is replaced with the release's version, or removed if the
  release removed it. A file you changed and the release did not stays yours. A file
  you and the release both changed stays yours, and the release's version is written
  beside it as `<file>.release-new` so you can compare the two, keep what you want
  and delete the `.release-new` file.
- It stops, writing nothing, if your copy has uncommitted changes or is not a git
  repository (a plain download needs `git init` first, above), if the release folder
  is incomplete or edited, or if the release is older than your copy.
- It cannot tell which files you changed if neither your copy nor the release holds the
  checksum list of the release your copy is on. Then it says which list is missing and how
  the sender makes it, and does not guess: every file that differs from the release stays
  as it is (one you do not have stays missing), the release's version is written beside
  it as `<file>.release-new`, and nothing is removed.
- It leaves the change uncommitted: nothing is staged, committed or pushed. Look at
  `git diff`, run `make install` and `make verify` (type `gmake` on a Mac), then commit.
  When projects are registered and the release changed the files that tell them how to
  work, its output says to run `./bin/watermill sync <project> --local` for each of them;
  it does not run that. Its output ends with the commands that undo exactly this change
  before you commit: a `git restore --source=HEAD` of each file it changed and an
  `rm -f` of each file it made, which the git guardrail allows.

**3.2 Install and check.** The **gate** is the one command whose result decides
whether work is kept. For the factory itself it is `make verify`: a guard, the
linter, then the full suite. Run both targets.

```bash
make install
make verify
```

If `bd` is not on your PATH, the gate skips the tests that need a real `bd`,
and its last line counts them as skipped. A skip means those tests did not run.
It does not mean they passed. To see why each was skipped, run
`.venv/bin/python -m pytest -q -rs tests/`: each one says "needs real bd".
Install `bd` (section 2) before you trust a green gate.

`make install` makes a `.venv` folder and installs the packages. `make verify`
ends with `verify: passed` when everything holds. On a cloud container used to
check this guide, install took a few seconds and verify about two minutes.

**3.3 Check that the factory is empty.**

```bash
./bin/watermill projects
```

It prints `No projects registered. Add one:  watermill add <name> <path>`. The
**registry** is the file `projects.yaml`, the list of repositories this factory
drives. It starts empty. The starter holds none of the author's projects. It does
hold some lessons about running the factory itself, from the factory it was built
from; section 8 says what they are.

**3.4 Make the example project.** The starter includes a script that writes a
small practice project: a till that turns receipt lines into a total. It has a
real test suite, a gate (`make verify`) and three beads. It also has a **fence**,
which is the list of files a task may never change: the factory names it in the
agent's prompt and then checks it against the finished diff. Of the three beads,
one is plain, one is a change whose obvious solution breaks the gate (the
project's rule is that money is whole cents, never a float), and one is a change
whose obvious solution crosses the fence. The second and third are there so you
can watch each check refuse.

```bash
scripts/make-example.sh ../example
```

The script writes `../example` as its own git repository on the branch `main`,
with one commit, and prints `three ready beads (bd ready)`. It refuses a
directory that is not empty (exit 3) and writes nothing. It needs only
`python3`, `make` and `git`, and uses `bd` when it is there. bd sends anonymous
usage metrics by default and records that choice in `~/.config/bd`; the script
sets `BD_DISABLE_METRICS=1` for the bd it runs, so neither happens, and it
changes nothing for the `bd` commands you type later (set the same variable in
your shell, or run `bd metrics off`, if you want that too). The project sits
beside the factory:

```text
code/
  water-mill/
  example/
```

Check it before you involve the factory:

```bash
cd ../example
make verify
bd ready
cd ../water-mill
```

`make verify` ends with `OK` and `bd ready` lists the three beads. To watch the
gate refuse, edit `till/receipt.py` so that tax is charged on `self.subtotal`
instead of `self.subtotal - self.discount`, run `make verify` (two tests fail),
then put it back with `git checkout -- till`. The project's own `README.md` lists
more to try.

**3.5 Register it.** A **contract** is a project's `watermill.yaml`, the only
thing the factory knows about the project. The example already has one, and its
`name` is `example`. **Canon** is the folder `canon/` in the factory that holds
the one master copy of every file projects share, such as the crew's
definitions. `--no-sync` skips the step that copies canon into the project,
because you run it on its own below, to see what it changes.

```bash
./bin/watermill add example ../example --no-sync
./bin/watermill validate example
```

`add` prints `registered example -> ../example`. `validate` prints
`example: ok` with the gate, branch, queue and fence it read, and two notes:
the example has no review command (so `watermill land` would refuse it) and no
backup check. Neither matters for practice. Then comes a line saying the
project's synced files DIFFER from canon, with the number of files missing and
the names of the first three, and `validate` exits 1. That is the truth at this
point: the crew's files are not in the example yet. The line names the command
that puts them there, which needs no GitHub:

```bash
./bin/watermill sync example --local
./bin/watermill validate example
```

`sync example --local` writes, into the example, the files `watermill sync` would
put in a pull request: the four crew role files in `.claude/agents/`, the
skills in both `.claude/skills/` and `.agents/skills/`, the git guardrail script
and its entry in `.claude/settings.json`, and the beads-sync workflow. It then
makes one local commit of exactly those files on the branch you are on, and says
so. It pushes nothing and opens no pull request. It refuses (exit 3, nothing
written) when the example has a git remote (then the plain `watermill sync`,
the pull request, is the route), when it has uncommitted changes, when a file canon would
write already exists and was not put there by an earlier sync, or when `.gitignore`
would keep a written file out of the commit; `--no-commit` writes the files and
leaves the commit to you. Run again once that is committed, it finds nothing
to do. `validate` then prints `example: synced files match canon` and exits 0. `scripts/init.sh
--example` does this step for you, so after it the example is already synced.

What this gets you, and what it does not. Claude Code reads the crew files in
`.claude/agents/` and the skills in `.claude/skills/`. For Codex, the skills are
also in `.agents/skills/`, the folder Codex's own account names for a
repository's skills; whether Codex picks them up is to be tried (`docs/CODEX.md`,
row T11). Codex is not shown to read `.claude/agents/` by itself: your first
message to each role names its role file (`docs/CODEX.md`, section 3). The git
guardrail is a Claude Code hook, wired in `.claude/settings.json`; Codex's own
account names `.codex/hooks.json` and `.codex/config.toml` as the places for
hooks, so with Codex you get the script as a file, not a guardrail that runs
(`docs/CODEX.md`, section 4). A real project of yours that is on GitHub takes the
pull request instead (section 7): `--local` refuses a checkout that has a git
remote and names the plain `watermill sync`. Once your own example is on GitHub with `main` pushed, `watermill
sync example` finds the files already there and opens nothing.

**3.6 Run the preflight with the gate.**

```bash
./bin/watermill doctor example --gate
# with only Codex installed (no claude command):
./bin/watermill doctor example --gate --agent codex
```

This is the check that matters on a first run. It lists each check as `ok`,
`skip` or `REFUSE`, runs the project's gate once, and exits 0 when nothing
refused. Look for `work available    3 ready` and
`baseline gate     make verify in 0s`. A refusal exits 3 and changes nothing.
The most likely one on a project of your own is `clean tree`: an untracked file
(a `__pycache__` folder, say) that needs a `.gitignore` line or a commit. Without
the agent command on your PATH it also refuses on `tooling` (`missing: claude`,
because `--agent` defaults to `claude`). If you use Codex, type the second
command of the block instead: it looks for `codex` and passes when that command
is found, which says nothing about Codex itself.

`make doctor` runs the same check over every registered project, without the gate. It
looks for `claude` unless you type `make doctor AGENT=codex`; either way it only
looks for the command and runs nothing.

**Which steps need a GitHub repository.** None of 3.1 to 3.6 does, and neither
does a practice run with an agent that does nothing:

```bash
./bin/watermill run example --max-spend 5 --max-tasks 1 --supervised --agent true
```

With `--supervised` it stops after each task and asks `Continue? [Y/n]`. It
prints `discarded: no commit and no changes -- the agent did nothing`, which
proves the plumbing and not an agent. It leaves the example checked out on a
branch named `watermill/<date>-<time>`, and the next run is refused
(`on base branch`) until you run `git checkout main` in the example.

One thing does need a GitHub repository: a crew run, because `millstone` opens a
pull request for every bead. The crew's files are already in the example (3.5),
so create a repository of your own (`gh repo create`) and push `main` to it. That
is section 4. A plain `watermill sync example`, the pull-request form, is for a
project that is already on GitHub (without an `origin` remote it fails with
`git fetch --quiet origin main failed`).

That is the whole path without GitHub. You now have a factory that can see a
project, run its gate and name what it would refuse.

## 4. Your first bead through the crew, on your laptop

You do the work in your agent, Claude Code or Codex, opened in the folder of
the project. The crew's definitions live in the project's `.claude/agents/`, one
file per role. Claude Code reads them there. Codex is not shown to read that
folder by itself, so with Codex your first message to each role names its role
file (`docs/CODEX.md`, section 3). They arrive there when the
sync pull request from section 7 is merged, so for a real project do section 7's
`watermill sync` first. The example already has them (`scripts/init.sh
--example`, or `./bin/watermill sync example --local`, 3.5); create a GitHub
repository for it and push `main` before the crew opens a pull request.

**Which file holds the instructions.** The repository's rules are written in
one file, and which one depends on the agent.

- **Claude Code:** reads `CLAUDE.md` by itself, at the root and in every folder
  you work in.
- **Codex:** reads `AGENTS.md` and not `CLAUDE.md`, where an `AGENTS.md` exists
  (read in Codex's source, and Codex's own account agrees; `docs/CODEX.md`,
  section 6, point 1). In this starter `AGENTS.md` carries what `CLAUDE.md`
  carries, and a test keeps the two from drifting apart. In a project of yours,
  `bd init` writes both files; keep the rules the crew needs in both, or begin
  your first message with "Read `CLAUDE.md` and the `CLAUDE.md` of every folder
  you touch" (to be tried; row T4 of `docs/CODEX.md`).

**What a bead needs.** Look at one before you run it:

```bash
bd ready
bd show <bead-id>
```

A well-specified bead names its goal, the files to change, a check specific to
this change, and what is out of scope. Section 7 shows one.

**What to type.** One sentence, in your agent, opened in the project:

```text
run bead <bead-id> through the mill
```

The order, who merges, one agent at a time and what to report are written in a
skill called `mill` (`.claude/skills/mill/SKILL.md`; `watermill sync` copies it
into your project with the crew's definitions), so you do not type them. What it
does with that sentence: it starts `millstone`, `bolter` and `sluice` one at a
time, hands each the pull request and the reports of the one before, stops when
`sluice` has reported and does not start `tailrace`, the agent that merges, so
you merge yourself. To let `tailrace` merge, say so in the same sentence: `run
bead <bead-id> through the mill and merge it`. It ends with one report. The
crew needs a remote on GitHub, where `millstone` opens the pull request; in a
cloud session (section 5) it also needs the session's own `claude/...` branch,
so say the sentence on that branch, not on `main`. In a cloud session the skill
checks both before the first agent and stops if one is missing.

- **Claude Code:** the sentence is enough: the skill's description says it is for
  that request, so Claude Code should load it. Claude Code also lists a skill as a
  slash command named by its folder, so `/mill` with the bead id should do the
  same; nobody here has typed it. The skill is a file, not a second copy of the
  crew: change what an agent does in its own file.
- **Codex:** the same skill is delivered at `.agents/skills/mill/SKILL.md`, and
  what you would say is `Follow .agents/skills/mill/SKILL.md for bead
  <bead-id> in this repository.` One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. Whether Codex follows this skill is not
  among what that run showed (to be tried;
  `docs/CODEX.md`: row T11 for whether Codex finds the skill, rows T1 and T2 for
  whether it can start a role). Codex's own account says `.agents/skills/` is
  where it looks for a repository's skills. If it cannot start the roles
  itself, there are two routes, and neither has been run (to be tried; section 3 of
  `docs/CODEX.md`). One is a Codex session per role, started one after another by
  you, in the order the skill gives, whose first message names the role file. The
  other is a custom agent per role, a small file in `.codex/agents/` that points at
  the role file (Codex's own account; the sketch of such a file is in
  `docs/CODEX.md`, and this starter ships none). A first message for the first
  route:

  ```text
  Follow .claude/agents/millstone.md as your instructions for bead <bead-id> in
  this repository. Where it names a Claude Code feature, use the matching row of
  section 3.1 of docs/CODEX.md in the factory (../water-mill). Stop when you have
  opened the pull request and written the note for the next agent, and tell me
  what you did.
  ```

  Then send the same message for the next role in a new session each time, with
  the pull request number in place of the bead.

Stopping before `tailrace` is the safe way to start. Once you trust the first
three, add "and merge it" and let the fourth merge. In the author's own practice
a master session (section 6) reviews and merges each pull request, and
`tailrace` only confirms that the checks on it are green.

A **handoff note** is the file an agent writes before it stops: where things
stand, what was tried and did not work, what to read first. There is one file
per bead, named by the bead's id without its project prefix, in the folder your
project's instruction file (`CLAUDE.md`, and `AGENTS.md` for Codex) names for
it. If it names none, the crew uses `brain/handoffs/mill/`. Each agent adds its own dated section. On a laptop the
note is never part of the bead's pull request. `tailrace` commits it after the
merge; if your main branch takes pull requests only, it lands as a pull request
from `docs/<slug>-handoff` that `tailrace` merges itself, only if it holds nothing but
handoff notes and run records and its checks are green, and the bead's closing goes
alone on a `claude/<slug>-close-beads` branch for the beads-sync workflow to carry to
`main` (no pull request). On a protected `main` that workflow needs the
`BEADS_SYNC_TOKEN` secret (the workflow file says how to make it); without it the
workflow fails and the bead stays open on `main`. If a run
stops before the merge, the report gives you the commands for each note. A rule
in your own `CLAUDE.md` that puts handoffs on the bead's pull request wins. These
steps are proved in git, in a practice project; no agent has been run through
them.

**The guard on dangerous git commands, and who writes the commit lines.** These
two differ, and both are written into the crew's rules.

- **Claude Code:** a hook, `.claude/hooks/block-dangerous-git.py`, wired in
  `.claude/settings.json`, refuses commands such as `git stash` and `git reset
  --hard` before they run. `watermill sync` copies it into your project. The
  crew's definitions tell each agent to end every commit with three lines:
  `Mill-Agent`, `Mill-Bead` and a `Co-Authored-By` naming the model its own
  session names.
- **Codex:** the starter ships no hook file for Codex, because nothing here has
  been run, and until one is made the list of commands never to run, in
  `AGENTS.md`, is a request that nothing enforces. Codex's source describes a hook
  that runs before a tool call and can refuse it, with the same fields the Claude
  Code guard reads (read in Codex's source; `docs/CODEX.md`, section 4, to be
  tried). Whether Codex adds a trailer to a commit of its own: cannot tell
  (Codex's own account). Write the three lines by hand, with the model your own
  session names, and read the last lines of each commit message before you push
  (`docs/CODEX.md`, row T10).

**What each agent does and hands on.**

| Agent | Does | Hands on |
|---|---|---|
| `millstone` | Works in its own copy of the repository (a git worktree). Claims the bead, writes tests that fail first, makes the change, pushes a branch named `bead/<short id>` and opens a pull request that shows the failing run | The pull request, and the first section of the handoff note |
| `bolter` | Reads the diff against `CODING_STANDARDS.md`, `docs/adr/`, `CONTEXT.md` and the folder `CLAUDE.md` files. Report only: it never pushes | A report that separates what breaks a written rule (blocking) from style points (advisory), and its own section of the note |
| `sluice` | Checks the pull request against the bead, the fence and the red-before-green evidence. Runs the checks itself. Fixes what is in scope on the branch. The only reviewer that pushes | Its verdict and its section of the note |
| `tailrace` | Checks the pull request's checks are green, squash-merges, closes the bead, marks the note landed | The merge, and the final section of the note |

**What you check before you merge.** Do these every time, even when all three
agents said yes.

1. The pull request's head is the commit the agents reported.
2. The diff touches nothing in the fence, unless the bead said to.
3. The checks on the pull request are green, and the gate passes when you run it
   yourself on the merged result.
4. The pull request shows the new tests failing before the change and passing
   after. If it says "docs only", check that no code changed.
5. You read the diff.
6. Read the handoff note, start with what failed.

Then merge. A **finding** is a sentence the factory records about what it
learned, so a later agent can look it up. Any of the crew's agents may record
findings as they go. Section 8 explains where they live.

A **cell** is the factory's word for a project it drives, as in the `--cell`
option of `recall`, which limits an answer to one project.

## 5. The same in cloud sessions

A cloud session is an agent running in a container instead of on your computer.
It starts from a clean clone of one repository. Everything in this section was
learned in Claude Code's cloud sessions, on claude.ai, by getting it wrong, and
the rest of it is written for them. Codex has a cloud of its own; the Codex
paragraph at the end of the section says what is known about it, which is little.
Several things differ from a laptop.

- **A clean clone has no `bd` and no task database.** The task list lives in a
  local database, not in the clone. `scripts/cloud-setup.sh` installs `bd`
  pinned to 1.3.4, builds the database of every checkout beside it from that
  checkout's tracked `.beads/issues.jsonl`, and runs `make install`. It does
  nothing outside a cloud session. It also sets `BD_DISABLE_METRICS=1` (bd's
  own switch for the usage metrics it sends by default) for its own `bd`
  commands and in the session's `CLAUDE_ENV_FILE`, so every later `bd` in that
  session has it; a `bd` you run on your own computer is not touched.
- **A synced project gets the session-start hook only if it asks.** The
  factory's own `.claude/settings.json` runs the setup at session start through
  `scripts/session-start.sh`. `watermill sync` copies only the git guard into a
  project, unless that project's entry in `projects.yaml` says
  `session_start_hook: true` (off by default). Then sync also merges one
  `SessionStart` hook into the project's `.claude/settings.json`, in the same
  pull request as the rest. It looks beside the project for the factory (a
  folder named `water-mill` first, then any folder holding
  `scripts/cloud-setup.sh`, `scripts/session-start.sh` and `bin/watermill`) and
  runs `scripts/session-start.sh` there: the setup, then `bd prime`, in one
  command, because hooks for one event may run in parallel. It does nothing,
  and exits 0, when the factory is not on disk at session start, which is the
  case in a plain cloud session, so it only helps where your environment
  already puts the factory there. A project that already has a `SessionStart`
  hook of its own is left alone, whether it asked or not, and `watermill sync
  <name> --dry-run` prints a `note` line saying so. Take the key out and the
  next sync removes the hook it installed.

  For a project that did not ask, run
  `bash /home/user/water-mill/scripts/cloud-setup.sh` by hand once the factory
  is attached (below), or add an entry like this one to the project's own
  `.claude/settings.json` yourself:

  ```json
  {
    "hooks": {
      "SessionStart": [
        {
          "matcher": "",
          "hooks": [
            {
              "type": "command",
              "command": "f=/home/user/water-mill/scripts/cloud-setup.sh; [ -f \"$f\" ] && bash \"$f\"; bd prime --hook-json",
              "timeout": 600
            }
          ]
        }
      ]
    }
  }
  ```

- **Why `BD_DOLT_AUTO_PUSH=false`.** `bd` keeps its database in a tool called
  Dolt, and it can push that database to your git remote. A cloud session may
  only push a branch, so that push fails with a 403. The setup script turns it
  off for the session. Put `BD_DOLT_AUTO_PUSH=false` in front of every `bd`
  command you type there yourself.
- **The `claude/*` branch.** A cloud session can only push the branch it was
  given, named `claude/` followed by something. That branch is the pull request
  branch for every bead in the session. The crew's definitions say so in their
  cloud section and do not make `bead/...` branches there.
- **The beads-sync workflow.** Bead changes made in a session travel as a commit
  of `.beads/issues.jsonl` on the `claude/*` branch. A GitHub workflow,
  `.github/workflows/beads-sync.yml`, copies them onto `main` when such a push
  arrives. It reaches your project through the same sync pull request as the
  crew files. It never runs inside a pull request, because a bead file in a pull
  request conflicts on line order alone.
- **GitHub is REST only.** In a cloud session `gh pr create` and `gh api
  graphql` fail. The agents use `gh api repos/<owner>/<repo>/...` instead. The
  crew's cloud sections already say how.
- **Handoff notes are committed.** The container is thrown away, so a note that
  stayed on disk is lost. The crew keeps them in a staging folder during review
  and `tailrace` commits them after the merge, so a review does not push a
  commit that only changes a note and run your checks again.

**Attach the factory read-only, so `recall` works.** A cloud session starts with
one repository, and the context graph (section 8) is in the factory. Nothing
makes the factory appear beside your project, so whoever starts the session
must say so. This is the paragraph to paste into the session's prompt. Replace
`<url>` with the address of your copy of the factory.

> Attach water-mill read-only so recall works. Call `add_repo` for water-mill
> with `access: "read"`. In `/home/user`, run `find . -maxdepth 1 -name '*:*'`
> (it must print nothing), then the one clone it gives, as
> `git clone --depth 1 <url> /home/user/water-mill` (beside the cell:
> `review --lag` finds the cell through `../<cell dir>`), then
> `register_repo_root`.
> Run `/home/user/water-mill/scripts/cloud-setup.sh` once. In every Bash call
> that needs it, `export WM=/home/user/water-mill`. A cell that gates against
> its base needs `git fetch --deepen=50 origin main` in the cell first. Before
> each bead ask by file, `"$WM/bin/watermill" recall --path <file> --cell <name>`,
> and by words (`recall "<question>"`) if that finds nothing or fails, with
> `<name>` the cell's name in `$WM/projects.yaml` (not always its folder's), and use
> `agents whoami` and `agents record` as your definition says. Do not run
> `remember`, `confirm`, `supersede` or `annotate-finding`: write the lessons
> under "Lessons for the graph" in the handoff and end it with
> `Findings: NEEDS_MANUAL`. Never push to water-mill. If `add_repo` is
> denied, do not retry it: report BLOCKED with the denial to the master and run
> the crew without `$WM`, as the agents' Cloud mode section says.

Put your project at `/home/user/<project folder>` beside the factory. The
registry keeps each project's path as you gave it to `add`, relative to the
factory, so a project registered as `../my-project` is found at
`/home/user/my-project` only when the factory is `/home/user/water-mill`.
`watermill review --lag` reads handoff notes through that path, and the crew
finds the factory at `../water-mill`.

The crew writes lessons down but never records them itself in that mode, so no
session can push to your factory and every finding stays a person's judgement.

**Codex cloud tasks.** Nothing above has been run in a Codex cloud task, and the
facts that decide whether it could apply are mostly not known.

- **Codex:** Codex's own account says its cloud has environments with setup
  steps, tools, network access and secrets, and that a task can end in a commit
  or a pull request. No variable saying "this is a Codex cloud run" was found, in
  Codex's source or in Codex's own account, so the crew's cloud switch, which
  reads `CLAUDE_CODE_REMOTE`, would read as not set and the laptop steps would
  apply. Whether a branch named `claude/<something>` may be pushed, and whether
  uncommitted files survive a task: cannot tell. A session-start hook would be a
  `.codex/hooks.json` file that runs only after the project is trusted (Codex's
  own account; read in Codex's source). Do not try a cloud run until the unknowns
  in `docs/CODEX.md`, section 7a (rows T6 to T8, T13 and T14), are settled (to
  be tried).

## 6. Running many beads: the master-session routine

One bead at a time through your own hands is how you learn. Once it works, the
way to run many is to keep a **master session**. It is the one session you talk
to, in your agent. It does three things and no more.

- It keeps the conversation with you.
- It files beads, and it starts one crew session for each group of related
  beads.
- It does not write code itself.

Everything else is delegated, and everything that is merged is checked by the
master first.

This routine was learned in Claude Code, where the master is a session that
starts the crew's sessions itself. The two agents differ in how a session is
started, and the review steps further down are plain `git` and `gh`, the same
in both.

- **Claude Code:** the master starts one crew session for each group of related
  beads, and writes each one the prompt below.
- **Codex:** nobody has run a Codex master. What this guide can say is to start
  each role's Codex session yourself, as section 4 describes, and to paste the
  parts of the prompt below that apply into the first message of each (to be
  tried; `docs/CODEX.md`, section 3).

**Which beads share a session.** Beads that change the same files go to the same
crew session, in order. Beads that do not can run in parallel sessions. A later
bead may be built on an earlier bead's branch, but its pull request opens only
after the earlier pull request has merged.

**The crew prompt.** The master writes one prompt for each crew session. The
procedure for running a bead through the crew is the `mill` skill (section 4), so
the prompt does not repeat it. A master adds only what the skill cannot know: who
it is and who the crew reports to, which beads and in which session, the project's
setup and off-limits paths, which branch name each pull request uses, where the
notes go, who merges, and the rules that override an agent's definition. The
parts below go in this order. Copy the skeleton and fill the placeholders.

```text
1. WHO YOU ARE
You are the crew orchestrator for <project>. You report to the master session,
never to the person. Send reports with <how the master is reached>.

2. WHAT THIS WORK IS FOR
<two or three sentences: what the beads below are meant to achieve>

3. SETUP
- Read first: <CLAUDE.md (AGENTS.md for Codex), CODING_STANDARDS.md, the files the beads touch>
- Beads in the cloud: prefix every bd command with BD_DOLT_AUTO_PUSH=false, and
  run `bd import -i .beads/issues.jsonl` first.
- The gate is <command>. It must be green before a pull request is reported.
- Off limits (the fence): <paths>. Do not change them unless a bead says so.
- Never: push to main, force-push, skip or delete a test to get green.
- <If the project is not the factory: paste the "attach the factory read-only"
  paragraph from section 5 here.>

4. HOW TO RUN EACH BEAD
For each bead below, follow the `mill` skill. It already says the order, one
agent at a time, what each agent is handed and that tailrace does not run. The
master merges: do not add "and merge it".

5. ONE PULL REQUEST PER BEAD
Each bead gets its own pull request and its own new branch name. Never reuse a
branch name that an earlier bead pushed.

6. HANDOFF
Write one note per bead to <folder>/<bead id without prefix>.md. End each note
with one line: Findings: NEEDS_MANUAL, or the ids you recorded.

7. REPORT TO THE MASTER, FOR EACH BEAD
The `mill` skill says what a report holds (the pull request and its head commit,
the test counts, what was not verified, whose each ruling was). Also report, in
plain words, what changed for a user and which statements in the docs the change
makes false.
Report once, on a green head. Do not re-run the gate each time main moves.

8. AFTER A MERGE
When the master tells you a pull request merged: close the bead, mark the note
landed, and start the next bead from main.

9. CLOUD NOTES
<GitHub is REST only; push only your claude/* branch; no docs-only push while a
pull request is open; the container is thrown away>

10. RULES THAT OVERRIDE ANY AGENT DEFINITION
<list the session's rules that must win over what an agent's own definition says,
for example "only the master records findings: do not run remember". Repeat this
list in the prompt you give EVERY agent, not only the first.>

11. THE BEADS, IN ORDER
- <bead id>: <one line>. Careful: <one trap or limit>.
- <bead id>: <one line>. Careful: <one trap or limit>.
```

**How the master reviews each pull request.** The crew's report is a lead, not
proof. Do these steps, in this order, every time. The commands are written for
a laptop. In a cloud session use `gh api` in the same places.

1. Fetch.

   ```bash
   git fetch origin
   ```

2. Check that the pull request's head commit is the one the crew reported. If it
   is not, stop and ask the crew.
3. Check out exactly that commit in a separate worktree, so your own work stays
   as it was.

   ```bash
   git worktree add --detach ../review-<pr> <head-sha>
   cd ../review-<pr>
   ```

4. Merge main into it, and read the result of that command itself. Do not put a
   pipe after it. A pipe once hid a failed merge, and the gate then passed on a
   tree with conflict markers inside a comment.

   ```bash
   git merge --no-edit origin/main
   echo "merge exit: $?"
   ```

5. Search for conflict markers. No output means none.

   ```bash
   git grep -n -E '^(<<<<<<<|>>>>>>>)( |$)'
   ```

6. Clear caches, so a stale build cannot make a failing tree pass.

   ```bash
   find . -name __pycache__ -type d -prune -exec rm -rf {} +
   rm -rf .pytest_cache
   ```

7. Run the whole gate on the merged result, never a part of it.

   ```bash
   make verify
   ```

8. Compare the test counts with the crew's. A different number is a question for
   the crew, not a detail.
9. Read the diff.
10. Squash-merge, naming the head commit you checked, so a push that arrived a
    moment ago makes the merge refuse instead of merging unseen code.

    ```bash
    gh pr merge <pr> --squash --match-head-commit <head-sha>
    ```

    In a cloud session the same merge is a REST call with the same commit:
    `gh api -X PUT repos/<owner>/<repo>/pulls/<pr>/merge -f merge_method=squash -f sha=<head-sha>`.
    A 409 means the head moved. A 405 means it is not mergeable: merge main in
    and review again.
11. Tell the crew session that it merged.

Then remove the review worktree (`git worktree remove <path>`).

**What went wrong, and the rule each failure left behind.** Keep these in the
prompt in your own words.

- A crew re-ran its gate every time main moved and never reported. So a crew
  reports once, on a green head, and the master runs the gate on the merged
  result.
- A crew wrote "the owner decided" about something the master had decided. So a
  report says whose decision each ruling was.
- A session hit its usage limit and sat silent for hours. So the master
  schedules a check-in for every crew session it starts and does not wait on
  silence.
- A bead's push reused a branch name whose earlier commit was not on main, and
  the push was rejected. So every bead's push uses a new branch name.
- A reviewing agent followed its own definition and wrote to the findings file,
  when the session's rules said only the master records findings. So the prompt
  for every agent, not only the first, repeats the rules that override that
  agent's definition.

**What only you do.** The master does not do these, and neither does any agent.

- Merging a change into a file that is off limits (the fence).
- Anything in a repository's settings.
- Creating repositories.
- Every decision about what the product should do.

## 7. Your own project

Do the four prerequisites in this order. Each one makes the next safe. A project
missing one can still be registered and driven with a person watching. It must
not run by itself overnight.

1. **A gate that catches real breakage.** Set `commands.gate` to exactly what
   your CI runs: not a subset and not a faster variant. Then break something on
   purpose and check the gate fails. A gate that cannot fail looks the same as a
   gate that ran. `./bin/watermill doctor --gate` proves it runs. The workflow
   this folder ships, `.github/workflows/verify.yml`, installs `bd` (the version
   pinned as `BD_VERSION` in `scripts/cloud-setup.sh`, from the npm registry)
   before `make verify`, so CI needs that registry. Under CI (`CI` set) a test
   that skips fails instead, so a check cannot silently stop running.
2. **A verified restore.** If your project holds data, `commands.backup_check`
   must exit zero only when a restore has been done and checked recently, not
   when a backup file exists. A project with no data to lose can leave it out.
   `validate` will say it has no backup check each time, which is true.
3. **A fence.** Ask: what has broken this project in production before? What can
   weaken the gate (the Makefile, the CI workflow, the linter config, the test
   helpers)? What took a long argument to decide? What holds credentials? The
   contract itself belongs in it. `validate` warns when the fence is empty. An
   empty fence is valid and a bad idea.
4. **A queue deep enough that the agent never invents work.** Create the beads
   first. `watermill run` refuses an empty queue with the words "generate
   tasks, do not raise caps". `doctor` prints the same words on an `ok` line
   and does not refuse.

Then, from the factory, write the project's contract:

```bash
./bin/watermill init ../my-project
```

`init` writes a commented `watermill.yaml` into the project. Edit it and commit
it in the project before anything else: preflight refuses a tree with an
untracked file, and a new `watermill.yaml` is one until it is committed. `init`
writes `gate: make verify`, `install: make install` and a beads queue, so your
project needs a `verify` target or whatever you put in `gate`. Then make the
task list, in the project:

```bash
bd init --prefix my-project
```

`bd init` makes its database folder, `.beads/`, and also writes and commits its
own instruction files: `AGENTS.md`, `CLAUDE.md`, a hook in
`.claude/settings.json` that runs `bd prime`, and folders for other agent
tools. Those files are what tell an agent in your project to use beads. Run with
`bd` 1.3.4 in a throwaway project, it also wrote the files Codex would use:
`.codex/hooks.json`, `.codex/config.toml` and `.agents/skills/beads/SKILL.md`.
That was seen by running `bd`, not by running Codex (`docs/CODEX.md`, section
2.1). It also points git's hooks at `.beads/hooks/`. Add your first beads with
`bd create` (an example is below). Then register the project, from the
factory. Register it under its folder's name: the crew gives the folder's name
to `recall` as the project's name.

```bash
./bin/watermill add my-project ../my-project --no-sync
./bin/watermill validate my-project
./bin/watermill doctor --gate my-project
# with only Codex installed, that last line is instead:
./bin/watermill doctor --gate my-project --agent codex
```

`validate` reports the contract and the line saying the project is not synced
yet (for a checkout with no git remote, `watermill sync my-project --local`
writes the crew files and makes one local commit instead of opening a pull
request; section 3.5 says what it does and refuses). `doctor` refuses with `no beads database found` when `bd init` has not
run, and with a task list but no bead it prints "queue is empty -- generate
tasks, do not raise caps" on an `ok` line.

**The sync pull request.** For a project with a git remote, plain `watermill add
my-project ../my-project` (no `--no-sync`) and `watermill sync my-project` open a
pull request that adds the crew, the skills, the git guard and the beads-sync
workflow. (With no git remote, plain `add` writes the same files and makes one
local commit instead.) The pull request needs an `origin` remote on GitHub that
already has your base branch, and `gh` signed in. Preview it with
`./bin/watermill sync my-project --dry-run` first. The factory never merges that
pull request. You do. Until it merges, `validate` prints that the synced files
DIFFER from canon and exits 1.

**Writing the fence.** The fence goes in `fence.paths` in the contract: the list
of paths that a task may not touch. The factory puts it in the agent's prompt
and then compares it to `git diff --name-only` after the agent stops, staged,
unstaged, untracked and committed. A task that touches a fenced path loses all
of its work, however good it was.

**What a good bead looks like.** It names its files, so the agent does not
search. It has a check specific to this change, not "the gate passes". It has an
out-of-scope clause that lists protected files, even ones that look unrelated.
A bead that needs a judgement call does not belong in a queue the agent works
alone. For example:

```bash
bd create "Add a whisper function" -t task -p 2 -d "Goal: add whisper(text) to shout.py, lowercase with a trailing period. Files: shout.py, tests/test_shout.py. Verification: a new test in tests/test_shout.py fails first, then passes. Out of scope: Makefile, watermill.yaml, anything under .github/."
```

A bead for the crew route can be looser than one for `watermill run`, because a
person is watching. Keep it this tight anyway while you learn.

**Handoffs and standards.** The crew writes handoff notes to
`brain/handoffs/mill/` unless your project's `CLAUDE.md` (or `AGENTS.md`, which
is the file Codex reads) names another folder.
Keep that default: `review --lag` reads only that folder. The crew also reads
`CODING_STANDARDS.md`, `CONTEXT.md` (your words and what they mean) and
`docs/adr/` (decisions and why) if they exist. A missing one is never a finding by itself, but bolter has nothing to
review against without them.

**Where the project must sit.** Keep projects next to the factory, because the
crew finds the factory at `../water-mill`. `watermill review --lag` (which
lists beads that landed with no finding) reads `brain/handoffs/mill/` at the
path in the registry, and the factory's own `HANDOFF-mill/`. A project whose
checkout is there without that folder, because nothing has landed yet or its
notes are kept elsewhere, is listed under `No handoff folder
brain/handoffs/mill, so not checked`. A registered path that is not a folder on
this machine is listed under `Checkout not found, so not checked`. If
`projects.yaml` is missing or cannot be read, a `Registry not read` line says
why, and only the factory's own notes are checked.

**The first supervised run.** `watermill run` is the engine from section 1. If
you want to see it work without spending anything, pass it an agent that does
nothing.

```bash
./bin/watermill run my-project --max-spend 5 --max-tasks 1 --supervised --agent true
```

It ends with the task discarded (`no commit and no changes -- the agent did
nothing`) and proves the plumbing, not an agent. The run leaves your project
checked out on the branch it made, named `watermill/<date>-<time>`. Run
`git checkout main` there before the next run, or preflight refuses with
`on base branch`. `./bin/watermill report my-project` prints what it did. Then
read `docs/CALIBRATION.md` before you let any real agent run it.

**Which agent the engine runs.** `watermill run` starts one agent command for
each task, and `--agent "<command>"` chooses it.

- **Claude Code:** the default. The engine starts `claude` in print mode and reads
  the cost from the keys it prints. The two supervised runs in section 1 used it.
- **Codex:** not usable today. The engine reads cost only from the keys Claude
  Code prints, and `codex exec --json` prints token counts and no dollar amount
  (read in Codex's source, printed by `codex --help`; Codex's own account agrees),
  so a task's cost would be unreadable and the third such task halts the run.
  Use the crew route of section 4 with Codex, supervised, and read `docs/CODEX.md`,
  section 5, for what would have to change.

**When you change the factory itself.** Your beads live in your projects, and
the example comes with its own, so the factory starts with no task list. If you
later want one for changes to the factory, run this in the factory:

```bash
bd init --prefix water-mill --skip-hooks --skip-agents
```

Use the two flags here, unlike in a project. The factory's own session-start hook already runs
`bd prime`, and plain `bd init` adds a second hook and writes instruction
files, after which five tests in `tests/test_session_start_hook.py` fail, on
purpose, because they guard the hook's shape; `make verify` says so in one sentence
before it runs them (its `guard` step). If you typed plain `bd init` and git committed
it (it does when git has your name and email), the block below undoes the hook and the
files and keeps your task list, and the starter's `make verify` is green again. It
applies only if the latest commit is bd's own (its subject starts with `bd init:`): it
checks that first and stops, changing nothing, if not, because after a later commit of
yours it would throw away your own changes to those three files. It leaves a
`core.hooksPath` of your own alone and says so. Type `bash`, paste the block, then type
`exit`: a step that fails stops the rest without closing your window.

```bash
set -eu
cd "$(git rev-parse --show-toplevel)"
case "$(git log -1 --format=%s)" in
  'bd init:'*) ;;
  *) echo "stopped, nothing changed: the latest commit is not bd's own" \
       "(its subject does not start with 'bd init:')"
     exit 1 ;;
esac
git checkout HEAD~1 -- .claude/settings.json CLAUDE.md AGENTS.md
git rm -rq .beads/hooks .codex .cursor .agents/skills/beads
hooks="$(git config --local --default '' --get core.hooksPath)"
case "$hooks" in
  '') ;;
  .beads/hooks | "$PWD/.beads/hooks") git config --local --unset core.hooksPath ;;
  *) echo "left alone: core.hooksPath is $hooks, which is not bd's .beads/hooks" ;;
esac
git commit -m 'undo plain bd init'
```

If git had no name and email, `bd` staged its files and committed nothing (it prints
`Warning: failed to commit beads files`), so the block above stops. Where your folder had a
commit before you typed `bd init`, give git your name and email (`git config user.name
"Your Name"` and `git config user.email "you@example.com"`). `bd` staged the whole of
`CLAUDE.md`, `AGENTS.md` and `.claude/settings.json`, so a change of yours in them that you
had not committed is in there too, and the block above takes it out: read `git diff HEAD --
CLAUDE.md AGENTS.md .claude/settings.json` and copy yours out first. Then type `bash`,
paste this block and type `exit`, and after it paste the block above the same way. This one
commits what `bd` staged, under a subject the other accepts. It stops, changing nothing, if
a file `bd` does not write is staged (`git status` says how to unstage it), if one of those
three files has a change you have not staged (copy it out, then `git add` the file), or if
there is nothing of `bd`'s to commit.

```bash
set -eu
cd "$(git rev-parse --show-toplevel)"
if ! git rev-parse -q --verify HEAD >/dev/null; then
  echo "stopped, nothing changed: this folder has no commit yet"
  exit 1
fi
if git diff --cached --quiet -- .beads/hooks; then
  echo "stopped, nothing changed: what bd init staged is not staged here"
  exit 1
fi
other="$(git diff --cached --name-only -- . \
  ':^.claude/settings.json' ':^.gitignore' ':^AGENTS.md' ':^CLAUDE.md' \
  ':^.agents/skills/beads/SKILL.md' ':^.agents/skills/beads/agents/openai.yaml' \
  ':^.codex/config.toml' ':^.codex/hooks.json' ':^.cursor/hooks.json' ':^.cursor/rules/beads.mdc' \
  ':^.beads/.gitignore' ':^.beads/README.md' ':^.beads/config.yaml' ':^.beads/metadata.json' \
  ':^.beads/hooks/post-checkout' ':^.beads/hooks/post-merge' \
  ':^.beads/hooks/pre-commit' ':^.beads/hooks/pre-push' ':^.beads/hooks/prepare-commit-msg')"
if [ -n "$other" ]; then
  echo "stopped, nothing changed: also staged, and not written by bd init: $other"
  exit 1
fi
if ! git diff --quiet -- .claude/settings.json CLAUDE.md AGENTS.md; then
  echo "stopped, nothing changed: settings.json, CLAUDE.md or AGENTS.md has a change not staged"
  exit 1
fi
git commit -m 'bd init: commit what bd init staged'
```

Where your folder had no commit before you typed `bd init` (a plain download that
`scripts/init.sh` staged and could not commit; `git log` shows no commit, or only `bd`'s),
git has nothing to go back to and neither block applies. Unpack the download again into a
new folder, give git your name and email (`git config --global user.name "Your Name"` and
`git config --global user.email "you@example.com"`), run `scripts/init.sh` in the new
folder, and copy over what you had changed in the old one, leaving out what `bd` wrote.

With the two flags the starter's own
`make verify` and `bin/watermill validate` stay green after it (measured in a built
starter with `bd` 1.3.4, 2026-12-11, built from 95910f5). If you want `bd`'s own pointer for
your agent in the factory, run `bd setup claude` or `bd setup codex` (`bd setup
--list` shows the others; `scripts/init.sh --codex-setup` runs the two commands
for Codex, section 3). The second wrote four Codex files when run in a built
starter, and the hook tests still passed; nobody has run Codex on them
(`docs/CODEX.md`, section 2.1).

## 8. What the factory learns

Every agent session can ask a store what the factory already knows, and every
session can add to it. The store is a **context graph**. It is three
append-only files, and the one you write to is `knowledge/findings.jsonl`. A
finding there is one sentence, always true, with a date, a project, a root cause
and a tag.

```bash
./bin/watermill recall "gate fails on a clean checkout"
./bin/watermill recall "fence" --cell my-project
./bin/watermill recall --path watermill.yaml
./bin/watermill remember my-project lesson "One sentence, always true." --cause pending --tag gate
./bin/watermill review
```

- `recall` asks. It returns a few one-line answers and says how many it left.
  Add `--detail <id>` to open one. When nothing matches it says so, with the
  number of items it searched. `--path <file>`, repeatable, asks what is known about
  a file.
- `remember` records. `--cause` is required. Use `pending` when you are not
  sure. Three causes (`none`, `gate-hole`, `agent-error`) are a person's
  judgement, so agents never choose them.
- `review` is the monthly sweep: a read-only list of what has gone stale or has
  no structure yet. `review --record` says the sweep happened and
  `review --check` exits non-zero when it is overdue.
- A finding that stops being true is superseded by a new one (`--supersedes`,
  with `--why`), never edited. A crew agent may propose that on the session's
  findings branch; nothing changes until you merge the findings pull request.

**The lessons you start with.** `knowledge/findings.jsonl` is not empty on day
one. It holds lessons about running the factory itself, written by the factory
this starter was built from. They are another factory's observations, not yours,
and each keeps the date it was observed there. `recall` marks each one
`from the author's factory, observed <date>`, so you can weigh it by its age.
`review` counts them apart, under `Inherited`, never asks you to confirm them and
never counts them as yours, so they cannot make `review --check` fail.
`review --inherited` lists them. To drop one of them, or all of them:

```bash
./bin/watermill drop <id>
./bin/watermill drop --all-inherited
```

A drop adds one line to the file and deletes nothing, and `recall` stops
returning what you dropped.

**The four places a lesson can go.** Ask in this order, and stop at the first
that fits.

1. **The gate.** A check that fails on the mistake. It cannot be ignored.
2. **The fence.** A path nobody should change. It is checked against the diff.
3. **A note in the contract.** Advice that neither of the first two can say. The
   agent reads it and nothing checks it. At most 20.
4. **A finding.** What is worth knowing sometimes but not every time.

A rule that a check could hold must not become a note or a finding. A note is a
request. A check is evidence.

A lesson belongs in the factory itself, not only in your project, when it has
appeared twice, in two projects. Until then it lives in that project's contract
and its calibration record (`./bin/watermill calibrate my-project` makes the
record).

## 9. What is not here

- **A starter cannot rebuild itself.** The build command lives in the source
  repository, which holds the list of what ships. Run inside a starter,
  `watermill starter build` exits 3 and tells you to rebuild from the source
  repository. `STARTER.md` at the root names the commit this copy came from.
- **No update path.** There is no command that brings a newer starter's changes
  into your copy. You get a new starter by taking a new copy and carrying your
  registry, findings and project contracts across by hand.
- **No mill-board mod.** The author uses an add-on for Claude Code that shows
  child sessions and open questions in panes. It has no Codex form. The starter
  leaves it out.
- **`publish` has one receiver.** `watermill publish` sends a status snapshot to
  a web app. The only app that accepts it is the author's own. The document it
  sends is described in `docs/PUBLISH.md` if you want to write a receiver. You
  can ignore it.
- **Nothing is approved for unattended nights.** The caps (spend, tasks, hours)
  have only been proven with stand-in agents. Read `docs/SAFETY.md` and
  `docs/CALIBRATION.md` before you try one, and begin with one task, watched.
- **A run in Codex.** One practice bead has been run through the four roles once in Codex, by the owner, on 2026-12-09 (`docs/CODEX.md`, section 3.3, says what that run showed); everything else on that page is still unrun in Codex. The
  checklist in `docs/CODEX.md` has not been run. Every
  Codex line in this guide comes from `docs/CODEX.md` and keeps its label.
  A Codex form of each crew role is separate work that is not done. The starter
  delivers each skill twice, at `.claude/skills/` and at `.agents/skills/`, and
  whether Codex picks up the second is to be tried (`docs/CODEX.md`, row T11).
- **Other agents than these two.** The crew's definitions are written for Claude
  Code, and nothing here covers a third agent.

**A note on ids.** In the other docs you will meet ids such as `water-mill-` and
a short code, or `f-` followed by a date. They are citations. A bead id is a task
in the author's own queue, and an `f-` id is a finding in the author's own graph.
Neither is in your copy. They resolve in the author's public repository, where
you can read the bead or finding for the reasoning behind a rule. You do not
need one to follow this guide.

## Where to read next

- `docs/CODEX.md`, what would change for Codex compared with Claude Code, row by
  row, with where each fact comes from and a checklist for a first run
- `docs/ONBOARDING.md`, the long form of section 7
- `docs/SAFETY.md`, what actually protects you
- `docs/CONTRACT.md`, every field of `watermill.yaml`
- `docs/KNOWLEDGE.md`, the context graph in full
- `docs/AI.md`, every AI adaptation in the factory
