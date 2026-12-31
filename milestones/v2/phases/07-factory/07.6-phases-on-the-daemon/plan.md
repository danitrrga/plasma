---
{
  "size": {"tag": "big", "parts": 1, "agents": 2},
  "criteria": [
    {"id": "C1", "text": "The owner starts a part or a close as before, and no terminal tab opens. The command only asks the daemon, shows the progress and ends with the same line and exit code.", "measure": "`node src/test/run.ts phase` exits 0: one toy phase of two parts, led once by the Python loop and once by the new one, gives the same result lines, exit codes, run files and audit rows, with times and random names masked. The toy Orca saw 0 terminals made in a workspace."},
    {"id": "C2", "text": "Everything a phase can do today still works: resume, fix a list of findings, start again at the gate, several repositories, CI after each wave, corrections, the close with its cost.", "measure": "The table `today's cases` of the same test names each flag and exit code of `apex wave run` and `apex wave close` from map `ts-1` and has a case for each. A name without a case fails it."},
    {"id": "C3", "text": "The factory's switch, its reserve and its two places never hold a phase that the owner started.", "measure": "The case `the owner's phase` of `node src/test/run.ts unattended`: with the reserve reached, two threads running and the factory stopped, a phase still starts."}
  ],
  "tasks": [
    {
      "id": "T1", "part": 6, "type": "feature", "wave": 1,
      "files": ["src/build/phase.ts", "src/build/loop.ts", "src/test/phase.test.ts"],
      "depends_on": [],
      "tests": [{"run": "node src/test/run.ts phase", "measures": "the seams of a phase: the folder of a part, several repositories, the owner's chat as the one who is asked and its answer given to the worker, the rows of the audit, and a run that starts at a fix or at the gate", "red": "with the rows of the audit left out: `audit rows of the new loop = 0, want 3`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T2", "part": 6, "type": "feature", "wave": 1,
      "files": ["src/build/wave-ci.ts", "src/test/wave-ci.test.ts"],
      "depends_on": [],
      "tests": [{"run": "node src/test/run.ts wave-ci", "measures": "CI after each wave: green, red with its fixer, no answer, and a verdict that is still open when the next wave ends", "red": "with no answer taken as green: `wave 1 without a verdict = green, want carried to the gate`"}],
      "size": "normal", "ui": false
    },
    {
      "id": "T3", "part": 6, "type": "refactor", "wave": 2,
      "files": ["src/commands/wave.ts", "src/build/list.ts", "src/main.ts", "bin/apex", "lib/apex/routes.py", "src/test/wave-commands.test.ts"],
      "depends_on": ["T1", "T2"],
      "tests": [{"run": "node src/test/run.ts wave-commands", "measures": "the words, output and exit codes of `wave run`, `wave list`, `wave list --open` with a lead at work, `wave remove` and the summary, on both sides", "red": "with a usage error ended by 1: `apex wave run without a part: exit 1, want 2`. It is green on Python first"}],
      "size": "big", "ui": false
    },
    {
      "id": "T4", "part": 6, "type": "refactor", "wave": 3,
      "files": ["src/build/close.ts", "src/build/cost.ts", "src/build/facts.ts", "src/commands/close.ts", "src/main.ts", "lib/apex/routes.py", "src/test/close.test.ts", "src/test/cost.test.ts"],
      "depends_on": ["T3"],
      "tests": [{"run": "node src/test/run.ts close cost", "measures": "the record that a finished review gives, and what a phase cost, on both sides", "red": "with a fixed blocker not looked at again: `apex tags record --check = valid, want refused`; with a model without a price counted as free: `usd = 0, want none`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T5", "part": 6, "type": "refactor", "wave": 4,
      "files": ["skills/execute/", "playbooks/", "docs/agent-guide.md", "README.md", "src/live/toy-phase.ts"],
      "depends_on": ["T4"],
      "tests": [{"run": "python3 tests/test_agent_guide.py", "measures": "that the guide has a section for each command that exists now and names none that is gone", "red": "with the section of the daemon left out: `object daemon has no section in docs/agent-guide.md`"}],
      "size": "normal", "ui": false, "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "A new form of the run files", "why": "The judging steps, the sidebar and phases that are already on disk read today's."},
    {"what": "A way to choose the old loop with a setting", "why": "The older version of Apex is still installed and can be put back. Two loops in one version would both have to be kept."}
  ],
  "later": [
    {"what": "The Python loop and its tests are deleted", "why": "At the start of 07.8, when the new loop has built 07.7."}
  ]
}
---

## Goal
**This is an outline. Its tasks are written in detail at the stop after 07.5, and nothing is started from it before.**

The owner's own phases are led by the same daemon and the same loop as the threads. A run opens no terminal tab, and an update or a restart does not cut it.

## Approach
The pieces in their order: what only a phase needs in the loop (T1) beside CI after each wave (T2), then the commands that ask the daemon (T3), then the close with its cost (T4), then the texts and one toy phase with real agents (T5). Map `ts-1` has the table of the seams and the table of the commands. About one sixth of the Python loop is for phases alone.

These are the first commands that move from Python. So T3 also brings `APEX_IMPL=py` or `ts`, which forces one side while both exist, and lets one test judge both.

**What proves it.** The same toy phase, led by both loops, compared file by file. Then `toy-phase.ts` with the real Orca, once. Then the real thing: 07.7 is built with it.

**What can go wrong**
- *Two programs that write runs.* While both loops exist, a branch belongs to one run at a time through the lock of 07.1. A run that Python started is resumed by Python only.
- *A question that reaches nobody.* A worker of a phase asks as in 07.3: it ends its turn with the question. What stays as today is the way to the orchestrator's chat. The run sends it one message (rule 15), the chat answers with a reply to that message, and the skills keep their words. The driver finds the reply by its thread (rules 14 and 18, built here) and gives it to the worker as a follow-up, no longer as a reply inside Orca. The driver stays while it waits. After the time that an open question has today (three times the worker's limit) the run ends for the owner, with the question kept.
- *The daemon is off or old.* A command that asks and gets no answer in a few seconds starts the daemon, and says so if that fails. It never waits in silence.
- *A phase that began before the update* has its run files and its audit rows from Python. The new loop reads them. That is a case of T1.
- *The terminal goes.* The owner watched the run there. The command prints the same lines, and the sidebar shows the run. The owner decides at the stop whether that is enough.

- *An update in the middle of a step.* `wave list --open` keeps the lines for a thread whose lead or second agent is at work (07.5, task 4). They are a case of T3.

**The way back.** The Python side is still whole. `APEX_IMPL=py` runs one command there. For good, `plasma plugin add danitrrga/apex@<commit before>` puts the older version back, and it asks no plugin first. A run that the new loop began is ended or removed before.

T5 is blocking, because the owner's step follows: merge, update, and start 07.7 with the new loop. For a phase the merge is armed as today, because the factory's `auto_merge` does not hold it.

**Without Node.** When `wave list` moves here, the line that `bin/apex` prints without Node (`in_node`) starts with `NOT RUN`, as in 07.7. For the question whether a run is open the words do not matter: Plasma takes every exit but 0 as no answer and stops the update, so without Node it stops. That is why the doctor's row `plugin node` (07.2) comes first.

## Size
Big, five pieces now. The detailed plan may have up to eight.
