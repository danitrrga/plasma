# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2027-01-01, 05:45: all 32 repairs of 07.3 are in (`05ae1b30`), the live test passed again. The last look found three points more; they run (`fix-07.3f.json`, same way as the rounds before). After it 07.3 stops: only the run with a restart of Orca is left, and it needs the owner.

## Done
- 07.1: seven tasks and 17 corrections, on `apex/v2-07-factory` of danitrrga/apex at `a6c042f9`, then the master of Apex taken in (`d9db872d`), pushed, green on Windows, Linux and macOS. Reviewed by Claude with ponytail and by Gemini (all 46 files, and the first 13 repairs again): ready to build 07.3 on. Gemini has read all but the last one, which keeps the built patterns; the lead has read that. Draft pull request 140 stays a draft until 07.4.
- 07.2: four tasks, reviewed by two Opus seats and Gemini, green at `e293a758`, record valid. **Pull request 648 of Plasma waits for the owner's merge**, then `plasma update` on every machine. No fault to repair before the merge; the small ones are Plasma issues 650, 651 and 652.

## Running
The repairs of 07.3 after its review, one round after the other, in the workspace `v2-07-factory` of apex. The files are in `.git/apex/notes/` of the main checkout of Plasma, on the owner's PC only, with both reviews:
1. `fix-07.3d1.json` (the loop and its steps, ten): done. Its builder ran into the 90 minutes before its report, so the lead read the change and merged it by hand.
2. `fix-07.3d2.json` (the daemon and its threads, seven): done.
3. `fix-07.3e3.json` (what the second look found, and the two serious ones about agents, eight): done. 4. `fix-07.3e4.json` (the rest, seven): done.
Each with `apex wave run --part-dir <07.3-daemon-and-build-loop> --branch apex/v2-07-factory --fix FILE --orchestrator ...`. If one was cut: `apex wave list --open` names it, `--resume` goes on. Not while the bot updates Apex on this PC.

After them:
1. The Claude reviewer looks at the repairs again (its session is still there: `orca orchestration send --to dispatch:ctx_111bdf4b5328`), and the live script runs once more, since the core of the loop changed.
2. Write to the bot. The planted faults when nobody builds.
3. Stop. The run with `--restart` needs the owner: they restart Orca once while it waits. Outside Orca: `node src/live/hand-plan.ts --restart`.

**Not explained:** the case of a cut merge in `loop.test.ts` was red once on GitHub's Windows machine and green in the next four. It says what the loop answered now.

## The next step
The files named here are in `.git/apex/notes/` of the main checkout of Plasma, on the owner's PC only.
1. 07.2 is done (above).
2. The small correction of 07.1 (built patterns are kept) is done.
3. **The whole run of the planted faults**, in the first gap when no builder of any phase works (nothing needs it before 07.5; take the commit `d16f2448` for it, before the code of 07.3) and the battery is above 30%: in the workspace of apex, `node src/faults/run.ts --side python`, one to two hours, it goes on where it was cut. Commit `src/faults/baseline.json` on the phase branch.
4. **07.3:** its plan is through the council and the post-mortem (`07.3-daemon-and-build-loop/postmortem.md`: no blocker). `github-answers.json` is on the phase branch. Nothing in it waits for the merge of 07.2. Take the master of Apex in, stage `executing`, then `apex wave run` on its folder, in a terminal of its own: a background command is stopped after two hours (the run itself lived on when that happened to 07.2).
5. **07.4:** its council has agreed. Before its code: 07.3 done, a post-mortem of its plan, the answers of GitHub recorded, the prompts tried by the lead before T8.

## To file or to repair
- A lead's answer must not let a task change a file of the task beside it: `apex wave report` refuses it each time (cost two tries in 07.2, T2). Say it in the report of the part.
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
