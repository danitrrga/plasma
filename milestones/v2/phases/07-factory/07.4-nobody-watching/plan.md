---
{
  "size": {"tag": "big", "parts": 1, "agents": 5},
  "criteria": [
    {"id": "C1", "text": "The owner's reserve stays theirs: with less than 30% left of the week or of the 5 hours no new thread starts, and the running ones finish their pull request and wait.", "measure": "`node --test factory/test/limits.test.ts factory/test/unattended.test.ts` exits 0. With 71% of the week used, 0 new threads start and the open one gets to its pull request. With 69% used, one starts."},
    {"id": "C2", "text": "One switch stops everything at once and keeps the work. Switched on again, each thread goes on where it was.", "measure": "The case `stop` of `factory/test/unattended.test.ts`: after `apex factory stop` no worker is left running, every commit is still there, and after `on` the thread ends with the same pull request."},
    {"id": "C3", "text": "The factory comes back by itself when it is not running, with no window that opens and no administrator's rights.", "measure": "On the owner's PC: the process is ended by hand and `apex factory status` shows a new one within 5 minutes. The restart of the PC itself is in the second criterion of the phase. On Linux the same with the user's own service, in the job on GitHub as far as systemd runs there, else `NOT RUN, NOT ARMED`."},
    {"id": "C4", "text": "An update during a thread breaks nothing: the thread ends with its own version, new threads take the new one, and Plasma does not update while a step runs.", "measure": "The case `update` of the same file, and `python3 tests/test_factory_cli.py`: with a step running `apex wave list --open` prints one line that names the thread, and between two steps it prints none."},
    {"id": "C5", "text": "A bot, or the owner away from the machine, sees what waits for them and can pass on an answer without opening a file.", "measure": "`node --test factory/test/status.test.ts` exits 0. The guide's section for a bot names the command that shows an open question and the one that passes on an answer, and both work as written there in a toy home. The try with a real bot is in the fifth criterion of the phase."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["factory/src/orca.ts", "factory/src/limits.ts", "factory/test/limits.test.ts", "factory/test/fake-orca.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/limits.test.ts", "measures": "whether a new thread may start: above and below the reserve, at the edge, for the week and for the 5 hours, and with no number, an old one or an error", "red": "with a missing number taken as nothing used: `no answer from Orca = may start, want wait`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T2",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["factory/src/service.ts", "factory/test/service.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/service.test.ts", "measures": "the entry that brings the daemon back on each system: written once, taken away whole, and pointing at the installed Apex and not at one version", "red": "with the folder of the version written: `the entry names data/plugins/apex/<commit>, want the link that an update moves`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T3",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["factory/src/versions.ts", "factory/test/versions.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/versions.test.ts", "measures": "two versions side by side: who takes new threads, who keeps the old ones, when the old one ends, and the mark that keeps its folder", "red": "with both taking new threads: `daemons that take issues = 2, want 1`; with the mark removed too early: `the mark is gone while a thread is open`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T4",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["lib/apex/execute/run.py", "tests/test_factory_cli.py"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_factory_cli.py", "measures": "what `apex wave list --open` says while a step of a thread runs, between two steps, with a dead daemon, and with a file that cannot be read", "red": "on today's code: `lines with a step running = 0, want 1`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T5",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["factory/src/status.ts", "factory/test/status.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/status.test.ts", "measures": "what a person and a bot read: what runs, what waits for the owner and since when, why nothing starts, that no text check is set, and an old daemon that died", "red": "with a dead daemon shown by its last word: `state = running, want not running`; with the reason left out: `nothing starts, and status does not say why`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T6",
      "part": 4,
      "type": "feature",
      "wave": 2,
      "files": ["factory/src/daemon.ts", "factory/src/main.ts", "factory/src/next.ts", "factory/test/unattended.test.ts", "lib/apex/config.py", "lib/apex/commands/factory.py", "lib/apex/routes.py", "docs/agent-guide.md", "README.md", "tests/test_config.py"],
      "depends_on": ["T1", "T2", "T3", "T4", "T5"],
      "tests": [
        {"run": "node --test factory/test/unattended.test.ts", "measures": "a thread with a toy GitHub and a toy Orca while the reserve is reached, the switch is used, the daemon is killed and started again, and a new version is installed", "red": "with `stop` waiting for the step: `workers running after stop = 1, want 0`; with the version read from the installed folder: `version of the step after the update = b, want a`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T7",
      "part": 4,
      "type": "feature",
      "wave": 3,
      "files": ["factory/live/proof.ts", "factory/test/proof.test.ts"],
      "depends_on": ["T6"],
      "tests": [
        {"run": "node --test factory/test/proof.test.ts", "measures": "the judge of the five threads itself, on lists of events and pull requests made up for it", "red": "with commits not compared: `five threads, one with a commit by hand = passed, want failed`; with nothing to look at: `0 threads = passed, want failed`"}
      ],
      "size": "small",
      "ui": false,
      "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "Messages to a chat app", "why": "The owner turned it down. A bot in Orca reads `status` and tells them."},
    {"what": "Counting what a thread costs", "why": "Nobody asked for it, and the reserve is the brake. The events hold each worker, so it can be worked out later. The reserve reached every week would bring it."},
    {"what": "Stopping a thread in the middle when the reserve is reached", "why": "The owner wants the running ones to finish their pull request."},
    {"what": "Reading the reserve of Codex or Gemini", "why": "The decision is about the Claude limits. A seat that is out of its limit already falls back, as in Apex."}
  ],
  "later": [
    {"what": "The proof on a server without a screen, with Orca's own server program", "why": "It is in the later part of this phase. Whether the limits can be read there is not known yet."}
  ]
}
---

## Goal
The owner switches the factory on once and forgets it. It leaves them their share of the limits, stops when told, comes back by itself and takes updates without losing work. When it needs them, it is easy to see.

## Approach
Five small pieces side by side, then one task that joins them, then the judge of the five real threads. Each piece answers one question and starts nothing itself: may a new thread start (T1), how does the daemon come back (T2), which version leads which thread (T3), is a step running (T4), what does a person see (T5).

**The commands after this part**

| Command | What it does |
|---|---|
| `apex factory on` | switches it on, and makes the entry that brings it back with the machine |
| `apex factory off` | takes no new issues; the open threads go on to their end |
| `apex factory stop` | stops everything at once, with the work kept. `on` goes on from there |
| `apex factory status` | what runs, what waits for the owner, and why nothing starts |

**The setting:** `reserve_percent` (30) joins the table `factory`.

**For all tasks:** the rules under "For all tasks" of the first part's plan hold here too. No test writes a real timer, a real service or the real home.

### T1: the reserve
- `orca.ts` learns one more question: how much of the Claude limits is used. `orca account list --json` gives it under `result.rateLimits.claude`: `session` (300 minutes) and `weekly` (10080), each with `usedPercent` and `resetsAt`, and `updatedAt`, `status` and `error` beside them. Another field there is a second weekly number for one model; it does not count.
- A new thread may start when both have at least `reserve_percent` left. A number that is missing, or older than 30 minutes, means no new thread, and the reason is kept for `status`. The running ones go on in every case.

Done when each row of the test's table passes.

### T2: coming back with the machine
- One entry, made for the user and without administrator's rights, that starts the daemon when it is not running. The lock of the first part makes a second start harmless.
- Windows: a task of the Task Scheduler, every 5 minutes and only while the user is signed in, with no window that flashes up. Linux: a service of the user's systemd that starts again after a crash, with the one command a server needs so that it runs with nobody signed in, printed for the owner to type. macOS: a line that says it is not there yet.
- The entry starts the `apex` that is installed, never the folder of one version, or an update would leave it behind.
- Taking it away removes only what it wrote, found by its exact name.
- When Orca is not up yet, the daemon waits for it and says so in `status`.

Done when the test passes on both systems, and the entry was made, seen to bring a killed daemon back, and removed once on the owner's PC, with the output in the report.

### T3: two versions side by side
- A thread keeps the folder of the Apex that it began with, for the prompts and commands of all its steps.
- After an update the new version's daemon starts beside the old one and takes the new issues. The old one takes none, leads its own threads to their end and then ends itself. The places are counted over both.
- After a restart of the machine a daemon is started for each version that still has an open thread.
- A thread that waits for the owner for weeks keeps its version too. That is the rule the owner chose.
- The mark `<commit>.in-use` beside the version's folder, with the line `thread <id>`, is made when a thread begins and removed when the last one of that version ended. Plasma's update reads it (part 3, second task).

Done when the test passes, with the old version's folder gone in one case: then the thread asks the owner and does not end silently.

### T4: a step is running
`open_runs` in `lib/apex/execute/run.py` also prints one line for each thread of this project that has a step running, with how to stop it. Between two steps it prints nothing. A dead daemon's step does not count when none of its workers is left. The manifest does not change: its `busy` key already asks this command.

Done when the test passes, and `tests/test_wave_run_core.py` and `tests/test_wave_liveness.py` too.

### T5: what one sees
- `status`: first what waits for the owner (the question in one line, the issue, since when), then what runs, then why nothing starts (off, reserve, no Orca, places taken, waiting to group). Without a `text_check` one line says that texts are published unchecked. With `--json` the same as data, with a version number, since a bot and one day a page read it.
- It reads the files itself, so it also answers when the daemon is dead, and says that.

Done when the test passes.

### T6: joining it
- The switches, the reserve and the versions become facts for `next.ts`, or are asked by the daemon before it starts something.
- `on` takes the place of `start` from the first part, and `start` goes: one name for one thing.
- `stop` stops the workers at once, writes each thread down as stopped by the switch, and ends the daemon. The entry that brings it back does not start it while the switch is off.
- The guide: the commands, the setting, and a section for a bot. It says what the bot reads, how it passes on an answer (`apex factory say`), and that it never answers a `needs-choice` and never adds `factory` by itself.
- `README.md`: a short part on the factory: the label, what comes back, the four commands, and that it works with the owner's own GitHub account.

Done when the test passes on both systems, and `tests/test_agent_guide.py` and `tests/test_config.py` too.

### T7: the judge of the five threads
A script that only reads. For the threads of one repository it prints a row for each: its issues, whether it asked, its pull request with the gate, the commits that no worker of the factory made, the steps that a person started, whether the machine restarted during it, and how it ended. Then the verdict against the first two criteria of the phase.

It is blocking, because the owner's steps come after it. They are listed in the phase's plan: the two merges, the setting for the text check, the update, `apex factory on`, the yes to the five issues, and one restart of the computer.

Done when the test passes and the script, run before any thread exists, exits 1 and says that it saw none.

## Size
Big, seven tasks, inside the band. If it grows, the first cut is the Linux entry: the first version is proven on the owner's PC, and a server gets `apex factory run` under a service made by hand until the later part.
