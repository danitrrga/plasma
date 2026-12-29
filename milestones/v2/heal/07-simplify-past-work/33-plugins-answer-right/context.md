# Context: 33-plugins-answer-right

## Intent
A few commands about plugins and online skills give a wrong answer or stop half way: a skill without a `path` ends in a traceback, the doctor names a command that moves a pin, and a damaged file of one plugin stops every command.
The findings and their check are in `heal07/reports/plugins/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: is each answer right now, does everything else stay as it was, and is the repair the smallest one?

## What success means
- An online skill without a `path` installs.
- The doctor names one command for a missing plugin, and it is the right one.
- A file that cannot be read is named, and nothing is half done.

## Decisions
- Only what gives a person a wrong answer today is repaired. No shortening beyond the lines a repair touches. Owner, 2026-12-29.

## Assumptions
- Part 32 runs at the same time and touches none of these files.

## Surfaces
none

## Approved UI
none: no layout changes

## Research
none
