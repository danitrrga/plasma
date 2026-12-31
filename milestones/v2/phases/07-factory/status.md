# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2026-12-31, 05:50: the corrections of 07.1 run.

## Done
- Discuss, pre-mortem, plan, post-mortem and the Gemini council on 07.1. The owner said `execute` and answered the six choices (`context.md`, end of Decisions).
- 07.1: all seven tasks are in the branch `apex/v2-07-factory` of danitrrga/apex, pushed, at `ffe754ad`. The checks of GitHub are green there on Windows, Linux and macOS (draft pull request 140, which stays a draft until 07.4).

## Running
- The corrections of 07.1, 13 findings of a Claude review and a Gemini reading. Their file is `.git/apex/notes/fix-07.1.json` in the main checkout of Plasma, on the owner's PC only.

## The next step
1. Look first: `git status` in the workspace of the phase (`v2-07-factory` of the repository apex), `apex wave list`. A run that was cut goes on with `apex wave run --resume <R> --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`.
2. When no run of corrections is there: from that workspace `apex wave run --part-dir <07.1-foundation> --branch apex/v2-07-factory --fix <that file> --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`.
3. When it is done: Gemini reads the difference to `ffe754ad`; stage `phase-review` on the folder of 07.1.
4. The whole run of the planted faults (`node src/faults/run.ts --side python`, one to two hours, much work for the computer): only on mains power. Its numbers go into `src/faults/baseline.json` before the pull request after 07.4.
5. The measured cost of 07.1 in `plan.md`, "What it costs".

## Then
- 07.2: its council has agreed. What changes in the plan is in `.git/apex/notes/changes-07.2.md` beside the file above: the planner puts it in, one short check follows. Then a branch in the repository of Plasma, the build, and Plasma's pull request, which stays open for the owner. No merge, no `plasma update`.
- 07.3: only its council and the corrections of its plan, until 07.2 is merged.

## To file or to repair
- For 07.3: a missing `orca` program is a fault that passes (`research/trials.md`, 10).

## Rules for the night
No more than two builders at once, a commit after each green step, nothing long that loses its result when it is cut. No new wave above 85% of the Claude week or 80% of the 5 hours.
