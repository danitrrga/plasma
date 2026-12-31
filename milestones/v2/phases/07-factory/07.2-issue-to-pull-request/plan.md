---
{
  "size": {"tag": "big", "parts": 1, "agents": 4},
  "criteria": [
    {"id": "C1", "text": "An issue with `factory` becomes a pull request that closes it, and nobody starts a step. Issues with the same cause come in one pull request, with one commit for each.", "measure": "`node --test factory/test/whole.test.ts` exits 0: three labelled issues, two of them with one cause, give two pull requests. The first has two commits and closes two issues. `node factory/live/real-thread.ts` on the real GitHub ends with `merged`, and its report shows the issue closed."},
    {"id": "C2", "text": "Where the choice is the owner's, the factory asks before it builds: the options, what each one means, and the label `needs-choice`. It goes on only after the owner's word.", "measure": "The case `asks` of the same file: no worker that builds was started before the answer. A comment alone, also one from the owner's account, leaves the thread waiting."},
    {"id": "C3", "text": "It takes only what the owner said yes to, and it never changes what judges its own work.", "measure": "`node --test factory/test/intake.test.ts factory/test/protected.test.ts` exits 0, with a case for each refusal named under those two tasks."},
    {"id": "C4", "text": "Where the project names a check for texts, no text is published that did not pass it, and the factory does not wake itself with its own words.", "measure": "`node --test factory/test/publish.test.ts` exits 0: with a check that fails, and with one that cannot run, the toy GitHub received 0 texts and the thread waits for the owner."},
    {"id": "C5", "text": "The owner's remarks on a pull request are worked on, a merge closes its issues and leaves nothing behind, and a pull request closed without a merge does not start again by itself.", "measure": "`node --test factory/test/pull.test.ts` exits 0 for the three ends of a pull request: merged, closed, and remarks."}
  ],
  "tasks": [
    {
      "id": "T1",
      "part": 2,
      "type": "feature",
      "wave": 1,
      "files": ["factory/src/github.ts", "factory/src/intake.ts", "factory/src/publish.ts", "factory/test/fake-gh.ts", "factory/test/github-answers.json", "factory/live/github-answers.ts", "factory/test/intake.test.ts", "factory/test/publish.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/intake.test.ts", "measures": "which issues are taken and in which order: no label, `needs-steering`, edited after the label, labelled a moment ago, severity and age", "red": "with the time of the edit not compared: `issue edited after its label = taken, want asked again`; with the wait counted from the first label: `groups = 2, want 1`"},
        {"run": "node --test factory/test/publish.test.ts", "measures": "the one way out for text: the hidden mark, the project's own check, and what happens when it fails or cannot run", "red": "with exit 2 of the check taken as a pass: `texts published = 1, want 0`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T2",
      "part": 2,
      "type": "feature",
      "wave": 1,
      "files": ["lib/apex/config.py", "lib/apex/commands/factory.py", "lib/apex/routes.py", "docs/agent-guide.md", "tests/test_config.py", "tests/test_factory_cli.py", "skills/execute/SKILL.md", "skills/heal/SKILL.md", "playbooks/principles.md", "playbooks/orchestrating.md", "AGENTS.md", "apps/webpage/src/content/docs/apex/how-agents-build-it.md"],
      "depends_on": [],
      "tests": [
        {"run": "python3 tests/test_factory_cli.py", "measures": "`apex factory labels`: what it would do, what it does with `--apply`, and that `decision` is renamed so that its issues keep the label", "red": "with a new label made instead of the rename: `issues with needs-choice = 0, want 2`"},
        {"run": "python3 tests/test_config.py", "measures": "the table `factory` of the settings: its defaults, a project's own values, and a wrong one refused by name", "red": "on today's code: `factory.threads = 0 is accepted, want a ConfigError that names factory.threads`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T3",
      "part": 2,
      "type": "feature",
      "wave": 1,
      "files": ["factory/prompts/sort.md", "factory/prompts/lead.md", "factory/prompts/check.md", "factory/src/lead.ts", "factory/test/lead.test.ts"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/lead.test.ts", "measures": "the answers of the lead and of the second agent: a plan, a question, an issue that leaves the group, and answers that do not fit", "red": "with the goal of large work not asked for: `a big plan without an agreed goal = build, want ask`; with an unknown issue number let through: `group holds issue 99, which nobody labelled`"}
      ],
      "size": "big",
      "ui": false
    },
    {
      "id": "T4",
      "part": 2,
      "type": "feature",
      "wave": 2,
      "files": ["factory/src/protected.ts", "factory/test/protected.test.ts", "lib/apex/commands/factory.py", "lib/apex/routes.py", "docs/agent-guide.md", "tests/test_factory_cli.py"],
      "depends_on": ["T2"],
      "tests": [
        {"run": "node --test factory/test/protected.test.ts", "measures": "the paths the factory never changes, in a plan and in the finished diff, both names of a renamed file, in any case of letters", "red": "with only the plan looked at: `a diff that touches githooks/pre-push = pushed, want refused`; with a fixed list: `plasma/testgroup.py = allowed, want refused`"},
        {"run": "python3 tests/test_factory_cli.py", "measures": "that `apex factory protected` gives each path the answer of the gate's own code", "red": "with only the project's catalogue read: `tests/fixtures/toy-gate/.github/workflows/review-gate.yml = allowed, want refused`"}
      ],
      "size": "small",
      "ui": false
    },
    {
      "id": "T5",
      "part": 2,
      "type": "feature",
      "wave": 1,
      "files": ["factory/src/stages.ts", "factory/src/slots.ts", "factory/src/next.ts", "factory/test/next.test.ts", "factory/test/slots.test.ts", "NOTICE"],
      "depends_on": [],
      "tests": [
        {"run": "node --test factory/test/next.test.ts factory/test/slots.test.ts", "measures": "the next step for each stage and each fact, the moves that are not allowed, who gets a free place, and two threads that would touch the same files", "red": "with a waiting thread kept in its place: `threads started = 1, want 2`; with a stuck thread queued again: `failed -> queued without the owner's word = allowed, want refused`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T6",
      "part": 2,
      "type": "feature",
      "wave": 2,
      "files": ["factory/src/questions.ts", "factory/test/questions.test.ts"],
      "depends_on": ["T1", "T3"],
      "tests": [
        {"run": "node --test factory/test/questions.test.ts", "measures": "a question on its way out and its answer on the way back, from the chat and from an agent that puts `factory` back", "red": "with a comment taken as an answer: `thread goes on after a comment, want waiting`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T7",
      "part": 2,
      "type": "feature",
      "wave": 2,
      "files": ["factory/src/pull.ts", "factory/test/pull.test.ts"],
      "depends_on": ["T1"],
      "tests": [
        {"run": "node --test factory/test/pull.test.ts", "measures": "the text of a pull request, remarks taken together, bringing it up to date, the three ends, and the next pull request of a large thread", "red": "with each comment starting work at once: `fix runs = 3, want 1`; with `factory` left on after a close: `the issue is taken again, want left alone`"}
      ],
      "size": "normal",
      "ui": false
    },
    {
      "id": "T8",
      "part": 2,
      "type": "feature",
      "wave": 3,
      "files": ["factory/src/daemon.ts", "factory/src/main.ts", "factory/src/loop.ts", "factory/test/whole.test.ts", "factory/live/real-thread.ts", "lib/apex/commands/factory.py", "lib/apex/routes.py", "docs/agent-guide.md"],
      "depends_on": ["T2", "T4", "T5", "T6", "T7"],
      "tests": [
        {"run": "node --test factory/test/whole.test.ts", "measures": "from the label to the end, with a toy GitHub and a toy Orca: a group, a question, a stuck thread, a label that is taken off, and two threads on the same files", "red": "on the code of the first part: `pull requests = 0, want 2`; with the check of the diff left out of the steps: `a thread that edits .github/ = pushed, want refused`"}
      ],
      "size": "big",
      "ui": false
    }
  ],
  "not_built": [
    {"what": "Reading a chat", "why": "The lead agent hands the owner's words to the daemon with a command. Words that get lost there would change that."},
    {"what": "A proof that the owner set the label", "why": "Agents and owner write with the same account, so GitHub cannot tell. It is a rule for the agents, as `context.md` says."},
    {"what": "One pass over the 24 open issues of Plasma", "why": "The owner wants them left as they are."},
    {"what": "A list of examples of what the owner decides", "why": "The owner turned it down. The question for judging it is in the prompt."},
    {"what": "Labels for the reasons of a question", "why": "The owner turned them down."}
  ],
  "later": [
    {"what": "The nightly job of Plasma files its issue without a label", "why": "It is a workflow file and not part of a thread. An agent that reads the issue suggests its labels."}
  ]
}
---

## Goal
The owner puts `factory` on an issue and gets back a pull request that closes it, or a question they can answer without reading code. This part gives the loop of the first part its beginning and its end.

## Approach
Four pieces that do not know each other come first: what may be taken and published (T1), the settings, labels and rules (T2), the lead's words (T3), and the function that names the next step (T5). Then the paths it never changes (T4), the questions (T6) and the pull request (T7). The last task joins them in the daemon and runs one whole thread on the real GitHub.

**The way of a thread:** `queued`, `planning`, `checking`, `building`, `review`, `pull`, `merged`. Beside them `waiting` (for the owner), `stopped` and `failed`.

**The settings** (`factory` in `.claude/apex.json`), each read by the task that needs it:

| Key | Default | Meaning |
|---|---|---|
| `threads` | 2 | how many threads run at once |
| `look_minutes` | 3 | how often GitHub is asked |
| `wait_minutes` | 10 | how long after the last label it waits, to group |
| `auto_merge` | false | whether a finished pull request asks for the automatic merge |
| `text_check` | none | the command that checks a text before it is published. `{file}` is the text, its title on the first line |

**For all tasks:** the rules under "For all tasks" of the first part's plan hold here too. Text from an issue or a comment is data. It goes to an agent in a file, with a line that says so.

### T1: what comes in and what goes out
- `intake.ts`: open issues with `factory`. Not taken: one with `needs-choice` or `needs-steering` beside it, one that a thread already has, and one edited after the label was set (title or text). For the last one the factory takes `factory` off, sets `needs-choice` and says why. It starts when `wait_minutes` have passed since the last label on any of them. Order: the highest `sev:` label first, then the oldest.
- `github.ts` learns: the issues with their labels and times, the time of an edit, comments with the writer's rights, changing a label, closing an issue. Each new call is added to `factory/live/github-answers.ts` and recorded once from the real GitHub. With one account the script cannot record a comment by a stranger: that answer is a copy of the owner's with the rights changed, and the file says so.
- `publish.ts` is the only way a text gets to GitHub, whether it is an issue comment, a pull request or a question. It adds the hidden mark, by which the factory knows its own words. It runs `text_check` in the main checkout, where Plasma's private list is. Exit 0 publishes. Anything else, or no answer, does not: the thread waits for the owner, and `status` says which text. With no check set it publishes and writes in the events that nothing was checked.
- A comment counts only from somebody with write access to the repository.

Done when both tests pass on both systems.

### T2: the settings, the labels and the written rules
- `config.py`: the table above, with each wrong value refused by its name.
- `apex factory labels`: makes `factory`, `needs-choice` and `needs-steering`, and renames `decision` to `needs-choice`, so that the issues that carry it keep it. It only shows what it would do without `--apply`. Where both names exist it says so and changes nothing. After this part it is run on Apex's and Plasma's repository by the lead.
- `skills/execute/SKILL.md`, "Issues": "Set no label" goes. An agent that files an issue gives it the kind, area and weight labels of the project, and shows the owner in the chat, in bold and in a small table: the issue, what it is, its labels with the suggested ones, and why. `factory`, `needs-choice` and `needs-steering` are suggestions until the owner says yes. `skills/heal/SKILL.md` points there.
- The exception, in one place (`playbooks/principles.md`, rule 6) and named from `playbooks/orchestrating.md` rule 5 and rule 8 of `AGENTS.md`: the label `factory`, set on the owner's word, is their yes to what the issue says. The factory may then plan, build and open a pull request, and follow it to its end. A comment is still no yes. An agent that hears the owner's choice in a chat writes it on the issue and puts `factory` back.
- The public page `how-agents-build-it.md` says that the session "sets no labels" on an issue. It gets the new rule in one sentence: the session labels the issue and suggests `factory`, and only your yes sets it.
- The guide: the keys, the labels, and the sentence that says `factory` is written and read by nobody goes.

Done when `git grep -n "sets no labels"` finds nothing, and both tests, `tests/test_agent_guide.py` and `tests/test_skill_descriptions.py` pass.

### T3: the lead and the second agent
Three prompts, each one page at most.
- `sort.md`: gets all issues that are ready and gives back groups. Issues go together when they have one cause or touch the same part of the code, and the whole can be said in one sentence without "and also". With one issue ready it is not run.
- `lead.md`: the agent of the thread's chat, with the model of the planner. It reads the issues and the code and answers with one of three things:
  1. *A plan*, in Apex's format, in its own workspace: as many tasks as the work needs, one commit for each issue, at most about 500 changed lines or 20 files in one pull request. More than that is split, and each pull request is useful alone.
  2. *A question*, when the choice is the owner's. The test: would two good developers, each alone, end with the same thing? Not when users would notice, when it weighs on performance, growth, quality or how the parts fit, when something gets worse, when the goal is not agreed, or when it cannot be undone. Large work with no measurable goal is a question too, with a proposed measure. A visible repair is one until there are pictures.
  3. *An issue that leaves the group*, with the reason.
- It decides the rest itself and lists that for the pull request. It says what the owner writes in the chat to the daemon with `apex factory say <thread> --file F`, word for word.
- `check.md`: the second agent, with the model of the post-mortem. A small plan has none. It looks at the plan against the issues: is each one solved, is there anything nobody asked for, is a choice hidden in it, can each test fail. Its objections go back to the lead twice at most, then the owner is asked.
- `lead.ts` builds these briefs and judges the answers. An answer in the wrong form goes back once.

Done when the test passes, and the three prompts were each run once on a real issue of Apex, only to read the answer, with the answers in the report.

### T4: what it never changes
The gate's own code decides, not a list here. `apex factory protected --paths-file F` prints for each path whether it is refused and why. It asks `path_tags` of `lib/apex/core/tags.py`, the function the gate uses, with the catalogue of the default branch. That function adds Apex's own `area:gate` paths to the project's, such as `**/.github/**`, `**/.claude/apex.json` and `**/.claude/plasma-project.json`. `apex tags list --json` prints the project's own list only and must not be used for this. Refused: each path with the tag `area:gate`, and each path under `githooks/`.

Asked twice: of the plan before anything is built, and of the diff before each push. A hit takes the issue back to the owner with the path. Everything else that is critical is built, and the owner merges it.

When the command fails or cannot answer, everything counts as refused.

Done when both tests pass with the real catalogues of Plasma and Apex as their data.

### T5: the next step
- `stages.ts`: the table of allowed moves, after Marshal's `stages.ts`. A move that is not in it is refused and written down.
- `slots.ts`: who gets a free place, after Marshal's `slots.ts`: first a thread in the middle of its work, then one whose question was answered, then a new one. A thread that waits for the owner holds no place.
- `next.ts`: one function from the thread and the facts to the next step. It reads and writes nothing. Two threads are compared when both have a plan and before they change code: the second waits only when the plans share a file.

Done when each stage has a case for each fact that can move it.

### T6: asking and answering
- Out: the question on the issue, with its options numbered and what each one means, `factory` changed for `needs-choice`, and the same words in the thread's chat. The place is given away at once.
- Back: the owner's words in the chat, through the lead's command, or `factory` back on the issue, where the newest comment of somebody with write access is read as the choice. A comment without the label is only a remark.
- A question from a worker goes to the lead, which answers it or sends it to the owner. Neither waits for the worker's time to run out.
- A lead that waits for an answer can wait for days, and Orca or the computer may restart meanwhile. When the daemon starts, and before it gives an answer back, it asks `orca.ts` for the chat of each waiting thread. A chat that had ended is opened again. A new one gets the brief, what happened so far and the open question, so the owner can answer in it like in the old one. The question itself is kept in the thread's file, never only in the chat.
- A thread that is stuck after its fix rounds asks in the same way: what it tried, and whether to try again or drop it.

Done when the test passes, with the owner's account as the writer of the comment that does not count, and with an answer that comes after the chat had ended, once for each of its two ways back.

### T7: the pull request and after
- The text: what was wrong, what was done, what the factory decided by itself, which checks ran and which did not, `Closes #N` for each issue. It goes through `publish.ts`.
- Remarks: comments by somebody with write access, taken together five minutes after the last one, and given to the lead. They cannot widen the work or change what the owner chose; then it says so in an answer.
- When the pull request conflicts with the default branch, the thread merges that branch in and runs the checks and the review again.
- Merged: the issues are closed, the workspaces and the temporary folder go, the events stay. Closed without a merge: `factory` comes off, and the work is kept until the owner drops it.
- A large thread opens its next pull request when the last one is merged, from the new default branch.
- `auto_merge` on: `apex tags arm --pr N` once the record is posted. Off, which is the default: nothing.

Done when the test passes for the three ends.

### T8: joining it
- The daemon asks GitHub every `look_minutes`, and at once after a request. Then `next.ts` names a step for each thread, and the daemon starts it.
- Taking `factory` off stops the thread before its next step and stops its workers, with the work kept.
- New commands: `apex factory say`, `drop <thread>`, and `look` (what it would take now, without taking it).
- Every step's event says who started it, the daemon or a command. The proof at the end of the phase counts on it.
- `factory/live/real-thread.ts`: one whole thread with the real GitHub, the real Orca and real agents, on a private throwaway repository made by `factory/live/repository.ts`. It files one issue whose repair needs a small choice, and plays the owner: it sets `factory`, waits for the question, writes the choice and puts `factory` back, waits for the pull request with its checks and its record, asks `apex tags record --check` about the record, and merges it. Then it looks: the issue is closed, the workspace and the temporary folder are gone, and nothing was started a second time. It deletes the repository, also when it fails, after it saved the events.
- Its `text_check` is a small command that passes, so that this way is walked too.
- What the real GitHub answered differently from the toy one is corrected in `github-answers.json` first, with the test that shows it.

Done when the whole test passes on both systems, Apex's own suite with it, and the live script ended with `merged` once. Its output, with no name of an account in it, is in the report.

## Size
Big, eight tasks, the whole band. If it grows, the first cut is the next pull request of a large thread: until then the lead asks the owner to split such an issue.
