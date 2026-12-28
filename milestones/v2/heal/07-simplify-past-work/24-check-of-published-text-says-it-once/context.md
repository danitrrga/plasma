# Context: 24-check-of-published-text-says-it-once

## Intent
`plasma/publish.py`, `plasma/guard.py`, the git hooks and their tests keep places, lists and tests from before the setup moved to its two homes. They go, or stand once.
The findings and their check are in `heal07/reports/publish-gate/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: does the behaviour stay where it should, was every caller found, and is the result easier to read?

## What success means
- `plasma lint`, the hooks and `plasma guard` answer as before.
- About 200 lines less.
- A pull request that changes only `README.md` or `AGENTS.md` runs the suites that read them.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. "Nobody uses it" is a question and not a reason to delete. Owner, 2026-12-28.

## Assumptions
- It starts after part 22, which changes the same files.

## Surfaces
security

## Approved UI
none: no layout changes

## Research
none
