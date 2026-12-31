# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2026-12-31, 14:50: mains power is back. The build of 07.2 runs.

## Done
- 07.1: seven tasks and 16 corrections, on `apex/v2-07-factory` of danitrrga/apex at `d010d63e`, pushed, green on Windows, Linux and macOS. Reviewed by Claude with ponytail and by Gemini (all 46 files, and the first 13 repairs again): ready to build 07.3 on. Gemini has not read the last three small repairs; the lead has. Draft pull request 140 stays a draft until 07.4.
- 07.2: its council has agreed, its plan is changed, checked by a post-mortem (no blocker) and corrected. It can be built.

## Running
The build of 07.2 (`apex wave run` in the workspace of Plasma). If it was cut: the same command there with `--resume`.

## The next step
The files named here are in `.git/apex/notes/` of the main checkout of Plasma, on the owner's PC only.
1. **07.2 first.** In the workspace `v2-07-factory` of the repository Plasma (branch `apex/v2-07-factory`, nothing on it yet): take in `origin/master`. Stage `executing` on the phase folder with `part 2 branch apex/v2-07-factory (repository danitrrga/plasma)`, `apex docs commit`, then there, in the background:
   `apex wave run --part-dir <07.2-plasma-side> --branch apex/v2-07-factory --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`.
   After it: a Claude review with ponytail, one Gemini seat over every changed file, the repairs, the third dry-run with the real `apex tags judge` (07.2, T2), then `apex wave close`, and the pull request waits for the owner with the text of T5. No merge, no `plasma update`.
2. **One small correction of 07.1**, beside it in the workspace of apex: `apex wave run --part-dir <07.1-foundation> --branch apex/v2-07-factory --fix fix-07.1c.json --orchestrator ...` (it keeps the built patterns, 16 s to 1.3 s). Stage `executing` on the folder of 07.1 before it.
3. **The whole run of the planted faults**, when no builder works and the battery is above 30%: in the workspace of apex, `node src/faults/run.ts --side python`, one to two hours, it goes on where it was cut. Commit `src/faults/baseline.json` on the phase branch.
4. **07.3:** only its council and the corrections of its plan, until 07.2 is merged.

## To file or to repair
- For 07.3: a missing `orca` program is a fault that passes (`research/trials.md`, 10).

## Rules
No more than three builders at once, the sidebar phase included, a commit after each green step, nothing long that loses its result when it is cut. No new wave above 85% of the Claude week or 80% of the 5 hours.
