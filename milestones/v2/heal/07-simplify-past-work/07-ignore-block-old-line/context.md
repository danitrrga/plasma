# Context: 07-ignore-block-old-line

## Intent
Less code with the same behaviour (`../context.md`). `plasma/ignoreblock.py` still takes in a single ignore line that an earlier version wrote for the generated file, and folds it into the block. No version since the rename can have written that line under a name the code recognises. The code for it goes.

## What success means
- The reading, folding and reporting of the old single line are gone from `plasma/ignoreblock.py`, with the test cases that plant it by hand.
- Every project keeps the block it has: a dry-run of `plasma sync` prints the same bytes before and after.

## Decisions
- `plasma/owned.py` is not touched: the guard lane holds it. The `folded` parameter of its `claim_ignore_block` stays, and this code leaves it at its default.

## Assumptions
- The claim of that line was written by `forge/framework.py` before commit a11e2843, under the plugin's old name, which never matches the present one. A second agent looked at every writer of such a claim (the adapters, `codex`, `mcp`, `skills`, `sync_system_doc`) and none writes it.

## Surfaces
none

## Approved UI
none: no screen changes

## Research
none
