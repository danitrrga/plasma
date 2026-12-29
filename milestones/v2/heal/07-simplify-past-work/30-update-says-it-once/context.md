# Context: 30-update-says-it-once

## Intent
`plasma/update.py`, `plasma/toolchain.py` and `plasma/lockfile.py` keep a step that decides nothing any more, and a few answers are wrong.
The findings and their check are in `heal07/reports/update/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: does the behaviour stay where it should, was every caller found, and is the result easier to read?

## What success means
- An update that stopped at the tools is finished by the next one.
- `plasma update --check` says when the list of tools is refused.
- About 80 lines less.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. "Nobody uses it" is a question and not a reason to delete. Owner, 2026-12-28.

## Assumptions
- Pull request 617 is merged. Part 28 changes two of the same files and comes after this one.

## Surfaces
none

## Approved UI
none: no layout changes

## Research
none
