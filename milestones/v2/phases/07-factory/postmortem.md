---
{"verdict": "objections", "security_review": true, "round": 6}
---
## Verdict
objections: **07.1 can start.** Its first three waves have no open point. One warning is about its last task, in wave 4: the whole run of the planted faults takes longer than a builder may work. One sentence repairs it, and it can be written while the first wave runs. The changes of the council make the part smaller and hold where they were tried. The three points of the last round are repaired.

## Findings
- warning the whole run of the planted faults does not fit in the time of the agent that has to do it / evidence: 07.1 T7 is done "when it ran once whole and the numbers are in the report". About 40 faults, and for each one the test files that should catch it. A builder is stopped after 90 minutes (`lib/apex/execute/run.py`, line 112), and it writes the faults and the runner in the same time. Measured on the owner's PC, three side by side: `test_wave_integrate.py` 111 s, `test_guard.py` 178 s, `test_wave_run_resume.py` 208 s. These are files from the list that T7 starts from. With one such file for each fault the run alone is one to two hours, and the parts of the plan that call real programs were moved to the lead for the same reason / owner: planner / hint: T7 is done when the runner's own test passes and a few faults of each group ran. The lead then runs it whole, and it writes each result down at once, so that a cut run goes on. `baseline.json` gets the numbers from that run, before the pull request
- info a patched lock in two tests is `None`, and 07.1 T3 now closes the lock by name / evidence: `tests/test_progress_encoding.py` line 83 and `tests/test_wave_run_faults.py` line 261 put `lambda top, branch: None` in the place of `lock_branch`. A plain `lock.close()` in `do_run` breaks both, and neither file is in the task's list or in its "Done when", so it would show only in the checks at the end of the part / owner: planner / hint: say "closes it when there is one", as `wave remove` needs too, and add the two tests to "Done when"
- info the right to delete repositories is said to be on the owner's list and is not there / evidence: `plan.md`, "What an agent of a thread can reach on GitHub", says that it "is on the owner's list, before the first thread with nobody watching", and the steps after 07.4 say "if the owner chose so". The table "What the owner confirms, and when" has the row on Gemini and none on this / owner: planner / hint: add the row, with what happens on a no: the login keeps the right, and `status` or the guide says so. It does not touch 07.1

## Criteria
- C1: can fail: fewer than 5 merged, no group, no question, a commit by hand, or one "no" of the owner.
- C2: can fail: steps not started by the daemon and threads without news are counted. The half about the server gets its check with the later part, and the phase does not close without it.
- C3: can fail: one `.py` file left, one run led by the old loop, or a machine without Node that gets no clear line.
- C4: can fail, and its numbers can now be reached: with the old marker changed, all 257 records are read, and none of those pull requests is of the severity `low`, where the gate would not look at the record (counted: 55 medium, 99 high, 103 critical).
- C5: can fail: a fault that is not caught any more, fewer than 35 tried, or numbers that are not lower.
- 07.1 C1: can fail: a run that looked at nothing is red. It names the two jobs that exist now.
- 07.1 C2: can fail: today's code gives 151 in place of 600. It holds for the lock on the branch of a run, the only one that both languages use before 07.7.
- 07.1 C3: can fail: cases without Node and with an old one.
- 07.1 C4: can fail: `wave fix` fails today, and the case counts seven steps.
- 07.1 C5: can fail: fewer than 35 faults, or zero. Who has the time to run it is the first finding.
- 07.2 C1: can fail: a toy plugin of each form, and the dry-run before and after.
- 07.2 C2: can fail: the red case names the whole update going back.
- 07.2 C3: can fail: the lines that change are named, and the four old project files must give no new line.
- 07.2 C4: can fail: five versions, and a plugin that does not answer.
- 07.2 C5: can fail: a size, and one sentence that says the opposite.
- 07.3 C1: can fail: on the real GitHub, run by the lead. With `--restart` one agent that chose by itself fails it. That half waits for the owner's step.
- 07.3 C2: can fail: counted against a run that was not cut.
- 07.3 C3: can fail: a rule number without a case is red. Rules 14, 18 and 26 are no longer in it, each with its reason.
- 07.3 C4: can fail: four commands of today read a run of the new loop, the cost only for a part of a phase.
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
- 07.7 C1: can fail: a command without a case, on both sides through `APEX_IMPL`, which comes in 07.6.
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
- The start of 07.1: Apex's default branch is the one on GitHub (`37f874bf`), and its checks are green, so the base needs no run on the owner's PC. No pull request is open there. Each file that a task changes exists or is made by a task, and no two tasks of one wave write the same file. No step of the owner comes before or inside the part.
- The limits: 63% of the week and 20% of the 5 hours are used now. With the estimate for 07.1 (3 to 8%) it stays under the stop of 85%. The sums of the table of the cost are right.
- The lock (07.1 T3), tried in a temporary folder with Python and Node: while one holds it the other hears "busy", after the close it is free, and a broken file gives another error than "busy". The error of SQLite is no `OSError`, as the plan says, so `hold` has to turn it into one.
- The three places that take the lock on a branch are `do_run`, `wave remove` and the close. The close gives it back by name already, and the other two are in the task. The tests that open the lock's file by its name are in the task's files.
- The private file on Windows (07.1 T2), tried: a file made with the mode 0600 alone has 3 entries, and one made in a private folder, cut loose and renamed has 1.
- The door (07.1 T4): a test does read the last item of a row, so a set of its own is right. It no longer waits for T5 and T6 in its list, but both are in the wave before, so the new options are there for the guide.
- What moved out of 07.1 has its new place: the two other locks, the ending of a program and Git's bash in 07.7 T1, `gitleaks` in 07.3 T6, `APEX_IMPL` in 07.6 T3. Nothing before those places needs them, because Python runs the checks until 07.7.
- The table of the source check: programs are started through `src/system/`, so `src/faults/run.ts` and the live scripts need no row of their own. The tasks that bring a new place have the file in their list (07.1 T2, 07.3 T2, 07.7 T4 and T5).
- The exit code of a wrong catalogue: the other verbs of `apex tags` end with 1, as 07.1 T5 says.
- `orca orchestration inbox` has `--run` and `--full`, and danitrrga/apex issue 139 is open and is about the agent that is told to decide alone.
- The last round: the sentence is looked for only at an agent that asked through Orca, the last line has one form, and the owner answers or drops a waiting thread before the update after 07.5.
- unproven: how long the whole run of the faults takes. Got as far as measuring three of the files it needs.

## Needs from the owner before executing
None.

## Not found wrong
- The part is smaller and still gives what 07.2 and 07.3 need from it: the folder with its checks, the lock on a branch, the door, the question about tags, and the steps on a temporary folder.
- The proof on three systems stands at the end of the part, where the checks can give it. Each task can be shown done on one machine with Windows.
- The new first rule for every task fits the loop of today: a report with a question stops the run for the owner, and nothing is guessed.
- The text on the GitHub login says what it is and what it is not: a guard against accidents, no wall. The choice about Gemini is with the owner, at the right time.
- The estimate of the cost says how unsure it is and what it leaves out, and it is replaced by real numbers after 07.1.
- The owner's steps, the order of the parts and the size are as in the last rounds, where they were found right.
- Security: the review stays true. 07.1 changes the checks and the tags, so its pull request is critical and the owner merges it, together with 07.3 and 07.4.
