---
{"verdict": "objections", "security_review": true, "round": 2}
---
## Verdict
objections: most of round 1 is solved. One repair fails on GitHub, five sentences do not fit the code.

## Findings
Paths are under Apex's `src/`, or `lib/apex/` for `.py`.

- blocker T12's push does not make `wave new` pass / evidence: CI runs on pull requests and on the default branch only (`.github/workflows/ci.yml`, Apex and Plasma), and `wave new` refuses at once when the head has no run (`core/ci_gate.py:130-134`). So *try again* between two waves still fails, and T15's check after a revert too when the plain `wave new` comes first / owner: planner / hint: before a new run on such a head, `wave merge --final` in the old run: it pushes, opens the draft and waits for CI, also with tasks left (`execute/integrate.py:590`). With every task merged, `--from gate` at once: it asks for no green base.
- warning a workspace "made again" (T10, T15) is the one the lead lives in (T11) / evidence: a red base shows at `wave new`, after the plan, so its chat and report would go / owner: planner / hint: keep the workspace and bring its branch forward with `git merge --ff-only`; it has no commits yet.
- warning "so its chat stays open" (T11) does not hold / evidence: agents send `worker_done` (`orca/orca.ts:228`), and Orca then closes the terminal about two minutes later (its help, `worker-release`). One that ended without it takes no follow-up (`orca.ts:375`) / owner: planner / hint: `worker-keep-open` exists; add `orca/host.ts`, `orca/orca.ts`, `test/orca.test.ts` and `test/toys/orca.ts` to T11. Or drop the promise: a message opens the chat again. Either way, stop an agent that is still `ready` first.
- warning an early answer is not "kept, as in 07.3" (T6, `not_built`) / evidence: it is put aside (`daemon/requests.ts:48`) / owner: planner / hint: a line in T10, which has the file: keep it until its question is the open one.
- warning "leaves when the wave at work has ended" (T15) has no way in the loop / evidence: `stopped` ends all workers at once (`build/loop.ts:317`), else `build` goes on to the next wave (`:476`) / owner: planner / hint: a line in T12: the caller may ask the build to end after this wave.
- warning T10's fetch needs files that it does not list / evidence: what the driver asks of git is in `build/git.ts`, and the toy of it in `test/toys/git.ts`; `test/source.test.ts` wants a row for a merge, and T12 has that file in the same wave / owner: planner / hint: all three to T10; T12 no longer needs `source.test.ts`.

One finding went to the lead.

## Criteria
- C1 to C5: can come out false.

## Checked
Round 1:
- Seat of the lead: solved by T11, but for the chat.
- *Try again*: solved in three of four places; the fourth is the blocker.
- An issue that leaves: gaps above.
- Red base: fetch solved, workspace not.
- Solved: changes without a home; the record past the text check; files not listed; the key for the remark; the prompts before T8; sizes, with a line in `## Decisions`.

Also:
- No file is in two tasks of one wave (run).
- The new reds of T10 and T12 can come out on today's code. T11's first only in `workers.test.ts`: `seat.ts` is not there yet.
- unproven: `wave merge --final` in a run that has ended; read, not run.

## Needs from the owner before executing
None.

## Not found wrong
- The five waves, what was left out, `other_families`.
