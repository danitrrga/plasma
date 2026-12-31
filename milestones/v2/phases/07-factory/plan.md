---
{
  "size": {"tag": "big", "parts": 11, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "Five real threads in Plasma end merged. At least one holds several issues, at least one stopped to ask the owner, and the owner repaired nothing in any of them. Each question and each pull request was clear to the owner without reading code.", "measure": "`node src/live/proof.ts --repo <owner/name>` of the installed Apex exits 0. It reads GitHub and the event lists and prints a row for each thread. It exits 1 with fewer than 5 merged threads, with none of 2 or more issues, with none that asked, or with a commit in a pull request that the factory did not make. The owner says for each question and each pull request whether it was clear: one `no` fails this."},
    {"id": "C2", "text": "It runs with nobody watching: no step was started by hand, no thread was ever without news, it comes back after the machine restarts, it starts nothing under the reserve, one switch stops everything, and an update during a thread breaks nothing. After the later part this also holds on a server with nobody at a screen, with a bot that passes on a question and its answer, and a visible repair has its pictures.", "measure": "The same command counts the steps not started by the daemon and the threads without news (0 wanted of each), and finds one restart of the machine inside a thread. `node src/test/run.ts unattended` exits 0 on Windows and Linux, with a case each for the reserve, the switch, the restart and the update. The later part, when it is planned, brings the check for the server, the bot and the pictures. The phase does not close without it."},
    {"id": "C3", "text": "All of Apex is TypeScript, one phase of the owner is built from start to end on it, and the programs and people around it keep working: Plasma, the Orca sidebar, and a machine that has no Node.", "measure": "In Apex, `git ls-files '*.py'` prints nothing, and no launcher or workflow names Python. The phase that the owner names at the stop after 07.5 is closed, and each of its runs was led by the new loop. `plasma update` and `plasma doctor` pass with it. In a check job without Node, `apex model planner small` answers in one line which Node it needs, and Plasma leaves the older version in place."},
    {"id": "C4", "text": "The new review gate decides like the old one, and a repository that still uses the old gate notices nothing.", "measure": "`node src/live/gate-compare.ts` reads every merged pull request of Plasma and Apex (639 on 2026-12-31) and gives each to both gates. In the saved copies the record marker from before the rename is changed to today's, since 114 of the 257 records carry the old one and no gate would read them. It exits 1 with fewer than 600 compared, with fewer than 257 whose record the old gate really read, or with one different state or text. After the switch, a pull request in a repository with the old pin still gets its status."},
    {"id": "C5", "text": "The tests protect as much as before with less: every planted fault that was caught before is still caught, with fewer lines and in less time.", "measure": "`node src/faults/run.ts` exits 0 against the list and the starting numbers of 07.1 (`src/faults/baseline.json`: 35,601 lines of tests, and the minutes of the checks, measured there). It fails with a fault that was caught and is not any more, with fewer than 35 faults tried, or when lines or minutes are not below the starting numbers."}
  ],
  "tasks": [
    {
      "id": "T1", "part": 1, "subphase": "07.1-foundation", "type": "feature", "wave": 1,
      "files": ["src/", "lib/apex/", "bin/apex", "tests/", ".github/", "docs/agent-guide.md", "AGENTS.md", ".gitignore"],
      "depends_on": [],
      "tests": [{"run": "python3 tests/test_lock_both.py", "measures": "that Python and Node hold one lock between them, which everything that is half moved stands on", "red": "with Python's lock of today: `the number after 600 additions = 151, want 600`"}],
      "size": "big", "ui": false
    },
    {
      "id": "T2", "part": 2, "subphase": "07.2-plasma-side", "type": "feature", "wave": 2,
      "files": ["plasma/", "tests/", "docs/agent-guide.md", "AGENTS.md", "README.md"],
      "depends_on": ["T1"],
      "tests": [{"run": "python3 tests/test_plugins.py", "measures": "that Plasma runs a plugin's commands with the program the file needs, and leaves a plugin at its version when that program is missing", "red": "on today's code: `busy of a .ts plugin = SyntaxError from Python, want its lines`"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T3", "part": 3, "subphase": "07.3-daemon-and-build-loop", "type": "feature", "wave": 3,
      "files": ["src/", "lib/apex/routes.py", "docs/agent-guide.md", "plasma-plugin.json", "AGENTS.md"],
      "depends_on": ["T2"],
      "tests": [{"run": "node src/test/run.ts loop", "measures": "a plan in a temporary folder and a part of a phase both go through the loop to a reviewed pull request, also when it is cut after any step", "red": "with the call that starts a worker repeated after a lost answer: `workers started for unit T1 = 2, want 1`"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T4", "part": 4, "subphase": "07.4-issue-to-pull-request", "type": "feature", "wave": 4,
      "files": ["src/", "docs/agent-guide.md", "skills/", "playbooks/", "AGENTS.md", "NOTICE", "apps/webpage/"],
      "depends_on": ["T3"],
      "tests": [{"run": "node src/test/run.ts whole", "measures": "a labelled issue becomes a pull request, or a question on the issue, with nobody starting a step", "red": "with the question left out of the steps: `thread asked = false, want true`, and the thread builds a choice that is the owner's"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T5", "part": 5, "subphase": "07.5-nobody-watching", "type": "feature", "wave": 5,
      "files": ["src/", "lib/apex/execute/run.py", "plasma-plugin.json", "docs/agent-guide.md", "README.md"],
      "depends_on": ["T4"],
      "tests": [{"run": "node src/test/run.ts unattended", "measures": "the reserve, the switch, the restart, the update and a thread that goes silent, each during a thread", "red": "with the version read from the installed folder and not from the thread: `version of the step after the update = b, want a`"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T6", "part": 6, "subphase": "07.6-phases-on-the-daemon", "type": "refactor", "wave": 6,
      "files": ["src/", "lib/apex/", "tests/", "skills/", "docs/agent-guide.md"],
      "depends_on": ["T5"],
      "tests": [{"run": "node src/test/run.ts phase", "measures": "that one toy phase led by the Python loop and by the new one gives the same result line, exit code, run files and audit rows", "red": "with the rows of the audit left out: `audit rows of the new loop = 0, want 3`"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T7", "part": 7, "subphase": "07.7-the-rest-of-the-code", "type": "refactor", "wave": 7,
      "files": ["src/", "lib/apex/", "tests/", "docs/agent-guide.md"],
      "depends_on": ["T6"],
      "tests": [{"run": "node src/test/run.ts both-sides", "measures": "that each command that moved gives the same output, exit code and files as its Python version, on the same toy project", "red": "with an error's exit code changed: `apex stage on a wrong move: exit 1, want 2`"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T8", "part": 8, "subphase": "07.8-review-gate", "type": "refactor", "wave": 8,
      "files": ["src/gate/", "src/core/", "gate/", ".github/", "lib/apex/", "tests/"],
      "depends_on": ["T7"],
      "tests": [{"run": "node src/test/run.ts gate", "measures": "the shared cases of the tags, the paths, the record and the gate, the broken ones included", "red": "with a recipe that is a list read as empty: `state = success, want error`"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T9", "part": 9, "subphase": "07.9-the-last-python", "type": "refactor", "wave": 9,
      "files": ["bin/", "src/", "lib/", "gate/", "tests/", "plasma-plugin.json", "orca/src/", ".github/", "README.md"],
      "depends_on": ["T8"],
      "tests": [{"run": "node src/test/run.ts entry", "measures": "that every caller of `apex` starts it with no Python on the machine", "red": "with the sidebar still looking for Python: `apex from the sidebar = no Python 3, want its JSON`"}],
      "size": "big", "ui": false, "review": "blocking"
    },
    {
      "id": "T10", "part": 10, "subphase": "07.10-test-clean-up", "type": "refactor", "wave": 10,
      "files": ["src/test/", "src/faults/", ".github/workflows/checks.yml"],
      "depends_on": ["T9"],
      "tests": [{"run": "node src/faults/run.ts", "measures": "that every planted fault which was caught before the clean-up is still caught after it", "red": "with the test of the cut run deleted: `fault lost-work-3 was caught, is not caught now`"}],
      "size": "big", "ui": false
    }
  ],
  "not_built": [
    {"what": "The measure of success in every discuss", "why": "danitrrga/apex issue 136. Here only the factory itself asks for a goal that can be measured before large work."},
    {"what": "A web page, a database and a network port", "why": "The owner wants the page later. The list of events in files is what a page would read. The page is what would bring a port."},
    {"what": "A lock against a second factory on another machine", "why": "The owner decided on one factory for each project, and the guide says so. Two pull requests for one issue would bring the lock."},
    {"what": "A limit of money or of threads in a day", "why": "The owner passed over both. The reserve of the Claude limits and the number of agents for each thread are the brakes."},
    {"what": "Starting agents with `claude --plugin-dir <version folder>`", "why": "The agents get their instructions in the text they are started with, taken from the version folder of their thread. The two small commands that they type keep their words, so nothing depends on the link. A command whose words must change would bring it."},
    {"what": "Coming back by itself on macOS", "why": "Plasma's timers for macOS wait in phase 11. The daemon runs there when it is started by hand."},
    {"what": "A package at run time, or a build step", "why": "An install is an unpacked archive with no install step. A runtime that cannot run these files would bring a bundle."},
    {"what": "Support for more than Orca", "why": "All calls to Orca are in one folder behind one list of what a host must give. The study of another host is danitrrga/apex issue 138."},
    {"what": "A change in `plasma prune` for the workspaces of threads", "why": "It already keeps a workspace with a live worker, and the chat of a thread is one until the thread ends. A thread that loses its workspace would bring it."}
  ],
  "later": [
    {"what": "The later part, the eleventh: pictures of before and after, the factory on a server with the bot, several open pull requests in one thread", "why": "The owner wants it after the first version works. It is planned at the stop after 07.5, with what the five threads taught, and gets its folder then."},
    {"what": "Plasma's fallback that imports the Python of an older gate provider", "why": "It serves an Apex that does not answer by command yet. It has no user after 07.9 and goes with Plasma's own move, or with the next change of `plasma/guard.py`."},
    {"what": "The other settings an earlier factory left in Plasma: `ui_image`, `critique_rounds_unattended`, `default_cap.unattended`", "why": "Nothing reads them, but `ui_image` belongs to the pictures of the later part, which decides whether it goes."},
    {"what": "The page `commands.md` of Apex's website does not list the new commands", "why": "It is generated from texts that are not in this repository, so a hand edit would be lost. The guide has the commands."},
    {"what": "The nightly job of Plasma files its issue without a label", "why": "It is a workflow file and not part of a thread. An agent that reads the issue suggests its labels."}
  ]
}
---

## Goal
Small work piles up as issues, because the owner has to start and follow each one. After this phase they say yes once, with the label `factory`, and get back a finished pull request or a clear question, also when nobody is at the machine.

The same daemon then leads the owner's own phases, and all of Apex becomes TypeScript, so there is one build loop and one language.

## Approach
Ten subphases in the order the owner set, and a later part after them.

| Part | What it gives | Decisions of `context.md` |
|---|---|---|
| 07.1 foundation | The TypeScript folder with its checks, one lock on the branch of a run for both languages, the door that passes a command to the side that has it, the list of planted faults | "All of Apex moves", "The order of the subphases", "Apex's Python tests move" |
| 07.2 Plasma's small change | Plasma can start a plugin that is not Python, asks by command, passes on the settings | "Plasma first", "Labels open the door" |
| 07.3 daemon and build loop | A plan made by hand becomes a reviewed pull request | "A daemon in TypeScript", "One build loop for everything", "Orca runs the agents first" |
| 07.4 from an issue to a pull request | Labels, grouping, planning, asking, remarks, the merge | what the factory takes, the grouping, "When the owner decides first", "Agents suggest", "Merging follows the review gate", "What one sees" |
| 07.5 nobody watching | The reserve, the switch, coming back, updates, the proof, and Plasma removes old versions. Then the five threads | "An update never touches the version that is running", "It must also run on servers", "It starts soon after the label" |
| 07.6 the owner's phases on the daemon | `apex wave run` and `close` only ask the daemon | "A daemon in TypeScript" (its last step) |
| 07.7 the rest of the code | State, settings, plans, documents, the judging steps, the reader of the sidebar's data. From 07.1: the two other locks, ending a program with all it started, Git's bash | "All of Apex moves" |
| 07.8 the review gate | The rules that decide a merge | "All of Apex moves", the third measure |
| 07.9 the last Python | The entry, the tests that start Apex as a command | "Apex's Python tests move" |
| 07.10 the clean-up of the tests | Fewer, faster tests that protect as much | "A subphase of its own at the end" |

07.1 to 07.5 are planned in full. 07.6 to 07.10 are outlines: goal, pieces, order, what proves each one and what can go wrong. Their tasks are written in detail at the stop after 07.5, and no run is started on an outline.

**Which repository.** 07.2 is Plasma's own repository, and so is one small pull request beside 07.5. All others are Apex's. The plan files stay here. The plans carry no `repo` key, because Apex has its own `.claude/apex.json` and Plasma's `project.repos` does not name it. The lead makes a branch for the phase in each repository, and starts the runs for Apex from a worktree of Apex with the full path of the part's folder here, as phase 20 did. File names in those plans are paths of Apex's repository.

**Which loop builds what.** The Python loop builds 07.1 to 07.6. The new loop builds 07.7 to 07.10, its first real proof on a phase. The Python loop is deleted at the start of 07.8, in a pull request of its own, when 07.7 has ended well. If the new loop fails in 07.7, the installed older version is still there to build with.

**When code is merged**

| After | Repository | What the pull request holds | `apex wave close --phase` gets | The other criteria |
|---|---|---|---|---|
| 07.2 | Plasma | 07.2 | 07.2 | none |
| 07.4 | Apex | 07.1, 07.3 and 07.4 | 07.4 | Before the close the lead starts one fresh `apex:reviewer` at the last commit. It answers the criteria of 07.1 and 07.3, one line of evidence for each. A `no` is repaired with `apex wave run --part-dir <07.4> --fix` and asked again |
| 07.5, beside it | Plasma | the removing of old versions alone (07.5, below T8). It is high, so GitHub merges it when the gate and the checks are green | not used, it is no part | none |
| 07.5, 07.6, 07.7 and 07.10 | Apex | that part alone | that part | none |
| each step of 07.8 and 07.9 | Apex | that step alone. Each of the two parts has three steps, and at the stop each step gets a plan of its own, because the owner's merge stands only between two plans | the plan of that step | none |

After each merge the branch starts again from the new default branch. Between merges `apex wave run` takes `origin/master` into the branch before the first wave of each run, so what another phase merged (the sidebar's, danitrrga/apex v1/02) comes in there. The five criteria of this file are never asked of a reviewer of one pull request. The lead checks them: the first two after the five threads, the others when 07.6 to 07.10 are done. Each pull request says which are still open. No criterion of a part waits for a merge, except where its text says so.

**The owner's steps, each on a part boundary**
- *Before the first part:* nothing.
- *After 07.2:* merge Plasma's pull request (critical: `plasma/lib.py` and `plasma/guard.py`), then run `plasma update` on every machine that has Plasma. An older Plasma refuses a plugin with keys it does not know, so this comes before Apex gets them. The lead lists the machines and asks for the version of each. The text of the pull request says what changes and how it is taken back: by a revert until the merge after 07.4, and after that by a pull request in Apex that takes the new keys out, then the revert.
- *After 07.3:* restart Orca once while the live script waits, at a moment the owner chooses. One lead has an open question at that moment, so it also shows whether the owner can still answer in its chat. If it fails, the way the daemon speaks to Orca changes before 07.4 is built.
- *After 07.4:* read the new words for `identity.md` and `philosophy.md` (below), merge Apex's pull request and the small one in their own settings repository, run `plasma update` and `apex factory on`, and say yes to one or two issues. The owner watches these first threads. They do not count for the five. If the owner chose so, they also take the right to delete repositories from the GitHub login, when the live scripts of 07.4 have run.
- *After 07.5:* answer or drop each thread that waits in the middle of a build (the version of 07.4 counts it as an open run, so it would stop the update), then merge, `plasma update`, `apex factory on` (which now also brings it back with the machine), the yes to the issues for the five threads, and one restart of the computer during a thread. The issues are new ones, or open ones that the owner sends.
- *After 07.6, 07.7 and each step of 07.8 and 07.9:* merge and `plasma update`, and what that part's plan names. The plans of 07.6 to 07.9 say how each step is taken back.

**The stop after 07.5.** The owner sees what the factory did, and three things:
1. One table of all commands: move, join with another, or drop, with the reason. It also answers what is left of phase v2/02.
2. The detailed plans of 07.6 to 07.10, corrected with what was learned and checked again by a post-mortem.
3. The plan of the later part.

The lead writes the stage `phase-review` and then `planning` for it. The rest starts at the owner's word.

**What the owner confirms, and when**

| What | When | If the answer is no |
|---|---|---|
| One merge for each issue in a group, in place of one commit | before 07.4 | a group is not made: each issue gets its own pull request |
| The extra measures: at most three acts for a pull request, an unclear planted issue asks and a clear one does not, no thread without news. The weekly numbers are only looked at | before 07.5 | the proof prints them and does not fail on them |
| Whether Gemini reviews inside a thread. Its shell can reach the GitHub login; 07.3 tries what can be kept from it | before the first thread with nobody watching | Opus and Sonnet take the seats, and the record says so |
| Taking the right to delete repositories from the GitHub login (said yes on 2026-12-31; the owner does it, with the command the lead gives) | after 07.4, before the first thread with nobody watching | the login keeps it, and the guide says so |
| Which phase is "one phase of the owner". Without one ready, 07.7 to 07.10 stand for it | at the stop | the phase stays open until that phase is built |
| Three things that are dropped: the terminal a run moves itself into, the refusals of command names that are gone, `apex tags audit` | at the stop | they move like the rest. Until then they are left for last |
| The words of the two durable pages | before the merge after 07.4 | the owner gives their own |

The proposed words. In `identity.md`, for "Not a pipeline that turns issues into code with nobody watching": "Not a pipeline that builds whatever comes in. The factory builds only an issue the developer said yes to, and asks where the choice is theirs." In `philosophy.md`, for "Present, not autonomous": "Present where it counts. The developer decides what is built and every choice that is theirs. What has one right result may be built with nobody watching."

**Shapes weighed**
- *Who runs the steps of a thread.* Either one daemon that does everything in one process, or a daemon that decides who may run and starts one process, a **driver**, for each thread or part that is moving. The driver. It is started from the version folder that its thread began with, so an update cannot change it, and no second daemon is needed for old threads. The daemon can end and come back without touching it (tried on Windows on 2026-12-31: a driver went on after its daemon had ended). A fault in one thread cannot stop another. The price is one more Node process for each running thread.
- *Where a thread lives.* Either a database of events, or one small file for each thread with the list of events beside it. The file. One person's machine needs no database, and a page can still be built on the list, which has the form of Marshal Factory.
- *How a command reaches the daemon.* Either a local network port, or a folder where a command leaves a small file that the daemon takes. The folder. Nothing listens, nothing needs a password, and a request made while the daemon is off is still there when it comes back.
- *What a build writes.* Either a new form, or the run files that Python writes today (`state.json` and the step files). Today's. So the judging steps, the list, the cost, the close and the sidebar read a run of the new loop from its first day.

**One owner for each piece of state**

| State | Who writes it |
|---|---|
| Whether an issue may be taken | the owner, with the label on GitHub. The factory only takes `factory` off or changes it for `needs-choice` |
| A thread: its step, issues, version | its driver, while it holds the thread's lock. The daemon only when no driver holds it |
| What happened | the same, added to the thread's list of events |
| A run: workers, steps, result | the driver, in the run files of today |
| A request (stop, go on, an answer) | the command that was typed. The daemon or the driver removes it once done |
| Whether the factory of a project is on | the commands `on`, `off` and `stop` |
| The plan of a thread | its lead agent, in its own workspace. The driver copies it and never edits it |
| The settings | the project's settings file, written by Plasma |
| The rows of a phase's audit | the commands that write them today |

All files of the daemon are in `~/.apex-daemon/`, outside every project: `requests/`, and for each project `threads/<id>/` (kept) and `plans/<id>/` (removed when the thread ends). The folder must not be called `.apex`: Apex takes a path with `.apex` in it for a project's documents and looks for it in the main checkout (`plan_step.resolve`).

**The first contact with the real GitHub comes early.** The toy GitHub of the tests answers what the real one said: the lead records it on a private throwaway repository, before the wave whose task needs it (07.3, task 3, and 07.4, task 1). 07.3 ends with a plan made by hand that becomes a reviewed pull request there, 07.4 with the whole way from the label to the merge. The scripts make the repository in the owner's account and delete only what they made. Such a repository has no workflow of the review gate, so the record is judged there by the same rules, and the gate itself is first seen on the pull requests of this phase.

**The lead's own work, not a task**
- The two live scripts, `src/live/hand-plan.ts` after 07.3 and `src/live/real-thread.ts` after 07.4, before the part's report is judged. A builder has 90 minutes, and a whole thread with its review may need more. A fault that shows goes back with `apex wave run --part-dir <part> --fix`.
- The answers of the real GitHub, before the first wave of 07.3 and of 07.4. No builder makes a repository in the owner's account.
- Two trials during 07.1, written into `research/trials.md`: the Orca plugin that starts a `.ts` file with Node, and the results of trials 2 and 4 on macOS and Linux, which the checks print at the end of the part.
- After 07.2: the pull request in the owner's settings repository with `plugin_settings.apex.factory` for Plasma, which names the text check `python3 bin/plasma lint --issue {file}`.
- During 07.5: the pull request in Plasma that removes old versions (07.5, below T8).
- When the Apex pull request after 07.4 is merged, in the same hour: the two durable pages, and ADR 0002, 0004, 0007, 0008, 0025, 0029 and 0032, each with one sentence for the factory where it says otherwise. They are on the branch of the documents, so they cannot be in the pull request.
- A decision record for the lock through SQLite, and one for the daemon with its drivers.
- The README of Plasma says "works" for the factory only after the five threads.

**How each objection of the pre-mortem is answered**
1. *A thread stops at its first fix:* repaired in 07.1, task 6, where each judging step runs once on a temporary folder.
2. *No phase is named:* the owner names it at the stop. "Which loop builds what" is above.
3. *The proof of the gate can be empty:* the fourth criterion has its smallest numbers.
4. *Server and other machines:* the second, third and fourth criterion hold the server, a machine without Node and a repository with the old gate.
5. *A thread may not keep its version:* the driver and the texts come from the version folder. Only `apex base` and `apex scratch` follow the link, and a test holds their words (07.5, task 3).
6. *Strangers and other agents:* only people with write access are heard, and marked texts of Apex or a bot are passed over (07.4, tasks 1 and 7).
7. *Dropping was not agreed:* the table at the stop. Nothing is dropped before it.
8. *Two changed decisions:* the first is confirmed before 07.4. For the second, the gate's own code answers (07.4, task 4).
9. *Extra measures:* confirmed before 07.5. The three acts are counted for each pull request, and weekly numbers never hold the phase open.
10. *The page on what Apex is:* the words above.

**Gaps filled, for the post-mortem to check**
- *One daemon for a machine, one factory for a project.* The daemon leads threads of every project whose switch is on, and later the phases of any project.
- *Grouping is the lead's first answer.* The lead agent of a new thread gets all issues that are ready and takes the first one with those that share its cause. The others stay for the next thread. So no agent is needed only for sorting.
- *One issue is one task in a group.* So one merge brings it in and one takes it out. An issue that needs more than one task is not put in a group.
- *What comes in is checked before it is merged.* Every commit of a worker passes the search for secrets, and in a thread the search for forbidden paths, before it enters the thread's branch. So nothing unchecked can be pushed. The search uses `gitleaks`. Without that program nothing is built, and the message says so.
- *What counts as the gate's own.* The tag `area:gate` that the gate gives to a path, and `githooks/`. A `package.json` or a script that a check calls makes the pull request critical, so the owner merges it, but the factory may write it.
- *Each thread has its own sender in Orca:* one terminal in the home folder and one Orca run, made by its driver and kept in the thread's file. Orca's `run-use` binds one run to a terminal and lets go of all others, so one terminal for all threads could not take them up again after a restart.
- *Small plans are checked too,* only for a choice that is the owner's, by the role `review-verifier`, which is the cheaper model in the project's settings.
- *A default branch that is red before the thread began* is not the thread's fault. The thread waits, says so, and changes no label.
- *What an agent reports outside its task* is listed in the pull request and in `status`. The factory files no issue.
- *A question is the result of a turn.* An agent that waits inside Orca is told to decide alone when its leader's terminal is gone, and does so (`research/trials.md`, 7). So it ends its turn with the question and gets the answer as a follow-up (07.3, task 5).
- *A worker's question* goes to the thread's lead first. It answers what the factory may decide, and sends the rest to the owner at once.
- *A worker that waits for a permission* gets a no with a reason and goes on, since nobody is there to click.
- *Text on GitHub is checked first.* These repositories are public. A text that does not pass the project's check, or could not be checked, is not published, and the thread waits for the owner.
- *An update of Plasma or Apex* is refused while a step runs, so with two threads it will often be refused. `apex factory stop`, the update and `apex factory on` are the way through, with no work lost.
- *Messages of commits* are not read by the text check. The git hooks of a project read them, as Plasma's do, and a project without such hooks publishes what its agents wrote there.
- *What an agent of a thread can reach on GitHub.* Only the driver uses the owner's login: it reads the issues, pushes, opens the pull request and posts. An agent gets what it needs as files, and its workspace is prepared (07.3, task 4) so that `gh` and `git push` have no login there. Tried on 2026-12-31 in Orca on Windows with a Claude agent: reading, writing and a dry push were refused. It keeps an agent from using the login by accident or because a text told it to run a normal command. It is not a wall: the agent runs as the same user of the computer, and one that goes looking can get around it. A wall needs a user of its own or a sandbox of the system, which belongs to the server of the later part. A reviewer of another harness does not read these settings: what it can reach is tried in 07.3 and told, and whether it takes a seat in a thread is on the owner's list. So the rights of the login itself matter: whether it may delete repositories is on the owner's list, before the first thread with nobody watching.
- *Throwaway repositories.* The live scripts make one private repository in the owner's account and delete it. When the login may no longer delete, they keep one, empty it and use it again.
- *Default numbers:* at most 20 agents for a thread, and remarks wake a thread at most 3 times before it asks.

**What it costs.** A rough estimate, at the price list of the models. On 2026-12-31 the work of the week on the owner's PC came to about 1,685 USD while Orca showed 63% of the Claude week used, so 1% is about 27 USD. The 18 parts and phases with a cost record took 6 to 74 USD for one small task (half of them under 15) and 6 to 13 USD for each task of the two with five or six. The tasks here are larger, so 12 USD is taken as low and 30 to 40 as high.

| Part | Tasks | Share of a Claude week | Days of work |
|---|---|---|---|
| 07.1 | 7 | 3 to 8% | 1 to 2 |
| 07.2 | 4 | 2 to 4% | half to 1 |
| 07.3 | 7 | 4 to 11% | 1 to 3 |
| 07.4 | 8 | 4 to 12% | 1 to 3 |
| 07.5 | 8, and the one in Plasma | 4 to 12% | 1 to 2 |
| Together | 35 | 17 to 47% | 5 to 11, without the time a step waits for the owner |

**Measured, 07.1** (2026-12-31): seven tasks and 13 corrections took 12 USD of builders and two hours of runs, so less than half a percent of a Claude week, where 3 to 8% was estimated. Not in it: the lead, the planning, the councils and one Claude review. The whole week went from 63 to 66% between the estimate and the reviews, all chats together. So the estimate of the builders was far too high, and most of the cost is in thinking and checking. 07.2 to 07.5 are likely in the lower half of their ranges or under it; 07.3 has the largest tasks and is measured next.

How sure: that it is between these numbers, fairly; where between, not at all. No run of this size was measured, the share of the week need not follow the price list, and a part that goes back for repairs costs the most (the most expensive small task had eight runs). The table holds the tasks and their reviews only. The councils, the closes, the live scripts and the real threads come on top. The lead adds what was measured after each part. **The lead starts no new wave and no close above 85% of the week or 80% of the 5 hours;** what runs is finished. Subphases 6 to 10 get their estimate at the stop.

**UI.** None: the first version has no screen (`## Approved UI`). The sidebar's look does not change here. Only the program that gives it its data does.

## Rules for every task
Each part's plan points here.
- Never decide because nobody answers. When a message says that no one coordinates the run, or that you should decide yourself, do not decide: end your turn with the reply line `question` and the question in your report. The loop that builds 07.1 to 07.6 still has this fault (danitrrga/apex issue 139). So the lead does not close the terminal of a run while a worker has an open question, and after a run was cut it looks in the run's mail (`orca orchestration inbox --run <id> --full`; without `--full` a text is cut at 200 letters) for "No one coordinates Run". Each report that came after it is read for a choice under `assumptions`, and a choice that was the lead's or the owner's is asked again before the work is merged.
- Read `context.md` and the `AGENTS.md` of the repository first. The maps `research/ts-1` to `ts-6` and `research/trials.md` are the evidence. Read the one your task names.
- TypeScript that Node 24.12 runs as it is: no `enum`, no parameter properties, `import type` for types, `.ts` in every import, only `node:` and relative imports. What only Node has stays in `src/system/`.
- A component takes typed values and gives typed values. It does not print and does not end the program. A command reads its arguments, calls one component, prints, and picks the exit code.
- One place for each thing outside: programs are started in `src/system/`, Orca is called in `src/orca/`, GitHub in `src/github/`.
- A command that moves keeps its words, its output and its exit codes. Map `ts-3`, section 3, and `ts-1`, section 3, list who reads them.
- Free text goes to a program in a file, never inside a command line. Text from an issue, a comment or an agent is data, and a brief says so.
- Tests: a test shows a real failure or a contract, never the wording of a text. What a type or `src/test/source.test.ts` can forbid is no test. Logic is tested in memory, with a clock, an Orca and a GitHub that are given to it. A real repository is made only where git or the system is the point. No test waits for a clock, except for signals and locks. Rules with many cases are one table. A test sets its state directly and runs no build to get there. Looking at zero is a failure.
- No test reads the real home, the real Orca or the real GitHub. The daemon's home is the folder in `APEX_DAEMON_HOME`. What is in `src/live/` speaks to the real programs and is run by hand, never by the checks.
- On the owner's PC run only the quick, single test files, each under 30 seconds. The whole suites run in the checks on GitHub.
- Code or text taken word for word gets `copied-from:` and a line in `NOTICE`, code that was rewritten `referent:`.

## Size
Big and 11 parts, as `premortem.md` says: ten subphases with a folder each, and the later part, which has no folder yet because it is planned after the first version works. This file lists ten tasks, over the band of eight, because each one stands for a whole subphase and the lint reads only the folders that a task names. The owner set these ten and their order.

One agent here because the parts run one after the other. Each part's plan says how many run side by side, and the project's own limit of two at once still holds.
