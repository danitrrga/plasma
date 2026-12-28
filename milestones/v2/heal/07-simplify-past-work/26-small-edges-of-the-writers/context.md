# Context: 26-small-edges-of-the-writers

## Intent
A few commands that write into a project follow the same rules as the others at every edge.
The findings are kept private until the change is merged, so this folder names only their ids. The findings and their check are in `heal07/reports/` of the machine's temporary folder (`/tmp` in Git Bash), in the folders `memory-mcp/`, `plugins/`, `setup/`: `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff: does the behaviour stay where it should, was every caller found, and is the result easier to read?

## What success means
- Each finding named in the plan has a row that is refused and a harmless neighbour that passes. Each refused row was seen passing before.
- A project without links and without a mistake in its configuration gets the same bytes and lines as before.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. "Nobody uses it" is a question and not a reason to delete. Owner, 2026-12-28.
- Commit messages, the title and the text of the pull request say what holds after the change, and nothing about before.

## Assumptions
- If a file of the list has another name in the repository, take the one the finding names.

## Surfaces
security

## Approved UI
none: no layout changes

## Research
none
