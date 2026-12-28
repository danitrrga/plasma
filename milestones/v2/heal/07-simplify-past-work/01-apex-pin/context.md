# Context: 01-apex-pin

## Intent
On hold: the pin moves once, to an Apex commit that is still to come. It takes Gemini 4 Carbon out of the model table of the review record again and adds Gemini Helium. The review gate of this repository then runs that commit. Nothing else changes. The commits named below are the ones read on 2026-12-28, before the hold, and are read again when the new one is there.

## What success means
- The gate of this repository runs Apex c549556f, and a review by Gemini 4 Carbon counts.
- Every other pull request gets the answer it gets today.

## Decisions
- The pin moves in a pull request of its own with nothing else in it. Owner: the yes to moving it came through the coordinator on 2026-12-28; the merge waits for the owner's yes to this very pull request.
- The light Gemini models keep counting, as the owner decided.

## Assumptions
- `tests/test_pr_guard.py` moves with it: it names the proven pin, so without it the suite is red.
- Between the old pin e6be50ec and the new one lie 69 commits (https://github.com/danitrrga/apex/compare/e6be50ec1d7e24903a61545898a6a0bf4735ed88...c549556f6d2c5d4a7dd0be286bbc308bf3260caa). The gate runs `gate/review_gate.py` and what it imports of `lib/apex/core/`. There, two things change: the table row, and `project.checks` of a committed recipe that is no list, or a `project` that is no table, now stops the gate with an error. The rest is the website, documents and wave commands, which the gate does not run.

## Surfaces
security

## Approved UI
none: no screen changes

## Research
none
