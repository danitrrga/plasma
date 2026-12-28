# Context: 16-one-read-per-run

## Intent
A sync, a session start and `plasma doctor` read the same files again and again: one `plasma sync plasma` walks the whole skills folder 70 times and loads a plugin 313 times. Each is to be read once per run, with the same output and with every check still made.
A reviewer reads every file of the change in full, not only the diff: can an old answer ever be used after something wrote, is any check skipped, and is each fix the smallest one?

## What success means
- The dry-run of `plasma sync --all`, `plasma sync NAME` and `plasma skills` is byte-identical before and after, and so are the rows of `plasma doctor`.
- `plasma sync --all` and a session start need clearly less processor time than before, measured before and after, old and new in turn.
- No check looks at less than before.

## Decisions
- Speed counts, measured, and never at the price of a check that is skipped. Owner, 2026-12-28.

## Assumptions
- Within one run nothing writes the skills folder or a plugin's folder between two reads of it; `plasma/sync.py` already empties two caches at the start of a run, and the new ones are emptied there too. A command that does change those folders (`plasma skills --apply`, `plasma plugin`, `plasma config`, `plasma update`) empties them after its write, or does not use them.
- `lib.projects()` stays as it is: a memo there would sit in `plasma/lib.py`, and it is a change of its own.

## Surfaces
none

## Approved UI
none: no output changes

## Research
- `../research/context-speed.md`: the baseline, the causes with their lines, and a trial of these fixes without a change of a file. The numbers S1, S3, S4, S5, D1, D4 and D6 below are its rows.

## What was found before
Three reviewers and a verifier read the core today. They confirm the walk of the skills folder (269 times in one `sync --all`), the two repeats in the rows `portable config` and `pr guard`, and the repeated probe in the row `ponytail`.
