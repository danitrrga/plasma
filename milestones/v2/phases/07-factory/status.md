# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2026-12-31, 06:15: 07.1 is built, reviewed, repaired and green.

## Done
- 07.1: its seven tasks and 13 corrections (a Claude review with ponytail and a Gemini reading of all 46 files) are pushed on `apex/v2-07-factory` of danitrrga/apex, at `dc18c522`. The checks of GitHub are green there on Windows, Linux and macOS. Draft pull request 140 stays a draft until 07.4.
- 07.2: its Gemini council has agreed (`research/council.md`) and its plan is changed.

## Running
- One Gemini seat reads the difference `ffe754ad..dc18c522`, the repairs of 07.1.

## The next step
1. The answer of that seat: check each point in the code. What holds goes in with a small run of corrections (`--fix`), or, when it is not needed before 07.3, into the plan of 07.3. Then stage `phase-review` on the folder of 07.1 and on the phase folder.
2. On mains power only: the whole run of the planted faults, from the workspace of the phase in apex: `node src/faults/run.ts --side python` (one to two hours; it goes on where it was cut). Its numbers in `src/faults/baseline.json` are committed on the phase branch.
3. The check of the changed plan before 07.2: stages `planning` and `postmortem` on the phase folder, then a post-mortem that looks at 07.2 and the lines of 07.3, 07.5, 07.6 and 07.7 that changed with it.
4. 07.2: a branch `apex/v2-07-factory` in the repository of Plasma (the workspace `v2-07-factory` there has it already, with nothing on it: take in `origin/master` first), stage `executing`, `apex wave run --part-dir <07.2-plasma-side> --branch apex/v2-07-factory --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`. It ends in a pull request that waits for the owner. No merge, no `plasma update`.
5. 07.3: only its council and the corrections of its plan, until 07.2 is merged.

## To file or to repair
- For 07.3: a missing `orca` program is a fault that passes (`research/trials.md`, 10).

## Rules for the night
No more than two builders at once, a commit after each green step, nothing long that loses its result when it is cut. No new wave above 85% of the Claude week or 80% of the 5 hours.
