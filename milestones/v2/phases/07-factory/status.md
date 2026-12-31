# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2026-12-31, 06:32: the last corrections of 07.1 run; the plan of 07.2 is checked and can be built.

## Done
- 07.1: its seven tasks and 13 corrections (a Claude review with ponytail and a Gemini reading of all 46 files) are pushed on `apex/v2-07-factory` of danitrrga/apex, at `dc18c522`. The checks of GitHub are green there on Windows, Linux and macOS. Draft pull request 140 stays a draft until 07.4.
- 07.2: its Gemini council has agreed (`research/council.md`) and its plan is changed.

## Running
- A last run of corrections of 07.1, three findings: `.git/apex/notes/fix-07.1b.json` in the main checkout of Plasma, on the owner's PC only.

## The next step
1. `apex wave list` in the workspace of the phase in apex. A run that was cut: `apex wave run --resume <R> --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`. No such run: `apex wave run --part-dir <07.1-foundation> --branch apex/v2-07-factory --fix <that file> --orchestrator ...`. When it is done, stage `phase-review` on the folder of 07.1 and on the phase folder.
2. On mains power only: the whole run of the planted faults, from the workspace of the phase in apex: `node src/faults/run.ts --side python` (one to two hours; it goes on where it was cut). Its numbers in `src/faults/baseline.json` are committed on the phase branch.
3. One more small correction in Apex, on the same branch: `lib/apex/core/globs.py` builds the same pattern again for each file (`glob_to_regex`); keep the built ones (`functools.lru_cache`). `apex tags judge` on 1,735 files took 16 s, and 1.3 s with it. It goes with the next run of corrections, a test of the time is not wanted.
4. 07.2: a branch `apex/v2-07-factory` in the repository of Plasma (the workspace `v2-07-factory` there has it already, with nothing on it: take in `origin/master` first), stage `executing`, `apex wave run --part-dir <07.2-plasma-side> --branch apex/v2-07-factory --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`. It ends in a pull request that waits for the owner. No merge, no `plasma update`.
5. 07.3: only its council and the corrections of its plan, until 07.2 is merged.

## To file or to repair
- For 07.3: a missing `orca` program is a fault that passes (`research/trials.md`, 10).

## Rules for the night
No more than two builders at once, a commit after each green step, nothing long that loses its result when it is cut. No new wave above 85% of the Claude week or 80% of the 5 hours.
