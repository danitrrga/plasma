# Context: 21-user-settings-go-again

## Intent
A key a person takes out of `user_settings` in `config/plasma.json` stays in `~/.claude/settings.json` for good, and Plasma forgets that it wrote it. The deny rules had the same fault and were repaired; plain keys and `env` keys are to go the same way. With it go three pieces of `plasma/hooks.py` that nothing reaches.
A reviewer reads every file of the change in full, not only the diff: does a value the person changed by hand always stay, and can a typing mistake in the configuration ever delete something?

## What success means
- A plain key or an `env` key taken out of `user_settings` leaves the file at the next sync, when it still holds what Plasma wrote. A value changed by hand stays and is named.
- When `user_settings` or its `env` is no object, nothing is taken out, the claims stay, and a "!" line says so.
- For everybody else the file and the output stay the same, but for one script less in the "already current" line.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. Owner, 2026-12-28.

## Assumptions
- `ROW_INTEGRATION` holds one name for one row, so a claim's owner is that name.

## Surfaces
none

## Approved UI
none: one "!" line in the form its neighbours have

## Research
none

## What was found before
Three reviewers and a verifier read `plasma/hooks.py` in full today. Their ids are the ones in the plan.
