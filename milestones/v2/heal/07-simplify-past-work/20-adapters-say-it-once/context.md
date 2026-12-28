# Context: 20-adapters-say-it-once

## Intent
`plasma/adapters/agy.py` was joined from two modules and holds the same steps three to five times: read a file, write it and say what happened, take our part out again. Two functions stand in both adapters. They become one of each, and nothing Plasma writes or prints changes, but for the small faults named below.
A reviewer reads every file of the change in full, not only the diff: does each call keep its mode and its backup, does the output stay the same to the byte, and is the shorter file easier to read?

## What success means
- The dry-run of `plasma sync --all` is byte-identical, and so are the rows of `plasma doctor` and the rules file for Codex, but for the two words `grep` and `rg`.
- About 100 lines less in the two adapters.
- A home or stack path with a `)` in it is a "!" line for Antigravity and Codex, as it is for Claude Code, and the sync goes on.
- An old `.agents/mcp_config.json.bak` goes at the next sync.
- Codex may search for a word such as `credentials` again: a rule that matches the search word protects no file.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. Owner, 2026-12-28.

## Assumptions
- `write_project_mcp` changes in another part, on the branch of pull request 615. This part leaves that function alone but for its `.bak`.

## Surfaces
none

## Approved UI
none: no layout changes

## Research
none

## What was found before
Three reviewers and a verifier read the adapters in full today and searched every caller. Their ids are the ones in the plan, with the verifier's corrections.
