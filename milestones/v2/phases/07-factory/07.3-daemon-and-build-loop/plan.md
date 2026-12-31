---
{
  "size": {"tag": "big", "parts": 1, "agents": 2},
  "criteria": [
    {"id": "C1", "text": "A plan written by hand in a temporary folder becomes a reviewed pull request on the real GitHub, with no phase folder, no chat that leads it and no terminal tab in a workspace.", "measure": "`node src/live/hand-plan.ts` ends with `reviewed` on a private throwaway repository: the pull request is open, its checks are green, and `apex tags record --check` accepts the record that was posted. It lists the terminals it saw in the workspaces that the run made: only the agents' own. With `--restart`, the owner's step after this part, two threads go on after Orca restarted, the builder whose turn had ended with a question gets the answer, and no agent chose by itself."},
    {"id": "C2", "text": "A driver or a daemon that is killed at any moment goes on where it was: no worker is started twice, no commit is lost, no pull request is opened twice.", "measure": "The group `cut` of `node src/test/run.ts loop` ends the driver after each step and starts it again, for a thread and for a part of a phase. Workers, commits, pull requests and rounds of fixes are counted against a run that was not cut. One more or one less of any fails it."},
    {"id": "C3", "text": "The rules that the Python loop learned about Orca and Windows hold in the new one.", "measure": "`node src/test/run.ts orca runfiles worktrees prompt workers loop` exits 0 with one case for each row number that the tasks below name, and prints the numbers. A number without a case fails it."},
    {"id": "C4", "text": "Normal Apex works as before, and today's commands and the sidebar can read a run of the new loop.", "measure": "The case `read by today's commands` of the loop's test asks today's commands about a finished run of the new loop: `apex wave list --json` names its workers and its end, `apex wave --run` its gate and rounds, and for a part of a phase `apex wave cost` its workers and `apex panel` the run. Apex's whole suite is green in the checks."},
    {"id": "C5", "text": "Nothing with a secret in it reaches a branch that is pushed.", "measure": "`node src/test/run.ts admit` exits 0: a worker's commit with a planted key is not merged, also when a later commit takes it out again. Without the search program no build starts and the message names it."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 3,
      "type": "feature",
      "wave": 1,
      "files": ["src/orca/host.ts", "src/orca/orca.ts", "src/test/orca.test.ts", "src/test/toys/orca.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts orca", "measures": "each rule about calls to Orca, against answers that the real one gave", "red": "with a new number for the call that is made again after a time-out: `workers started = 2, want 1`; with a release before the stop: `dispatch_inactive`; with the session's variables kept: `the call carried ORCA_AGENT_SESSION_ID`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T2",
      "part": 3,
      "type": "feature",
      "wave": 1,
      "files": ["src/daemon/store.ts", "src/build/runfiles.ts", "src/core/apex-folder.ts", "src/system/processes.ts", "src/test/store.test.ts", "src/test/runfiles.test.ts", "src/test/system/processes.test.ts", "src/test/source.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts store runfiles", "measures": "a thread's file and its events, and that the run files are the ones Python reads", "red": "with no key on an event: `events = 2, want 1`; with the lock of the branch not taken: `apex wave list = dead, want alive`; with a key of today's file left out: `keys not written: fallback`"},
        {"run": "node src/test/run.ts source", "measures": "that a word of git counts only where git is run", "red": "on the code of 07.1: `src/build/x.ts:1: merges without a row in the table` for `['wave', 'merge']`; with every word before it taken as an excuse: `gh pr merge = found nothing, want src/build/x.ts:1`"},
        {"run": "node src/test/run.ts processes", "measures": "a step that lives on when the program that started it is killed, with its output in files", "red": "with the step started by `run`: `output after its parent was killed = nothing, want its last line`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T3",
      "part": 3,
      "type": "feature",
      "wave": 3,
      "files": ["src/github/github.ts", "src/test/github.test.ts", "src/test/toys/github.ts", "src/live/repository.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts github", "measures": "finding the pull request of a branch, in the form that the real GitHub answers, and which repository the live scripts may delete", "red": "with closed ones counted too: `pull request of the branch = the closed one, want the open one`; with the name not compared with the one that was made: `delete of another repository = sent, want refused`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T4",
      "part": 3,
      "type": "feature",
      "wave": 2,
      "files": ["src/build/worktrees.ts", "src/build/prompt.ts", "src/build/guard.ts", "src/test/worktrees.test.ts", "src/test/prompt.test.ts"],
      "depends_on": ["T1", "T2"],
      "tests": [
        {"run": "node src/test/run.ts worktrees prompt", "measures": "a worktree that is made, prepared and removed without losing work, the text a worker is started with, and a worker that changed the shared git setup", "red": "with the removal forced: `the commit only this branch had is gone`; without the exclude line: `git status in the worktree = ?? .claude/settings.local.json, want empty`; with the agent's text read through the link: `text of version b, want a`; with the settings of a thread's agent left out: `GH_TOKEN in its workspace = unset, want none`; with the shared git setup not compared: `changes told = 0, want core.hooksPath`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T5",
      "part": 3,
      "type": "feature",
      "wave": 3,
      "files": ["src/build/workers.ts", "src/test/workers.test.ts"],
      "depends_on": ["T4"],
      "tests": [
        {"run": "node src/test/run.ts workers", "measures": "the life of a worker: done, failed, silent, asking, past its time, sent back once, taken up again after a cut, and stopped with its work kept", "red": "with a result taken that came after Orca had said that nobody coordinates: `worker that chose alone = done, want sent back`; with a question judged like a finished task: `reviewer with a question = failed, want asking`; with the last line read at once: `reply line missing, want done`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T6",
      "part": 3,
      "type": "feature",
      "wave": 4,
      "files": ["src/build/loop.ts", "src/build/steps.ts", "src/test/loop.test.ts", "src/test/toys/steps.ts"],
      "depends_on": ["T3", "T5", "T8"],
      "tests": [
        {"run": "node src/test/run.ts loop", "measures": "a build and a review from a plan to the posted record, with a conflict, a red check, a finding to fix, the last round used up, and a cut after each step", "red": "with the step written down after it was done and not before: `rounds used after the cut = 2, want 1` and `workers started = 2, want 1`; with a cut merge left as it is: `exit of the next merge = 2, want 0`; without the limit of rounds: `fix rounds = 4, want stopped at 3`; with the names of the workers left out of `state.json`: `apex wave list --json names 0 workers, want 3`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T7",
      "part": 3,
      "type": "feature",
      "wave": 5,
      "files": ["src/daemon/daemon.ts", "src/daemon/requests.ts", "src/daemon/driver.ts", "src/commands/daemon.ts", "src/commands/factory.ts", "src/main.ts", "src/test/daemon.test.ts", "lib/apex/routes.py", "docs/agent-guide.md", "plasma-plugin.json"],
      "depends_on": ["T6"],
      "tests": [
        {"run": "node src/test/run.ts daemon", "measures": "the daemon takes a request, starts one driver for each thread, leaves a living driver alone when it comes back, and a second daemon ends at once", "red": "with a driver that waits for a held lock in place of ending: `thread led again after its end = 1, want 0`; with a driver that is not started apart, and the daemon ended with all that it started: `thread after the daemon was killed = stopped, want running`; with the request removed before its event is written: `requests after the cut = 0, want 1`; with an answer not handed on: `thread after its answer = waiting, want running`"}
      ],
      "size": "normal",
      "ui": false,
      "review": "blocking"
    },
    {
      "id": "T8",
      "part": 3,
      "type": "feature",
      "wave": 2,
      "files": ["src/build/admit.ts", "src/test/admit.test.ts", ".github/workflows/checks.yml"],
      "depends_on": ["T2"],
      "tests": [
        {"run": "node src/test/run.ts admit", "measures": "what may enter the branch that is pushed", "red": "with only the last commit searched: `a key that a later commit removed = merged, want refused`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T9",
      "part": 3,
      "type": "feature",
      "wave": 6,
      "files": ["src/live/hand-plan.ts", "src/test/hand-plan.test.ts"],
      "depends_on": ["T7"],
      "tests": [
        {"run": "node src/test/run.ts hand-plan", "measures": "the live script against the toys: two threads that end, one agent that chose by itself, and what is left when it fails", "red": "with the check for an agent that chose left out: `script with an agent that chose = exit 0, want 1`; with the removal only at the good end: `repositories left = 1, want 0`; with the terminals not looked at: `script with a tab of its own in a workspace = exit 0, want 1`"}
      ],
      "size": "normal",
      "ui": false,
      "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "The judging steps in TypeScript", "why": "`apex wave new`, `report`, `merge`, `review`, `findings`, `fix` and `close` are called as they are, so there is never a second copy. Each moves in 07.7 behind the same words."},
    {"what": "The commands of the owner's phases on the new loop", "why": "They move in 07.6, after the five threads. The loop itself takes a part of a phase from now on, and a test holds that."},
    {"what": "CI after each wave of a thread", "why": "A thread is small, at most about 500 lines. The checks at the end are enough until threads are seen to lose time there. 07.6 brings it for phases."},
    {"what": "A run that moves itself into a terminal, and pausing by a signal", "why": "They serve a run that lives in a terminal. A driver has none, and `stop` pauses it."},
    {"what": "The reader of the sidebar's data in TypeScript", "why": "It does nothing for the factory. The sidebar's own phase (danitrrga/apex, v1/02) writes it now, over the run files of today."},
    {"what": "Threads in the sidebar", "why": "The sidebar's own phase (danitrrga/apex, v1/02) decides what it shows. The run files are the ones it reads today."},
    {"what": "Reading the checks and the gate of a pull request", "why": "`wave merge --final` waits for the checks, and `apex pr` reads both well. It moves in 07.7."},
    {"what": "Cutting a judging step when somebody stops a thread", "why": "On Windows only the first program would end, and its checks would go on writing. `stop` ends the agents at once and lets the step end."}
  ],
  "later": []
}
---

## Goal
A plan in a temporary folder becomes a reviewed pull request, led by a program that can be stopped and started at any moment. Nothing here reads an issue yet: that is the next part. This one proves the piece that everything else stands on, first alone and then once on the real GitHub.

## Approach
Read `## Rules for every task` and `**Shapes weighed**` in the phase's `plan.md` first, then map `ts-1`. Its table "Rules learnt about Orca and Windows" has 52 numbered rules with their place in Python and their test. Each task below names the numbers it owes.

First the two pieces that do not know each other: Orca and the files on disk. Then the worktrees, beside the search for secrets. Then the life of a worker, beside the lookup on GitHub, the loop, the daemon with its commands, and last the live script. The council asked for this order (`research/council.md`): each task finds what it needs already written.

No wave has more than two tasks, because another phase builds on the same computer at the same time.

Rules of `ts-1` that no task below names: 40 and 43 are in `src/system/` since 07.1. 41, 42 and 49 to 51 are about the checks, which stay in Python until 07.7.

**Driving and judging.** The new code drives: it starts agents, waits, asks, and knows which step is next. Judging stays with today's `apex wave` steps, which are asked as commands and print JSON:

| The loop needs | It asks |
|---|---|
| the tasks, waves, models and briefs | `wave new`, with `--from close` for a review |
| is this report good | `wave report` |
| merge a wave, run the checks, push, wait for CI | `wave merge`, with `--final` for the last |
| who reviews, what the reviewers found | `wave review`, `wave findings` |
| may this be fixed once more | `wave fix`, with `--mechanical` for a conflict or a red check |
| the record, the labels | `wave close --reuse --no-arm --pr N` |

**Two entries.** `build` goes from the plan, or from findings to repair, to a green gate. `review` goes from there to the posted record. A thread is one build and one review. A phase is several builds and one review. Both write the run files of today.

### T1: the one folder that talks to Orca
- `host.ts` is the list of what the rest may ask of a program that runs agents, and nothing more: is it there, and if not, what is missing; the words that tell an agent how it finishes and how it asks; make and remove a workspace; the terminals that a workspace has; start a worker; look at it; read its last text; send it a message; read and answer questions; say no to a permission; stop and release it; which workers of a run exist; all questions of a run, answered or not (in Orca `inbox --run <id> --full` with a limit named; a full page means "not known", never "no question"); the lines of a transcript that are not the agent's own; how much of the limits is used (07.5 fills that in). No word of Orca's own leaves this folder.
- For a chat it says one of three things: it is there, it was opened again, or it is a new one. The caller must know the third, to give it the brief again.
- Each thread has one Orca run and one sender for it, a terminal in the home folder that its driver makes. Its lead, its second agent and its workers are all in that run. Both names are one field `host` in the thread's file, which only `host.ts` reads. In `state.json` they stay under the names of today, `orca_run` and `terminal`, because `apex wave list --json` gives `orca_run` to the sidebar. The new loop does not read them there. When the terminal is gone, the driver makes a new one and takes the run up with `run-use`. That command lets go of every other run of the same terminal, so a sender is never shared between threads. For a part of a phase it is the same, one run and one sender.
- A start and a follow-up carry a number of their own, `--retry-request <uuid>`, which the caller saved before. After a lost answer the same call is made with the same number, and Orca gives the first result again (`research/trials.md`, 11). That is how rule 5 is kept: a start is never made again with another number. After a cut of the driver the list of the run's workers is asked first, and the call follows only when the agent is not in it.
- A sender is closed only when no agent of its run is live.
- A missing `orca` program is a fault that passes, like a dead one (rule 8): when Orca updates itself there is none for a minute or more (`research/trials.md`, 10). Only `is it there` says it at once.
- Rules 1 to 13, 15 to 17, 22 and 31, with rule 10 changed: the sender is in the home folder. Of rule 2 only the limit of 120 s stays: a driver has no terminal, so no Ctrl-C reaches it. Rules 13, 16 and 17 are here only for a worker that asks through Orca all the same (task T5).
- The last line of an agent has one form everywhere: `<word> <path>`, with `commits=<n>` after it or not. The lead's `done` and `question` in 07.4 are read by the same reader.
- `toys/orca.ts` is an Orca in memory with a clock that the test moves. It refuses what `tests/fake_orca.py` refuses, which was made from what the real one said. When a terminal is closed, it does what trial 7 saw: each worker of that run that waits for an answer gets "No one coordinates Run ... now, so no one will read your question. Decide it yourself and say what you chose when you report."

Done when the test passes on both systems.

### T2: what is on disk
- `store.ts`: for each thread `thread.json`, written whole beside and renamed, with `schema: 1`, and `events.jsonl`, only ever added to. An event has the fields of Marshal Factory: `seq`, `stream`, `stream_version`, `type`, `version`, `source`, `idempotency_key`, `payload`, `created_at`. An event whose key is there already is not added again.
- `runfiles.ts` writes `state.json`, in the folder where Python keeps it, with the lock of the branch held by the driver. It has every key that `run.py` writes, not only those in map `ts-1`: `close`, `report`, `cost`, `facts` and the sidebar read `args.from`, `args.base`, `args.models`, `args.agents`, `args.checkout`, `fallback`, `worktrees`, and of each worker `attempt` and `report`. The test compares the keys with a finished run of Python. The step files are written by the judging commands themselves. This file only reads them.
- While a thread waits for somebody, its run is `needs-owner` with `result` empty, and `active` again when it goes on. That state exists: today's commands take it for a run that has ended, and not for one that died.
- `src/core/apex-folder.ts` is the one place that asks git for Apex's folder in `.git` (`--git-common-dir`), as `config.apex_dir` is in Python. It also gives the common git folder, so that T4 asks for neither. This task adds that row to the table of `source.test.ts`.
- In `source.test.ts` a word such as `merge` passes when the first word of its list is `wave` or `remote`, and `merge` followed by `--abort` passes. `gh pr merge` does not.
- `processes.ts` gets a second start apart, for a step of T6: the program lives on when its parent is killed, writes its output and its errors into two files that the caller names, and the caller gets its number and later its exit code. `run` does not do this: on Windows what it started ends with it, and only the checks that the step had started go on.
- All files of the daemon are in `~/.apex-daemon/`, or in the folder that `APEX_DAEMON_HOME` names: `requests/`, and for each project `threads/<id>/` (kept) and `plans/<id>/` (removed when the thread ends). A project's folder has the name of its main checkout with a short number made from its whole path. `store.ts` is the one place that knows this layout, and T7 asks it.
- Rule 44. Rules 45 and 46 are in `src/system/` already: use them.

Done when a toy run written here is listed as alive by `apex wave list`, and as dead after its writer was killed.

### T3: GitHub
- `github.ts`, through `gh`. This part needs one thing of it: the open pull request of a branch. `wave merge --final` opens it as a draft, after it looked for one, and waits for its checks. It stays a draft in this part. What the factory writes on GitHub comes in 07.4, with its first caller.
- `src/live/repository.ts` makes a private repository `apex-live-<random>` in the account that is signed in and deletes it. It writes down the name it made and deletes that one only. The local clone goes in `apex-live-<random>/toy-repo`, the form of name that `plasma prune` already cleans out of Orca.
- The call is `gh pr list --head <branch> --state open --json number,url,state,isDraft,headRefName,headRefOid,baseRefName`. An empty list is the answer for no pull request.
- `toys/github.ts` is a GitHub in memory that keeps what was written to it. The form of each answer comes from `github-answers.json`. A call that is not in it fails the test, so no answer is guessed.
- The lead wrote that file before the first wave from what the real GitHub answered, with names, numbers of accounts and addresses replaced, and `plasma lint` passes on it. No builder makes a repository.

Done when the test passes on both systems.

### T4: a worker's place and its text
- `worktrees.ts` makes a worktree through Orca, prepares it as `prepare_worker` and `_lean` of `lib/apex/execute/orca.py` do, and removes it only when it is clean and merged.
- `prompt.ts` writes the text a worker is started with, as `Run.spec` in `lib/apex/execute/run.py` does: the text of its role, its brief, what an earlier attempt left, earlier answers. The text of the role comes from the version folder of the driver, never through the link. The caller can add a text of its own that every worker gets. The factory uses it for its rule about being blocked (07.4).
- The text says how a question is asked, for each role but the verifier, in place of `ASK` of `run.py`: write the question in `report.json`, finish as for a done task, and end the turn with the reply line `question <path> commits=<n>`. The answer comes as a message in the same session. How an agent finishes, and which way of asking it leaves alone, comes from the host (T1). For Orca that is `worker_done`, and not the `ask` command of its preamble. It also says: never decide because nobody coordinates or nobody answers. End the turn with the question then too.
- `guard.ts` compares the shared git setup before and after, and what a reading seat left behind.
- `mainCheckout` (where the settings are) and `repoCheckout` (where the work is) are two names from the start, as in `run.py`. A phase may have them apart.
- Rules 33 to 39 and 47.
- The workspace of a thread's agent is prepared without the owner's GitHub login, through the `env` of its local settings (`research/trials.md`, 9), so that `gh` and `git push` are refused there: `GH_TOKEN` is `none`, `GH_CONFIG_DIR` an empty folder, `GIT_TERMINAL_PROMPT` 0, `GCM_INTERACTIVE` `never`, and `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_0` and `GIT_CONFIG_VALUE_0` empty `credential.helper`. Each harness is tried in the live script. Whether it reviews in a thread is the owner's choice (`plan.md`). For a phase nothing changes.

Done when the tests pass on both systems.

### T5: the life of one worker
- Start, look, settle, ask, answer, stop, release, take up again.
- **A question is a result** (`research/trials.md`, 7 and 8). While an agent waits inside Orca and its leader's terminal goes, Orca tells it to decide alone, and it does. So no agent waits there:
  1. A builder, resolver, fixer, reviewer or lead ends its turn with the line `question <path>`. The driver takes this line from every role and does not give it to a judging step.
  2. The question comes out as data (who asks, what, since when), and the caller decides who answers. No clock runs, and the place is free.
  3. The answer goes as a follow-up to the same session, which gets a new number in Orca (rules 20 and 21). If Orca can only start a new one, that one gets the brief with the question and its answer.
- The path on the reply line is not used. The question is read from the report folder that the driver made for that agent, after a look that the real path lies inside its worktree with no link on the way (rule 48).
- **A worker that asks through Orca all the same** gets a reply at once: end your turn with this question as your result. Nobody answers it there. While Orca shows such a question without an answer, the agent does not count as idle.
- **A result that came after "No one coordinates Run" is not accepted.** When an agent settles, the driver looks at two things, and only for an agent that Orca's list shows a question of, answered or not (one that never asked there cannot have been told to decide, and may only have read or written the sentence; a case of the test edits a file that holds it): whether that sentence is in its transcript, and whether a question of it is still without a reply in Orca's list (in trial 7 it was). If one of them is so and the turn did not end with a question, the agent gets a follow-up: say what you chose, take it back, and end with the question. After a second time a new worker starts.
- A permission that a worker waits for gets a no, with a reason that tells it to find another way or to ask. For a phase it stays with the owner, as today: the caller says which. When Orca can only allow it, the worker is stopped and counts as failed, with that reason.
- At a usage limit the worker's clock stands, and the caller is told what it waits for and until when. The council seat is stopped there (rule 19).
- Rules 19 to 21, 23 to 25, 27 to 30, 32 and 48. Of rule 26 only the line about idle above stays. Rules 14 and 18 (reading the reply of the owner's orchestrator chat) serve a phase only and come in 07.6.

Done when each number has a case, and one case kills the driver between a start and its answer.

### T6: the loop
- The loop is given what it works with: the steps, the host, GitHub, a clock, and a function that says whether somebody asked it to stop (T7 joins that to the requests). So its test needs no Orca, and Python in the case `read by today's commands` only. `toys/steps.ts` answers as the judging commands do, made from the step files of a finished run.
- `steps.ts`: the table above, asked with the Apex of the driver's own version folder, one step at a time. A step is written down before it is done, with its arguments, its process and the number of the last step file, and its result after. The commands name their files `integrate` and `fix-round`, and `new` and `close` write none. A loop that starts again asks what became of the step it finds open:
  - Its process may still run, since it is started apart (T2) and does not end with the driver. The loop waits for it. A number from before the last start of the computer is not that process.
  - A newer file with the same arguments is the result, and nothing is asked again. One that cannot be read, or that says `lost: true`, is no result.
  - Without a result the step is asked again. First the loop puts right what a cut leaves: a merge that was not finished (`git rev-parse -q --verify MERGE_HEAD`, then `git merge --abort`), and the briefs that this step wrote (`wave review` and `wave findings` refuse a file that is there), told apart by the list of those that were there before.
  - `wave fix` spends its round before it writes its file. So the count of `apex rounds` is noted too, with no audit file counted as 0. If it grew by one, the round was given. A conflict, a red check and a closing review count from the step files and need no such look.
  - A second folder that `wave new` leaves has no state, and nothing lists it.
  - A review that ended well at this head is used, not run again (`wave close --reuse`, asked after `state` is `done`).
  - A workspace gets its name written down first, and is looked for by that name before a second one is made. An agent has its number (T1).
- **Time limits.** Every step gets two hours, more than the limits that Python has itself: a merge without `--final` runs the setup and the quick checks too. While a step runs, the loop asks whether it should stop. Then it ends the agents at once and lets the step end.
- `guard.ts` (T4) is asked before and after each group of workers. When the shared git setup changed, the thread stops for the owner and names what changed.
- `loop.ts`: the two entries, with waves, a resolver for a conflict, a fixer for a red check, the review with its fixer and its second look, the default branch taken in before the review (`wave merge --update`), both counters of rounds, and the end with its reason. A question that comes out of T5 goes to the caller of the loop. `build` also takes findings in place of tasks (`wave new --fix`): one fixer, then the checks. 07.4 uses it for remarks on a pull request, and 07.6 for a phase.
- A council seat that cannot run is replaced as `fall_back` and `reviewers` of `run.py` do, and `fallback` says so in `state.json`, where the record reads it.
- Rule 52: a path of this computer is taken out of the reason of an end, in both forms. The end keeps what is not merged and removes the rest.
- `admit.ts` (T8) is asked before each branch of a worker, a resolver or a fixer is merged. After a hit nothing is merged, and the thread stops for the owner with commit, file and line.
- The case `a part of a phase` uses a toy phase with two parts and no other code path.
- The case `read by today's commands` writes a finished run into a toy repository and asks the real Python commands, as criterion C4 says for each.

Done when the group `cut` passes with a cut after every step, for both entries.

### T7: the daemon and its commands
- The daemon goes round every two seconds: it takes requests from the folder, sees which threads may move, and starts a driver for each. A driver takes the lock of its thread with no waiting and ends at once when it is held. The daemon starts none while the one it started lives, and leaves a thread whose lock is held or cannot be read.
- The name of a request's file is the key of its event. The event is written first, then the file goes, so a cut neither loses nor doubles a request.
- A driver ends when its thread waits for somebody or has ended. `stop` reaches it as a request that it looks for between two looks at its workers, since Windows has no signals for this. It closes its sender when none of its agents is live, and the next driver takes the run up with a new one.
- Commands, all in TypeScript: `apex daemon start` (in the background), `run` (in front, for a server's own service), `stop`, `status`, and `apex factory build <folder>` (a thread from a plan made by hand). `build` starts the daemon when it is off.
- Three requests: build, stop, and an answer to the question of a thread, with its text in a file. The driver gives the loop the real steps, host and GitHub, and the test of this task gives it the toys of T1, T3 and T6. The daemon takes the answer, starts a driver for that thread, and the driver sends it to the agent as a follow-up (T5). The command that a person types for it, `apex factory say`, comes in 07.4.
- `start` looks for `git`, `gh` with its login and `gitleaks`, asks the host whether it is there, and says what is missing.
- The manifest gets `node` and `judge`. An older Plasma refuses them, but a machine only gets this file with the merge after 07.4, and 07.2 is on every machine before that. So nothing here waits for 07.2.
- The guide gets `### apex daemon` and `### apex factory`. Its sentence that the setup tool writes `factory.ui_bugs` and `project.factory_branch` goes: 07.2 stops that.

Done when the test passes on both systems.

### T8: what may enter the pushed branch
- `admit.ts` searches every commit of a branch for secrets with `gitleaks`. A hit is told with commit, file and line, never the value. The search program missing is a refusal that names it, not a pass.
- Only the tests of this search use the real program. All others get a stand-in. This task installs it in the job `TypeScript` of `checks.yml`, a fixed version with its checksum for each system, because the machines of GitHub have none. The next part adds the forbidden paths here.

Done when the test passes on both systems.

### T9: the live script
- `src/live/hand-plan.ts`: a throwaway repository on the real GitHub, a plan with two tasks, real Orca and real agents, until the record is posted. With `--restart` it leads two threads: one has a builder at work, and the other a builder whose turn ended with a question, because its plan leaves a choice open. It asks for a restart of Orca, then answers that question, goes on, and says whether both threads ended, whether the chat was opened again or is a new one, and whether Orca told any agent that nobody coordinates. An agent that chose by itself fails it. It also has one agent of each harness that may take a seat try `gh` in its workspace, and prints what it reached for the lead only: no public text repeats it. It removes what it made, also when it fails.
- It gives that answer as a request (T7), so that the way a person's answer will take is the one that is tried.
- It looks at the terminals of every workspace that the run made while it runs, and fails when one is there that is no agent's own.
- Against the toys both threads are led in one process, with the toy Orca, GitHub and steps. Against the real ones they are led by the daemon.

This task is blocking, because the owner's step follows: they restart Orca once while the live script waits.

Done when the live script runs through against the toys. The lead then runs it for real before the part is judged, because it can take longer than a builder may work, and puts its output, with no name of an account in it, in the part's report.

## Size
Big, nine tasks, of which two are cut out of others so that each fits one builder. The Python loop that these tasks replace has about 2,500 lines for driving alone, with 14,000 lines of tests, so it could grow. The first cut is the second wave of a thread: one wave is enough for most small work. The rules with numbers are not cut.
