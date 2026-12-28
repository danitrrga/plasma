# Context: 01-apex-pin

## Intent
The review gate of this repository runs Apex commit 9293dfac. Nothing else changes.

## What success means
- The gate of this repository runs that commit.
- Every other pull request gets the answer it gets today.

## Decisions
- The pin moves once, in a pull request of its own with nothing else in it. The merge waits for the owner's yes to this very pull request.

## Assumptions
- `tests/test_pr_guard.py` moves with it: it names the proven pin, so without it the suite is red.
- Between the old pin e6be50ec and the new one lie 94 commits (https://github.com/danitrrga/apex/compare/e6be50ec1d7e24903a61545898a6a0bf4735ed88...9293dfac614e6d5093e571ba346f26d8cfe46fab). The gate runs `gate/review_gate.py` and what it imports of `lib/apex/core/`. There, two things change. A record's model is read by its maker and its first word, so a new model of a known maker needs no new pin. A `project.checks` of a committed recipe that is no list, or a `project` that is no table, stops the gate with an error. The rest is the website, documents and wave commands, which the gate does not run.
- Both gates were run read-only on 45 pull requests of this repository, 5 open and 40 merged, 36 of them with a valid review record: the same state and the same line on each.

## Surfaces
security

## Approved UI
none: no screen changes

## Research
none
