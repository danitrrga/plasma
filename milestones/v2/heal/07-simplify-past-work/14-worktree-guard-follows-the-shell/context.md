# Context: 14-worktree-guard-follows-the-shell

## Intent
`hooks/worktree_guard.py` keeps an agent in a linked worktree from writing outside it by mistake. It reads the command to know where a write lands, and it is to follow the shell in the ordinary shapes, with less code where two pieces do the same. An agent is stopped less often in work that is harmless.
The findings are kept private until the change is merged, so this folder names only their ids. They are in `heal07/reports/worktree-consent/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads both files in full, not only the diff, and both files of findings: does each shape follow the shell, is a harmless neighbour still allowed, and is the reading of the command one short piece?

## What success means
- Each finding named in the plan has a row that is refused and a row that passes. Each refused row was seen the other way round before the change, and so were the harmless ones that pass now.
- The guard is no slower at a call that writes nothing outside.

## Decisions
- This hook stops mistakes and not a person who means harm. Shapes that need a new parser stay known limits, written in its docstring.
- The hook stands alone by design: the scan of quotes and comments in `hooks/consent_guard.py` (`read_shell`) is copied as far as it fits, not shared. One reader for both is a proposal for the owner.
- Commit messages, the title and the text of the pull request say what the guard follows after the change, and nothing about before.

## Assumptions
- `env -C` and `sudo -D` stay known limits, and so does a destination an agent computes (a variable, an argument of a script).

## Surfaces
security

## Approved UI
none: no screen changes

## Research
none
