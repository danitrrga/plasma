# Context: 12-metrics-are-tested

## Intent
`plasma metrics` tells a person what a session of a project loads and what a commit costs. Nothing tests its numbers. The wrapper of its test went in pull request 372 and the test itself in 611, and since then a wrong number has gone unseen: `--baseline` counts `AGENTS.md` as 0 bytes in every project that has no `CLAUDE.md`, which is the setup Plasma asks for. The test comes back and runs in CI, and the baseline tells the truth.
A reviewer reads every file of the change in full, not only the diff: does the test hold the numbers a person reads, and is it the smallest one that does?

## What success means
- `plasma test` runs the cases of `harness-metrics.mjs` on every pull request, and a run that looked at no case is red.
- `plasma metrics NAME --baseline` counts the instruction files a session really loads.

## Decisions
- "Nobody uses it" is a question, not a reason to delete. Owner, 2026-12-28. Here the answer is: the command is used and its test was not started by anything, so the test is wired in again.

## Assumptions
- The node cases come back as they were (30 cases, all passing on the day of their deletion). Of the Python file of 372 only what holds a number a person reads comes back: the run of the node cases with its count, and the rows of the baseline.
- Which instruction files a session loads follows what `docs/harness-facts.md` records and what the doctor's `instruction files` row already does in `plasma/cli.py`: `AGENTS.md` is read when no Claude file is on the path, and the person's own `~/.claude/CLAUDE.md` does not change that. An `@path` line is followed one level.
- Figures measured before and after are not comparable for such a project. The pull request says so.

## What was found before
Three reviewers read this area in full before the repair, and a verifier checked their findings. Two of them hold here.
- Nothing started the test of `harness-metrics.mjs` since pull request 372, and 611 deleted it for that reason. The command it tested is documented and in use, so 611 took away the wrong half.
- `--baseline` counts `AGENTS.md` only as an import of a `CLAUDE.md`. In a toy project with an `AGENTS.md` alone the row says 0 bytes.

## Surfaces
none

## Approved UI
none: one row's label may change in a report a person reads; its layout stays

## Research
none
