---
{
  "size": {"tag": "big", "parts": 1, "agents": 3},
  "criteria": [
    {"id": "C1", "text": "A plan written by hand in a temporary folder becomes a reviewed pull request on the real GitHub, with no phase folder, no chat that leads it and no terminal tab in a workspace.", "measure": "`node src/live/hand-plan.ts` ends with `reviewed` on a private throwaway repository: the pull request is open, its checks are green, and `apex tags record --check` accepts the record that was posted. It lists the terminals it saw in the workspaces: only the agents' own. With `--restart`, the owner's step after this part, two threads go on after Orca restarted, the lead whose turn had ended with a question gets the answer, and no agent chose by itself."},
    {"id": "C2", "text": "A driver or a daemon that is killed at any moment goes on where it was: no worker is started twice, no commit is lost, no pull request is opened twice.", "measure": "The group `cut` of `node src/test/run.ts loop` ends the driver after each step and starts it again, for a thread and for a part of a phase. Workers, commits and pull requests are counted against a run that was not cut. One more or one less of any fails it."},
    {"id": "C3", "text": "The rules that the Python loop learned about Orca and Windows hold in the new one.", "measure": "`node src/test/run.ts orca worktrees workers` exits 0 with one case for each row number that the tasks below name, and prints the numbers. A number without a case fails it."},
    {"id": "C4", "text": "Normal Apex works as before, and today's commands and the sidebar can read a run of the new loop.", "measure": "The case `read by today's commands` of the loop's test runs `apex wave list`, `apex wave --run`, `apex wave cost` and `apex panel` on a finished run of the new loop, and each names its workers and its end (`apex wave cost` on the run of a part of a phase only: it needs a folder in a repository). Apex's whole suite is green in the checks."},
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
        {"run": "node src/test/run.ts orca", "measures": "each rule about calls to Orca, against answers that the real one gave", "red": "with a starting call repeated after a time-out: `worker-start calls = 2, want 1`; with a release before the stop: `dispatch_inactive`; with the session's variables kept: `the call carried ORCA_AGENT_SESSION_ID`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T2",
      "part": 3,
      "type": "feature",
      "wave": 1,
      "files": ["src/daemon/store.ts", "src/build/runfiles.ts", "src/core/apex-folder.ts", "src/test/store.test.ts", "src/test/runfiles.test.ts", "src/test/source.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts store runfiles", "measures": "a thread's file and its events, and that the run files are the ones Python reads", "red": "with no key on an event: `events = 2, want 1`; with the lock of the branch not taken: `apex wave list = dead, want alive`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T3",
      "part": 3,
      "type": "feature",
      "wave": 1,
      "files": ["src/github/github.ts", "src/test/github.test.ts", "src/test/toys/github.ts", "src/test/toys/github-answers.json", "src/live/repository.ts", "src/live/github-answers.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts github", "measures": "each call to GitHub against the answers that the real one gave, a write whose answer was lost, and which repository the live scripts may delete", "red": "with a field name guessed: `checks of the pull request = undefined, want the recorded ones`; with the name not compared with the one that was made: `delete of another repository = sent, want refused`"}
      ],
      "size": "normal",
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
        {"run": "node src/test/run.ts worktrees prompt", "measures": "a worktree that is made, prepared and removed without losing work, the text a worker is started with, and a worker that changed the shared git setup", "red": "with the removal forced: `the commit only this branch had is gone`; without the exclude line: `git status in the worktree = ?? .claude/settings.local.json, want empty`; with the agent's text read through the link: `text of version b, want a`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T5",
      "part": 3,
      "type": "feature",
      "wave": 2,
      "files": ["src/build/workers.ts", "src/test/workers.test.ts"],
      "depends_on": ["T1", "T2"],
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
      "wave": 3,
      "files": ["src/build/loop.ts", "src/build/steps.ts", "src/build/admit.ts", "src/test/loop.test.ts", "src/test/admit.test.ts", ".github/workflows/checks.yml"],
      "depends_on": ["T3", "T4", "T5"],
      "tests": [
        {"run": "node src/test/run.ts loop", "measures": "a build and a review from a plan to the posted record, with a conflict, a red check, a finding to fix, the last round used up, and a cut after each step", "red": "with the step written down after it was done and not before: `pull requests opened after the cut = 2, want 1`; without the limit of rounds: `fix rounds = 4, want stopped at 3`"},
        {"run": "node src/test/run.ts admit", "measures": "what may enter the branch that is pushed", "red": "with only the last commit searched: `a key that a later commit removed = merged, want refused`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T7",
      "part": 3,
      "type": "feature",
      "wave": 4,
      "files": ["src/daemon/daemon.ts", "src/daemon/requests.ts", "src/daemon/driver.ts", "src/commands/daemon.ts", "src/commands/factory.ts", "src/main.ts", "src/test/daemon.test.ts", "src/live/hand-plan.ts", "lib/apex/routes.py", "docs/agent-guide.md", "plasma-plugin.json", "AGENTS.md"],
      "depends_on": ["T6"],
      "tests": [
        {"run": "node src/test/run.ts daemon", "measures": "the daemon takes a request, starts one driver for each thread, leaves a living driver alone when it comes back, and a second daemon ends at once", "red": "without the thread's lock: `drivers of one thread = 2, want 1`; with the driver a child that ends with its parent: `thread after the daemon was killed = stopped, want running`"}
      ],
      "size": "big",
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
    {"what": "Threads in the sidebar", "why": "The sidebar's own phase (danitrrga/apex, v1/02) decides what it shows. The run files are the ones it reads today."}
  ],
  "later": []
}
---

## Goal
A plan in a temporary folder becomes a reviewed pull request, led by a program that can be stopped and started at any moment. Nothing here reads an issue yet: that is the next part. This one proves the piece that everything else stands on, first alone and then once on the real GitHub.

## Approach
Read `## Rules for every task` and `**Shapes weighed**` in the phase's `plan.md` first, then map `ts-1`. Its table "Rules learnt about Orca and Windows" has 52 numbered rules with their place in Python and their test. Each task below names the numbers it owes.

First the three pieces that do not know each other: Orca, the files on disk, GitHub. Then the worktrees and the life of a worker. Then the loop, and last the daemon with its commands.

**Driving and judging.** The new code drives: it starts agents, waits, asks, and knows which step is next. Judging stays with today's `apex wave` steps, which are asked as commands and print JSON:

| The loop needs | It asks |
|---|---|
| the tasks, waves, models and briefs | `wave new`, with `--from close` for a review |
| is this report good | `wave report` |
| merge a wave, run the checks, push, wait for CI | `wave merge`, with `--final` for the last |
| who reviews, what the reviewers found | `wave review`, `wave findings` |
| may this be fixed once more | `wave fix`, with `--mechanical` for a conflict or a red check |
| the record, the labels | `wave close --reuse --no-arm --pr N` |

**Two entries.** `build` goes from the plan to a green gate. `review` goes from there to the posted record. A thread is one build and one review. A phase is several builds and one review. Both write the run files of today.

### T1: the one folder that talks to Orca
- `host.ts` is the list of what the rest may ask of a program that runs agents, and nothing more: is it there; make and remove a workspace; start a worker; look at it; read its last text; send it a message; read and answer questions; say no to a permission; stop and release it; which workers of a run exist; all questions of a run, answered or not (in Orca `inbox --run <id> --full`); the lines of a transcript that are not the agent's own; how much of the limits is used (07.5 fills that in). No word of Orca's own leaves this folder.
- For a chat it says one of three things: it is there, it was opened again, or it is a new one. The caller must know the third, to give it the brief again.
- Each thread has one Orca run and one sender for it, a terminal in the home folder that its driver makes. Its lead, its second agent and its workers are all in that run. Both names are kept in the thread's file and in the run files. When the terminal is gone, the driver makes a new one and takes the run up with `run-use`. That command lets go of every other run of the same terminal, so a sender is never shared between threads. For a part of a phase it is the same, one run and one sender.
- Rules 1 to 13, 15 to 17, 22 and 31, with rule 10 changed: the sender is in the home folder. Rules 13, 16 and 17 are here only for a worker that asks through Orca all the same (task T5).
- The last line of an agent has one form everywhere: `<word> <path>`, with `commits=<n>` after it or not. The lead's `done` and `question` in 07.4 are read by the same reader.
- `toys/orca.ts` is an Orca in memory with a clock that the test moves. It refuses what `tests/fake_orca.py` refuses, which was made from what the real one said. When a terminal is closed, it does what trial 7 saw: each worker of that run that waits for an answer gets "No one coordinates Run ... now, so no one will read your question. Decide it yourself and say what you chose when you report."

Done when the test passes on both systems.

### T2: what is on disk
- `store.ts`: for each thread `thread.json`, written whole beside and renamed, with `schema: 1`, and `events.jsonl`, only ever added to. An event has the fields of Marshal Factory: `seq`, `stream`, `stream_version`, `type`, `version`, `source`, `idempotency_key`, `payload`, `created_at`. An event whose key is there already is not added again.
- `runfiles.ts`: `state.json` and the step files in the form of today (map `ts-1`, section 3), in the folder where Python keeps them, with the lock of the branch held by the driver.
- `src/core/apex-folder.ts` is the one place that asks git for Apex's folder in `.git` (`--git-common-dir`), as `config.apex_dir` is in Python. This task adds that row to the table of `source.test.ts`. T4 uses it.
- Rule 44. Rules 45 and 46 are in `src/system/` already: use them.

Done when a toy run written here is listed as alive by `apex wave list`, and as dead after its writer was killed.

### T3: GitHub
- `github.ts`, through `gh`. What this part needs: find a pull request by its branch, read its checks and its gate, change its text, mark it ready. Checks that have not all reported are not green.
- Everything written outside carries a key in a hidden line. After a lost answer the key is looked for first, so nothing is written twice.
- `src/live/repository.ts` makes a private repository `apex-live-<random>` in the account that is signed in and deletes it. It writes down the name it made and deletes that one only. When the login may not delete, it keeps that one, empties it and uses it again the next time. The local clone goes in `apex-live-<random>/toy-repo`, the form of name that `plasma prune` already cleans out of Orca.
- `src/live/github-answers.ts` makes each call on such a repository, with one small workflow as its check, and saves the answers. Names, numbers of accounts and addresses are replaced by neutral ones before the file is written, and `plasma lint` must pass on it.
- `toys/github.ts` answers with that file. A call that is not in it fails the test, so no answer is guessed.

Done when the test passes, and the answers were recorded once from the real GitHub with the repository gone or empty after it.

### T4: a worker's place and its text
- `worktrees.ts` makes a worktree through Orca, prepares it as `prepare_worker` and `_lean` of `lib/apex/execute/orca.py` do, and removes it only when it is clean and merged.
- `prompt.ts` writes the text a worker is started with, as `Run.spec` in `lib/apex/execute/run.py` does: the text of its role, its brief, what an earlier attempt left, earlier answers. The text of the role comes from the version folder of the driver, never through the link. The caller can add a text of its own that every worker gets. The factory uses it for its rule about being blocked (07.4).
- The text says how a question is asked, for each role but the verifier, in place of `ASK` of `run.py`: write the question in `report.json`, end the turn with the reply line `question <path> commits=<n>`, and do not use the `ask` command of the Orca preamble. The answer comes as a message in the same session. It also says: never decide because nobody coordinates or nobody answers. End the turn with the question then too.
- `guard.ts` compares the shared git setup before and after, and what a reading seat left behind.
- Rules 33 to 39, 47 and 52.
- The workspace of a thread's agent is prepared without the owner's GitHub login, through the `env` of its local settings (`research/trials.md`, 9), so that `gh` and `git push` are refused there. What an agent of another harness, such as Gemini, reaches with this is tried in the live script and told. Whether it reviews in a thread is the owner's choice (`plan.md`). For a phase nothing changes.

Done when the tests pass on both systems.

### T5: the life of one worker
- Start, look, settle, ask, answer, stop, release, take up again.
- **A question is a result** (`research/trials.md`, 7 and 8). While an agent waits inside Orca and its leader's terminal goes, Orca tells it to decide alone, and it does. So no agent waits there:
  1. A builder, resolver, fixer, reviewer or lead ends its turn with the line `question <path>`. The driver takes this line from every role and does not give it to a judging step.
  2. The question comes out as data (who asks, what, since when), and the caller decides who answers. No clock runs, and the place is free.
  3. The answer goes as a follow-up to the same session, which gets a new number in Orca (rules 20 and 21). If Orca can only start a new one, that one gets the brief with the question and its answer.
- **A worker that asks through Orca all the same** gets a reply at once: end your turn with this question as your result. Nobody answers it there.
- **A result that came after "No one coordinates Run" is not accepted.** When an agent settles, the driver looks at two things, and only for an agent that Orca's list shows a question of, answered or not (one that never asked there cannot have been told to decide, and may only have read or written the sentence; a case of the test edits a file that holds it): whether that sentence is in its transcript, and whether a question of it is still without a reply in Orca's list (in trial 7 it was). If one of them is so and the turn did not end with a question, the agent gets a follow-up: say what you chose, take it back, and end with the question. After a second time a new worker starts.
- A permission that a worker waits for gets a no, with a reason that tells it to find another way or to ask. For a phase it stays with the owner, as today: the caller says which.
- Rules 19 to 21, 23 to 25, 27 to 30 and 32. Rule 26 (an open question stops the clock) is needed no longer. Rules 14 and 18 (reading the reply of the owner's orchestrator chat) serve a phase only and come in 07.6.

Done when each number has a case, and one case kills the driver between a start and its answer.

### T6: the loop
- `steps.ts`: the table above, asked with the Apex of the driver's own version folder. A step is written down before it is done and its result after. A loop that starts again asks what became of the step it finds open:
  - A judging step leaves a numbered file in the run's folder. The number of the last one is noted before the step is asked. If a newer file with the same arguments is there, its result is taken and nothing is asked again. Else a round of fixes would be spent twice.
  - A review that ended well at this head is used, not run again (`wave close --reuse`).
  - A workspace or an agent gets its name written down first, and is looked for by that name before a second one is made.
- `loop.ts`: the two entries, with waves, a resolver for a conflict, a fixer for a red check, the review with its fixer and its second look, both counters of rounds, and the end with its reason. The end keeps what is not merged and removes the rest.
- `admit.ts` is asked for each branch of a worker, a resolver and a fixer before it is merged. It searches every commit of that branch for secrets with `gitleaks`. A hit is told with commit, file and line, never the value, and nothing is merged. Only the tests of this search use the real program. All others get a stand-in. This task installs it in the job `TypeScript` of `checks.yml`, a fixed version with its checksum for each system, because the machines of GitHub have none. The next part adds the forbidden paths here.
- The case `a part of a phase` uses a toy phase with two parts and no other code path.

Done when the group `cut` passes with a cut after every step, for both entries.

### T7: the daemon, its commands and the live script
- The daemon goes round every two seconds: it takes requests from the folder, sees which threads may move, and starts a driver for each. A driver takes the lock of its thread. When the daemon comes back it leaves a thread whose lock is held.
- A driver ends when its thread waits for somebody or has ended. `stop` reaches it as a request that it looks for between two looks at its workers, since Windows has no signals for this.
- Commands, all in TypeScript: `apex daemon start` (in the background), `run` (in front, for a server's own service), `stop`, `status`, and `apex factory build <folder>` (a thread from a plan made by hand). `build` starts the daemon when it is off.
- `start` looks for `git`, `gh` with its login, `orca`, `gitleaks` and says which one is missing.
- The manifest gets `needs` and `judge`. This needs 07.2 on every machine first.
- The guide gets `### apex daemon` and `### apex factory`, and the Layout of `AGENTS.md` a line for `src/`.
- `src/live/hand-plan.ts`: a throwaway repository on the real GitHub, a plan with two tasks, real Orca and real agents, until the record is posted. With `--restart` it leads two threads: one has a builder at work, and the other a lead whose turn ended with a question. It asks for a restart of Orca, then for an answer in that chat, goes on, and says whether both threads ended, whether the chat was opened again or is a new one, and whether Orca told any agent that nobody coordinates. An agent that chose by itself fails it. It also has one agent of each harness that may take a seat try the GitHub login in its workspace, and tells what it reached. It removes what it made, also when it fails.

This task is blocking, because the owner's step follows: they restart Orca once while the live script waits.

Done when the test passes on both systems and the live script runs through against the toys. The lead then runs it for real before the part is judged, because it can take longer than a builder may work, and puts its output, with no name of an account in it, in the part's report.

## Size
Big, seven tasks. The Python loop that these tasks replace has about 2,500 lines for driving alone, with 14,000 lines of tests, so it could grow. The first cut is the second wave of a thread: one wave is enough for most small work. The rules with numbers are not cut.
