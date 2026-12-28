# Context: 18-core-says-it-once

## Intent
In `plasma/skills.py`, `plasma/cli.py`, `plasma/uninstall.py` and `plasma/sync.py` several things are written twice or three times, built and then thrown away, or kept for a case that can no longer happen. They go, and nothing a person or another program sees changes.
A reviewer reads every file of the change in full, not only the diff: does the output stay the same to the byte, was every caller found, and is the shorter form easier to read?

## What success means
- The dry-run of `plasma sync --all` and `plasma skills`, and the rows of `plasma doctor`, are byte-identical.
- About 150 lines less in the engine, and no test that held a real behaviour is lost.

## Decisions
- "Nobody uses it" is a question and not a reason to delete. Owner, 2026-12-28. What goes here is a second copy or a branch nothing can reach; a feature a person can call is not in this part.

## Assumptions
- It starts after the branch `feat/one-default-for-every-project` is merged, which changes `resolve_lists` and `option`, and is built on top of it.
- It starts after part 16 is merged, since both change the same files.

## Surfaces
none

## Approved UI
none: no output changes

## Research
none

## What was found before
Three reviewers and a verifier read these files in full today and searched every caller, in the engine, the tests, the docs, the plugins and the scripts. Their ids are the ones in the plan, with the verifier's corrections.
