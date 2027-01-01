---
{
  "size": {"tag": "big", "parts": 1, "agents": 7},
  "criteria": [
    {"id": "C1", "text": "An issue with `factory` becomes a pull request that closes it, and nobody starts a step. Issues with the same cause come in one pull request, and each can be taken out alone.", "measure": "`node src/test/run.ts whole` exits 0: three labelled issues, two of them with one cause, give two pull requests. The first has one merge for each of its two issues, and `git revert -m 1` of one leaves the other's files as they were. `node src/live/real-thread.ts` on the real GitHub ends with `merged`, and its report shows the issue closed."},
    {"id": "C2", "text": "Where the choice is the owner's, the factory asks before it builds: the options, what each one means, and the label `needs-choice`. Where there is one right result it asks nothing. It goes on only after the owner's word.", "measure": "The cases `asks` and `clear` of the same file: a planted unclear issue, small enough to need no other check, ends in a question and no agent that builds was started, a planted clear one gets 0 questions. A comment alone, also one from the owner's account, leaves the thread waiting."},
    {"id": "C3", "text": "It takes only what the owner said yes to, it listens only to people with write access, and it never changes what judges its own work.", "measure": "`node src/test/run.ts intake protected pull` exits 0, with a case for each refusal named under those tasks. One case is a path that only the gate's own code finds, `tests/fixtures/toy-gate/.github/workflows/review-gate.yml`. One is a comment by a stranger, one a review record."},
    {"id": "C4", "text": "Where the project names a check for texts, no text is published that did not pass it, nothing is written twice, and the factory does not wake itself with its own words.", "measure": "`node src/test/run.ts publish` exits 0: with a check that fails, and with one that cannot run, the toy GitHub received 0 texts and the thread waits for the owner. After a lost answer it holds one comment, not two."},
    {"id": "C5", "text": "The owner's remarks on a pull request are worked on, a merge closes its issues and leaves nothing behind, and a pull request closed without a merge does not start again by itself.", "measure": "`node src/test/run.ts pull` exits 0 for the three ends of a pull request: merged, closed, and remarks. The fourth round of remarks asks the owner."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["src/github/github.ts", "src/test/github.test.ts", "src/test/toys/github.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts github", "measures": "every call of GitHub that this part needs, each against the answer that the real one gave, and a write repeated after a lost answer", "red": "with the rights of a comment's writer left out: `comments of people with write access = 2, want 1`; with no key looked for first: `comments after a lost answer = 2, want 1`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T2",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["src/factory/settings.ts", "src/factory/labels.ts", "src/test/settings.test.ts", "src/test/labels.test.ts", "docs/agent-guide.md", "skills/execute/SKILL.md", "skills/heal/SKILL.md", "playbooks/principles.md", "playbooks/orchestrating.md", "AGENTS.md", "apps/webpage/src/content/docs/apex/how-agents-build-it.md"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts settings labels", "measures": "the table `factory` with its defaults and a wrong value refused by name, and that `decision` is renamed so that its issues keep the label", "red": "with a number not checked: `factory.threads = 0 is accepted, want an error that names factory.threads`; with a new label made in place of the rename: `issues with needs-choice = 0, want 2`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T4",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["src/factory/protected.ts", "src/factory/fence.ts", "src/factory/context.ts", "src/test/protected.test.ts", "src/test/context.test.ts", "src/test/toys/plasma-tags.json"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts protected", "measures": "the paths the factory never changes, in a plan and in a worker's commits, both names of a renamed file, in any case of letters", "red": "with only the plan looked at: `a commit that touches githooks/pre-push = merged, want refused`; with a list written here in place of the question: `plasma/testgroup.py = allowed, want refused`"},
        {"run": "node src/test/run.ts context", "measures": "foreign text in a brief reads as data, and the `context.md` of a thread holds the issues in their own words, the owner's choice and the sentence about open choices", "red": "with the text put in as it is: `an issue that closes the fence = its next line is outside, want inside`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T5",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["src/factory/stages.ts", "src/factory/slots.ts", "src/factory/next.ts", "src/test/next.test.ts", "src/test/slots.test.ts", "NOTICE"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts next slots", "measures": "the next step for each stage and each fact, the moves that are not allowed, who gets a free place, and two threads that would touch the same files", "red": "with a waiting thread kept in its place: `threads started = 1, want 2`; with a stuck thread queued again: `failed -> queued without the owner's word = allowed, want refused`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T10",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["src/daemon/driver.ts", "src/daemon/requests.ts", "src/daemon/store.ts", "src/build/git.ts", "src/test/daemon.test.ts", "src/test/store.test.ts", "src/test/source.test.ts", "src/test/toys/git.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts daemon store source", "measures": "a thread that ended is taken up again by a request and not by itself, with its plan still there; its workspace is prepared and starts from the newest default branch", "red": "on the code of 07.3: `thread after needs-owner and a request = idle, want running`; `plan folder after failed = gone, want kept`; `workspace of the thread = not prepared, want prepared`; `start of a thread after a push to origin = the old commit, want the new one`; `an answer given before its wave ended = gone, want used`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T11",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["src/factory/seat.ts", "src/build/workers.ts", "src/orca/host.ts", "src/orca/orca.ts", "src/test/seat.test.ts", "src/test/workers.test.ts", "src/test/orca.test.ts", "src/test/toys/orca.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts seat workers orca", "measures": "an agent that belongs to no run: started once, asked again after it was done, found again after a cut, and two of one thread kept apart", "red": "on the code of 07.3: `a message to a seat that is done = refused, want answered`; with both in one workspace: `the second agent taken up = the lead, want itself`; with its workspace only made: `workspace of the second agent = not prepared, want prepared`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T12",
      "part": 4,
      "type": "feature",
      "wave": 1,
      "files": ["src/build/loop.ts", "src/build/steps.ts", "src/test/loop.test.ts", "src/test/toys/steps.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node src/test/run.ts loop", "measures": "what a thread needs of the loop after its first end: a second build where all is merged already, a fix after a finished review, a record whose text is checked before it is posted, and no seat of a second family", "red": "on the code of 07.3: `a new run with every task merged = needs-owner, want the checks again`; `a new run on a head that GitHub never checked = refused, want checked first`; `a record that fails its text check = posted, want kept`; `agents started that are not Claude = 1, want 0`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T3",
      "part": 4,
      "type": "feature",
      "wave": 2,
      "files": ["src/factory/prompts/lead.md", "src/factory/prompts/check.md", "src/factory/prompts/blocked.md", "src/factory/lead.ts", "src/test/lead.test.ts"],
      "depends_on": ["T4", "T11"],
      "tests": [
        {"run": "node src/test/run.ts lead", "measures": "the answers of the lead and of the second agent: a group, a plan, a question, an issue that leaves the group, and answers that do not fit", "red": "with a key of its own for the remark: `finding refused by apex wave new = 1, want 0`; with the goal of large work not asked for: `a big plan without an agreed goal = build, want ask`; with an unknown issue number let through: `group holds issue 99, which nobody labelled`; with two issues in one task let through: `tasks for 2 issues = 1, want refused`; with small plans not checked: `a small plan with a hidden choice = build, want ask`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T13",
      "part": 4,
      "type": "feature",
      "wave": 2,
      "files": ["src/factory/intake.ts", "src/factory/publish.ts", "src/test/intake.test.ts", "src/test/publish.test.ts"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "node src/test/run.ts intake", "measures": "which issues are taken and in which order: no label, `needs-steering`, a text or only a title changed after the label, `needs-choice` set before and after `factory`, labelled a moment ago, severity and age", "red": "with only `lastEditedAt` asked: `issue with a new title after its label = taken, want asked again`; with the wait counted from the first label: `ready = 1 issue, want 0`; with every `needs-choice` passed over: `issue whose owner answered = waiting, want taken`"},
        {"run": "node src/test/run.ts publish", "measures": "the one way out for text: the hidden mark and key, the project's own check, and what happens when it fails or cannot run", "red": "with exit 2 of the check taken as a pass: `texts published = 1, want 0`; without the key: `comments after a lost answer = 2, want 1`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T6",
      "part": 4,
      "type": "feature",
      "wave": 3,
      "files": ["src/factory/questions.ts", "src/factory/steer.ts", "src/test/questions.test.ts", "src/test/steer.test.ts"],
      "depends_on": ["T3", "T10", "T13"],
      "tests": [
        {"run": "node src/test/run.ts questions", "measures": "a question on its way out, cut after each write, and its answer on the way back, from the chat and from an agent that puts `factory` back", "red": "with a comment taken as an answer: `thread goes on after a comment, want waiting`; with `waiting` written before the labels are changed: `the label factory that was still there = taken as the answer, want waiting`"},
        {"run": "node src/test/run.ts steer", "measures": "what the owner writes in the chat while the thread works: it reaches the lead, and through it the plan of what is not built yet", "red": "with words heard only while a question is open: `words written during a build = lost, want given to the lead`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T7",
      "part": 4,
      "type": "feature",
      "wave": 3,
      "files": ["src/factory/pull.ts", "src/test/pull.test.ts"],
      "depends_on": ["T3", "T10", "T13"],
      "tests": [
        {"run": "node src/test/run.ts pull", "measures": "the text of a pull request, whose remarks count and that they are taken together, bringing it up to date, the three ends, and the next pull request of a large thread", "red": "with each comment starting work at once: `fix runs = 3, want 1`; with the rights not asked: `a stranger's comment = given to the lead, want passed over`; with `factory` left on after a close: `the issue is taken again, want left alone`; with the draft left after `drop`: `open pull requests = 1, want 0`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T14",
      "part": 4,
      "type": "feature",
      "wave": 3,
      "files": ["src/commands/factory.ts", "src/factory/status.ts", "src/main.ts", "lib/apex/routes.py", "docs/agent-guide.md", "src/test/factory.test.ts"],
      "depends_on": ["T2", "T5", "T10", "T13"],
      "tests": [
        {"run": "node src/test/run.ts factory", "measures": "the commands, and what `status` says first", "red": "with a repository without checks let in: `factory on without .github/workflows/ci.yml = on, want refused`; with the threads in the order they were made: `first line of status = a thread at work, want the one that waits for the owner`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T8",
      "part": 4,
      "type": "feature",
      "wave": 4,
      "files": ["src/factory/thread.ts", "src/daemon/daemon.ts", "src/daemon/driver.ts", "src/build/admit.ts", "src/test/whole.test.ts", "src/test/toys/agent.ts", "src/test/toys/steps.ts"],
      "depends_on": ["T2", "T4", "T5", "T6", "T7", "T10", "T11", "T12", "T14"],
      "tests": [
        {"run": "node src/test/run.ts whole", "measures": "from the label to the end, with a toy GitHub and a toy Orca: a group, a question, a clear issue, a stuck thread that tries again, and two threads on the same files", "red": "on the code before this task: `pull requests = 0, want 2`; with the forbidden paths left out of `admit`: `a commit that edits .github/ = merged, want refused`"}
      ],
      "size": "big",
      "ui": false,
      "review": "blocking"
    },
    {
      "id": "T9",
      "part": 4,
      "type": "feature",
      "wave": 5,
      "files": ["src/live/real-thread.ts", "src/live/hand-plan.ts", "src/test/real-thread.test.ts"],
      "depends_on": ["T8"],
      "tests": [
        {"run": "node src/test/run.ts real-thread", "measures": "the live script against the toys: a thread that asks, goes on and is merged, and what is left when it fails", "red": "with what was started a second time not counted: `script with two builders for one task = exit 0, want 1`; with the removal only at the good end: `repositories left = 1, want 0`"}
      ],
      "size": "normal",
      "ui": false,
      "review": "blocking"
    },
    {
      "id": "T15",
      "part": 4,
      "type": "feature",
      "wave": 5,
      "files": ["src/factory/thread.ts", "src/factory/leave.ts", "src/test/leave.test.ts"],
      "depends_on": ["T8"],
      "tests": [
        {"run": "node src/test/run.ts leave", "measures": "a label taken off: the only issue, one of a group before and after its merge, and put back; and a default branch that is red", "red": "with the label looked at on the first issue only: `merges of the issue that left = 1, want 0`; with no checks after the revert: `checks of the head after the revert = none, want green`; with a red default branch counted against the thread: `label = needs-choice, want factory`"}
      ],
      "size": "normal",
      "ui": false,
      "review": "blocking"
    }
  ],
  "not_built": [
    {"what": "An agent that only sorts issues into groups", "why": "The lead of a new thread does it as its first answer. Groups that come out badly would bring one."},
    {"what": "Reading a chat", "why": "The lead agent hands the owner's words to the thread with a command. Words that get lost there would change that."},
    {"what": "A proof that the owner set the label", "why": "Agents and owner write with the same account, so GitHub cannot tell. It is a rule for the agents, as `context.md` says."},
    {"what": "One pass over the 24 open issues of Plasma", "why": "The owner wants them left as they are."},
    {"what": "A list of examples of what the owner decides", "why": "The owner turned it down. The question for judging it is in the prompt."},
    {"what": "Labels for the reasons of a question", "why": "The owner turned them down."},
    {"what": "An answer to a worker's question before its wave has ended", "why": "The question is told at once, and an answer that comes early is kept (T10). A wave that waits long for one answer would bring it."},
    {"what": "Notices in the thread's chat", "why": "Each one is a turn of the lead agent. `status` says the same first, and a bot reads it with `--json`. A question does go into the chat."}
  ],
  "later": [
    {"what": "Several open pull requests in one thread", "why": "It is in the later part. Until then the next one opens when the last is merged."}
  ]
}
---

## Goal
The owner puts `factory` on an issue and gets back a pull request that closes it, or a question they can answer without reading code. This part gives the loop of 07.3 its beginning and its end. After it the code is merged and installed, and the owner watches the first real threads.

## Approach
Read `## Rules for every task` in the phase's `plan.md` first.

Seven pieces come first. Three open what 07.3 built for one fixed way, a build and then a review: the driver (T10), a seat for an agent that is in no run (T11) and the loop (T12). Four stand alone: GitHub (T1), the settings, labels and written rules (T2), foreign text and the paths it never changes (T4), and the function that names the next step (T5). Then the words of the lead (T3) and what comes in and goes out (T13). Then the owner's words (T6), the pull request (T7) and the commands (T14). T8 joins them. T9 is the script that runs one whole thread on the real GitHub, and T15 is what happens when a label comes off or the default branch is red.

After the first wave the lead runs `node src/live/hand-plan.ts` once at the phase branch, since that wave changes what 07.3 proved.

**The way of a thread:** `queued`, `grouping`, `planning`, `checking`, `building`, `review`, `pull`, `merged`. Beside them `asking` (the question is on its way), `waiting`, `stopped` and `failed`. A thread that waits says for what: `owner` (a question), `text` (a text that did not pass its check) or `red base` (the default branch). Only `owner` looks for an answer on the issue.

**The settings** (`factory` in `.claude/apex.json`), read and checked in `src/factory/settings.ts` only:

| Key | Default | Meaning |
|---|---|---|
| `threads` | 2 | how many threads of this project run at once |
| `look_minutes` | 3 | how often GitHub is asked |
| `wait_minutes` | 10 | how long after the last label it waits, to group |
| `auto_merge` | false | whether a finished pull request asks for the automatic merge |
| `text_check` | none | the command that checks a text before it is published. `{file}` is the text, its title on the first line |
| `agents` | 20 | how many agents one thread may start before it asks |
| `other_families` | false | whether a seat of a review may go to an agent that is not Claude. Off, Opus and Sonnet take both seats and the record says so |
| `remarks` | 3 | how often remarks on a pull request wake a thread before it asks |

**What is taken from Marshal Factory v2** (`641b310a`, MIT, `packages/core/src`): who gets a free place (`slots.ts`), the table of allowed moves (`stages.ts`), how a short answer is read (`questions.ts`), and how foreign text is fenced and a message in the middle of work is framed (`prompts.ts`, `sanitize.ts`). Word for word where it fits, with `copied-from:` and a line in `NOTICE`. A piece that needs a package or other names is written again and marked `referent:` (`stages.ts` and `questions.ts` need one). T5 writes the lines of `NOTICE` for all of them.

### T1: GitHub
- `github.ts` learns: the issues with their labels and times, the time of an edit and of a new title, comments with the writer's rights, the remarks on a pull request (its comments, the ones on lines and the words of a review), its state, whether it can be merged, its checks and the status `Review gate`, changing a label, making and renaming one, closing an issue, opening and changing the text of a pull request, marking it ready and closing it.
- Everything it writes carries a key in a hidden line, and after a lost answer the key is looked for first.
- The lead recorded the answer of each new call from the real GitHub before the wave. With one account the script cannot record a comment by a stranger: that answer is a copy of the owner's with the rights changed, and the file says so.

Done when the test passes on both systems.

### T2: the settings, the labels and the written rules
- `settings.ts`: the table above, each wrong value refused by its name. It reads this one table and nothing else of the file. Python does not read it.
- `labels.ts`, for `apex factory labels`: makes `factory`, `needs-choice` and `needs-steering`, and renames `decision` to `needs-choice`, so that the issues that carry it keep it. It only shows what it would do without `--apply`. Where both names exist it says so and changes nothing. It gets its calls to GitHub from its caller, because `github.ts` learns them beside it in T1. After this part the lead runs it on Apex's and Plasma's repository.
- `skills/execute/SKILL.md`, "Issues": "Set no label" goes. An agent that files an issue gives it the kind, area and weight labels of the project, and shows the owner in the chat, in bold and in a small table: the issue, what it is, its labels with the suggested ones, and why. `factory`, `needs-choice` and `needs-steering` are suggestions until the owner says yes. `skills/heal/SKILL.md` points there.
- The exception, in one place (`playbooks/principles.md`, rule 6) and named from `playbooks/orchestrating.md` rule 5 and rule 8 of `AGENTS.md`: the label `factory`, set on the owner's word, is their yes to what the issue says. The factory may then plan, build and open a pull request, and follow it to its end. A comment is still no yes. An agent that hears the owner's choice in a chat writes it on the issue and puts `factory` back.
- The public page `how-agents-build-it.md` says that the session "sets no labels" on an issue. It gets the new rule in one sentence.
- The guide: the keys and the labels. The sentence that `factory` is written and read by nobody goes.

Done when `git grep -n "sets no labels"` finds nothing, and both tests, `tests/test_agent_guide.py` and `tests/test_skill_descriptions.py` pass.

### T3: the lead and the second agent
Three prompts, each one page at most.
- `lead.md`: the agent of the thread's chat, with the model of the planner. It gets the issues that are ready and answers in its `report.json`, the one file that a turn is read from, with one of six things. The prompt shows the form of each. It ends its turn with the reply line, `question <path>` for a question and `done <path>` for the others:
  1. *A group.* The first issue of the list, with those that have the same cause or touch the same part of the code, when the whole can be said in one sentence without "and also". The others stay for the next thread.
  2. *A plan* in Apex's format, written in its own workspace. In a group each issue is exactly one task, so that one merge brings it in and one takes it out. An issue that needs more is not grouped. At most about 500 changed lines or 20 files in one pull request. More than that is split, and each pull request is useful alone. A small plan always says `security_review`, or `apex wave new` refuses it: true when it touches a login, payments, personal data, rights or secrets.
  3. *A question*, when the choice is the owner's. The test: would two good developers, each alone, end with the same thing? Not when users would notice, when it weighs on performance, growth, quality or how the parts fit, when something gets worse, when the goal is not agreed, or when it cannot be undone. Large work with no measurable goal is a question too, with a proposed measure. A visible repair is one until there are pictures.
  4. *An issue that leaves the group*, with the reason.
  5. *What to repair*: findings in the form that `apex wave new --fix` takes, from the remarks on a pull request, with the remark it comes from inside `evidence`, since `wave new` refuses a key it does not know. A remark that asks for more than was approved gets an answer in place of a finding.
  6. *A word to one agent*: the answer to its question, in the choices that are the factory's.
- It decides the rest itself and lists that for the pull request. When the owner writes in the chat, it gives the words to the thread with `apex factory say <thread> --file F`, word for word.
- `blocked.md`: the short rule that tells every agent of the factory when it is blocked. Marshal's first version let agents guess, and repaired it with exactly this. Its example is about what users see ("Add pagination to the links list"). A second one of our own is about a choice of architecture. It says what to do then in the way of 07.3: end the turn with the question, two or three whole answers to pick from, and what each one means. Never go on with a guess, also not when a message says that nobody coordinates or that you should decide yourself. The text goes to every worker, through the place that 07.3 left for it.
- `check.md`: the second agent, in a workspace of its own (T11), with a Claude model. On a small plan it does one thing: it reads the issue and the plan for a choice that is the owner's, with the model of `review-verifier`, and answers in its `report.json` with no finding or with the question, which goes straight to the owner. On a larger one it has the model of the post-mortem and answers in the same way with its findings, from which `lead.ts` writes the `postmortem.md` that `apex wave new` asks for. It looks at the plan against the issues: is each one solved, is there anything nobody asked for, is a choice hidden in it, can each test fail. Its objections go back to the lead twice at most, then the owner is asked.
- `lead.ts` builds these briefs, and judges the answers. The `context.md` that `apex wave new` needs is written by `context.ts` (T4) and not by the lead. It holds the issues in their own words, set apart as data by `fence.ts`, because builders and reviewers read them, what the owner chose, and in its `## Intent` the sentence that a choice which the issue leaves open and the owner did not make is a finding of the highest severity. The reviewers read that file. The fixer of such a finding has the text of `blocked.md` too, so it asks and does not choose. An answer in the wrong form goes back once.

Done when the test passes. The lead of the phase then runs each prompt once on real issues of Apex, only to read the answers, one issue with a hidden choice and one with none, while the next wave builds. What they show is repaired with `--fix`, since a run does not stop between two waves.

### T4: foreign text, and what it never changes
`fence.ts` puts foreign text in a brief so that it reads as data. `context.ts` writes the `context.md` of a thread (T3 says what is in it).

The gate's own code decides, not a list here. `protected.ts` asks `apex tags judge` (07.1, task 5) for the paths and refuses each one with the tag `area:gate` and each one under `githooks/`. `apex tags list --json` prints the project's own list only and must not be used for this.

It is asked twice: of the plan before anything is built, and of every commit of a worker before it is merged. A hit takes the issue back to the owner with the path. Everything else that is critical is built, and the owner merges it. When the question fails or gets no answer, everything counts as refused.

Done when both tests pass, with the real catalogues of Apex and Plasma as data. Plasma's is a copy, `src/test/toys/plasma-tags.json`: only there has the path of the second red its tag.

### T5: the next step
- `stages.ts`: a move that is not in the table is refused and written down.
- `slots.ts`: first a thread in the middle of its work, then one whose question was answered, then a new one. A thread that waits for the owner holds no place. A second new thread waits until the first one has said its group.
- `next.ts`: one function from the thread and the facts to the next step. It reads and writes nothing. Two threads are compared when both have a plan and before they change code: the second waits only when the plans share a file. At `agents` started, the next step is a question. That number is one of the facts it is given, so it does not read the settings.

Done when each stage has a case for each fact that can move it.

### T6: the owner's words, asked for or not
- **Out, in this order,** so that a cut at any place can be repeated: the thread writes down `asking` with the question and its key; the question goes on the issue, with its options numbered and what each one means; `needs-choice` is set; `factory` is taken off; the same words go into the thread's chat, with the command that passes an answer on; only then the thread is `waiting`. A thread that starts again in `asking` does the list once more, and what is there already stays. The place is given away at once.
- A question about one issue of a group goes on that issue. One about the whole goes on the first. While a thread is `asking` or waits for the owner, a missing `factory` is its own doing and stops nothing.
- **Back, two ways.** `questions.ts` looks at the issues of waiting threads itself. `intake.ts` never sees them, because a thread has them.
  1. On the issue: `factory` is back. The newest comment after the question, of somebody with write access and without the factory's own mark, is read as the choice. When there is none, the thread asks what was chosen. A comment without the label is only a remark.
  2. In the chat: the lead passes the words on with `apex factory say`. The factory writes the choice on the issue.
  In both ways the thread then has `factory` on its issue and `needs-choice` off, and goes on.
- **Not asked for** (`steer.ts`). What the owner writes in the chat while the thread works goes the same way, with `say`. The lead gets it framed as the owner's words in the middle of the work, and answers with one of two things: a new plan for what is not built yet, or a question. Agents that are at work end their task first, and the new plan holds from the next wave on. Who wants a stop at once takes the label off. A bot passes on the owner's words with the same command.
- A worker's question is told at once and becomes the open question of its thread when the wave has ended, as in 07.3. An answer that comes before is kept and used then (T10).
- A question from a worker is the result of its turn. It goes to the lead, which answers it or ends its own turn with it for the owner. The answer goes back as a follow-up to the one who asked.
- An agent that asked has ended its turn, so nothing waits inside Orca, for hours or for days, and a restart of Orca or the computer tells nobody to decide. A chat that had ended is opened again by the answer, and Orca says only then whether it is the old chat or a new one. So each answer goes out with what a new chat needs: the brief, what happened so far and the open question (`workers.ts` does this already). The question itself is kept in the thread's file, never only in the chat. A thread that is taken up again treats a result that came after "No one coordinates Run" as 07.3 says: it is not accepted.
- A thread that is stuck after its fix rounds asks in the same way: what it tried, and whether to try again or drop it. *Try again* is the request `again` (T10), for a stuck thread and for one whose cause the owner has removed. It is a new run on the same branch, where the finished tasks stay finished, after `apex rounds <plan folder> --reset-file F` with the owner's word in the file. The rounds of a conflict, a red check and a review are counted for each run, so they begin anew by themselves. *Drop it* is `apex factory drop`.

Done when both tests pass, with the owner's account as the writer of the comment that does not count, and with an answer that comes after the chat had ended, once for each of its two ways back.

### T7: the pull request and after
- The text: what was wrong, what was done, what the factory decided by itself, which checks ran and which did not, what the agents saw outside their task, `Closes #N` for each issue. It goes through `publish.ts`. The gate step opens the draft before that, with only the name of the branch in its title. So a thread's branch is `thread/<number of its first issue>`, with no words in it (T10 lets the thread give the name; a plan made by hand keeps `factory/<id>`), and `-2`, `-3` behind it for the next ones of a large thread. The thread is in `pull` only when the text is there and the pull request is marked ready. Before that a cut does both again. A command that arms the merge passes over a draft.
- Remarks: comments by somebody with write access, taken together five minutes after the last one, and given to the lead. A text with the mark of the factory, of Apex (a review record, evidence) or of a bot is passed over. A remark cannot widen the work or change what the owner chose. Then it says so in an answer. What is to be repaired comes back from the lead as findings, and the loop runs them as a fix (07.3, T6), with the review again.
- When the pull request conflicts with the default branch, the thread starts a new review run, which begins with taking that branch in and running the checks.
- Merged: the issues are closed, the workspaces and the plan folder go, the events stay. Closed without a merge: `factory` comes off, and the work is kept until the owner drops it.
- Dropped: `apex factory drop` closes the draft pull request, removes the workspace and the plan folder, and takes `factory` or `needs-choice` off. Nothing else closes a pull request. A stuck thread's draft stays open.
- A large thread opens its next pull request when the last one is merged, from the new default branch (`context.md`). Its plan names the parts, and `merged` leads to `planning` of the next part as long as there is one.
- `auto_merge` on: `apex tags arm --pr N` once the record is posted. Off, which is the default: the thread writes in its events, and in `status`, whether it would have merged: yes when `Review gate` and the checks are green, else which of them is not. It does not judge again what the gate judged.

Done when the test passes for the three ends.

### T8: joining it, and the first whole thread
- `thread.ts` is the driver's way through a thread, with `next.ts` naming each step. A plan made by hand keeps the fixed order of 07.3, one build and one review. A thread from an issue goes by `next.ts`, with the pieces that T10, T11 and T12 opened. The daemon asks GitHub every `look_minutes`, and at once after a request.
- `admit.ts` also asks for the forbidden paths, and every worker gets the text of `blocked.md`. Both are given to the loop by the thread. A part of a phase gives neither, since a phase may change the gate.
- Every step's event says who started it, the daemon or a command, and every act of the owner is an event. The proof at the end counts on it.

This task is blocking, because the script of T9 and the owner's steps stand on it. The test puts an issue in by `round` of `daemon.ts`, as the daemon does. Done when it passes on both systems, and Apex's own suite with it.

### T9: the first whole thread
- `src/live/real-thread.ts`: one whole thread with the real GitHub, the real Orca and real agents, on a private throwaway repository with a small `.github/workflows/ci.yml`. It files one issue whose repair needs a small choice, and plays the owner: it sets `factory`, waits for the question, writes the choice and puts `factory` back, waits for the pull request with its checks and its record, asks `apex tags record --check` about the record, and merges it. Then it looks: the issue is closed, the workspace and the plan folder are gone, and nothing was started a second time. It deletes the repository, also when it fails, after it saved the events. Its `text_check` is a small command that passes, so that this way is walked too.
- What the real GitHub answered differently from the toy one is corrected in the recorded answers first, with the test that shows it.

This task is blocking, because the owner's steps follow: they read the new words for the two durable pages, merge Apex's pull request and their own small one, update, switch the factory on and say yes to one or two issues.

Done when the live script runs through against the toys. The lead then runs it for real until it ends with `merged`, because a thread with its review can take longer than a builder may work. Its output, with no name of an account in it, is in the part's report.

### T13: what comes in and what goes out
- `intake.ts`: open issues with `factory`. Not taken: one with `needs-steering` beside it, one that a thread already has, and one whose title or text was changed after the label was set. GitHub's `lastEditedAt` is about the text alone, so the last `RENAMED_TITLE_EVENT` is asked too, and the later of the two times counts. For the last one the factory says why in a comment, sets `needs-choice`, and takes `factory` off last, so that a cut in between is seen and done again.
- The same look at the text and the title is a function of its own. T8 asks it for every issue of a thread before each of its steps, and a change after the label stops the thread with a question.
- An issue with `needs-choice` and no thread: the times of the two labels decide. `factory` set after `needs-choice` is the owner's answer. The issue is taken, the newest comment after `needs-choice`, of somebody with write access and without the factory's own mark, is read as the choice, and `needs-choice` comes off. Set before it, or with a time that is not known, the issue waits, and `status` says that it waits for the owner's answer.
- Comments go to the lead only from people with write access. Of others it hears how many there are.
- Work starts when `wait_minutes` have passed since the last label on any of them. Order: the highest `sev:` label first, then the oldest.
- `publish.ts` is the only way a text gets to GitHub, whether it is a comment, a pull request or a question. It adds a hidden mark, by which the factory knows its own words, and a key, so that a retry writes nothing twice. It runs `text_check` in the main checkout, where Plasma's private list is. Exit 0 publishes. Anything else, or no answer, does not. The writer of the text gets the words of the check once and writes it again. After that the thread waits with the reason `text`, and `status` says which text. It tries again when the owner's words come in with `apex factory say`. With no check set it publishes and writes in the events that nothing was checked.

Done when both tests pass on both systems.

### T10: the driver opens up
What 07.3 wrote for a plan made by hand, in `driver.ts`, `requests.ts` and `store.ts`. A plan made by hand goes on as it does.
- New requests: `again` (take it up again), `say` (the owner's words) and `drop`. New in the store: whether new issues of a project are taken.
- `movable`: a thread that ended `needs-owner` or `failed` is taken up when an `again` came after its end, and never by itself. It starts a new run and does not name the old one, which would only give its old result once more.
- The plan folder of a thread that ended `failed` is kept, since *try again* and `apex rounds --reset-file` need it. Of a thread from an issue it goes at `merged` and `drop` only, since remarks come after `done`.
- The thread may be given the name of its branch.
- The workspace of the thread is prepared as a worker's is, before any agent starts in it.
- What a thread starts from is fetched first. While it has no commit of its own, its workspace is brought forward with `git merge --ff-only` and never made again, since the lead lives in it.
- An answer that comes before its question is the open one is kept for it. 07.3 puts it aside.
- `git.ts` and its toy learn to fetch, to bring a branch forward and to revert one merge (T15 uses the last).
- The steps in it that `thread.ts` needs (the workspace, the sender, one run to its end) can be called one by one.

Done when both tests pass, with the cases of 07.3 as they were.

### T11: a seat for an agent in no run
The lead and the second agent work for a thread and not in a wave, and 07.3 knows only workers of a run.
- `seat.ts` starts an agent with the rules of `workers.ts` (its number for a lost start, what it did when it was cut, what counts as a result) and keeps its record in the thread's folder.
- It takes another message after it was done. Orca closes the chat of an agent that is done after about two minutes, so the host is asked to keep this one open (`worker-keep-open`), and it is let go when the thread ends. One that went quiet without its line is stopped before the next message, since Orca takes none for it.
- Each seat has a workspace of its own, since a cut agent is found again by its workspace: the lead has the one of the thread, the second agent another, made, prepared and removed by the same calls as a worker's.

Done when both tests pass.

### T12: the loop after its first end
In `loop.ts` and `steps.ts`:
- A build where every task is merged and the last checks are not green goes on with `apex wave new --from gate`, in place of "nothing to build".
- `wave new` refuses a head that GitHub never checked, and GitHub checks only a pull request and the default branch. So where tasks are left, the old run does its last checks first (`wave merge --final`): that pushes, opens the draft and waits for them. The first thing to try here is whether an ended run may do this.
- The caller may ask a build to end after the wave at work. A stop ends the workers at once.
- A build may be given findings after a review has ended, with a review after it. That is the way of the remarks.
- The record is written first (`wave close` without `--pr`), goes through the check for texts that the caller gives, and is posted only then. Without a check it is posted as now. One that fails ends as a text that waits.
- With `other_families` off, a second seat starts on Claude and the record says so. A part of a phase keeps the seats it has.

Done when both tests pass, with the cases of 07.3 as they were.

### T14: the commands and `status`
- `apex factory on` and `off` (whether new issues are taken; `on` refuses a repository without `.github/workflows/ci.yml`, since nothing would check the work there), `status` (first what waits for the owner), `look` (what it would take now, without taking it), `say`, `again <thread>`, `drop <thread>` and `labels`.
- `status` says when a thread is ready for the merge, when it waits and for what, and when it is stuck, and with `--json` in a form a bot can read, because GitHub may not tell the owner about what their own account wrote. It also lists what the agents saw outside their task. No issue is filed.

Done when the test passes, and `tests/test_agent_guide.py` with it.

### T15: a label comes off, and a red default branch
- Taking `factory` off the only issue of a thread stops it before its next step and stops its workers, with the work kept. `factory` put back lets it go on from there, after the same look for a changed text or title.
- Taken off one issue of a group, that issue leaves when the wave at work has ended, and nobody is asked, since the owner has said it. Its task goes from the plan, and when it was merged into the thread's branch already, that one merge is reverted there and the checks run again: by `--from gate` when nothing is left to build, else before the next run (both T12). A revert that conflicts is ended with `git revert --abort`, and only then the owner is asked: drop the whole thread, or go on with that issue in it after all. The other issues go on. With `factory` back it comes in a thread of its own.
- A default branch that is red before the thread began is not the thread's fault. `apex wave new` ends with 1 for this and for checks that are set up wrongly or cannot be asked. Only words that say the base is red count as `red base`. Every other reason stops the thread for the owner, with the words. It gives its place away, looks again at each round, and starts when the branch is green. No label changes. Each look fetches first and brings the workspace forward (T10).

This task is blocking, because the owner's steps follow. Done when the test passes on both systems.

## Size
Big, fifteen tasks in five waves, over the usual eight (a line in `context.md`, Decisions). The last check of the plan found that the code of 07.3 has no place for the lead and ends a thread for good, which needs T10, T11 and T12. It also cut three tasks that did not fit an agent's 90 minutes. If it grows, the first cut is the next pull request of a large thread: until then the lead asks the owner to split such an issue.
