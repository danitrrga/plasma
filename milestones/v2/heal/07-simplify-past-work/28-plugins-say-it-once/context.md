# Context: 28-plugins-say-it-once

## Intent
`plasma/plugins.py`, `plasma/skillpins.py` and `scripts/sync/relink_skills.py` do the same thing in two ways in several places, and a few answers are wrong.
The findings and their check are in `heal07/reports/plugins/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: does the behaviour stay where it should, was every caller found, and is the result easier to read?

## What success means
- An online skill without a `path` installs.
- The doctor names one command for a missing plugin, and it is the right one.
- About 60 lines less.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. "Nobody uses it" is a question and not a reason to delete. Owner, 2026-12-28.

## Assumptions
- It starts after part 16 is merged, since both change `plasma/plugins.py`.

## Surfaces
none

## Approved UI
none: no layout changes

## Research
none
