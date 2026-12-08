# Water Mill (starter)

A multi-project orchestrator for supervised and unattended agent work: it
claims a task from a project's queue, hands it to an agent, independently
verifies what reached the repository, and writes down what happened.

This is the starter: the engine, the crew, the skills and the docs, with no
projects registered and an empty context graph. A guide for running it on your
own projects is coming; until then, start with `docs/ONBOARDING.md`.

```bash
make install
make verify
bin/watermill projects
```

`STARTER.md` records the commit this copy was built from and how to rebuild it.
