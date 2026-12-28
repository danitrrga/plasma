# What an issue must say so that it can be built with nobody there

Saved on 2026-12-28 from the skill `factory-issue` of apex, which is taken out: it wrote issues for a factory that was never built. The owner builds the factory fresh; this is a starting point, not a plan.
The facts about the old plan and Marshal v2 stand in the other files of this folder.

## What was offered to the factory
- A bug with a known way to reproduce it. The risk of the change does not limit what may be built: a critical pull request is built like any other and waits for the owner's merge.
- A mechanical change from a closed list. The list was never written.
- A visible change only when the project had said so and there were screenshots of it.

Everything else (a feature, a decision of taste) stayed in the owner's session, and they were told why. Marshal v2 goes another way: any task enters, and a sharp definition of "blocked" sends a choice back.

## The issue
One issue for each task, each readable by somebody who never saw the conversation it came from. English, the title on the first line, then:
- **Context**: why it matters, with the decisions of the owner that bind it under "Decided by the owner". In a public repository in the writer's own words, never a quotation.
- **Reproduce**: the steps that show the fault.
- **Expected**: what should happen instead.
- **Out of scope**: what the builder leaves alone.
- **Evidence**: output, a file and line, a screenshot by its file name and not by a path of a machine.
- **Origin**: where the task came from.

## Before it is published
- The owner sees every issue as a problem, what will be built in a sentence or two, and the bets the writer made without asking. It is created only after their own yes to that text; a changed text is shown again.
- What is open is listed first, and an issue that already says it is not filed twice.
- A security weakness that is still open, and anything about one machine or a person, goes to a private repository, which the factory does not build from.

## When a job comes back
The old plan ended a job at a question and had a command to take it up again as a new phase. In Marshal v2 the job waits, and the answer goes on in the same session, so no such command is needed.
