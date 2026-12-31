# Context: 26-t3-code-beside-orca

**Status: waits.** Decided on 2026-12-31. It starts when the new build loop of phase 07 has run on Orca, which its live script in 07.3 shows. Its discuss comes first, with the smallest first step below. No plan and no code before that.

## Intent
Somebody who uses Plasma and Apex can choose T3 Code instead of Orca, or use both, and each feels made for them. T3 Code is a second choice beside Orca and replaces nothing.

The owner, on 2026-12-31: "remember that we have like really a lot of parts of our systems that are embedded inside Orca as well. For example, the inline things that we send, like what we just approved. Like the chat UI, like to show how is the [phase] going and all that stuff. That renders natively in Orc as well and should be in T3 code nicely as well. Also remember like how we spawn the workers in Orca, we have to like do a similar way or even like have a different framework for spawning them and managing agents. For T3 code, if it's different So it does really change and we have to engineer this cleanly. So it's perfectly adapted to both of the platforms."

## What success means
A proposal, which the owner settles in the discuss:
- One real phase is built from start to end on T3 Code: builders and reviewers started, a question asked and answered, one agent stopped, and the pull request ready.
- The same build loop runs on Orca and on T3 Code. What differs is in one folder for each platform, and the loop's own tests need neither of them.
- The approved cards and the approved sidebar show in T3 Code with real data and look as approved.
- A skill says what to show and never on which platform. A search finds no line of Orca's left in the skills and agents of Apex for showing something.
- An agent that the loop starts in T3 Code has none of T3 Code's own GitHub tools.
- Orca works as before.
- It is tried on Windows and on Linux, with one named version of T3 Code.

## Decisions
- T3 Code is a second choice beside Orca. Owner, choosing on the item: "Yes, try it, as a second choice beside Orca". Rejected: it may replace Orca for the owner too.
- T3 Code becomes a phase, after part 3 of the factory has run on Orca, with one build loop for both apps (design A). Each platform has a folder that starts, answers and stops agents in its own way. Owner, choosing on the item: "Yes, one build loop for both apps". Rejected: a separate loop for each app (design B), where each could use all its platform has, but waiting, trying again, limits and restarts would be written and repaired twice; not now, only keep the door open.
- The sidebar stays exactly the approved one wherever it is shown. In T3 Code the same page stands beside the chat. Rejected: a look of its own for T3 Code.

## Assumptions
- **The one list is for leading agents only.** What a person sees does not go through it, so nothing of T3 Code is pressed into Orca's shape.
- **The list** is `src/orca/host.ts` of 07.3, and most of it holds: is it there, make a workspace, start, look, read the answer, send, stop, limits. It bends in five places:
  1. *How an agent says it is finished.* In Orca it sends a message; in T3 Code its turn ends. 07.3 already takes these words from the host.
  2. *The run and its sender.* T3 Code has neither, so its folder keeps the list of agents itself. 07.3 already keeps Orca's two names in one field that only the host reads.
  3. *Permissions.* A script sees that a T3 Code agent waits, but its commands and its MCP tools have no answer for a permission. Saying no needs T3 Code's inner connection, or a mode in which no agent asks.
  4. *Extra tools.* T3 Code gives its agents tools of its own, Orca does not. The list needs a place for "what this agent must not have".
  5. *A restart.* In Orca the agents go on. In T3 Code they end with the server, and work in the middle of a turn is cut, though the thread can go on. The loop must learn that a restart can end agents.
- **The folder for T3 Code is not thin.** Its commands alone cannot stop an agent, use a worktree made by us or repeat a start safely. Its MCP tools can, so the folder speaks both.
- **`apex show`, one place for "show this to the person".** A skill names what to show: this card in the chat, this page beside it, this file. The command sees where it runs and says how. In Orca it prints today's line. In T3 Code it tells the agent which tool to call, since only the agent can put a page into its own thread. Anywhere else it gives the path. So the skills say "do what the command prints". It grows from `show()` of the chat cards (Apex, v1/02, part 02.4), which already knows the host for the cards.
- Seven places in Apex depend on Orca for this today: four show something to the person (the demo agent, `discuss` twice, `execute`), three take pictures for an agent to check its own work (the demo agent, the builder, the UI walk). The three need a small command of their own.
- **The GitHub tools of T3 Code are closed to the loop's agents**, because the factory's rule is that an agent does not work with the owner's login. For Claude one deny rule in the agent's workspace hides them. It prevents a mistake and is not a full separation, which stays with the server part of the factory. Codex and Gemini need a rule of their own. The chat that leads gets only the few tools it needs, by name.
- T3 Code changes fast, so one tested version is named, and a live check runs before a newer one is taken.
- Bots, reminders and items stay Orca's: neither Plasma nor Apex calls them.
- The effort is a rough guess: 7 to 10% of one Claude week for the whole phase.

## Smallest first step
About 3 to 4% of a Claude week, part of the guess above. The live script of the loop runs once on T3 Code: one builder, one Claude reviewer, and at the end the card "built" with real data in the chat. On the way:
1. the server is stopped once in the middle of a turn,
2. a permission is refused,
3. T3 Code runs without the owner's GitHub login.

These three are where it is most likely to fail, so they come first. If one cannot be solved, the owner decides again before anything else is built.

## Open, for the discuss
- How a click on an agent in the sidebar reaches its thread: a link in the page opens inside the panel.
- How the decision page gives its answers back: its copy button probably does not reach the clipboard in T3 Code's web version.
- How a person opens a file: no way was found for an agent to open one in T3 Code's files panel.
- Whether Gemini runs there. It needs a sign-in in T3 Code, and that is the owner's to do or not.

## Surfaces
- `ui`: the cards, the sidebar and the decision page in a second app.
- `security`: which tools and logins an agent has.

## Approved UI
No new look. The approved pages are in Apex's documents, `v1/02-sidebar-and-asks/demo/settled/`: `chat-cards.html` and `sidebar.html`.

## Research
- `research/trials.md`: what was tried in T3 Code on 2026-12-31, what it showed, and what nobody has tried.
