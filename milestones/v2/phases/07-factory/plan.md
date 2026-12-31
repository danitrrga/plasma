---
{
  "size": {"tag": "big", "parts": 4, "agents": 1},
  "criteria": [
    {"id": "C1", "text": "Five real threads in Plasma end merged. At least one holds several issues, at least one stopped to ask the owner, and the owner repaired nothing in any of them.", "measure": "`node factory/live/proof.ts --repo <owner/name>` of the installed Apex exits 0. It reads GitHub and the event lists and prints one row for each thread. It exits 1 with fewer than 5 merged threads, with none of 2 or more issues, with none that asked, or with a commit in a pull request that the factory did not make."},
    {"id": "C2", "text": "It runs with nobody watching: no step of the five threads was started by hand, it comes back after the machine restarts, it starts nothing under the reserve, one switch stops everything, and an update during a thread breaks nothing.", "measure": "The same command counts the steps whose source is not the daemon (0 wanted) and looks for one restart of the machine inside a thread. `node --test factory/test/unattended.test.ts` exits 0 on Windows and Linux with a case for each of the reserve, the switch, the restart and the update."},
    {"id": "C3", "text": "It fits with what is already there: Orca, GitHub's review gate, the normal runs of Apex, and the update of Plasma.", "measure": "Each of the five pull requests has a green `Review gate` or its `owner merges`, read by the same command. The whole suite of Apex and the whole suite of Plasma are green in the checks of the two pull requests. Before they are merged, `node factory/live/real-thread.ts` ended well once on the real GitHub. After it, `plasma update` with a step running exits 1 and names the thread, and `plasma doctor plasma` prints PASS for `agents md`."},
    {"id": "C4", "text": "It never changes what judges its own work, and it never takes an issue without the owner's word.", "measure": "`node --test factory/test/protected.test.ts factory/test/intake.test.ts` exits 0: a plan and a diff that touch a path which the gate itself calls `area:gate`, or `githooks/`, are refused, and so is an issue without `factory` or one that was edited after it. One case is a path that only the gate's own code finds, `tests/fixtures/toy-gate/.github/workflows/review-gate.yml`."},
    {"id": "C5", "text": "The owner understands what the factory wants from them without reading code: each question has its options and what each one means, and each pull request says what was wrong and what was done.", "measure": "The owner answers the question of the thread that asked, and reads the five pull requests. They say for each whether it was clear. One `no` fails this. A chat that has only the guide's section for a bot finds the open question and passes on their answer."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "subphase": "07.1-daemon-and-build-loop",
      "type": "feature",
      "wave": 1,
      "files": ["factory/", "lib/apex/commands/factory.py", "lib/apex/routes.py", "docs/agent-guide.md", "tests/test_factory.py", "tests/test_factory_cli.py", ".github/"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/loop.test.ts", "measures": "a plan in a temporary folder goes through its waves, the checks, the review and the fix rounds to a pull request, against a toy Orca and a toy GitHub", "red": "with the call that starts a worker repeated after a lost answer: `workers started for unit T1 = 2, want 1`"}
      ],
      "size": "big",
      "ui": false,
      "review": "blocking"
    },
    {
      "id": "T2",
      "part": 2,
      "subphase": "07.2-issue-to-pull-request",
      "type": "feature",
      "wave": 2,
      "files": ["factory/", "lib/apex/config.py", "lib/apex/commands/factory.py", "docs/agent-guide.md", "skills/execute/SKILL.md", "playbooks/", "AGENTS.md"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "node --test factory/test/whole.test.ts", "measures": "a labelled issue becomes a pull request, or a question on the issue, with nobody starting a step", "red": "with the question left out of the steps: `thread asked = false, want true`, and the thread builds a choice that is the owner's"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T3",
      "part": 3,
      "subphase": "07.3-plasma-side",
      "type": "feature",
      "wave": 3,
      "files": ["plasma/plugins.py", "plasma/lib.py", "AGENTS.md", "README.md", "docs/agent-guide.md", "tests/"],
      "depends_on": ["T2"],
      "tests": [
        {"run": "python3 tests/test_plugins.py", "measures": "the factory's settings of a project reach the file Apex reads, and an unused version of a plugin is removed while one in use stays", "red": "on today's code: `factory of the written file = {'ui_bugs': False}, want the table of the project's plugin_settings`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T4",
      "part": 4,
      "subphase": "07.4-nobody-watching",
      "type": "feature",
      "wave": 4,
      "files": ["factory/", "lib/apex/execute/run.py", "lib/apex/config.py", "lib/apex/commands/factory.py", "docs/agent-guide.md", "README.md"],
      "depends_on": ["T3"],
      "tests": [
        {"run": "node --test factory/test/unattended.test.ts", "measures": "the reserve, the switch, the restart and the update, each during a thread", "red": "with the version read from the installed folder instead of from the thread: `version of the step after the update = b, want a`"}
      ],
      "size": "big",
      "ui": false,
      "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "Reading a phase folder in the new build loop, and moving normal Apex to it", "why": "It is the next phase (danitrrga/apex issue 137). The loop has one place where a plan comes in, so that phase adds a second reader there."},
    {"what": "The full rewrite of Apex in TypeScript", "why": "It comes after this phase closes, and the owner arranges it with the main agent. Here only the build loop for threads is written in TypeScript."},
    {"what": "The measure of success in every discuss", "why": "danitrrga/apex issue 136. Here only the factory itself asks for a goal that can be measured before large work."},
    {"what": "A web page, a database and a network port", "why": "The owner wants the page later. The list of events in files is what a page would read. The page is what would bring a port."},
    {"what": "A lock against a second factory on another machine", "why": "The owner decided on one factory for each project, and the guide says so. Two pull requests for one issue would bring the lock."},
    {"what": "A limit of money or of threads in a day", "why": "The owner passed over both. The reserve of the Claude limits is the brake."},
    {"what": "Coming back by itself on macOS", "why": "Plasma's timers for macOS wait in phase 11. The daemon runs there when it is started by hand."},
    {"what": "A change in `plasma prune` for the workspaces of threads", "why": "It already keeps a workspace with a live worker, and the chat of a thread is one until the thread ends. A thread that loses its workspace would bring it."},
    {"what": "Support for more than Orca", "why": "All calls to Orca are in one file. T3 Code is a study of its own (danitrrga/apex issue 138)."}
  ],
  "later": [
    {"what": "The later part of this phase: pictures of before and after, the factory on a server with the bot, several open pull requests in one thread", "why": "The owner wants it after the first version works. It is planned with what the five threads taught, as a new part of this phase."},
    {"what": "The other settings an earlier factory left in Plasma: `ui_image`, `critique_rounds_unattended`, `default_cap.unattended`", "why": "Nothing reads them, but `ui_image` belongs to the pictures of the later part, which decides whether it goes."},
    {"what": "The page `commands.md` of Apex's website does not list `apex factory`", "why": "It is generated from texts that are not in this repository, so a hand edit would be lost. The guide has the commands. It goes in when the page is generated again."}
  ]
}
---

## Goal
Small work piles up as issues, because the owner has to start and follow each one. After this phase they say yes once, with the label `factory`, and get back a finished pull request or a clear question. A program that stays on takes the issue, plans it, builds it with agents, has it reviewed and opens the pull request, also when nobody is at the machine.

## Approach
Four parts. Each one works on its own when it is done:

1. **The daemon and the build loop** (Apex). A plan written by hand in a temporary folder becomes a pull request. Decisions: "One build loop for everything", "A daemon in TypeScript", "Orca runs the agents first".
2. **From an issue to a pull request or a question** (Apex). Labels, grouping, planning, the second agent that checks the plan, asking, answering, remarks. Decisions: what the factory takes, the grouping, "When the owner decides first", "Labels open the door", "Agents suggest", "Merging follows the review gate", "What one sees".
3. **The Plasma side** (Plasma). The settings reach Apex, the old switches go, old versions of a plugin are cleaned, and the rule about who may start work gets its exception. Decisions: "Plasma first", "An update never touches the version that is running".
4. **Nobody watching** (Apex). The reserve, the switches, coming back with the machine, updates beside a running thread, what a bot reads, and the proof. Decisions: "It must also run on servers", "It starts soon after the label", "An update never touches the version that is running".

**Which repository.** The plan files are here. The code of parts 1, 2 and 4 is in Apex's own repository, and part 3 is in Plasma's. The plans carry no `repo` key, because Apex has its own `.claude/apex.json` and `project.repos` of Plasma does not name it. So the lead makes the phase branch in both repositories, and starts the runs of parts 1, 2 and 4 from a worktree of Apex with the full path of the part's folder here. Phase 20 ran its second part this way. File names in those three plans are paths of Apex's repository.

**Shapes weighed**
- *Where a thread lives.* Either a database of events from which every state is worked out, as in Marshal Factory, or one small file for each thread with the list of events beside it. The second. One person's machine needs no database, the file can be read with any editor, and the list has Marshal's form, so a page can still be built on it.
- *How a command reaches the daemon.* Either a local network port, or a folder where a command leaves a small file that the daemon takes. The folder. Nothing listens, nothing needs a password, and a request made while the daemon is off is still there when it comes back.
- *Who decides the next step.* Either a lead agent that drives the thread, which the owner turned down, or one function that takes the thread and the facts and names the next step. The function. It changes nothing itself, so every rule can be tested without Orca or GitHub.

**One owner for each piece of state**

| State | Who writes it |
|---|---|
| Whether an issue may be taken | the owner, with the label on GitHub. The factory only takes `factory` off or changes it for `needs-choice` |
| A thread: its step, issues, workers, version | the daemon, in the thread's file |
| What happened | the daemon, added to the thread's list of events |
| A request (stop, go on, an answer) | the command that was typed. The daemon removes it once done |
| Whether the factory is on | the commands `on`, `off` and `stop` |
| The plan | the thread's lead agent, in its own workspace. The daemon copies it and never edits it |
| The settings | the project's settings file, written by Plasma |

All of the factory's files are in `~/.apex/factory/<owner>-<repository>/`, outside every project.

**The owner's steps, each on a part boundary**
- *Between parts 1 and 2:* restart Orca once while the live script of part 1 waits for it. One program leading two runs was tried on 2026-12-31. After a restart of Orca it was not, and everything later stands on it. A restart ends the open chats, so only the owner can choose the moment. If it fails, the way the daemon speaks to Orca changes before part 2 is built. One of the two toy threads has a lead with an open question at that moment, so the restart also shows whether the owner can still answer in its chat.
- *After part 4, before the later part:*
  1. Merge the pull request of Plasma and then the one of Apex. Both are critical, because they change checks, the tags or `plasma/lib.py`.
  2. Merge the small change in their own settings repository that names the text check. The lead has written it by then.
  3. Run `plasma update`, then `apex factory on`.
  4. Say yes to the issues for the five threads.
  5. Restart the computer once during a thread.
- Nothing is needed from the owner before part 1.

**The phase stays open after part 4.** Its two pull requests are opened and merged then, since the five threads need the installed version. The stage does not move to `closed`: the later part is planned next, and the phase closes after it.

**The closes.** There are two pull requests, and each gets the folder of one part, never the phase's. With the phase's folder the reviewer would be asked every criterion, also those of the other repository and of the five threads, which cannot be true yet. Both closes start after part 4:

| Pull request | Started from | Command | What its reviewer is asked |
|---|---|---|---|
| Plasma | Plasma's worktree of the phase | `apex wave close --phase <full path of 07.3-plasma-side> --pr N` | the criteria of 07.3 |
| Apex | Apex's worktree of the phase | `apex wave close --phase <full path of 07.4-nobody-watching> --pr N` | the criteria of 07.4. The review still reads the whole diff, parts 1 and 2 with it |

- *The criteria of 07.1 and 07.2.* Before Apex's close the lead starts one fresh `apex:reviewer` at the last commit. It answers those two lists, one line of evidence for each, and reads both plans. A `no` is repaired with `apex wave run --part-dir <07.4> --fix`, and asked again. Only then the close runs.
- *The criteria of this file.* The fourth is answered with those two lists. The first, second, third and fifth wait for the owner's steps after part 4. The lead checks them then, with the proof script and the owner's answers, and no reviewer is asked. The bodies of both pull requests say that they are open.
- No criterion of a part waits for a merge.

**The first contact with the real GitHub comes before the merge.** The toy GitHub of the tests answers what the real one said: a script records the answers on a private throwaway repository (07.1, task 3). At the end of part 2 one whole thread runs on such a repository, from the label to the merged pull request, with one question on the way (07.2, task 8). The script makes the repository in the owner's account and deletes it at the end, and it can delete only what it made itself. What this does not show is the workflow of the review gate, which such a repository does not have. The record is judged there by the same rules, and the gate itself is seen on the two pull requests of this phase.

**The lead's own work, not a task**
- The setting of the text check: a pull request in the owner's settings repository, `text_check` for the project Plasma with the command `python3 bin/plasma lint --issue {file}`. It is written after part 3 and before the owner's steps.
- When the two pull requests are merged, in the same hour: ADR 0029 (an issue has labels now, and the three of the factory), ADR 0004 (Apex's work ends at the pull request, but the factory follows its own to the end) and `durable/philosophy.md` (the pause of the factory is over). They are documents on a branch of their own, so they cannot be in the pull requests. They do not wait for the close of the phase.

**How each reason of the pre-mortem is answered**
1. Success with half of the phase missing: C2 and C3 cover the restart, the reserve, the switch, the update, Orca, GitHub and normal Apex. The server is in the later part.
2. No work for the five threads: they come from new issues, or from open ones the owner sends (`context.md`). It is the fourth step above.
3. The largest work rests on a question: the owner has now seen its size and said "keep the rewrite in typescript". The loop here is for threads only.
4. Work that is not needed: the phase folder and the discuss are in `not_built`.
5. Agents without a terminal: tried with two runs, and the restart is the first owner's step.
6. Another agent's comment taken for the owner's: a comment never counts as a yes (07.2, tasks 2 and 6).
7. The list of what it must never change: asked of the same code that the gate uses (07.2, task 4).
8. An update of Plasma during a thread: `context.md` now says that a thread may end with a newer Plasma. The update refuses while a step runs (07.4, task 4).

**Gaps filled, for the post-mortem to check**
- *What counts as the gate's own.* The tag that the gate gives to a path. A `package.json` or a script that a check calls has no such tag. It makes the pull request critical, so the owner merges it, but the factory may write it.
- *Who answers in a thread's chat.* The lead agent of the thread, the one that made the plan. When the owner writes there, that agent hands the words to the daemon with a command. So the daemon never reads chats.
- *A worker's question* goes to that lead first. It answers what the factory may decide, and sends the rest to the owner at once.
- *A worker that waits for a permission* gets a no with a reason and goes on, since nobody is there to click. Orca has a command for this.
- *Text on GitHub is checked first.* These repositories are public, and nobody reads a text before it is out. A setting names the project's own check (for Plasma, `plasma lint --issue`). A text that does not pass, or that could not be checked, is not published, and the thread waits for the owner. Where no check is set, `apex factory status` says so.
- *Only people with write access are heard.* A comment of anybody else is not given to an agent.
- *Coming back* is one timer that starts the daemon when it is not running, so it covers a crash as well as a restart.
- *An update with two threads running* will often be refused. `apex factory stop`, the update and `apex factory on` are the way through, with no work lost.

**Tests.** On the owner's Windows PC only quick, single test files are run. The whole suites run in the checks on GitHub, on Windows and Linux.

**UI.** None: the first version has no screen (`## Approved UI`).

## Size
Big and four parts, as `premortem.md` says, but its fourth part is not the same one. The pre-mortem counted the later part as the fourth. `context.md` says that part is planned only after the first version works, so it has no folder yet and stands in `later`. The fourth place is taken by the Plasma side, which the pre-mortem did not count: a part works in one repository, and Plasma holds the settings, the update and the rule about who may start work.

One agent here because the parts run one after the other. Each part's plan says how many run side by side, and the project's own limit of two at once still holds.
