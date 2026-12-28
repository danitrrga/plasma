# Context: 25-bench-and-tools-say-it-once

## Intent
The scripts in `scripts/bench/`, `scripts/dev/` and some helpers of the engine hold copies, dead branches and a few checks that pass after looking at nothing.
The findings and their check are in `heal07/reports/tools/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: does the behaviour stay where it should, was every caller found, and is the result easier to read?

## What success means
- A check that looked at nothing says so and is no pass.
- About 80 lines less.
- Every shipped bench task gets the verdict it had.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. "Nobody uses it" is a question and not a reason to delete. Owner, 2026-12-28.

## Assumptions
- It starts after part 23, which changes the same scripts.
- `plasma/testgroup.py` is a file of the highest class; its copy of the process groups (code-11, code-13) is a change of its own.

## Surfaces
none

## Approved UI
none: no layout changes

## Research
none
