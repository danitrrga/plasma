# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2026-12-31, about 05:15, while 07.1 was being built.

## Done
- Discuss, pre-mortem, plan, post-mortem and the Gemini council on 07.1. The owner said `execute` and answered the six choices (`context.md`, end of Decisions).
- 07.1: T1, T2, T4, T5 and T6 are merged into the branch `apex/v2-07-factory` of the repository danitrrga/apex. Nothing is pushed.

## Running
- 07.1, wave 3: T3, the lock that Python and Node share, in the workspace `07.1-T3`. Its first two commits are there.
- The run is `07.1-foundation-37f874b-1`. It was resumed once after an update of Orca.

## The next step
1. Look first: `git status` in the workspace of the phase (`v2-07-factory` of the repository apex), `apex wave list`, and `orca orchestration inbox --run <Orca run> --full` for "No one coordinates Run" (the Orca run is in the `state.json` of the run).
2. If the run is not alive, from that workspace, in the background:
   `apex wave run --resume 07.1-foundation-37f874b-1 --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`
3. After T3 comes wave 4, T7: the list of planted faults. Its file list lacks `src/test/source.test.ts`, which it needs for one row: that is allowed.
4. When the run says `done`: stage `reviewing` on the folder of 07.1, the reviews of Claude with ponytail, the repairs, one or two Gemini seats over every changed file, then the lead's whole run of the planted faults (one to two hours, it writes each result down at once), the checks on three systems, and the measured cost in `plan.md`.

## Then
- 07.2: one or two Gemini seats on its plan, a branch in the repository of Plasma, the build, and Plasma's pull request, which stays open for the owner. No merge, no `plasma update`.
- 07.3: only its council and the corrections of its plan, until 07.2 is merged.

## To file or to repair
- `docs/agent-guide.md`: its layout does not name `src/` yet (seen by T5, belongs to 07.1).
- For 07.3: a missing `orca` program is a fault that passes (`research/trials.md`, 10).

## Rules for the night
No more than two builders at once, a commit after each green step, nothing long that loses its result when it is cut. No new wave above 85% of the Claude week or 80% of the 5 hours.
