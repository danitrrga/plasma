# Context: 13-update-waits-for-new-releases

## Intent
`plasma update` installs a version the moment it is released. The owner wants it to wait, and to say how long: "that should be a setting, like the threshold we want minimum of days after a version release". One number in the owner's configuration says how many whole days a version has to be out before the update installs it.
A reviewer reads every file of the change in full, not only the diff: is this the smallest thing that does it, can a held version ever stop the rest of the update, and does each message say the truth?

## What success means
- `minimum_release_age_days` in `config/plasma.json`: missing means 1, 0 means at once, and anything that is no whole number from 0 is refused in one clear line before anything moves.
- A tool of mise, a pip library and an online skill whose newest version is younger than that stay where they are, and the row names the version, the day it was released and the day it may come.
- Everything else moves in the same run, and the exit code is 0. That is shown by a run.
- Plasma and Apex themselves do not wait.

## Decisions
- One place, one name, whole days, default 1. Owner, 2026-12-28.
- The number is passed on to mise's own waiting time; there is no second mechanism for what mise installs. 2026-12-28.
- What does not go through mise gets the same number where the date can be read without much code. 2026-12-28.
- For one urgent version, what mise offers is enough; the docs name it. 2026-12-28.

## Assumptions
- Plugins do not wait. Their date costs a further request for each, and the code would have to know which plugin is Apex. The docs say so.
- For pip libraries and online skills the newest version is held until it is old enough; the update never picks an older one in between. "The newest commit older than N days" could move a pin back or into a merged branch. So a skill repository with a commit every day stays where it is until it pauses, and the docs say so.
- The help line of the command in `plasma/cli.py` stays as it is for now: another lane holds that file.

## Surfaces
none

## Approved UI
none: a row and a refusal in the output of a command, in the form its neighbours have

## Research
- `../research/context-release-age.md`: what mise, PyPI and the repositories offer, each tried or cited, and the smallest design.
