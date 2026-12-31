---
{
  "size": {"tag": "big", "parts": 1, "agents": 3},
  "criteria": [
    {"id": "C1", "text": "TypeScript in Apex is checked from its first line, on Windows and Linux: its types, its rules and its tests. A run that looked at nothing is red.", "measure": "In the checks the job `TypeScript` is green on Ubuntu and Windows, and the job `portable` on macOS. Each prints how many TypeScript tests ran. `python3 tests/test_ts.py` exits 0, and its cases with an empty folder and with a file that holds no test are red."},
    {"id": "C2", "text": "A Python program and a Node program never hold the same lock at once, and a lock is free as soon as its holder dies, on Windows, Linux and macOS.", "measure": "`python3 tests/test_lock_both.py` exits 0 in the checks on the three systems: 600 additions by two programs of each language give 600, and a killed holder leaves the lock free."},
    {"id": "C3", "text": "A command reaches the language that has it, and a machine without Node loses nothing it has today.", "measure": "`python3 tests/test_door.py` exits 0. Arguments, standard input and exit codes pass unchanged. Without Node, or with one that is too old, a moved command says in one line which Node it needs, and `apex model planner small` works as before."},
    {"id": "C4", "text": "The judging steps work on a plan in a temporary folder, fixes included, and another program can lead them.", "measure": "`python3 tests/test_wave_outside.py` exits 0: each of `new`, `report`, `merge`, `review`, `findings`, `fix` and `close` ran once on a folder outside every repository. The case counts seven."},
    {"id": "C5", "text": "What the tests catch today is written down by somebody who writes none of the code.", "measure": "`node src/faults/run.ts --side python` tries at least 35 faults and prints for each which test caught it. `src/faults/baseline.json` holds that list with the lines of the tests and the minutes of the checks. Zero faults tried is exit 1."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "feature",
      "wave": 1,
      "files": ["src/package.json", "src/package-lock.json", "src/tsconfig.json", "src/test/run.ts", "src/test/source.test.ts", "tests/test_ts.py", ".github/workflows/checks.yml", ".github/tags.json", ".gitignore", "AGENTS.md"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_ts.py", "measures": "that Apex's own checks start the TypeScript tests, count them, and are red for an empty folder and for a file without a test", "red": "with `node --test` called without the count: `an empty folder = exit 0, want 1`"},
        {"run": "node src/test/run.ts source", "measures": "the rules that are read from the source: who may start programs, merge, push or reset, which imports are allowed, and that no force is ever used", "red": "with a planted `git push --force` in src/build/x.ts and the rule switched off: `found nothing, want src/build/x.ts:1`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T2",
      "part": 1,
      "type": "feature",
      "wave": 2,
      "files": ["src/system/programs.ts", "src/system/processes.ts", "src/system/locks.ts", "src/system/files.ts", "src/test/system/programs.test.ts", "src/test/system/processes.test.ts", "src/test/system/locks.test.ts", "src/test/system/files.test.ts", "src/test/source.test.ts"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "node src/test/run.ts system", "measures": "that a program in the working folder is never started, that a lock goes with its holder, that a file is whole after a write that was cut, and that a private file can be read by its user alone", "red": "with the file written in place: `file after a cut write: Unexpected end of JSON input`; with Node's mode 0600 alone on Windows: `entries of the private file = 3, want 1`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T3",
      "part": 1,
      "type": "refactor",
      "wave": 3,
      "files": ["lib/apex/sysutil.py", "lib/apex/execute/run.py", "lib/apex/execute/cleanup.py", "lib/apex/commands/wave.py", "tests/test_lock_both.py", "tests/test_sysutil.py", "tests/test_wave_liveness.py", "tests/test_wave_run_resume.py", ".github/workflows/checks.yml"],
      "depends_on": ["T2"],
      "tests": [
        {"run": "python3 tests/test_lock_both.py", "measures": "one lock held by Python and Node programs in turn, and what each sees when the holder is killed", "red": "on today's code: `the number after 600 additions = 151, want 600`"},
        {"run": "python3 tests/test_wave_liveness.py", "measures": "that a run counts as alive only with a live process and a held lock, as before", "red": "with every lock file counted as held: `a run whose process is dead = alive, want dead`; with an unreadable lock counted as free: `a run whose lock cannot be read = dead, want alive`. It is green on today's code first"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T4",
      "part": 1,
      "type": "feature",
      "wave": 2,
      "files": ["bin/apex", "lib/apex/routes.py", "src/door.mjs", "src/main.ts", "tests/test_door.py", "tests/test_entry.py", "docs/agent-guide.md", ".github/workflows/checks.yml"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "python3 tests/test_door.py", "measures": "that arguments, standard input, output and exit codes pass from Python to Node unchanged, and what a person reads without a Node that is new enough", "red": "with the version not asked: `Node 20: a SyntaxError, want one line that names Node 24.12`; with the arguments joined to one text: `an empty argument = lost, want kept`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T5",
      "part": 1,
      "type": "feature",
      "wave": 1,
      "files": ["lib/apex/commands/tags.py", "lib/apex/routes.py", "docs/agent-guide.md", "tests/test_tags_judge.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_tags_judge.py", "measures": "that `apex tags judge` gives each path the answer of the gate's own code, checks a catalogue, and says which paths a pattern covers", "red": "with only the project's own catalogue read: `tests/fixtures/toy-gate/.github/workflows/review-gate.yml: no area:gate, want area:gate`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T6",
      "part": 1,
      "type": "bug",
      "wave": 1,
      "files": ["lib/apex/core/rounds.py", "lib/apex/commands/rounds.py", "lib/apex/execute/prepare.py", "lib/apex/execute/close.py", "lib/apex/commands/wave.py", "tests/test_wave_outside.py", "tests/test_close_record.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_wave_outside.py", "measures": "each judging step and `apex rounds --reset` once, on a plan in a folder that is in no repository", "red": "on today's code: `wave fix: NoRepository: not in a git repository`"},
        {"run": "python3 tests/test_close_record.py", "measures": "that a close told only to reuse a finished review starts no agent, and that it arms no merge when told so", "red": "on today's code: `apex wave close --reuse: usage error`; with the option read and not used: `workers started = 1, want 0`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T7",
      "part": 1,
      "type": "feature",
      "wave": 4,
      "files": ["src/faults/faults.json", "src/faults/plants-python.json", "src/faults/baseline.json", "src/faults/run.ts", "src/test/faults.test.ts"],
      "depends_on": ["T3", "T4", "T6"],
      "tests": [
        {"run": "node src/test/run.ts faults", "measures": "the runner itself, on a toy project: a fault that is caught, one that is not, and one whose place in the code is gone", "red": "with a plant that no longer fits passed over: `fault with no place in the code = passed, want an error`"}
      ],
      "size": "normal",
      "ui": false
    }
  ],
  "not_built": [
    {"what": "Moving a first command, such as `apex path`, to TypeScript now", "why": "Behind the Python door it would take 167 ms in place of 39, and skills call it all the time. The first command that uses the door is new (07.3)."},
    {"what": "A lock helper in C or a package for it", "why": "SQLite is built into both languages and was tried."},
    {"what": "A pinned Node that Apex brings along", "why": "It would add a download to an install that has none. The message says which version is needed."}
  ],
  "later": [
    {"what": "The check of a private file's rights on Windows, `is_private`", "why": "Only tests use it. 07.7 decides with the rest of the system layer."}
  ]
}
---

## Goal
From here on TypeScript and Python live side by side in Apex without hurting each other, and every new line is checked. Nothing the owner uses changes yet.

## Approach
Read `## Rules for every task` in the phase's `plan.md` first.

First three pieces that do not know each other: the folder with its checks, the question about tags, and the judging steps on a temporary folder. Then what touches the system, and the door. Then Python takes the new lock for the branch of a run. Last, one agent that wrote none of this lists the faults.

**The folder.** `src/` holds all TypeScript: `main.ts` (the entry), `commands/`, `system/`, `orca/`, `github/`, `build/`, `daemon/`, `panel/`, `core/`, `factory/` (the factory, in a folder of its own), `test/`, `faults/` and `live/`. Its `package.json` is inside it, not at the root, or Claude Code would install packages in its own copy of the plugin.

Two shapes for the lock: every piece that locks moves to one language first, or both languages change to one kind of lock. The second. It lets each command move when it is ready, and a run of the new loop is seen as alive by the Python commands from its first day. Only the lock on the branch of a run is needed by both languages before 07.7, so only that one changes here.

**What shows a task done.** Each "Done when" is what one machine with Windows can show. That it holds on the three systems, and the results of trials 2 and 4 of `research/trials.md` on Linux and macOS, are shown at the end of the part by the checks of the pull request. Reading them is the lead's work.

### T1: the folder and its checks
- `package.json` has the kind `module`, no dependencies, `typescript` and `@types/node` for development only, and Node 24.12 or newer. `tsconfig.json` checks strictly, with only types that can be stripped.
- `src/test/run.ts [name...]` starts the tests whose file or folder has that name, or all of them, and counts. Node itself counts an empty folder and a file without a test as passed (map `ts-4`, its probes), so this program is the only way the tests are started.
- `src/test/source.test.ts` reads the source, as `tests/test_single_writer.py` and `tests/test_apex_dir.py` do for Python. It says how many files it read. Zero is red. Its table of who may do what holds only places that exist. T1 has one row: `src/test/run.ts` starts programs. A row whose place is gone, or no longer does it, is red. The task that makes a new place adds its row and has this file in its list. The rule for Apex's folder in `.git` (`--git-common-dir`) becomes such a row in 07.3. Without a row nobody starts a program, merges, pushes, rebases or resets. The part about git does not read `test/`, `faults/` and `live/`, which work in repositories of their own. No force is allowed anywhere.
- `checks.yml`: a job `TypeScript` on Ubuntu and Windows that installs, checks the types and runs all tests. The jobs `tests` and `portable` get Node 24 too (`actions/setup-node`, before the step that runs the test files), or the tests of the lock and the door would be passed over there. Actions stay pinned by commit.
- `tests/test_ts.py` starts the same from Apex's own list of tests, so that a local check covers it. Without a Node that is new enough it prints `NOT RUN, NOT ARMED` and exits 77. A test that needs a program which is not installed, such as `typescript` for the types, is named there as `NOT RUN, NOT ARMED`, and the rest counts. In the job `TypeScript` the same gap is a failure, because that job installs what the tests need and is the proof.
- `.github/tags.json`: `src/**` joins `area:apex-engine` (high). `src/gate/**` and `src/core/{tags,trusted,globs,record}**` join `area:gate` (critical) now, before they exist, each written as its own pattern since the catalogue takes no braces. No pattern of today is loosened. `package.json` needs no row: the gate counts every one as critical already (`trusted_edits`).

Done when both tests pass, the types are checked with no error, and `tests/test_tags.py`, `tests/test_workflows.py` and `tests/test_gitattributes.py` pass.

### T2: what touches the system
Port the rules, not the code, from `lib/apex/sysutil.py`: rows 40, 43, 45, 46 and 49 of the table in map `ts-1`. One named case for each row. Rows 41 and 42 (Git's bash, and ending a program with all it started) wait for 07.7: until then Python runs every check.
- `programs.ts`: find a program only in absolute folders of `PATH`, and on Windows only `.exe` and `.com`. Start it and give back exit code and output, with a time limit and room for large answers (Node stops at 1 MiB by itself).
- `processes.ts`: is a process alive, and start one apart from its parent.
- `locks.ts`: a lock is a small SQLite file, held by `BEGIN EXCLUSIVE`. Only the answer "busy" means that somebody holds it. Any other error is an error, never "free".
- `files.ts`: write beside and rename, with the retries for Windows; add one line to a file in one write; a file only its user can read. On Windows Node's mode does not do that. So: make a folder beside the target, make it private with `icacls`, write the file in it, keep its entries with `icacls <file> /inheritance:d`, and rename it into place. The test asks `icacls` for the entries of the file at its place.
- It adds the rows of `programs.ts` and `processes.ts` to the table of `source.test.ts`.

Done when the tests pass, with trials 2 and 4 of `research/trials.md` among their cases, so that the checks print the results for Linux and macOS.

### T3: Python takes the same lock
- Only the lock on the branch of a run changes: `lock_branch` in `run.py` and `branch_locked` in `cleanup.py`. The numbers of folders (`state.py`) and the checks of a project (`verify.py`) are used by Python alone until 07.7, and change there.
- `try_lock`, `wait_lock` and `unlock` take an open file, which SQLite cannot lock. So `sysutil.py` gets two new functions: `hold(path, timeout)`, which gives back a handle with `close()`, and `is_held(path)`. `hold` takes 0 (ask once) and None (no limit). "Busy" is a `TimeoutError`. Every other `sqlite3.Error` becomes an `OSError` with its text, because that is what the callers catch.
- `branch_locked` counts a lock that cannot be read as held, as today.
- `lock_branch` still gives back something to close, and `lib/apex/commands/wave.py` closes it by name at its two places (`do_run` and `wave remove`). Today both leave it to the end of the program.
- The file gets a new name (`.lock-<hash>.db`), so an old lock file is never read as a new one.
- The old functions, `sysutil.held` too, stay for the two other locks, for `relaunch.py`, which locks a file that it also reads, and for the toy Orca of the tests.
- An old and a new Apex never lead a run of one branch at the same time, because an update is refused while a run is open. This holds for runs only: `apex verify` and `apex wave new` are no run.
- A Python without `sqlite3` gets one clear line.
- `test_lock_both.py` ends with 77 and `NOT RUN, NOT ARMED` without a Node that is new enough.
- `checks.yml`: the job `portable` also runs `test_lock_both.py` and `node src/test/run.ts system`, so both run on macOS too.

`tests/test_progress_encoding.py` (line 83) and `tests/test_wave_run_faults.py` (line 261) put `None` in the place of the lock, so it is closed only when there is one.

Done when both tests pass, with `tests/test_sysutil.py`, `tests/test_wave_run_resume.py`, `tests/test_progress_encoding.py` and `tests/test_wave_run_faults.py`.

### T4: the door
- `lib/apex/routes.py` gets a set of its own with the names of the commands that are in TypeScript. The form of a row does not change, since a test reads its last item. For a name in the set `bin/apex` finds Node by its full path and starts `src/door.mjs` with the same arguments, input and output. That file is plain JavaScript, so that an old Node can read it. It looks at `process.versions.node` first, and says what is needed and ends with 1, or goes on with `await import('./main.ts')`.
- `src/main.ts` holds the table of the moved commands. An unknown word is refused as Python refuses it.
- The guide gets a short part on the door, and the new options of `apex wave new` and `close` from task T6.
- No command moves yet. The test adds one to a copy of the tree.
- `test_door.py` ends with 77 and `NOT RUN, NOT ARMED` without a Node that is new enough, and this task adds it to the job `portable` in `checks.yml`.

Done when the test passes.

### T5: one question about tags, answered by the gate's own code
`apex tags judge --ask FILE` reads JSON and answers in JSON. In: `paths`, `patterns`, and `catalogue` (without it, the one of the project's default branch). Out: the checked catalogue, for each path its severity and tags, for each pattern the paths it covers, from which severity the owner merges, and the order of the severities. It calls `validate`, `classify`, `path_tags`, `owner_merges` and `matches`, the functions that the gate and `plasma guard` use. A catalogue that is wrong is exit 2 with the reason in the words of today. That holds for this new verb only: the others end with 1 for it and stay so.

Two programs ask it: Plasma's guard (07.2) and the factory (07.4). Its form is written in the guide, because it is now an interface.

Done when the test passes with the real catalogues of Plasma and Apex as its data.

### T6: the judging steps for another driver
- The bug is danitrrga/apex issue 115: the number of rounds is asked from the plan's folder. For a folder in no repository, `cap` of `lib/apex/core/rounds.py` asks from the checkout it was started in. That cures `wave fix` and the summary. `apex rounds --reset` stops earlier, at `state.team_gate` in `lib/apex/commands/rounds.py`, so that line asks from the checkout too. "Try again" in 07.4 needs it.
- `apex wave new --from close` prints the arguments that the close builds for its own review today, so that the new loop does not work them out again: the base is where the branch left the default branch (`_merge_base`), not the head, and the name of the run ends in `-close`. One helper builds them for `close.py` and for this.
- `apex wave close --reuse` uses a finished review of that head or ends with 1, and starts nobody. `--no-arm` leaves out the automatic merge. For a folder in no repository the close skips the block with the cost (`_phase_cost`), which cannot be read there and would only print a line that it failed.
- Without the new options every output stays as it is.

Done when both tests pass, and `tests/test_wave_integrate.py` and `tests/test_close_loop.py` too.

### T7: the planted faults
The agent of this task writes no other code of the phase, and reads no plan of it but this one.
- `faults.json`: about 40 faults in plain words, in three groups: a wrong merge or gate, lost work, damage to files or git. Each says what goes wrong for a person, not how the code is written. Start from the list "Tests that must never have a gap" in map `ts-4`.
- `plants-python.json`: how each one is put into today's Python (file, text, new text) and which test files should catch it. It says how the baseline was made, and nobody keeps it up to date after that.
- `run.ts --side python|ts`: puts one fault into a copy of the tree, runs its tests, and says whether they were red. A plant whose place is gone is an error, not a pass.
- `baseline.json`: what was caught and by which test, the lines of the tests, and the minutes of the last five runs of the checks. A fault that nothing catches today is written down as that.
- Each result is written down at once, so that a run that was cut goes on where it was.
- It takes long, so it is run at the end of a part, on its own, and never in each pull request. The 30 seconds of the rules do not hold for it.

Done when the runner's own test passes and three faults of each group ran. The whole run takes longer than an agent may work (one to two hours, measured on three of its test files), so the lead starts it after this task and puts its numbers in `baseline.json` before the pull request.

## Size
Big, seven tasks. The first to give way, if it grows, is the door on macOS. The lock is not cut.
