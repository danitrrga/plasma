# Heal: 07-simplify-past-work

## Purpose
More than five hundred merged pull requests built the engine, many of them repairs of repairs. This heal reviews what is left of them today and makes it smaller and simpler, with the same behaviour. The owner asked on 2026-12-28 for "reviews of past PRs, trying to simplify and improve the quality of our code", with Claude reviewers, the ponytail review and a Gemini opinion on the approach, run through Apex. On the same day they added speed: what makes a sync, the doctor, a hook before each step, the start of a chat or the tests slow. Each change is held to `durable/philosophy.md` and `durable/value.md`: less code, delete before simplifying, no layer added.

## Extent
- In: the engine as it is now, in nine areas (below); deletions, merges of copies, simpler code, defects a review proves; what is slow, measured before and after; a missing test where a risky piece is changed. Never faster by skipping a check.
- Out: features, options, new layers, rewrites for taste, tests for their own sake; architecture, vision and anything one can see (a proposal in the report, never a pull request); the plugins (their own repositories); the study of 2026-12-24.
- Held until the guard lane is merged: areas 8 and 9, the shared texts and the tests that lane changes.
- If it grows past this, stop and say so.

## Areas, in order
The order is the number of merged repair pull requests that touched the area; the two areas the guard lane holds come last. Lines are without tests, counted at de658905.

| # | Area | Lines | Pull requests | Repairs | Why here |
|---|---|---|---|---|---|
| 1 | publish-gate: publish, guard, the ignore blocks, repo-kit, githooks, CI | 3443 | 93 | 41 | repaired most often |
| 2 | tools: bench, metrics, dev and maintenance scripts, test runner, usage, sysutil | 6456 | 73 | 28 | the largest, and the least of it is product |
| 3 | memory-mcp: servers, launch, stack files, memory and system-document generators | 3714 | 50 | 24 | repaired in half of its pull requests |
| 4 | plugins: plugins, marketplace, swap, skill pins and links | 2506 | 49 | 23 | one module of 1594 lines, repaired in half of its pull requests |
| 5 | setup: configure, new, ask, selector, profiles, completion | 3543 | 52 | 19 | several ways to ask the same thing |
| 6 | update: update, lockfile, toolchain, installers, two copies | 2632 | 37 | 12 | young code, changed quickly |
| 7 | worktree-consent: worktree guard, consent guard, prune | 3812 | 26 | 8 | critical by the gate, so each change waits for the owner |
| 8 | core: cli, lib, sync, skills, owned, uninstall | 8143 | 177 | 70 | the most important, held by the guard lane |
| 9 | guard-adapters: the command guard, hook rows, the adapters | 4530 | 48 | 19 | held by the guard lane |

304 of the 503 pull requests that could be mapped to files touched one of these areas. The others built what lives in another repository now, documents, the website or data.

## Work, for each area
1. Three Opus reviewers, blind to each other: code, security, ponytail (the ponytail audit, with speed).
2. Distil: every finding is checked in the code; without a file, a line and a case it is dropped.
3. Repair in small pull requests, one idea each, by at most two executors at a time in worktrees of their own.
4. Each pull request, before it is ready: a ponytail review, then one Gemini review near the end, never two at once. Gemini reads every file the pull request is about in full, the Claude findings and the reason of the change; its answer is checked before it counts. It is the second family where the gate asks for one. If its limit is reached, the seat stays open and is not filled by Claude. The model is always Gemini 4 Neon at high effort (the owner's rule: Neon for every review and opinion, Gemini Helium for a light second view, Carbon for nothing); the record names the model that ran.
5. Facts that matter for a later question, whether to write the engine in TypeScript, are noted for the report. Nothing is built or cleaned up with that in mind.

## Assumptions
- The reviewers read present files, not a diff: `apex wave review` makes briefs only for the diff of a run, so these briefs are written by hand and the roles are Apex's.
- The reviewers run on Opus here, as the owner asked, and not on the model `apex model reviewer` gives.
- A test is reviewed with the code it tests; test lines are counted apart from code lines.
- A change in behaviour, however small, is not a simplification: it is a repair with its own proof, or a proposal.
- An open security finding is kept in the machine's run files and reported to the coordinator, never written here before it is repaired.

## Growth
What would grow the system beyond the problem (a new capability nobody needs for the fix, or something big) is not done here: it becomes a new phase, or a milestone if it is big enough, and this heal never takes more work for it.
