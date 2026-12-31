---
{"verdict": "objections", "security_review": true, "round": 2}
---
## Verdict
objections: the twelve findings of round 1 are solved. One repair brought in a check that fails on a correct run; one sentence in T9 mends it. The rest is wording.

## Findings
New in this round:
- warning T9 looks at more workspaces than the run has / evidence: T9 "looks at the terminals of every workspace while it runs, and fails when one is there that is no agent's own". The owner's PC has workspaces that have nothing to do with the run, with terminals open (`orca terminal list`, today). C1 is about the workspaces of the run. `host.ts` gives the terminals of one workspace and no list of all workspaces / owner: planner / hint: "of every workspace that the run made", in T9 and C1.
- info two sentences of the phase's plan.md still say what was before / evidence: "After 07.3" says one lead has the open question and the owner answers in its chat, while T9 now asks a builder. The red of the phase's T3, "the call that starts a worker repeated after a lost answer", now gives one worker, as the call keeps its number / owner: planner / hint: say builder there, and "repeated with a new number".
- info T6 and T7, two half sentences / evidence: T6 says "its test needs no Python and no Orca", and its case `read by today's commands` asks the real Python commands. T9 leads its threads in one process with toys, and T7 does not say that the daemon and the driver are given the steps, the host and GitHub, as the loop is / owner: planner / hint: "except the case `read by today's commands`, which reads a run that the loop finished", and the same sentence for T7 as for T6.

From round 1:
- 1, the two-minute limit (was blocker): solved. Every step gets two hours.
- 2, a step ends with its driver (was blocker): solved. T2 starts a step apart with its output in files, in `processes.ts`, with a red; T6 uses it.
- 3, the lead and the answer (was blocker): solved. The question comes from a builder, T7 has an `answer` request with a red, and T9 uses it.
- 4, a lost start (was warning): solved. The call keeps its number, the red counts workers, and `research/trials.md` 11 now has `worker-start`.
- 5, criterion C4 (was warning): solved. Each command has what it must show, and T6 holds the case with a red.
- 6, stand-ins for the steps (was warning): solved, with the half sentence on T7 above.
- 7, two pieces of T4 (was warning): solved. T6 calls the guard, T4 names the settings, each has a red.
- 8, the requests of a later task (was warning): solved. The loop is given a function.
- 9, the daemon's folder (was warning): solved. T2 has the layout and `store.ts` owns it.
- 10, the list of terminals (was warning): solved. `host.ts`, T9 and a red have it; its reach is the new warning.
- 11, writes of T3 (was info): solved. T3 finds a pull request only, the writes are in 07.4 T1, and the draft stays a draft.
- 12, rules not placed (was info): solved. The Approach places them.

## Criteria
- C1: can come out false. As T9 words the look at the terminals, it also fails on a correct run.
- C2: can come out false. A killed step and a lost start are now covered by T2 and T1.
- C3: can come out false for each number that a task names.
- C4: can come out false, and can pass.
- C5: can come out false.

## Checked
- Round 2 read the diff of the repair and the sentences around it, not the whole evidence again.
- That `worker-start` replays a number: read in `research/trials.md` 11, tried by the lead, not run by me.
- A step started apart on Windows has no console, so a program that it starts gets one of its own (ran: a console under the start apart, none under the start of `run`). Whether a window shows on the screen: unproven, the call that asks said no here. Worth a look in the first live run.
- That T1, T5 and T6 each fit 90 minutes: unproven, said so. T6 has grown by a toy, the guard and one case.

## Needs from the owner before executing
None.

## Not found wrong
- The new files of T2 and T6 clash with no other task of their wave.
- `src/test/system/processes.test.ts` exists, and `node src/test/run.ts processes` finds it; `processes.ts` already has its row in the source test.
- 07.4 T1 takes over the writes of GitHub in files that it already lists.
