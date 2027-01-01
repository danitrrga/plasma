# Where phase 07 stands

For the lead of the phase, who may be new: this page is enough to go on. Then read `context.md` (Decisions), `plan.md` ("Rules for every task"), and the plan of the part that is built next.

**Last renewed:** 2027-01-01, 20:22. 07.1 to 07.3 are done. 07.4 is planned and checked, and no line of it is built. It starts on Monday 2027-01-04 after 05:00, when the bot "admin plasma" writes, and not before.

**What it is:** a program, "the factory", that takes the issues the owner said yes to (label `factory`), and ends each in a pull request or a question, with nobody watching. In the same phase Apex moves from Python to TypeScript.

## Done
- **07.1:** seven tasks and 17 corrections, on `apex/v2-07-factory` of danitrrga/apex at `a6c042f9`, then the master of Apex taken in (`d9db872d`), pushed, green on Windows, Linux and macOS. Reviewed by Claude with ponytail and by Gemini (all 46 files, and the first 13 repairs again): ready to build 07.3 on. Gemini has read all but the last one, which keeps the built patterns; the lead has read that. Draft pull request 140 stays a draft until 07.4.
- **07.2:** four tasks, reviewed by two Opus seats and Gemini, green at `e293a758`, record valid. Pull request 648 of Plasma is merged, at the owner's word, and installed on this PC; every other machine still needs `plasma update`. The small faults left are Plasma issues 650, 651 and 652.
- **07.3:** nine tasks, 7 corrections before the review, then Claude with ponytail and Gemini over the whole difference, and 35 repairs in five rounds after them, each read by the lead. Head `eef34cba` on `apex/v2-07-factory`, pushed, green on Windows, Linux and macOS, in the draft pull request 140. The live script passed on that head on the first try, in 5 minutes: a real pull request, green checks, a record that is accepted, nothing left behind.
- **The restart of Orca** (07.3, C1), 06:35: two threads lived through the owner's restart. The builder at work finished, the one that had asked got its answer in its own chat, no agent was started twice or told to decide alone, two pull requests with green checks and accepted records. The script did not see the restart (its look at the terminals waits until Orca is back), so the lead handed in the answer through `submit` and checked the rest by hand. The script is repaired at `bb3f074e`, with a case that was red first; it was not run again across a restart.
- **The planted faults** (what the Python tests catch, as the mark for the TypeScript ones): all 51 tried on the tree of `d16f2448`, 47 caught. The other four are repaired at `6d65e2fd`, and each was planted again and turned its test red: a failed run's review that is used again, a program in the current folder, a live agent's worktree, and a worker that was not released (here only the list of tests was short). `src/faults/baseline.json` holds the run before these repairs, so it says 47: the mark for the TypeScript tests is 51. One fault ran out of time and one test failed without a fault while four copies ran beside each other; alone both were as they should be. On Windows the whole run took about two and a half hours in four copies, so `--only` is enough wherever the plan does not ask for all of them.

## Where things are
- **The code:** branch `apex/v2-07-factory` of danitrrga/apex, in the Orca workspace `v2-07-factory` of apex, at `6d65e2fd`. Draft pull request 140: it stays a draft until 07.4 is in, then the owner merges it.
- **The plans:** this folder. What the councils said: `research/council.md`. What the real Orca does: `research/trials.md`. Read both before you judge a finding about Orca.
- **Notes that are not public:** `.git/apex/notes/` of the main checkout of Plasma, on the owner's PC only: the reviews, the lists of repairs, `github-login.md` (what each kind of agent reaches with the owner's login: never in a public text), `07.2-tries/` (two refused tries, as a bundle; the merged version does the same).

## The next step: 07.4, on Monday
1. Ask the bot whether the week is new and nobody else builds. Look at `git log HEAD..origin/master` on the branch and take the master of Apex in.
2. Record what the real GitHub answers to each call that T1 names, on a private throwaway repository, into `src/test/toys/github-answers.json` with names, numbers and commits replaced, as the call that is there. `src/live/repository.ts` makes and deletes such a repository. Commit it. Only the lead does this: no builder makes a repository.
3. `apex stage <07.4-issue-to-pull-request> executing`.
4. In the workspace, in a terminal of its own or as a background command: `apex wave run --part-dir <07.4-issue-to-pull-request> --branch apex/v2-07-factory --orchestrator "orca_session_id:$ORCA_AGENT_SESSION_ID"`. A background command ends after two hours and the run lives on. One that was cut: `apex wave list --open`, then `apex wave run --resume <run>`.
5. After the first wave `node src/live/hand-plan.ts` once at the phase branch (five minutes; it makes and removes a repository): that wave changes what 07.3 proved. T12 first tries whether an ended run may do its last checks again; if not, that is a question to the lead, and the plan changes there.
6. While a later wave builds: the three prompts of T3, each once on real issues. What they show, and what the reviews find, goes back with `--fix FILE`.
7. At the end: `node src/live/real-thread.ts` until it says `merged`, one fresh reviewer on the criteria of 07.1 and 07.3 (`plan.md`, the table of the closes), the closing review (Claude and Gemini, every changed file), one check of the repairs, `apex wave close`. Then stop for the owner.

Fifteen tasks in five waves. 07.3 took 63 USD at list price, 2 to 3% of a Claude week, without its reviews. For 07.4: 3 to 5%, up to 8% with the reviews and the first real threads.

**What only the owner does, after 07.4:** read the new words for `identity.md` and `philosophy.md`, merge pull request 140 and the small one in their settings repository, `plasma update` on each machine (07.2 needs it there too), `apex factory on`, and say yes to one or two issues. Gemini does not review inside a thread unless they say so (`other_families` in the plan).

## To file or to repair
- `src/test/hand-plan.test.ts` leaves one folder `apex-live-run-*` in the temporary folder at each run (the case that keeps it for a look does not remove it). One line, for T9 of 07.4, which has `hand-plan.ts`.
- From the sidebar (Apex pull request 141): a task may carry `title`, only once every Apex that checks the plan has it. `apex stage` notes the leading chat in `leads/`; the guide has the form.
- The live script was not run again across a restart of Orca after its repair (`bb3f074e`). It has a case. A second restart is not worth asking the owner for.
- The case of a cut merge in `loop.test.ts` was red once on GitHub's Windows machine and green in the next four. It says what the loop answered now.

## Rules while the owner is away (from 2026-12-31, 16:25)
The owner: "manage everything", "just don't ask anything that doesn't strictly need me", "targeted and realistic", "consistent throughout time and efficient".
- Technical questions go to the bot. What is the owner's (vision, look, critical merges, logins, a restart of Orca) goes on one list with a recommendation, and the work goes on with the rest.
- No critical merge, no `plasma update`, no restart of Orca.
- No new wave above 85% of the Claude week or 80% of the 5 hours: save a resume point and rest. (For the week until Monday 2027-01-04 the owner said 90%.) No more than three builders at once on this PC, those of other phases included, and nothing heavy while the PC is on its battery.
- A builder has 90 minutes. A lead's answer never lets a task change a file that another task of its wave lists.
- An agent never merges, and no agent deletes a repository but the live scripts, each its own.
- Reviews: one round and one check of the repairs. One more only for a blocker. One Gemini seat for an approach and one at the end, two only for the build loop (07.3).
- What comes up beside the plan becomes an issue. A resume point after each finished step. Commit after each green step.
