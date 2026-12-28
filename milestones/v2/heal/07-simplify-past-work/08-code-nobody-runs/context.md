# Context: 08-code-nobody-runs

## Intent
Less code with the same behaviour (`../context.md`). The review of the scripts found code that nothing starts and nobody reads. It goes, and nothing is put in its place.

## What success means
- The files and names below are gone, and no text in the repository still points at them.
- Every command, check and test that ran before still runs and gives the same answer.

## Decisions
- Deletions only: no new helper, option or test. The one repair inside is that `live_check.py` uses the shared removal of a folder, so that the warning it already has for a folder it could not remove can appear.

## Assumptions
- `scripts/maintenance/data_history_homes.py` guarded one delete, that of the private data history. `adr/0001-one-public-history.md` says that history is gone, so the script has no input left. Three reviewers found this independently, and a fourth agent confirmed it.
- `scripts/metrics/test-harness-metrics.mjs` lost the wrapper that started it in pull request 372, which took it for dev tooling. No command, workflow or hook starts it. A test nobody runs protects nothing.
- The names `default_jobs` and `found` in `plasma/testgroup.py` are left over too, but that file is critical at the gate, so they wait for another pull request.

## Surfaces
none

## Approved UI
none: no screen changes

## Research
none
