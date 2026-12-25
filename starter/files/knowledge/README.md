# What the factory has learned

`knowledge/findings.jsonl` is the context graph's one file you write to. A
finding is one sentence that a later session should know, recorded with the date
it was observed, the project it is about, a root cause and a tag. The file is
append-only: one JSON line per finding.

It is committed on purpose. The history of runs (`runs/`) is large, written by
machines and local to one computer, so it stays out of git. Findings are small,
written by hand and the most useful thing the factory produces, so they live in
git, where they can be reviewed and are present in every checkout.

Do not edit a line in this file. A finding that stopped being true is
superseded by a new one, and both lines stay. A finding that still holds is
confirmed, which adds a line. A store you can edit is one whose history can be
quietly improved.

```bash
./bin/watermill remember my-project lesson "One sentence, always true." --cause pending --tag gate
./bin/watermill recall "a question in plain words"
./bin/watermill review
```

`remember` records, `recall` asks, `review` is the monthly sweep. The agents ask
the graph with `recall` before they work, which is a shell command and so the
same in Claude Code and in Codex. They never load the whole file, so a bigger
graph gives better answers, not longer ones. The engine can also offer the graph
to its agent as a tool; whether Codex can call that tool is to be tried
(`docs/CODEX.md`, section 5). `docs/KNOWLEDGE.md` has the full design.

## Where a lesson can go

A finding is the weakest of four places for a lesson, so ask these in order
before you write one:

1. **The gate.** The gate is the command that decides whether work is kept.
   Can a check fail on this mistake? Then add the check. A gate cannot be
   ignored.
2. **The fence.** Is it a file nobody should touch? Then list it in the
   project's `fence.paths`. The factory checks the list against every diff.
3. **A note in the contract.** Advice that neither of the first two can say. It
   reaches the agent's prompt and is never checked afterwards. At most 20.
4. **A finding here.** Everything else: worth knowing sometimes, not every time.

A rule that can be a check must not be written as a note or a finding. A note
is a request. A gate or a fence is evidence.

## What is in the file on day one

The file is not empty. It holds lessons about running the factory itself,
written by the factory this copy was built from. Each is another factory's
observation, not yours: it is tagged `inherited`, it keeps the date it was
observed there, and `recall` marks it
`from the author's factory, observed <date>`. The monthly sweep (`review`)
counts them apart, under `Inherited`, and does not ask you to confirm them or
count them as yours; `review --inherited` lists them. To drop any of them:

```bash
./bin/watermill drop <id>
./bin/watermill drop --all-inherited
```

A drop adds one line and deletes nothing; `recall` stops returning that finding.
Everything you record with `remember` is yours and is swept as usual.
