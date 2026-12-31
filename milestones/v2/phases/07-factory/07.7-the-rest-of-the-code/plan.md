---
{
  "size": {"tag": "big", "parts": 1, "agents": 2},
  "criteria": [
    {"id": "C1", "text": "Every command but those of the tags and the gate runs in TypeScript, with the words, output, exit codes and files it had.", "measure": "`node src/test/run.ts both-sides` exits 0. It runs each row of the command table on the same toy project in both languages and compares output, exit code and files. It counts the rows, and a command without a case fails it."},
    {"id": "C2", "text": "The programs that read Apex notice nothing: Plasma's doctor and update, the sidebar, the skills.", "measure": "The error texts that `plasma/plugins.py` looks for are rows of the same test. `plasma doctor` and `plasma update` pass with this version on the owner's PC, and `plasma update` still stops when a run is open."},
    {"id": "C3", "text": "The everyday commands work with the daemon off, and none is slower than before.", "measure": "`node src/live/times.ts` measures `model`, `path`, `session --json`, `audit` and `plan lint` three times each before and after, from Git Bash and through `apex.cmd`. One that is more than 20% slower at the door fails it, and stays on Python until 07.9."},
    {"id": "C4", "text": "No test went without a named successor.", "measure": "Each pull request has the list: this case is now that test, or it is dropped because of this. `node src/faults/run.ts --side ts` catches every fault of the groups `lost work` and `damage` that Python caught."}
  ],
  "tasks": [
    {
      "id": "T1", "part": 7, "type": "refactor", "wave": 1,
      "files": ["src/core/settings.ts", "src/core/state.ts", "src/core/audit.ts", "src/test/tables/", "src/test/core.test.ts", "src/system/processes.ts", "src/test/system/", "lib/apex/state.py", "lib/apex/core/verify.py", "tests/test_state.py", "tests/test_wave_prepare.py", "tests/test_lock_both.py"],
      "depends_on": [],
      "tests": [{"run": "node src/test/run.ts core", "measures": "settings, folders, their numbers and the rows of the audit, as tables that Python passed first", "red": "with a wrong type let through: `rounds = \"3\" is accepted, want an error that names rounds`; with two writers at once and no whole write: `rows = 199, want 200`"}, {"run": "node src/test/run.ts system", "measures": "that a check is ended with all it started, and runs in Git's bash on Windows", "red": "with `taskkill /T` on Windows: `the program whose parent had ended = alive, want ended`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T2", "part": 7, "type": "refactor", "wave": 1,
      "files": ["src/core/plan.ts", "src/core/plan-form.ts", "src/core/plan-steps.ts", "src/test/plan.test.ts"],
      "depends_on": [],
      "tests": [{"run": "node src/test/run.ts plan", "measures": "which plans are refused and with which words, on every plan file of the public documents and on broken ones", "red": "with an unknown field passed over: `a plan with the field taks = valid, want refused`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T3", "part": 7, "type": "refactor", "wave": 2,
      "files": ["src/commands/state.ts", "src/commands/plan.ts", "src/commands/discuss.ts", "src/commands/model.ts", "src/main.ts", "lib/apex/routes.py", "src/test/both-sides.test.ts"],
      "depends_on": ["T1", "T2"],
      "tests": [{"run": "node src/test/run.ts both-sides", "measures": "the commands of phases, heals, stages, sessions, plans and the discuss on both sides", "red": "with an error's exit code changed: `apex stage on a wrong move: exit 1, want 2`"}],
      "size": "normal", "ui": false
    },
    {
      "id": "T4", "part": 7, "type": "refactor", "wave": 2,
      "files": ["src/core/docs.ts", "src/commands/docs.ts", "src/test/docs.test.ts", "src/test/source.test.ts"],
      "depends_on": ["T1"],
      "tests": [{"run": "node src/test/run.ts docs", "measures": "saving documents with two people at once, in real repositories", "red": "with the lease left out of the push: `the other person's commit = gone, want kept`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T5", "part": 7, "type": "refactor", "wave": 3,
      "files": ["src/build/prepare.ts", "src/build/briefs.ts", "src/build/merge.ts", "src/build/setup.ts", "src/build/verify.ts", "src/build/ci-gate.ts", "src/main.ts", "lib/apex/routes.py", "src/test/merge.test.ts", "src/test/verify.test.ts", "src/test/source.test.ts"],
      "depends_on": ["T3"],
      "tests": [{"run": "node src/test/run.ts merge verify", "measures": "what `wave new`, `wave merge` and `verify` decide: a base that is red, a conflict, a red check, a project without checks, a push that was refused", "red": "with no checks taken as green: `verify without checks = exit 0, want 2`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T6", "part": 7, "type": "refactor", "wave": 4,
      "files": ["src/build/report.ts", "src/build/review.ts", "src/build/rounds.ts", "src/build/cleanup.ts", "src/main.ts", "lib/apex/routes.py", "src/test/review.test.ts", "src/test/report.test.ts"],
      "depends_on": ["T5"],
      "tests": [{"run": "node src/test/run.ts review report", "measures": "how a report and a review are judged, and which worktrees may go", "red": "with a report that names another worker's branch let through: `next = merge, want relaunch`; with a worktree that has unmerged work: `removed, want kept`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T7", "part": 7, "type": "refactor", "wave": 5,
      "files": ["src/github/pr.ts", "src/github/arm.ts", "src/commands/pr.ts", "src/panel/shape.ts", "src/panel/read.ts", "src/commands/panel.ts", "orca/src/model.ts", "src/main.ts", "lib/apex/routes.py", "src/test/pr.test.ts", "src/test/panel.test.ts"],
      "depends_on": ["T6"],
      "tests": [{"run": "node src/test/run.ts pr", "measures": "the state of a pull request, waiting for it, and when the merge is armed", "red": "with a check that has not reported counted as passed: `pr status = green, want pending`"}, {"run": "node src/test/run.ts panel", "measures": "what the sidebar gets for a phase, a part, a worker's workspace and none of them, on both sides", "red": "it is green on Python first. With the parts left out of the new one: `roadmap[0].parts = [], want 2 rows`"}],
      "size": "normal", "ui": false
    },
    {
      "id": "T8", "part": 7, "type": "refactor", "wave": 6,
      "files": ["src/walk/", "src/commands/walk.ts", "src/commands/agent.ts", "src/main.ts", "lib/apex/routes.py", "docs/agent-guide.md", "src/test/walk.test.ts"],
      "depends_on": ["T7"],
      "tests": [{"run": "node src/test/run.ts walk", "measures": "the app that a walk starts and ends, the login it removes, and a browser verb that is not allowed", "red": "with the app's children left: `processes after stop = 1, want 0`"}],
      "size": "big", "ui": false, "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "Deleting a Python module that the Python loop still imports", "why": "The loop goes at the start of 07.8. Until then those modules stay as they are, and nobody changes them."},
    {"what": "A shared framework for reading arguments", "why": "One small function reads them for all commands. A command that needs more would bring it."}
  ],
  "later": [
    {"what": "The commands `tags` and the rules under them", "why": "They decide a merge and move with the gate in 07.8. Until then TypeScript asks `apex tags judge` and `apex tags check`."}
  ]
}
---

## Goal
**This is an outline. Its tasks are written in detail at the stop after 07.5, and nothing is started from it before.**

State, settings, plans, documents, the judging steps, pull requests and the walk become TypeScript, one piece after another behind the same words. It is built with the new loop, as its first real proof on a phase.

## Approach
The import graph gives the order, not the list of commands: settings, state and plans first, because nearly everything reads them (map `ts-3`). Then the commands on top of them and the documents. Then the judging steps, which become functions that the driver calls without starting a program. Then pull requests with the reader of the sidebar's data, and last the walk.

**The sidebar's data.** `apex panel` gets one written shape with a version, worked out with the sidebar's own phase (danitrrga/apex, v1/02). That phase writes the reader now, and this part only moves its file (the owner's choice of 2026-12-31). The task here stays as written until the plan of that phase is final, and is cut at the stop after 07.5. It is asked every 5 seconds, so its time is measured before and after (about 300 ms today).

This is the largest part, about 9,000 lines of Python. At the stop it is measured again, and if the pieces do not fit in one plan it gets a second one. The owner's table of commands comes first: what is dropped or joined there is not moved.

**What comes here from 07.1,** in T1, because nothing in TypeScript needs it before:
- The two locks that Python still holds in the old way: the numbers of folders (`state.py`) and the checks of a project (`verify.py`). Both change to `hold`, with the new names `number.db` and `gate.db`, before TypeScript takes them.
- Ending a program with all it started (rule 42 of map `ts-1`), on Windows with a job made by a few lines of PowerShell. It costs about 0.8 s for each start, so only checks and setups use it. Trial 3 of `research/trials.md` is repeated on Linux and macOS.
- Running a project's commands in Git's bash on Windows (rule 41).

T4 and T5 bring the first places that push, merge or rebase, so each adds its row to the table of `source.test.ts`.

**For each piece, in one change:** the cases as tables, seen green on Python; the new code; the old command tests run against it (`APEX_IMPL=ts`); the route switched; and the Python deleted with only those tests that have a successor. A Python file that the Python loop still imports stays until 07.8, and the change says so.

**What proves it.** The comparison of both sides, the planted faults, and every day of use while the rest is built.

**What can go wrong**
- *A wrong input that JavaScript lets through.* Python stops at a wrong type, JavaScript often goes on. Every reader of a file checks its form first and names the field. The table in map `ts-2` has the known differences.
- *Two writers of one file.* The rows of the audit and the numbers of folders are written by both languages for a while. The lock and the whole write of 07.1 hold them apart. A piece that writes moves whole, never half.
- *Lost documents.* `docs commit` rebases and pushes. It is moved alone, with real repositories and two people in its tests.
- *Texts that a program reads.* Plasma looks for some error texts word for word (map `ts-3`, section 3). They are rows of the test. Once `wave list` (07.6) or `tags list` (07.8) runs in TypeScript, the line that `bin/apex` prints without Node (`in_node`) starts with `NOT RUN`: Plasma's doctor reads that word as "could not be asked", and a message without it as a fault of the project's catalogue.
- *Seven test files* call the commands inside their own process and would not see the new side. They are changed to a real start first.
- *Slower commands.* Behind the Python door a command takes longer. One that agents call all the time stays there until 07.9.

**The way back.** Each piece is a merge of its own on the branch, and can be taken out alone before the pull request is merged. After that the older version is put back with `plasma plugin add danitrrga/apex@<commit before>`. `APEX_IMPL=py` helps only for a command whose Python is still there. The files on disk keep their form, so the older version reads them.

T8 is blocking, because the owner's step follows: merge and update. The lead then looks at how the new loop did in this part, and only with a good end does 07.8 delete the old one.

## Size
Big, eight pieces, the whole band. A second plan is likely, and is decided at the stop.
