# Context: 19-hooks-read-the-shell

## Intent
Two hooks judge a shell command: `hooks/sensitive_files.py` in every session, `hooks/guard_tool_use.py` in a guarded project. Both are to read everyday commands as the shell does, with as little code as possible, and to stop an agent less often in work that shows nothing.
The findings are kept private until the change is merged, so this folder names only their ids. They are in `heal07/reports/guard-adapters/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads both hooks in full, not only the diff, and both files of findings: does each new row follow the shell, and does its harmless neighbour still run?

## What success means
- Each finding named in the plan has the rows its verdict lists, for what must stay allowed and for what must stay refused. Each row that changes was seen the other way round before the change.
- No other row of the two suites changes its answer.
- A call that names no sensitive file is judged as fast as before.

## Decisions
- An agent is not stopped in daily work, and no value of a secret lands in a transcript. The hooks stop accidents and are not the boundary, as `AGENTS.md` says.
- Commit messages, the title and the text of the pull request say what the hooks read after the change, and nothing about before.

## Assumptions
- The verdicts were tried over the 546 commands of the suites, and their corrections hold over the findings' own fixes.

## Surfaces
security

## Approved UI
none: the sentences of a refusal stay

## Research
none
