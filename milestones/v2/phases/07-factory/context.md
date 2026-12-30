# Context: 07-factory

**Status: the discuss is open since 2026-12-30.** Prepared for it: `research/start-here.md`.

## Intent
The owner's words, in short:
- It runs without anybody watching.
- Strongly inspired by Marshal Factory v2.
- Built fresh.
- Modular and reusable (general components, commands as thin layers): a direction, not a strict rule.
- In TypeScript.
- Smooth and fast.
- Simple, no over-engineering.

## What success means

## Decisions
- Several similar issues go in one pull request. Owner: "I think a PR should be bigger. Maybe we can put similar issues in a single PR". Rejected: one issue for one pull request.
- The factory plans its own work. Owner: "they should actually do the planning for these factory sessions." Rejected: a person writes every plan.
- The factory does not work on phases. It takes loose work the owner raises as an issue, small or large (an optimisation of the whole setup, "the time compiling code is way too big"). Work that needs documents and much planning stays a phase. Owner: "Not with phases though", "Doesn't need to be small". Rejected: the factory also builds planned phases; only small jobs.
- The factory sizes the work itself: how many agents, how big each pull request, and how the work is split. Owner: "see how many agents are necessary, get the size of the PR, and just partition the work as it needs to be". Rejected: the person who raises the issue splits it.
- A factory job leaves no document in the project: its record is the pull request, the commits and the issues. What the agents write while they plan goes in a temporary folder that is not kept. Owner: "the actual information lies inside [the] PR", "they can just use a temp directory". Rejected: a `factory/` folder in the milestone with a page for each job; a part of a heal; a database of its own.

## Assumptions

## Surfaces

## Approved UI

## Research
The files of `research/`. `how-developers-group-pull-requests.md`: what belongs in one pull request, and how big it may be.
