---
{
  "size": {"tag": "big", "parts": 1, "agents": 5},
  "criteria": [
    {"id": "C1", "text": "The owner's reserve stays theirs: with less than 30% left of the week or of the 5 hours no new thread starts, and the running ones finish their pull request and wait. No thread is ever without news.", "measure": "`node src/test/run.ts limits unattended` exits 0. With 71% of the week used, 0 new threads start and the open one gets to its pull request. With 69% used, one starts. In the case `silent`, a thread whose driver ends without a word is started again, and after the third time it asks the owner."},
    {"id": "C2", "text": "One switch stops everything at once and keeps the work. Switched on again, each thread goes on where it was.", "measure": "The case `stop` of `unattended`: after `apex factory stop` no worker is left running, every commit is still there, and after `on` the thread ends with the same pull request."},
    {"id": "C3", "text": "The factory comes back by itself when it is not running, with no window that opens and no administrator's rights.", "measure": "On the owner's PC: the process is ended by hand and `apex daemon status` shows a new one within 5 minutes. The restart of the PC itself is in the second criterion of the phase. On Linux the same with the user's own service, in the job on GitHub as far as systemd runs there, else `NOT RUN, NOT ARMED`."},
    {"id": "C4", "text": "An update during a thread breaks nothing: the thread ends with its own version, new threads take the new one, no folder that is in use is removed, and Plasma does not update while a step runs.", "measure": "The case `update` of `unattended`, and `node src/test/run.ts versions`. `python3 tests/test_wave_open.py`: with a step running `apex wave list --open` prints one line that names the thread, and between two steps none."},
    {"id": "C5", "text": "A bot, or the owner away from the machine, sees what waits for them and can pass on an answer without opening a file.", "measure": "`node src/test/run.ts status` exits 0. The guide's section for a bot names the command that shows an open question and the one that passes on an answer, and both work as written there in a toy home. After the five threads a chat that has only that section finds an open question and passes on the owner's answer."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 5,
      "type": "feature",
      "wave": 1,
      "files": ["src/orca/orca.ts", "src/factory/limits.ts", "src/test/limits.test.ts", "src/test/toys/orca.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts limits", "measures": "whether a new thread may start: above and below the reserve, at the edge, for the week and for the 5 hours, and with no number, an old one or an error", "red": "with a missing number taken as nothing used: `no answer from Orca = may start, want wait`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T2",
      "part": 5,
      "type": "feature",
      "wave": 1,
      "files": ["src/daemon/service.ts", "src/test/service.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts service", "measures": "the entry that brings the daemon back on each system: written once, taken away whole, and pointing at the installed Apex and not at one version", "red": "with the folder of the version written: `the entry names data/plugins/apex/<commit>, want the link that an update moves`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T3",
      "part": 5,
      "type": "feature",
      "wave": 1,
      "files": ["src/daemon/versions.ts", "src/test/versions.test.ts", "tests/test_small_commands.py"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts versions", "measures": "which version folder leads a thread, when the daemon goes over to a new version, and which folders are in use", "red": "with the driver started from the link: `driver of thread 1 = version b, want a`; with a waiting thread not counted: `folders in use = [b], want [a, b]`"},
        {"run": "python3 tests/test_small_commands.py", "measures": "the words, output and exit codes of `apex base` and `apex scratch new`, which agents of an older version type too", "red": "with the exit code of a wrong base changed to 1: `apex base <wrong>: exit 1, want 42`. It is green on today's code first"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T4",
      "part": 5,
      "type": "feature",
      "wave": 1,
      "files": ["lib/apex/execute/run.py", "tests/test_wave_open.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_wave_open.py", "measures": "what `apex wave list --open` says while a step of a thread runs, between two steps, with a dead driver, and with a file that cannot be read", "red": "on the code of 07.4: `lines while the lead plans = 0, want 1`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T5",
      "part": 5,
      "type": "feature",
      "wave": 1,
      "files": ["src/factory/status.ts", "src/test/status.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts status", "measures": "what a person and a bot read: what waits for the owner and since when, what runs, why nothing starts, that no text check is set, and a daemon that died", "red": "with a dead daemon shown by its last word: `state = running, want not running`; with the reason left out: `nothing starts, and status does not say why`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T6",
      "part": 5,
      "type": "feature",
      "wave": 2,
      "files": ["src/daemon/daemon.ts", "src/daemon/driver.ts", "src/factory/next.ts", "src/factory/settings.ts", "src/commands/daemon.ts", "src/commands/factory.ts", "src/main.ts", "src/test/unattended.test.ts", "plasma-plugin.json", "docs/agent-guide.md", "README.md"],
      "depends_on": ["T1", "T2", "T3", "T4", "T5"],
      "tests": [
        {"run": "node src/test/run.ts unattended", "measures": "a thread with a toy GitHub and a toy Orca while the reserve is reached, the switch is used, the daemon is killed and started again, a new version is installed, and a driver ends without a word", "red": "with `stop` waiting for the step: `workers running after stop = 1, want 0`; with the version read from the installed folder: `version of the step after the update = b, want a`; with a silent thread left alone: `threads without news = 1, want 0`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T7",
      "part": 5,
      "type": "feature",
      "wave": 3,
      "files": ["src/live/proof.ts", "src/test/proof.test.ts"],
      "depends_on": ["T6"],
      "tests": [
        {"run": "node src/test/run.ts proof", "measures": "the judge of the five threads itself, on lists of events and pull requests made up for it", "red": "with commits not compared: `five threads, one with a commit by hand = passed, want failed`; with nothing to look at: `0 threads = passed, want failed`"}
      ],
      "size": "small",
      "ui": false,
      "review": "blocking"
    },
    {
      "id": "T8",
      "part": 5,
      "type": "feature",
      "wave": 3,
      "files": ["src/faults/plants-ts.json", "src/test/caught.test.ts"],
      "depends_on": ["T6"],
      "tests": [
        {"run": "node src/faults/run.ts --side ts", "measures": "that the planted faults about lost work, a wrong merge and damage to files are caught in the loop and the factory too", "red": "on the first run each fault that no test catches is named, such as `lost-work-3: not caught`, until its case is written"}
      ],
      "size": "normal",
      "ui": false
    }
  ],
  "not_built": [
    {"what": "Messages to a chat app", "why": "The owner turned it down. A bot in Orca reads `status` and tells them."},
    {"what": "Counting what a thread costs", "why": "Nobody asked for it, and the reserve is the brake. The run files hold each worker, so it can be counted later; `apex wave cost` cannot do it today, as a thread's folder is in no repository. The reserve reached every week would bring it."},
    {"what": "Stopping a thread in the middle when the reserve is reached", "why": "The owner wants the running ones to finish their pull request."},
    {"what": "Reading the reserve of Codex or Gemini", "why": "The decision is about the Claude limits. A seat that is out of its limit already falls back, as in Apex."},
    {"what": "A second daemon that leads the threads of an older version", "why": "Each thread has a driver of its own version, so one daemon is enough."}
  ],
  "later": [
    {"what": "The proof on a server without a screen, with Orca's own server program", "why": "It is in the later part of this phase. Whether the limits can be read there is not known yet."}
  ]
}
---

## Goal
The owner switches the factory on once and forgets it. It leaves them their share of the limits, stops when told, comes back by itself and takes updates without losing work. When it needs them, it is easy to see. After this part the five threads run.

## Approach
Read `## Rules for every task` in the phase's `plan.md` first.

Five small pieces side by side, each answering one question and starting nothing itself: may a new thread start (T1), how does the daemon come back (T2), which version leads which thread (T3), is a step running (T4), what does a person see (T5). Then one task joins the pieces (T6). Last, side by side, the judge of the five threads (T7), and an agent that wrote none of the code plants the faults in all of it (T8).

**The commands after this part**

| Command | What it does |
|---|---|
| `apex factory on` | takes issues of this project, and makes the entry that brings the daemon back with the machine |
| `apex factory off` | takes no new issues. The open threads go on to their end |
| `apex factory stop` | stops all threads at once, with the work kept. `on` goes on from there |
| `apex factory status` | what waits for the owner, what runs, and why nothing starts |

**The setting:** `reserve_percent` (30) joins the table `factory`. The reserve, the number of threads and the switch hold threads only. A phase that the owner starts is never refused by them.

No test writes a real timer, a real service or the real home.

### T1: the reserve
- `orca.ts` learns how much of the Claude limits is used. `orca account list --json` gives it under `result.rateLimits.claude`: `session` (300 minutes) and `weekly` (10080), each with `usedPercent` and `resetsAt`, and `updatedAt`, `status` and `error` beside them. Another field there is a second weekly number for one model. It does not count.
- A new thread may start when both have at least `reserve_percent` left. A number that is missing, or older than 30 minutes, means no new thread, and the reason is kept for `status`. The running ones go on in every case.

Done when each row of the test's table passes.

### T2: coming back with the machine
- One entry, made for the user and without administrator's rights, that starts the daemon when it is not running. The daemon's lock makes a second start harmless. It covers a crash as well as a restart.
- Windows: a task of the Task Scheduler, every 5 minutes and only while the user is signed in, with no window that flashes up. Linux: a service of the user's systemd that starts again after a crash, with the one command a server needs so that it runs with nobody signed in, printed for the owner to type. macOS: a line that says it is not there yet.
- The entry starts the `apex` that is installed, never the folder of one version. It holds the full path of Node, because a timer may not have it on `PATH`, and the daemon checks that path at each start.
- Taking it away removes only what it wrote, found by its exact name.
- When Orca is not up yet, the daemon waits for it and says so in `status`.

Done when the test passes on both systems, and the entry was made, seen to bring a killed daemon back, and removed once on the owner's PC, with the output in the report.

### T3: versions
- A thread writes down the real folder of the Apex that it began with. Its driver is always started from there, and with it every step and every text for an agent.
- The daemon looks at the link between two rounds. When it points to a new version, the daemon starts the new one and ends. Living drivers are not touched.
- A thread that waits for the owner for weeks keeps its version too. That is the rule the owner chose. When its folder is gone all the same, the thread asks the owner and does not end silently.
- `versions.ts` says which folders are in use: by an open thread, a living driver or the daemon itself. T6 makes it the command `apex daemon versions` and names it in the manifest as `in_use`, both in one change. It prints the commit of each (40 letters and digits), one on each line, and works in the home folder, outside every project. When it cannot read a thread it prints nothing and exits 1, so nothing is removed. The cleaning that asks it is in Plasma, in a pull request of its own (below T8).
- `apex base` and `apex scratch new` are typed by agents of older versions through the link. The test holds their words from now on.
- A development checkout has one folder, so this holds only for an installed Apex. The guide says so.

Done when both tests pass on both systems.

### T4: a step is running
`open_runs` in `lib/apex/execute/run.py` already prints the builds and reviews of a thread, because they are runs. It also prints one line for a thread whose lead or second agent is at work, with how to stop it. Between two steps it prints nothing. A thread that waits for an answer is between two steps, though its run is not ended: that run gives no line and is not called cut, or a question open for days would hold up every update. A dead driver's step does not count when none of its workers is left. The manifest does not change: its `busy` key already asks this command.

Done when the test passes, and `tests/test_wave_liveness.py` too.

### T5: what one sees
- First what waits for the owner (the question in one line, the issue, since when), then what is ready for the merge and whether it would have merged by itself, then what runs, what the agents saw outside their task, then why nothing starts (off, reserve, no Orca, places taken, waiting to group, an issue whose `needs-choice` is not answered). Without a `text_check` one line says that texts are published unchecked. With `--json` the same as data, with a version number, since a bot and one day a page read it.
- It reads the files itself, so it also answers when the daemon is dead, and says that.
- A thread is *without news* when no living driver holds it, it does not wait for the owner or a place, and it has not ended. `status` names each one.

Done when the test passes.

### T6: joining it
- A driver that dies before it can write why (its version folder is gone, a file cannot be loaded) is started again every two seconds today, and nobody hears of it. It gets a file of its thread for its output, its end without a word counts as a failure like the others, and after the third in a row `status` names the thread first, with the last line of that file.
- The switches, the reserve and the versions become facts for `next.ts`, or are asked by the daemon before it starts something.
- `stop` stops the workers at once and writes each thread down as stopped by the switch. The daemon stays up only when something else needs it. The entry does not bring it back while every factory is stopped or off.
- A thread without news gets its driver again. After the third time in a row it asks the owner, with what is known.
- The guide: the commands, the setting, and a section for a bot. It says what the bot reads, how it passes on an answer (`apex factory say`), and that it never answers a `needs-choice` and never adds `factory` by itself.
- `README.md`: a short part on the factory: the label, what comes back, the four commands, and that it works with the owner's own GitHub account.

Done when the test passes on both systems, and `tests/test_agent_guide.py` too.

### T7: the judge of the five threads, and the owner's steps
A script that only reads. For the threads of one repository it prints a row for each: its issues, whether it asked, its pull request with the gate, the commits that no worker of the factory made, the steps that a person started, how often it was without news, whether the machine restarted during it, how often the owner had to act for each pull request, the time from the yes to the pull request, and how it ended. Then the verdict against the first two criteria of the phase. More than three acts for a pull request fail it only when the owner has confirmed that measure.

It is blocking, because the owner's steps come after it: the merge, the update, `apex factory on`, the yes to the five issues, and one restart of the computer during a thread. Then the stop, where they see what the factory did and the table of commands. All are listed in the phase's plan.

Done when the test passes, and the script, run before any thread exists, exits 1 and says that it saw none.

### T8: the faults in the new code
The agent of this task wrote no other code of 07.3 to 07.5. For each fault of `src/faults/faults.json` about lost work, a wrong merge or damage to files it finds the place in the new loop and factory, plants it, and runs the tests. A fault that no test catches gets its case in `caught.test.ts`. A fault that cannot happen there is written down with the reason.

Done when the runner ends well with at least 20 faults tried, and the report names those that no test had caught.

### In Plasma's repository: removing old versions
A pull request of its own in Plasma, and no task of this plan, because the run of this part works in Apex's repository. The lead has it built beside this part. It is high and not critical (`plasma/plugins.py`, `plasma/update.py`). The two pull requests may be merged in any order: without an answer nothing is removed. A second small one beside it closes the four gaps of danitrrga/plasma issue 651 (a plugin that needs Node) and issue 652, before a command of Apex runs with Node in 07.9.
- Plasma asks the plugin with the key `in_use`, which it accepts since 07.2, run in the home folder. A command and not a file beside the version: a file that a dead program left behind would keep a folder for ever.
- Of the folders in `data/plugins/<plugin>/` these stay: the linked one, the pinned one, each that `in_use` prints, and the newest other one by its time on disk (going back needs it, and open chats may still read from it). The rest is removed.
- A plugin that does not answer, answers in another form or has no `in_use` keeps everything.
- Only a folder whose name is a commit (`plugins.SHA`) is ever touched. Links are passed over. One that cannot be removed, because a file is open on Windows, is named and left for the next time.
- It runs only at the very end of an update that went well, never in `move_pin`. It says how many it looked at, removed and kept.

Done when the cases `old versions` of Plasma's `tests/test_plugins.py` pass on Windows and Linux. Seen failing first: with no answer read as nobody, `version b (the plugin did not answer) = removed, want kept`; with every folder taken, `the folder notes = removed, want kept`.

## Size
Big, eight tasks, the whole band. If it grows, the first cut is the Linux entry: the first version is proven on the owner's PC, and a server gets `apex daemon run` under a service made by hand until the later part.
