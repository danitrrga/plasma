# Context: 27-memory-and-servers-say-it-once

## Intent
`scripts/sync/memory_doctor.py`, `scripts/sync/sync_system_doc.py`, `plasma/mcp.py`, `plasma/launch.py` and `plasma/stack_io.py` hold copies, branches nothing reaches and a few wrong answers.
The findings and their check are in `heal07/reports/memory-mcp/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: does the behaviour stay where it should, was every caller found, and is the result easier to read?

## What success means
- A broken `mcp-registry.json` is refused by `plasma import` and stays as it is.
- `plasma switch` carries `--tools` and `--restricted` along.
- About 110 lines less.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. "Nobody uses it" is a question and not a reason to delete. Owner, 2026-12-28.

## Assumptions
- The functions of `plasma/mcp.py` that write secrets change in pull request 615; it starts after that is merged.
- Reading each plugin once is part 16.

## Surfaces
security

## Approved UI
none: no layout changes

## Research
none
