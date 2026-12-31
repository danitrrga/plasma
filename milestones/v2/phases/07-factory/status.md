# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2026-12-31, about 06:00: 07.1 is built and green, its reviews begin.

## Done
- Discuss, pre-mortem, plan, post-mortem and the Gemini council on 07.1. The owner said `execute` and answered the six choices (`context.md`, end of Decisions).
- 07.1: all seven tasks are in the branch `apex/v2-07-factory` of danitrrga/apex, pushed, at `ffe754ad`. The checks of GitHub are green there on Windows, Linux and macOS (draft pull request 140, which stays a draft until 07.4).

## Running
- The reviews of 07.1: one Claude reviewer with ponytail and one or two Gemini seats over the diff `origin/master...ffe754ad`.

## The next step
1. Look first: `git status` in the workspace of the phase (`v2-07-factory` of the repository apex), `apex wave list`.
2. Collect the reviews, check each finding in the code, and write what holds to a JSON list (`id`, `file`, `line`, `claim`, `evidence`, `severity`). Then, from that workspace:
   `apex wave run --part-dir <07.1-foundation> --branch apex/v2-07-factory --fix <file> --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`, with stage `executing` (`part 1 corrections`) before it.
3. The guide's layout does not name `src/` yet: it goes into the same corrections.
4. The whole run of the planted faults (`node src/faults/run.ts --side python`, one to two hours, much work for the computer): only on mains power. Its numbers go into `src/faults/baseline.json` before the pull request after 07.4.
5. The measured cost of 07.1 in `plan.md`, "What it costs".

## Then
- 07.2: one or two Gemini seats on its plan, a branch in the repository of Plasma, the build, and Plasma's pull request, which stays open for the owner. No merge, no `plasma update`.
- 07.3: only its council and the corrections of its plan, until 07.2 is merged.

## To file or to repair
- For 07.3: a missing `orca` program is a fault that passes (`research/trials.md`, 10).

## Rules for the night
No more than two builders at once, a commit after each green step, nothing long that loses its result when it is cut. No new wave above 85% of the Claude week or 80% of the 5 hours.
