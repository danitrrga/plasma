# Context: 08-code-nobody-runs

## Intent
Less code with the same behaviour (`../context.md`). The review of the scripts found code that nothing starts and nobody reads. It goes, and nothing is put in its place.
A reviewer reads every file of the change in full, not only the diff, and the section "What the review of the area found" below: is the deletion right as a whole, what else in these files need not exist, and what did the others not see?

## What success means
- The files and names below are gone, and no text in the repository still points at them.
- Every command, check and test that ran before still runs and gives the same answer.

## Decisions
- Deletions only: no new helper, option or test. The one repair inside is that `live_check.py` uses the shared removal of a folder, so that the warning it already has for a folder it could not remove can appear.

## Assumptions
- `scripts/maintenance/data_history_homes.py` guarded one delete, that of the private data history. `adr/0001-one-public-history.md` says that history is gone, so the script has no input left. Three reviewers found this independently, and a fourth agent confirmed it.
- `scripts/metrics/test-harness-metrics.mjs` lost the wrapper that started it in pull request 372, which took it for dev tooling. No command, workflow or hook starts it. A test nobody runs protects nothing.
- The names `default_jobs` and `found` in `plasma/testgroup.py` are left over too, but that file is critical at the gate, so they wait for another pull request.

## What the review of the area found
Three Claude reviewers (code, security, ponytail) read the scripts at de658905 without seeing each other, and a fourth agent of another model checked every finding in the code:
- All three named `data_history_homes.py` with its test as the best thing to take out. The check found no caller and no input left.
- Code and ponytail named `test-harness-metrics.mjs`: the command it tests stays live and is untested since pull request 372, which chose that.
- Code and ponytail named the folder removal in `live_check.py`: a copy of `sysutil.rmtree` that swallows every error, so the warning after it could never be printed.
- `WORKFLOW_TOOLS`, `World.settings()`, `toy_measure_store` and the import `resolve`: no reader in the whole tree, documents, workflows and plugins included.
- Left for another pull request on purpose: `default_jobs` and `found` in `plasma/testgroup.py`, critical at the gate.

## Surfaces
none

## Approved UI
none: no screen changes

## Research
none
