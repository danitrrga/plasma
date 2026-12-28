# Context: 17-accents-and-line-ends

## Intent
On Windows two ordinary things go wrong. A project in a folder with an accent in its name stops `plasma sync` with a traceback, or gets its ignore line written into a folder that was never there. And a `.gitignore` with Windows line ends is rewritten whole when one line is added to it. Both are repaired in the functions where they start, together with three small faults the same reading found.
A reviewer reads every file of the change in full, not only the diff: is each fault repaired at its root, does a file with Unix line ends keep its bytes, and does Linux behave as before?

## What success means
- A project in a folder named `Índice` or `José` syncs on Windows, and its ignore line lands in that project's own repository.
- Adding a line to a `.gitignore` or to `.git/info/exclude` changes that line only, whatever line ends the file has.
- A file that cannot be written during `plasma uninstall` is a "!" line; the other files are still done, and the exit code is 1.
- A row of the doctor that skipped something gives no advice about it.

## Decisions
- The aim is less and better code with the same behaviour; a proven fault is repaired. Owner, 2026-12-28.

## Assumptions
- git prints paths as UTF-8 on every system, so its output is read as that, with `surrogateescape` for a name that is not.
- The suites set `PYTHONUTF8=1` through `tests/sandbox.py`, which hides the fault. The new case runs without it.

## Surfaces
none

## Approved UI
none: two lines of the doctor lose a wrong piece of advice

## Research
none

## What was found before
Three reviewers and a verifier read the core today; the faults were reproduced in toy repositories. Their ids are the ones in the plan.
