---
{"verdict": "objections", "security_review": true, "round": 7}
---
## Verdict
objections: **07.2 can start as soon as the first finding is written into its plan.** There is no blocker, nothing waits for the owner, and no new council is needed. Finding 1 belongs to T1, the first wave. Findings 2 and 3 belong to T2 (wave 2) and finding 4 to T5 (wave 3), so they can be written while T1 is built. The new shape of the part (one key for Node, no removing of versions, a plugin that stays without sending the update back) fits the code of Plasma.

## Findings
- warning 1. a plugin that waits for its Node stops every later update of the tools on that machine / evidence: 07.2 T1 leaves the new pin written and the link on the older version when the pin came with the stack. `toolchain.check` then gives "FAIL missing, pinned ..." for it, and `plasma toolchain --fix` ends with 1. Tried in a toy home with `ensure` answering that Node is missing: `step_toolchain -> 1`. That is the first step of `toolchain_part` in `plasma/update.py`, which stops at the first step that fails. So when a tool has a new version, the new pins are written, and the libraries, the online skills and the lock are not done. C2 says "the rest of the update goes on". The test would not show it, because the program in `tests/test_update_move.py` is a stand-in whose `toolchain --fix` always works / owner: planner / hint: in `plasma/toolchain.py` a pinned plugin that is unpacked and only waits for its Node is a WARN that says so. The FAIL is the row `plugin node`. Add `plasma/toolchain.py` and `tests/test_toolchain.py` to T1, with that case
- warning 2. nothing in 07.2 asks Apex's real `apex tags judge`, so C1 can be green while the guard cannot work with it / evidence: T2 tests with a toy command that its own builder writes. The comparison on a real repository uses the installed Apex, whose manifest has no `judge`, so both runs take the old import. The first real question would come when Apex's manifest gets the key, after this critical pull request is merged and on every machine / owner: planner / hint: the command is built (branch `apex/v2-07-factory` of Apex). In T2, run the dry-run of one real repository a third time, in a toy home with a copy of that branch whose manifest has `judge`, and compare the catalogue with the one of the import. The lead can do it before the pull request
- warning 3. sending all tracked files to the command is slow, and a large repository would never get an answer / evidence: `_ask` stops after 30 seconds. Measured on the owner's PC with the built command, about 10 ms for each file: Plasma 886 files 9 s, 1,735 files 16 s (17 s with three others beside it, as the doctor does), 2,403 files 22.6 s. So at about 3,000 files the guard refuses always. The row `pr guard` asks this for each guarded repository, and an update runs the doctor twice. Today the guard judges only the files that a protected path matches. The time goes into building the same pattern again for each file (`glob_to_regex` in Apex's `lib/apex/core/globs.py`). With each pattern built once, the 1,735 files took 1.3 s / owner: planner / hint: one small correction in Apex, on the phase branch that is still open: keep the built patterns (`functools.lru_cache`). And in T2 give this question a longer limit than the 30 seconds of `busy`
- warning 4. the way back that T5 writes for the owner does not work / evidence: it says `plasma plugin add <owner>/apex@<commit before the keys>`, then the revert. A pin that `plugin add` writes follows the newest version. Tried in a toy home: after adding commit `ccc`, the next update would go to `ddd`. `plasma update` moves the plugins before the engine. So it brings Apex with the new keys back, then the reverted Plasma refuses it ("unknown manifest key node", tried), the row `plugins` fails, and the whole update goes back. The revert never reaches a machine / owner: planner / hint: first a pull request in Apex that takes the new keys out of its manifest (they are optional, and until 07.8 the Python is still there), then the revert in Plasma. Both arrive by a normal `plasma update`. The same sentence is in `plan.md`, "After 07.2"
- info `AGENTS.md` would name labels that do not exist yet / evidence: Plasma's repository has `decision` and none of `factory`, `needs-choice`, `needs-steering`. `apex factory labels` makes them in 07.4 / owner: planner / hint: T5 says that the rule holds once the factory is installed, or the lead makes the labels at the merge of 07.2
- info the reason in 07.6, "Without Node", is not right / evidence: it says that Plasma reads the word `NOT RUN` in the answer about open runs. `busy` in `plasma/plugins.py` takes any exit other than 0 as no answer and stops the update, whatever the words are. Only the row `framework tags` reads that word, as 07.7 says / owner: planner / hint: leave the rule and correct the reason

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
- 07.2 C1: can fail: a toy plugin of each form, and the whole update twice in a row. It does not ask Apex's real command, so it can pass while the guard cannot use it (second finding).
- 07.2 C2: can fail: the pin, the link, the rest of the update and the exit code each have a wanted value. The stand-in program of that test hides one stop (first finding).
- 07.2 C3: can fail: the lines that change are named, and the four old project files must give no new line.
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
- 07.5 C4: can fail: one line with a step running, none between two steps. The removing of old versions in Plasma has its own two red cases below T8.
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
- Only what changed since the last round was looked at. No test suite was run. The three points of the last round are repaired in the plan of 07.1 and in `plan.md`.
- 07.2 T1 against `plasma/plugins.py` and `plasma/update.py`: `_ask` has two callers, and `move_pin` has the two that the plan names. `_load`, `_script_error` and `_permission_rules` look in the linked folder, as the plan says. A new version is unpacked before the pin and the link move, so there is a place to ask about Node. A row in `APART` never sends the update back, and a row the old doctor did not have does not either.
- 07.2 T2 against `plasma/guard.py` and the built `apex tags judge`: its answer has all that the guard needs (the checked catalogue, the severity of each path, the paths of each pattern without regard to case, from when the owner merges, the order). With a catalogue in the question it works outside a repository (tried in a temporary folder). `gate_files` is used only for the number in the text of the pull request.
- 07.2 T3: nothing in the installed Apex reads `factory_branch` or `ui_bugs`. Four project files hold `factory: "off"`, as the plan says, and none holds the other field. The machine's own table for Apex has no `factory`, so the dry-run changes as C3 says.
- 07.2 T5: `AGENTS.md` has 18,996 bytes and LF, and 23,928 with the local file. The skill `factory-issue` is gone from Apex, and the README still lists it.
- Files and waves of 07.2: every file exists, and T2 and T3, which run side by side, share none. The owner's step comes after the last task, which is blocking.
- The lines that follow from it: the key is `node` in 07.3 too, `in_use` has one form in 07.2 and 07.5, no line points to the old task 4 of 07.2, the sums of the cost are right, and the reader of the sidebar's data says the same in `context.md`, 07.3 and 07.7. The pull request that removes old versions is high and not critical by Plasma's own tags.
- unproven: how long `tests/test_update_move.py` takes on the owner's PC with the two new cases. Got as far as an older plan that wants it within about 90 seconds on Windows, which is more than the 30 seconds of the rules for the owner's PC. The checks on GitHub run it on Windows and Linux.

## Needs from the owner before executing
None.

## Not found wrong
- One key for Node in place of a table of programs: no name of a program comes out of a manifest.
- The removing of old versions in a pull request of its own: the critical one gets smaller, and nothing is lost before 07.5.
- The update run twice in a row in the toy machine: it closes a gap that the update itself has.
- The old fields in the projects' files are passed over and not refused, also in a file that a team shares.
- The order "Plasma first, then the plugin" is the one of ADR 0030.
- The website's page with the doctor's checks is made from texts outside this repository, so the new row shows there only when that page is made again. It is no fault of this part.
- Security: the review stays true. 07.2 changes `plasma/lib.py` and `plasma/guard.py`, so its pull request is critical and the owner merges it.
