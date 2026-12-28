# Context: 29-making-a-project-says-it-once

## Intent
`plasma/new.py`, `plasma/configure.py`, `plasma/profiles.py`, `plasma/ask.py` and `plasma/completion.py` grew one pull request at a time and hold copies of each other's small parts.
The findings and their check are in `heal07/reports/setup/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: does the behaviour stay where it should, was every caller found, and is the result easier to read?

## What success means
- `plasma new`, `plasma project add` and `plasma config` ask, write and print what they did.
- `plasma config` answers a step in clearly less time.
- About 150 lines less.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. "Nobody uses it" is a question and not a reason to delete. Owner, 2026-12-28.

## Assumptions
- It starts after the branch `feat/one-default-for-every-project` is merged, which changes `resolve_lists` and `option`, and is built on top of it.
- The search for an undo in `plasma config` stays, as the check of its test showed.

## Surfaces
none

## Approved UI
none: no layout changes

## Research
none
