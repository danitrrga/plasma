# Context: 22-lint-reads-what-is-published

## Intent
`plasma lint` keeps personal data out of what is published: a commit, a push, an issue. It is to read all of what goes out, and to refuse nothing that is harmless, with as little code as possible.
The findings are kept private until the change is merged, so this folder names only their ids. They are in `heal07/reports/publish-gate/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff, and both files of findings: is each kind of published text read, and does a harmless neighbour still pass?

## What success means
- Each finding named in the plan has a row that is refused and a harmless neighbour that passes. Each refused row was seen passing before.
- `plasma lint --all` on this repository passes, and so does the range of each pull request that is open.
- A commit made in an editor and one made with a message are read alike.

## Decisions
- Commit messages, the title and the text of the pull request say what the check reads after the change, and nothing about before.

## Assumptions
- The verdicts narrow several fixes; they hold over the findings' own fixes.

## Surfaces
security

## Approved UI
none: a refusal keeps the form its neighbours have

## Research
none
