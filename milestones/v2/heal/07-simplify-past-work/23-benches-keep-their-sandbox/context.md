# Context: 23-benches-keep-their-sandbox

## Intent
`skill-bench` runs an agent on a small task and grades what it did. The run and the grading are to happen in the sandbox the command names, and without a sandbox the bench stops and says so.
The findings are kept private until the change is merged, so this folder names only their ids. They are in `heal07/reports/tools/` of the machine's temporary folder (`/tmp` in Git Bash): `findings.json` and `verdicts.json`.
A reviewer reads every file of the change in full, not only the diff, and both files of findings: does everything the agent wrote stay inside, and do the shipped tasks get the verdicts they had?

## What success means
- Without bubblewrap a run ends at once with a clear line, unless the person asked for none by name. No sandbox means a clear stop, not a silent run.
- The grading runs where the session ran.
- The README and the docstrings say what the code does.
- Every shipped task gets the same verdict as before from `validate`, and from a graded run where bubblewrap is there.

## Decisions
- "Benches: no sandbox must mean a clear stop, not a silent run. Small repair, normal order." 2026-12-28.
- A finding that is only read counts as open until a run shows it. CI has no bubblewrap today, so the report says which rows ran and where, and which did not.

## Assumptions
- The verdicts narrow several fixes; they hold over the findings' own fixes.

## Surfaces
security

## Approved UI
none: a refusal keeps the form its neighbours have

## Research
none
