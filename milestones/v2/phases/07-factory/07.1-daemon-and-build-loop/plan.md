---
{
  "size": {"tag": "big", "parts": 1, "agents": 3},
  "criteria": [
    {"id": "C1", "text": "A plan written by hand in a temporary folder becomes a reviewed pull request, with no phase folder, no chat that leads it and no terminal tab in a workspace.", "measure": "`node --test factory/test/loop.test.ts` exits 0 on Windows and Linux. `node factory/live/toy-thread.ts` with the real Orca on the owner's PC ends with `thread done` for two threads at once, and lists the terminals it saw in their workspaces: only the agents' own. With `--restart`, the owner's step after this part, both threads end too, and the lead that waited for an answer gets it."},
    {"id": "C2", "text": "A daemon that is killed at any moment goes on where it was: no worker is started twice, no commit is lost, no pull request is opened twice.", "measure": "The group `cut` of `factory/test/loop.test.ts` ends the loop after each step and starts it again. Workers, commits and pull requests are counted against a run that was not cut. One more of any fails it."},
    {"id": "C3", "text": "The rules that the Python loop learned about Orca and Windows hold in the new one.", "measure": "`node --test factory/test/orca.test.ts factory/test/workers.test.ts` exits 0, with one named case for each row of the table under Approach."},
    {"id": "C4", "text": "Normal Apex works as before, and the new code is checked from its first change.", "measure": "Apex's whole suite is green in the pull request's checks. The job `Factory` ran on Windows and on Linux and says how many tests it ran; zero fails it."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 1,
      "type": "feature",
      "wave": 1,
      "files": ["factory/package.json", "factory/package-lock.json", "factory/tsconfig.json", "factory/src/store.ts", "factory/src/exec.ts", "factory/test/store.test.ts", "tests/test_factory.py", ".github/workflows/checks.yml", ".github/tags.json", ".gitignore", "NOTICE"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/store.test.ts", "measures": "a thread's file is whole after a write that was cut, the list of events keeps its order and takes the same event once, and only one daemon holds the lock", "red": "with the file written in place: `thread file after a cut write: Unexpected end of JSON input`; with no key on the event: `events = 2, want 1`"},
        {"run": "python3 tests/test_factory.py", "measures": "that Apex's own checks start the factory's tests and count them", "red": "with the test folder empty: `FAIL: the factory's tests ran 0 test(s)`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T2",
      "part": 1,
      "type": "feature",
      "wave": 2,
      "files": ["factory/src/orca.ts", "factory/test/orca.test.ts", "factory/test/fake-orca.ts"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "node --test factory/test/orca.test.ts", "measures": "each rule about calls to Orca, against a toy Orca that refuses what the real one was seen to refuse", "red": "with a starting call repeated after a time-out: `worker-start calls = 2, want 1`; with a release before the stop: `dispatch_inactive`; with the session's variables kept: `the call carried ORCA_AGENT_SESSION_ID`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T3",
      "part": 1,
      "type": "feature",
      "wave": 2,
      "files": ["factory/src/git.ts", "factory/src/workspace.ts", "factory/src/checks.ts", "factory/src/github.ts", "factory/test/git.test.ts", "factory/test/checks.test.ts", "factory/test/github.test.ts", "factory/test/fake-gh.ts", "factory/test/github-answers.json", "factory/live/repository.ts", "factory/live/github-answers.ts"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "node --test factory/test/git.test.ts", "measures": "merging the branches of a wave, a conflict that is named and undone, a workspace that is prepared like Apex's own and leaves git clean, and the removal that keeps work which is not merged", "red": "with the removal forced: `the commit only this branch had is gone`; without the exclude line: `git status in the workspace = ?? .claude/settings.local.json, want empty`"},
        {"run": "node --test factory/test/checks.test.ts", "measures": "the project's checks: green, red, past their time, and none at all", "red": "with an empty list taken as green: `no checks = green, want refused`"},
        {"run": "node --test factory/test/github.test.ts", "measures": "each call to GitHub against the answers that the real one gave, a call that starts something after a lost answer, and which repository the live scripts may delete", "red": "with a field name guessed: `checks of the pull request = undefined, want the recorded ones`; with the name not compared with the one that was made: `delete of another repository = sent, want refused`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T4",
      "part": 1,
      "type": "feature",
      "wave": 2,
      "files": ["factory/src/plan.ts", "factory/src/brief.ts", "factory/src/report.ts", "factory/test/plan.test.ts", "factory/test/brief.test.ts"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "node --test factory/test/plan.test.ts factory/test/brief.test.ts", "measures": "a plan from a folder becomes waves of tasks, a bad plan is refused with Apex's own words, a brief has no empty field, and a worker's last line and report are judged", "red": "with the report's branch not compared: `a report that names another worker's branch = accepted, want sent back`; with an empty field let through: `the brief has an empty ACCEPTANCE`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T5",
      "part": 1,
      "type": "feature",
      "wave": 3,
      "files": ["factory/src/workers.ts", "factory/test/workers.test.ts"],
      "depends_on": ["T2", "T3", "T4"],
      "tests": [
        {"run": "node --test factory/test/workers.test.ts", "measures": "the life of a worker: done, failed, silent, asking, past its time, sent back once, taken up again after a cut, and stopped with its work kept", "red": "with a worker counted as idle while its question is open: `worker stopped at its limit, want waiting for the answer`; with the last line read at once: `reply line missing, want done`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T6",
      "part": 1,
      "type": "feature",
      "wave": 3,
      "files": ["factory/src/review.ts", "factory/test/review.test.ts"],
      "depends_on": ["T3", "T4"],
      "tests": [
        {"run": "node --test factory/test/review.test.ts", "measures": "the reviewers owed for each severity, the findings that are fixed, and a record that Apex's own rules accept", "red": "with the re-check left out after a fix: `apex tags record --check` exits 1, and the case prints its line, want `record valid`; with the author's model given a seat: `reviewers = [the author's model], want another`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T7",
      "part": 1,
      "type": "feature",
      "wave": 4,
      "files": ["factory/src/loop.ts", "factory/test/loop.test.ts"],
      "depends_on": ["T5", "T6"],
      "tests": [
        {"run": "node --test factory/test/loop.test.ts", "measures": "a whole thread from the plan to the pull request, with a red check, a finding to fix, the last fix round used up, and a cut after each step", "red": "with the step written down after it was done instead of before: `pull requests opened after the cut = 2, want 1`; without the limit of rounds: `fix rounds = 4, want stopped at 3`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T8",
      "part": 1,
      "type": "feature",
      "wave": 5,
      "files": ["factory/src/daemon.ts", "factory/src/main.ts", "factory/test/daemon.test.ts", "factory/live/toy-thread.ts", "lib/apex/commands/factory.py", "lib/apex/routes.py", "docs/agent-guide.md", "AGENTS.md", "tests/test_factory_cli.py"],
      "depends_on": ["T7"],
      "tests": [
        {"run": "node --test factory/test/daemon.test.ts", "measures": "the daemon takes a request from the folder, runs two threads side by side, and a second daemon refuses to start", "red": "with the loop awaited inside the round: `second thread's first step at round 9, want round 1`; without the lock: `daemons = 2, want 1`"},
        {"run": "python3 tests/test_factory_cli.py", "measures": "the commands of `apex factory`: they pass on to Node, say plainly when Node is missing or too old, and give the project's settings as JSON", "red": "with no version asked: a SyntaxError of Node 20 in place of `apex factory needs Node 24 or newer`"}
      ],
      "size": "normal",
      "ui": false,
      "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "A package at run time (zod, a GitHub client, a logger)", "why": "Plasma installs Apex by unpacking it and runs no install step, so the factory must run from its source. TypeScript and the types of Node are for the checks only."},
    {"what": "A build step or a bundle", "why": "Node 24 and newer run these files as they are. A runtime that cannot would bring it."},
    {"what": "CI after each wave", "why": "A thread is small, at most about 500 lines. The checks at the end are enough until threads are seen to lose time there."},
    {"what": "Copying the Python loop line by line", "why": "The rules are carried over with their tests, not the shape. Much of that code serves a chat that leads and a phase folder."}
  ],
  "later": [
    {"what": "The Python loop is deleted", "why": "When normal Apex moves to the daemon (danitrrga/apex issue 137)."}
  ]
}
---

## Goal
A plan in a temporary folder becomes a reviewed pull request, led by a program that can be stopped and started at any moment. Nothing here reads an issue yet: that is the next part. This one proves the piece that everything else stands on.

## Approach
The files are in `factory/` of Apex's repository, a folder of its own beside `lib/`. The commands are thin: `apex factory ...` is one Python file that starts Node.

Foundation first (T1). Then three pieces that do not know each other: Orca, git with GitHub, and the plan with its briefs. Then the life of one worker and the review. Then the loop that joins them, and last the daemon with its commands. That last one is blocking, because the owner's step comes after it: they restart Orca once while the live script waits.

**For all tasks**
- Read `AGENTS.md` of Apex and `context.md` first. No test reads the real home, the real Orca or the real GitHub: the home is a temporary folder named by `APEX_FACTORY_HOME`.
- Only what Node, Bun and Deno all have: `node:fs`, `node:path`, `node:child_process`, `node:crypto`, `node:test`. Types must be ones Node can strip: no `enum`, no parameter properties.
- Programs are started through `exec.ts` only, Orca is called in `orca.ts` only, GitHub in `github.ts` only.
- Free text goes to a program in a file, never inside a command line.
- Every test file ends in under 30 seconds on Windows.
- What is under `factory/live/` speaks to the real programs. It is run by hand, never by the checks.
- Code taken word for word from Marshal Factory v2 (`641b310a`, MIT) gets the header `copied-from:` and a line in `NOTICE`. Code that was rewritten gets `referent:`.

**The rules carried over from Python.** They are explained in the head of `lib/apex/execute/orca.py` and `lib/apex/execute/run.py`, with their tests in `tests/test_wave_run_*.py` and `tests/test_spawn*.py`. Read both before you write.

| Rule | In |
|---|---|
| Calls lose Orca's session variables, or a worker's answer lands in somebody's chat | T2 |
| A worker starts only in a workspace that exists, and Orca may need up to a minute to know it | T2 |
| A call that starts something is never repeated. When the answer was lost, Orca is asked what it started | T2 |
| A fault that passes is asked again for five minutes. After that the thread pauses, and it does not fail | T2 |
| When the sender's terminal is gone (Orca restarted), a new one is made in the home folder and takes over the open runs with `run-use` | T2 |
| A chat that ended because Orca or the computer restarted is opened again with a follow-up, and it remembers. When Orca can only start a new one, that one gets the brief, what happened so far and the open question | T2 |
| On Windows Node cannot start `orca.cmd` by itself: `orca.exe` beside it is started. The same for `apex`: Python is started with the file `bin/apex` | T1, T2 |
| Children get a process group of their own, so that ending the daemon does not cut a start in two | T1 |
| A worker is stopped before it is released, unless it has ended | T5 |
| A worker can count as done before its last line is there: wait up to 15 seconds | T5 |
| Idle on two looks without a `worker_done` means that it ended its turn. Then its last line is read | T5 |
| A worker with an open question is not idle, and its time does not run | T5 |
| A bad report goes back to the same worker once, then a new worker gets the reason | T5 |
| A workspace with work that is not merged is never removed | T3 |

### T1: the folder, the state on disk, and the checks
- `package.json` with the kind `module`, no dependencies, `typescript` and `@types/node` for development only, Node 24 or newer, and two scripts: `types` (`tsc --noEmit`) and `test` (`node --test`).
- `store.ts`: a folder for each thread with `thread.json`, always written whole beside and then renamed, and `events.jsonl`, only ever added to. An event has Marshal's fields: `seq`, `stream`, `stream_version`, `type`, `version`, `source`, `idempotency_key`, `payload`, `created_at`. An event whose key is already there is not added again. A lock with the number of the process and its start time, so that a dead daemon does not keep it.
- `exec.ts`: start a program and give back its exit code and its output, with a time limit.
- `checks.yml`: a job `Factory` on Ubuntu and Windows that installs, checks the types, runs the tests and fails when none ran. The actions stay pinned by commit.
- `tests/test_factory.py`: runs `node --test` from Apex's own list of tests, so that a local check covers it too. Without a Node that is new enough it prints `NOT RUN, NOT ARMED` and exits 77.
- `.github/tags.json`: `factory/**` joins `area:apex-engine`, which is high.

Done when the job is green on both systems, and `tests/test_tags.py`, `tests/test_workflows.py` and `tests/test_gitattributes.py` pass.

### T2: the one file that talks to Orca
- What the rest may ask of it, and nothing more: is Orca there; make and remove a workspace; start a worker; look at it; read its last text; send it a message; read open questions and answer them; say no to a permission it waits for; stop and release it; which workers of a run exist. This list is what another program such as T3 Code would have to give, so no word of Orca's own leaves this file.
- One sender for the whole daemon, a terminal in the home folder. One Orca run for each thread.
- For a chat it says one of three things: it is there, it was opened again, or it is a new one. The caller must know the third, to give it the brief.
- Every row of the table with this task's name has a case of its own.
- The toy Orca is a small program in TypeScript that answers like the real one. Take the answers from `tests/fake_orca.py`, which was made from what the real one said.

Done when the tests pass on both systems.

### T3: git, workspaces, checks and GitHub
- `git.ts`: the head, a merge of several branches one by one (a conflict is undone and named with its files), the diff between two commits, the files changed, a push that is never forced.
- `workspace.ts`: prepares a workspace as `prepare_worker` and `_lean` of `lib/apex/execute/orca.py` do (the copy of the local settings, the marker, the exclude line, and fewer tools for a reviewer), then runs `apex wave setup` there. It removes a workspace only when it is clean and merged.
- `checks.ts`: runs the project's quick checks in a workspace, each with the project's time limit. Commands run in Git's bash on Windows, as Apex does. No checks at all is a refusal, never green.
- `github.ts`: the only file that calls GitHub, through `gh`. Here it can open a draft pull request, read its checks, mark it ready, and find a pull request by its branch. The last is how a cut thread learns that it had opened one.
- `factory/live/repository.ts`: makes a private repository `apex-live-<random>` in the account that is signed in, and deletes it. It writes down the name it made and deletes that one only. The local clone goes in `apex-live-<random>/toy-repo`, the form of name that `plasma prune` already cleans out of Orca.
- `factory/live/github-answers.ts`: makes each call of `github.ts` on such a repository, with one small workflow as its check, and saves the answers in `github-answers.json`. Names, numbers of accounts and addresses are replaced by neutral ones before the file is written, and `plasma lint` must pass on it.
- `fake-gh.ts` answers with that file. A call that is not in it fails the test, so no answer is guessed.

Done when the three tests pass on both systems, and the answers were recorded once from the real GitHub with the repository gone after it.

### T4: the plan comes in, the brief goes out, the report comes back
- `plan.ts` is the one place where a plan comes in. It takes a folder with a `plan.md` in Apex's format, asks `apex plan lint` about it, and gives back tasks in waves. The phase folder of the next phase will be a second reader beside this one, with the same result.
- `brief.ts` fills `data/executor-brief.md` and puts the text of `agents/executor.md` before it, so that a worker of the factory and one of normal Apex get the same rules. Briefs of a fixer and of a reviewer are made here too.
- `report.ts` reads a worker's last line and its `report.json`, in the forms that `agents/executor.md` and `agents/reviewer.md` give. A report that names files, a branch or commits that do not fit is sent back with the reason.

Done when a plan of Apex's own tests is read to the same tasks and waves as `apex wave new` gives.

### T5: the life of one worker
Start, look, settle, ask, answer, stop, release, take up again. The table has the rules. A question comes out as data (who asks, what, since when) and the caller decides who answers. Permission prompts are refused with a reason that tells the worker to find another way or to ask. Time limits as today: 90 minutes for one that builds, 60 for a reviewer.

Done when each row of the table with this task's name has a case, and one case kills the process between start and answer.

### T6: the review
- `apex tags check` says the severity. Low needs no reviewer, medium one, high and critical two of different families with one on security for critical, as the table in section 5 of Apex's guide says. Models and agents come from the project's settings. When the second family cannot be had, Opus and Sonnet take the seats and the record says why.
- A finding is checked by the verifier, then fixed or answered. After a fix the reviewers look again at the new head.
- The record is written as JSON and must pass `apex tags record --check` before it is posted. The Python rules stay the judge.

Done when a record for each severity passes the real `apex tags record --check` in a toy repository.

### T7: the loop
- Steps: start a wave, merge it, run the quick checks, next wave; push and open a draft pull request; wait for its checks; review; fix; post the record and the labels; mark it ready. A project with no CI on GitHub runs its own checks here instead.
- Each step is written down before it is done, and its result after. A loop that starts again asks what became of the step it finds open, and does not do it twice.
- Fix rounds: the project's `rounds` (3). After the last one the thread stops, keeps its work and says what it tried.
- It never merges, and it does not ask for the automatic merge here.

Done when the group `cut` passes with a cut after every step.

### T8: the daemon, the commands and the live script
- The daemon goes round every two seconds: it takes requests from the folder, asks each thread for its next step and starts it without waiting for its end. A fault in one thread is written to that thread and does not stop the others.
- Commands: `apex factory start` (in the background), `run` (in front, for a server's own service), `stop`, `status`, `build <folder>` (a thread from a plan made by hand) and `settings --json`. This last one is answered in Python, because the settings are read in one place, `lib/apex/config.py`.
- The guide gets `### apex factory`, and the Layout of `AGENTS.md` a line for `factory/`.
- `factory/live/toy-thread.ts`: a local repository with a folder as its remote and the toy GitHub, two small threads at once with the real Orca and real agents. With `--restart` it stops after the first wave, when one thread builds and the other has a lead with an open question. It asks for a restart of Orca, then answers the question in that chat, goes on, and says whether both threads ended and whether the chat was opened again or is a new one. It removes what it made. It is run by hand, never by the checks.

Done when the live script ended well once on the owner's PC without the restart, and its output is in the report. The run with the restart is the owner's step after this part.

## Size
Big, eight tasks, the whole band. The loop is new code for work that takes Python about 6,700 lines, with 13,500 lines of tests, so it could grow past this. The owner knows that size and keeps the rewrite. The first cut is the second wave of a thread: one wave is enough for most small work. The rules in the table are not cut.
