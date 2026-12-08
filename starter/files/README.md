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
- The command that works a queue with nobody watching (`watermill run`) has only
  been proven with stand-in agents and two supervised runs. It has never run a
  night. Nothing here approves it for one.
- Nobody but the author had used either route before this starter. Expect rough
  edges, and say where you hit them.

## What you need

`git`, GNU Make 3.82 or newer, Python 3.11 or newer, `gh` signed in, `bd` (the
task list tool) at version 1.3.4, Claude Code signed in, and a GitHub repository
for each project. macOS ships make 3.81, which the Makefile refuses: on a Mac run
`brew install make`, then type `gmake` wherever these docs say `make`
(`docs/START-HERE.md` says what to do about the `make` the factory runs for
you).
Claude Code needs a paid plan or API credit, so check the current prices first.
`docs/START-HERE.md` says what each one is for and what it costs.

## The fifteen-minute path

```bash
make install
make verify
./bin/watermill projects
scripts/make-example.sh ../example
./bin/watermill add example ../example --no-sync
./bin/watermill doctor example --gate
```

That builds the environment, runs the factory's own checks, shows an empty list
of projects, writes a small practice project beside the factory, registers it and
runs its checks. It is section 3 of `docs/START-HERE.md`, which explains each
step and the one red line you will see on the way.

## Where to go next

Read [docs/START-HERE.md](docs/START-HERE.md). It is written for someone who has
never seen this repository, in the order you will need things.

`STARTER.md` records which commit of Water Mill this copy was built from.
