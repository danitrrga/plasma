---
{
  "size": {"tag": "big", "parts": 1, "agents": 2},
  "criteria": [
    {"id": "C1", "text": "No Python is left in Apex, and it starts faster than before.", "measure": "`git ls-files '*.py'` prints nothing, and `git grep -il python -- bin src .github orca plasma-plugin.json` names no file that starts it. `apex model planner small` from Git Bash takes less than the 266 to 298 ms of today, three times in a row."},
    {"id": "C2", "text": "Everybody who starts Apex still can: a person in each shell, agents, Plasma, the sidebar, the tests.", "measure": "`node src/test/run.ts entry` exits 0 on Windows, Linux and macOS in a job without Python, with a case for each of the five callers. On the owner's PC `plasma doctor`, `plasma update` and the sidebar work with it."},
    {"id": "C3", "text": "A machine without Node, or with a Plasma from before 07.2, is told what to do and loses nothing.", "measure": "A job without Node: `apex` says in one line which Node it needs and ends with 127. `plasma update` there keeps the older version. With an old Plasma the update of Apex stops before anything moves."},
    {"id": "C4", "text": "The repositories that use the gate are on the new one, one after the other.", "measure": "For each guarded repository its first pull request after the new pin has a status from the new gate. The report lists them with the pin."}
  ],
  "tasks": [
    {
      "id": "T1", "part": 9, "type": "refactor", "wave": 1,
      "files": [".github/workflows/review-gate.yml", "plasma-plugin.json", "src/test/workflows.test.ts"],
      "depends_on": [],
      "tests": [{"run": "node src/test/run.ts workflows", "measures": "that the called workflow starts the new gate and fetches the folders it needs, and the other rules for the workflows", "red": "with the folder left out of the fetch: `sparse checkout holds gate lib data, want src data`"}],
      "size": "normal", "ui": false, "review": "blocking"
    },
    {
      "id": "T2", "part": 9, "type": "refactor", "wave": 2,
      "files": ["src/test/commands/state/", "src/test/commands/docs/", "src/test/commands/plan/"],
      "depends_on": ["T1"],
      "tests": [{"run": "node src/faults/run.ts --side ts --group damage", "measures": "that the translated tests of state, documents and plans catch what the Python ones caught", "red": "with the case of two writers left out: `damage-4 was caught, is not caught now`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T3", "part": 9, "type": "refactor", "wave": 2,
      "files": ["src/test/commands/wave/", "src/test/commands/worktree/", "src/test/commands/pr/"],
      "depends_on": ["T1"],
      "tests": [{"run": "node src/faults/run.ts --side ts --group lost-work", "measures": "that the translated tests of runs, worktrees and pull requests catch what the Python ones caught", "red": "with the case of the cut run left out: `lost-work-3 was caught, is not caught now`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T4", "part": 9, "type": "refactor", "wave": 3,
      "files": ["bin/apex", "bin/apex.cmd", "src/door.mjs", "src/main.ts", "plasma-plugin.json", "orca/src/run.ts", "orca/src/worker.ts", "agents/", "src/test/entry.test.ts"],
      "depends_on": ["T2", "T3"],
      "tests": [{"run": "node src/test/run.ts entry", "measures": "that each caller of `apex` starts it with no Python on the machine, arguments with quotes and spaces included", "red": "with the sidebar still looking for Python: `apex from the sidebar = no Python 3, want its JSON`"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T5", "part": 9, "type": "refactor", "wave": 4,
      "files": ["lib/", "gate/", "tests/", ".github/workflows/checks.yml", ".github/tags.json", "README.md", "AGENTS.md", "docs/agent-guide.md", "apps/webpage/src/content/docs/apex/install.md"],
      "depends_on": ["T4"],
      "tests": [{"run": "node src/test/run.ts source", "measures": "that no Python file is left and nothing names one", "red": "with one file left: `lib/apex/util.py: a Python file, want none`"}],
      "size": "normal", "ui": false, "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "Keeping the Python command tests as a second judge", "why": "The owner decided that no Python is left (\"2a.\")."},
    {"what": "One program file for each system", "why": "It is 100 to 160 MB, unsigned, and needs a build. Machines that cannot have Node would bring it."}
  ],
  "later": [
    {"what": "The part of Plasma that imports an older provider's Python", "why": "Nobody needs it after this. It goes with Plasma's own move."}
  ]
}
---

## Goal
**This is an outline. Its tasks are written in detail at the stop after 07.5, and nothing is started from it before.**

The door, the tests that start Apex as a command, and the last checks become TypeScript, and Python goes. After it a machine needs Node for Apex. Python stays only where Plasma needs it.

## Approach
Three steps, each a pull request that the owner merges before the next begins. At the stop each step gets a plan of its own.

| Step | Pieces | What it changes | The way back |
|---|---|---|---|
| 1. The callers of the gate | T1 | the workflow's other line runs Node. A repository gets it only when its pin moves | move the pin of that repository back to the commit before. In Apex, put the line back |
| 2. The entry | T2, T3, T4 | `apex` starts with Node everywhere. All Python files are still there | `plasma plugin add danitrrga/apex@<commit before>`, which asks no plugin first |
| 3. The Python goes | T5 | only files that nothing starts | the same, or take the pull request back |

Between the second and the third step the owner uses the new entry for some days, on each machine. The third begins at their word.

- **The callers of the gate.** The workflow's other line changes to Node (T1). After the merge the lead moves the pin of one repository with `plasma guard NAME --apply`, watches real pull requests, then the next. Old pins keep running the old gate from the history.
- **The tests.** 19 files with about 9,400 lines start Apex as a program and have judged both languages until now. Only what is worth keeping is translated: a case that a planted fault, a contract or a real failure asks for. Each file gets the list "now that test" or "dropped because".
- **The entry.** `bin/apex` becomes a few lines of `sh` that start Node, and `bin/apex.cmd` the same. The manifest names `src/main.ts` for `busy`, `catalogue`, `judge` and `in_use`, which Plasma starts with Node since 07.2, and `src` as the folder of the gate's rules.

**What proves it.** A job on each system with no Python, a job with no Node, the planted faults, and some days of use on the owner's machines before anything is deleted.

**What can go wrong**
- *An old Plasma somewhere.* With an entry that Python cannot start, its update refuses to move anything, itself included. So the lead asks each machine for its version of Plasma before the merge. The way out is `plasma plugin add <owner>/apex@<older commit>`, which asks nothing first.
- *The sidebar is empty until Orca reads its plugin again.* The owner loads that plugin in Orca by hand. So the lead tells the owner to reload it after step 2, and looks at it with them.
- *Node is not on the PATH* of a timer, a service or an app that was started from the desktop. The entry looks at the usual places and says where it looked.
- *Quotes and special letters on Windows.* The cases of trial 5 in `research/trials.md` are run against the new `apex.cmd`.
- *A test that nobody translated.* The faults are run before and after, and the counts are in the report.

T1, T4 and T5 are blocking, because each ends a step: the owner merges, runs `plasma update` on each machine, and after the first step merges each new pin of the gate.

## Size
Big, five pieces in three steps. The detailed plan may cut the tests into more.
