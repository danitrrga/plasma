# Context: 32-servers-answer-right

## Intent
A few commands about servers, sessions and the memory give a wrong answer or lose something: an import writes over a server file it could not read, a switch drops two limits of a session, and the memory check reports things that are not so.
The findings and their check are in `heal07/reports/memory-mcp/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: is each answer right now, does everything else stay as it was, and is the repair the smallest one?

## What success means
- An import with a server file it cannot read refuses, and the file keeps its bytes.
- A switched session keeps `--tools` and `--restricted`.
- The memory check says a fault where there is one, and none where there is none.

## Decisions
- Only what gives a person a wrong answer today is repaired. No shortening beyond the lines a repair touches. Owner, 2026-12-29.

## Assumptions
- `plasma/cli.py` and `docs/agent-guide.md` stay untouched: another pull request works there at the same time.

## Surfaces
none

## Approved UI
none: no layout changes

## Research
none
