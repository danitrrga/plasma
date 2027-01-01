# Where phase 07 stands

Renewed after each finished step. A new chat goes on from here: read this, then `context.md` (Decisions) and `plan.md` (Approach).

**Last renewed:** 2027-01-01, 08:01: 07.3 is complete, the restart of Orca included. The plan of 07.4 is checked and changed; it is built from Monday 2027-01-04, after 05:00, when the bot writes. The planted faults are stopped at 31 of 51.

## Done
- 07.1: seven tasks and 17 corrections, on `apex/v2-07-factory` of danitrrga/apex at `a6c042f9`, then the master of Apex taken in (`d9db872d`), pushed, green on Windows, Linux and macOS. Reviewed by Claude with ponytail and by Gemini (all 46 files, and the first 13 repairs again): ready to build 07.3 on. Gemini has read all but the last one, which keeps the built patterns; the lead has read that. Draft pull request 140 stays a draft until 07.4.
- 07.2: four tasks, reviewed by two Opus seats and Gemini, green at `e293a758`, record valid. Pull request 648 of Plasma is merged, at the owner's word, and installed on this PC; every other machine still needs `plasma update`. The small faults left are Plasma issues 650, 651 and 652.
- 07.3: nine tasks, 7 corrections before the review, then Claude with ponytail and Gemini over the whole difference, and 35 repairs in five rounds after them, each read by the lead. Head `eef34cba` on `apex/v2-07-factory`, pushed, green on Windows, Linux and macOS, in the draft pull request 140. The live script passed on that head on the first try, in 5 minutes: a real pull request, green checks, a record that is accepted, nothing left behind.

- **The restart of Orca** (07.3, C1), 06:35: two threads lived through the owner's restart. The builder at work finished, the one that had asked got its answer in its own chat, no agent was started twice or told to decide alone, two pull requests with green checks and accepted records. The script did not see the restart (its look at the terminals waits until Orca is back), so the lead handed in the answer through `submit` and checked the rest by hand. The script is repaired at `bb3f074e`, with a case that was red first; it was not run again across a restart.

## Running
Nothing. All was stopped at 08:00 on 2027-01-01, at the owner's word, since the PC was on its battery. They go on the next day and say when: nothing starts before the bot writes, the worktrees of phase 07 included, which stay as they are until then.

**The planted faults:** 31 of 51 tried, 30 caught, 20 left.
- To go on, with nobody building and the charger in: in each of `planted-1` to `planted-4` of the temporary folder (copies of the commit `d16f2448`), `node src/faults/run.ts --side python --only "$(cat ../live73/only-N.txt)"`, with its output outside that folder: one file more in it changes the tree's mark and all starts again. What is tried is skipped. The last nine took 77 minutes in four copies, and the slow ones are left: count on some three hours. If the temporary folder is gone, the results are also in `planted/` of the notes on the owner's PC: make the copies again with `git archive d16f2448` and put each `baseline-N.json` back as `src/faults/baseline.json`.
- To stop: the runner first, its tests after (`stop.ps1` in the same notes).
- Left: audit-log-overwritten, other-branch-removed, unreleased-worker-cleaned, seat-leftovers-deleted, machine-path-published, interrupt-drops-workers, windows-line-ends-misread; closed-discuss-deleted, teammates-phase-taken, program-from-working-folder, other-labels-removed; same-phase-number-twice, moved-phase-branch-unseen, token-in-check-output; live-agent-removed, worker-report-lost, red-gate-passes-the-run, unfixed-finding-recorded-fixed, git-setup-change-unseen, two-runs-one-branch.
- **Not caught: failed-review-reused.** `test_close_record.py` and `test_close_loop.py` stay green with it. Not looked at yet: either the fault is planted where it changes nothing, or the tests have a gap, and then the new ones need a case for it.
- **Out of time: red-gate-passes-the-run.** One test did not end in 20 minutes, with four running beside each other. It counts as not tried. Alone first; if it hangs again, the fault makes the test wait for ever, and that is a catch of its own.
- **Cannot judge: `test_wave_run_resume.py`.** It ended with 1 on the tree without a fault (`FAIL: removed: both workers are recorded: units ['T1']`), perhaps from the load. In `planted-3` that result is remembered, so take its line out of `clean` in the `baseline.json` there, and run the test alone on the clean tree first. Faults judged without it in that copy were judged by their other tests only.
- At the end the four `baseline.json` become one (the same mark in all: `8ac3210c0a405314`), committed on the phase branch.

**Not explained:** the case of a cut merge in `loop.test.ts` was red once on GitHub's Windows machine and green in the next four. It says what the loop answered now.

## The next step
The files named here are in `.git/apex/notes/` of the main checkout of Plasma, on the owner's PC only.
1. 07.2 is done (above).
2. The small correction of 07.1 (built patterns are kept) is done.
3. The planted faults (above).
4. 07.3 is done.
5. **07.4:** the plan is ready: fifteen tasks in five waves (`research/council.md`, the last section). On Monday, in this order: take the master of Apex in; record GitHub's answers for the calls of T1 on a private throwaway repository; stage `executing`; `apex wave run`. After the first wave `node src/live/hand-plan.ts` once. While a later wave builds, the three prompts on real issues, each once.

## To file or to repair
- `src/test/hand-plan.test.ts` leaves one folder `apex-live-run-*` in the temporary folder at each run (the case that keeps it for a look does not remove it). One line, for T9 of 07.4, which has `hand-plan.ts`.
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

**The order:** 07.2 to the end. The whole run of the planted faults. 07.3 on the phase branch, all but what needs the new Plasma installed, after a post-mortem of its changed plan. Then stop: its restart test needs the owner. 07.4 gets its council and a reading of its plan, no code.
