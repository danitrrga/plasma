# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2026-12-31, 16:55: 07.2 is built and in its last checks. The plans of 07.3 (council and post-mortem) and 07.4 (council) are changed and can be built.

## Done
- 07.1: seven tasks and 17 corrections, on `apex/v2-07-factory` of danitrrga/apex at `a6c042f9`, then the master of Apex taken in (`d9db872d`), pushed, green on Windows, Linux and macOS. Reviewed by Claude with ponytail and by Gemini (all 46 files, and the first 13 repairs again): ready to build 07.3 on. Gemini has read all but the last one, which keeps the built patterns; the lead has read that. Draft pull request 140 stays a draft until 07.4.
- 07.2: its council has agreed, its plan is changed, checked by a post-mortem (no blocker) and corrected. It can be built.

## Running
The build of 07.2 (`apex wave run` in the workspace of Plasma). If it was cut: the same command there with `--resume`.

## The next step
The files named here are in `.git/apex/notes/` of the main checkout of Plasma, on the owner's PC only.
1. **07.2 first.** In the workspace `v2-07-factory` of the repository Plasma (branch `apex/v2-07-factory`, nothing on it yet): take in `origin/master`. Stage `executing` on the phase folder with `part 2 branch apex/v2-07-factory (repository danitrrga/plasma)`, `apex docs commit`, then there, in the background:
   `apex wave run --part-dir <07.2-plasma-side> --branch apex/v2-07-factory --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`.
   After it: a Claude review with ponytail, one Gemini seat over every changed file, the repairs, the third dry-run with the real `apex tags judge` (07.2, T2), then `apex wave close`, and the pull request waits for the owner with the text of T5. No merge, no `plasma update`.
2. The small correction of 07.1 (built patterns are kept) is done.
3. **The whole run of the planted faults**, when no builder works and the battery is above 30%: in the workspace of apex, `node src/faults/run.ts --side python`, one to two hours, it goes on where it was cut. Commit `src/faults/baseline.json` on the phase branch.
4. **07.3:** its plan is through the council and the post-mortem (`07.3-daemon-and-build-loop/postmortem.md`: no blocker). `github-answers.json` is on the phase branch. Nothing in it waits for the merge of 07.2. Take the master of Apex in, stage `executing`, then `apex wave run` on its folder, in a terminal of its own: a background command is stopped after two hours (the run itself lived on when that happened to 07.2).
5. **07.4:** its council has agreed. Before its code: 07.3 done, a post-mortem of its plan, the answers of GitHub recorded, the prompts tried by the lead before T8.

## To file or to repair
- A lead's answer must not let a task change a file of the task beside it: `apex wave report` refuses it each time (cost two tries in 07.2, T2). Say it in the report of the part.
- 07.2, T2 keeps the 30 seconds of `_ask`; the plan says 120. Correct the plan when the run has ended.
- From the sidebar (Apex pull request 141): a task may carry `title`, only once every Apex that checks the plan has it. `apex stage` notes the leading chat in `leads/`; the guide has the form.
- For 07.3: a missing `orca` program is a fault that passes (`research/trials.md`, 10).

## Rules while the owner is away (from 2026-12-31, 16:25)
The owner: "manage everything", "just don't ask anything that doesn't strictly need me", "targeted and realistic", "consistent throughout time and efficient".
- Technical questions go to the bot. What is the owner's (vision, look, critical merges, logins, a restart of Orca) goes on one list with a recommendation, and the work goes on with the rest.
- No critical merge, no `plasma update`, no restart of Orca.
- No new wave above 85% of the Claude week or 80% of the 5 hours: save a resume point and rest until Monday 05:00. No more than three builders at once, the sidebar phase included.
- Reviews: one round and one check of the repairs. One more only for a blocker. One Gemini seat for an approach and one at the end, two only for the build loop (07.3).
- What comes up beside the plan becomes an issue. A resume point after each finished step. Commit after each green step.

**The order:** 07.2 to the end (it then waits for the owner). The whole run of the planted faults. 07.3 on the phase branch, all but what needs the new Plasma installed, after a post-mortem of its changed plan. Then stop: its restart test needs the owner. 07.4 gets its council and a reading of its plan, no code.
