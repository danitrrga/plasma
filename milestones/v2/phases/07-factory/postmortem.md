---
{"verdict": "objections", "security_review": true, "round": 5}
---
## Verdict
objections: one small warning, which one sentence in 07.3 T5 repairs. The three warnings and two notes of the last round are repaired, and the new way of asking is right: an agent ends its turn with the question, so nobody waits where Orca can tell it to decide alone. Nothing stops the work.

## Findings
- warning good work is refused when an agent has only read or written the sentence "No one coordinates Run" / evidence: 07.3 T5 looks "whether that sentence is in its transcript", and one of its two signs is enough to refuse a result. A transcript of Orca also holds what the agent read and wrote: in a real one there were 34 calls of tools with their input and 34 results, and the text of the edits is in it. The toy Orca (07.3 T1) and the test of T5 contain the sentence. 07.10 T3 cleans exactly those files (`src/test/toys/`, `src/test/workers.test.ts`), and the new loop builds that part. Its worker would be sent back, then replaced, and the next one meets the same. The factory would do the same with an issue of Apex about this text / owner: planner / hint: an agent that never asked through Orca cannot have been told to decide. So look at the sentence only when Orca's list holds a question of this agent, answered or not. Add the case: a worker that edits a file with the sentence is accepted
- info the last line of an agent has two forms in the plan / evidence: 07.3 T4 says `question <path> commits=<n>`, 07.3 T5 and 07.4 T3 say `question <path>`, and the lead also ends with `done <path>`. The Python of today knows `done` and `question` only with `commits=` (`REPLY_LINE` in `lib/apex/execute/orca.py`). If the reader of 07.3 is made after it, the lead's answers are not seen / owner: planner / hint: name one form in 07.3 T1, with `commits=` allowed to be missing, and use it in all three places
- info between 07.4 and 07.5 a question in the middle of a build stops every update / evidence: 07.5 T4 repairs it, but the version of 07.4 is the one that is asked when 07.5 is installed. `open_runs` in `lib/apex/execute/run.py` then says that the run "was cut" and names `apex wave run --resume`, which would start the Python loop on a thread / owner: planner / hint: one line in the owner's steps after 07.5: answer or drop such a thread before `plasma update`

## Criteria
- C1: can fail: fewer than 5 merged, no group, no question, a commit by hand, or one "no" of the owner.
- C2: can fail: steps not started by the daemon and threads without news are counted. The half about the server gets its check with the later part, and the phase does not close without it.
- C3: can fail: one `.py` file left, one run led by the old loop, or a machine without Node that gets no clear line.
- C4: can fail, and its numbers can now be reached: with the old marker changed, all 257 records are read, and none of those pull requests is of the severity `low`, where the gate would not look at the record (counted: 55 medium, 99 high, 103 critical).
- C5: can fail: a fault that is not caught any more, fewer than 35 tried, or numbers that are not lower.
- 07.1 C1: can fail: a run that looked at nothing is red. It names the two jobs that exist now.
- 07.1 C2: can fail: today's code gives 151 in place of 600.
- 07.1 C3: can fail: cases without Node and with an old one.
- 07.1 C4: can fail: `wave fix` fails today, and the case counts seven steps.
- 07.1 C5: can fail: fewer than 35 faults, or zero.
- 07.2 C1: can fail: a toy plugin of each form, and the dry-run before and after.
- 07.2 C2: can fail: the red case names the whole update going back.
- 07.2 C3: can fail: the lines that change are named, and the four old project files must give no new line.
- 07.2 C4: can fail: five versions, and a plugin that does not answer.
- 07.2 C5: can fail: a size, and one sentence that says the opposite.
- 07.3 C1: can fail: on the real GitHub, run by the lead. With `--restart` one agent that chose by itself fails it. That half waits for the owner's step.
- 07.3 C2: can fail: counted against a run that was not cut.
- 07.3 C3: can fail: a rule number without a case is red. Rules 14, 18 and 26 are no longer in it, each with its reason.
- 07.3 C4: can fail: four commands of today read a run of the new loop.
- 07.3 C5: can fail: a key that a later commit took out must still be found.
- 07.4 C1: can fail: 2 pull requests wanted, and one issue taken out alone.
- 07.4 C2: can fail: the planted unclear issue is a small one, and a comment alone must leave the thread waiting.
- 07.4 C3: can fail: a case for each refusal, with a changed title and `needs-choice` set before and after `factory`.
- 07.4 C4: can fail: 0 texts wanted when the check fails or cannot run.
- 07.4 C5: can fail: three ends, and a fourth round of remarks.
- 07.5 C1: can fail: 71% and 69% used give different answers.
- 07.5 C2: can fail: workers left running are counted.
- 07.5 C3: can fail: the process is ended by hand and looked for again.
- 07.5 C4: can fail: one line with a step running, none between two steps.
- 07.5 C5: can fail; its last sentence waits for the five threads.
- 07.6 C1: can fail: both loops on one toy phase, compared.
- 07.6 C2: can fail: a flag or an exit code without a case.
- 07.6 C3: can fail: a phase must start with the reserve reached.
- 07.7 C1: can fail: a command without a case.
- 07.7 C2: can fail: the texts that Plasma looks for are rows.
- 07.7 C3: can fail: 20% slower is the limit.
- 07.7 C4: can fail: the faults of two groups are planted again.
- 07.8 C1: can fail, with the numbers of C4 above.
- 07.8 C2: can fail: three kinds of broken input must end in `error`.
- 07.8 C3: can fail: a new record must pass the old `record.py`.
- 07.8 C4: can fail: a loaded file below critical, or zero files.
- 07.9 C1: can fail: one file left, or a slower start.
- 07.9 C2: can fail: a job without Python and a case for each caller.
- 07.9 C3: can fail: a job without Node, and an old Plasma.
- 07.9 C4: can fail: each repository is listed with its pin.
- 07.10 C1: can fail: a fault that was caught and is not any more.
- 07.10 C2: can fail: a number that is not lower.
- 07.10 C3: can fail: a wait that is not on the list, or one test that a type could replace.

## Checked
- What changed since the last round, and what it touches. What was proved before was not run again.
- The repair of the rounds (07.1 T6): tried in both places that it names, on a folder outside every repository. `apex rounds <folder> --reset` ends with 0 and writes its row.
- `needs-choice` without a thread (07.4 T1): the times of the two labels decide, each way has a case, and `status` names an issue that still waits (07.5 T5). `factory` put back on a stopped thread lets it go on (07.4 T8).
- `gitleaks` and `typescript` (07.1 T1): what is missing is named as not run in `test_ts.py`, and is a failure in the job `TypeScript`, which installs both. Only the tests of the search need the real program (07.3 T6).
- The table of who may run git says that it does not hold for tests, faults and live scripts.
- The way of asking against `research/trials.md`, 7 and 8: way (a) is the rule, and an agent that asks through Orca all the same gets a reply at once. The answer comes as a follow-up, which today's loop uses too. The two trials were read, not run again.
- `agents/executor.md` says "ask as your prompt says", so the new text of 07.3 T4 fits it, and `question` is a status that its report already has.
- The rules of map `ts-1` are still shared out: 14 and 18 went to 07.6, where the owner's chat answers, and 26 is not needed when nobody waits with an open question.
- A run whose driver has ended while it waits for an answer is not cleaned away by anything: in the code only a typed `apex wave remove` does that.
- By 07.5 T4 a question that is open for days gives no line in `apex wave list --open`, so updates go on.

## Needs from the owner before executing
None.

## Not found wrong
- The decision "ask well, never a guess" is served better than before: the instructions, the driver and the live script each hold it, and `context.md` says it in one line.
- The place of a thread is free while it waits, and no clock runs.
- For a phase the owner sees no difference: one message in the chat, one reply (07.6). The driver of a phase waits as long as a question may stay open today.
- Proportion: no new part, task or program came in. Two rules moved and one went.
- The owner's steps, the order of the parts, the size and what needs the owner's word are as in the last round, where they were found right.
- Security: the review stays true, because the factory works alone, with the owner's GitHub account, on issues of public repositories, and later moves the code that decides a merge.
