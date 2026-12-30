# Context: 07-factory

**Status: final. The owner closed the discuss with `premortem` on 2026-12-31.** `research/start-here.md` was written before the decisions: where the two differ, this page holds.

## Intent
Small and loose work piles up as issues, because the owner has to start and follow each one. With the factory they say yes once and get back a finished pull request or a clear question. The owner's words, in short:
- It runs without anybody watching.
- Strongly inspired by Marshal Factory v2.
- Built fresh.
- Modular and reusable (general components, commands as thin layers): a direction, not a strict rule.
- In TypeScript.
- Smooth and fast.
- Simple, no over-engineering.

## What success means
Five real threads in Plasma end well: at least one with several issues together, and one that stops to ask the owner. The owner merges them without repairing anything themselves.

## Decisions
- One piece of work is a **thread**, as in T3 Code. Owner: "no confusion with orca". Rejected: job.
- The factory takes loose work raised as an issue, small or large, and no phases. It plans the work itself: how many agents, how big each pull request, how it is split. Owner: "just partition the work as it needs to be", "Not with phases though". Rejected: it also builds planned phases; only small work; a person writes the plan.
- Issues go in one pull request when they share a cause or the same part of the code: it can be described in one sentence without "and also". One commit for each issue. A soft limit of about 500 changed lines or 20 files, above it the work is split. Owner: "I think a PR should be bigger". Rejected: one issue for one pull request; group by the `area:` label.
- A thread leaves no document in the project: its record is the pull request, the commits and the issues, and the agents' plans go in a temporary folder that is not kept. Owner: "the actual information lies inside [the] PR". Rejected: a page for each in the milestone; a part of a heal.
- It is a part of Apex, in a folder of its own, with the same tags, review gate and way of deciding as when the owner is present. Owner: "its part of apex", "enforce the same ideology". Rejected: a repository of its own; rules of its own.
- When the owner decides first: the factory builds alone what has one right result. The owner chooses where there is a choice that people who use the app would notice, or a choice of architecture or code that weighs on performance, growth, quality or how the parts fit together; and where something else gets worse, the goal is not agreed or it cannot be undone. Neither the size nor the files decide this. A hint for judging: would two good developers, each alone, end with the same thing? Owner: "not only what they see (users) but also architectural and code decisions". Rejected: ask when more than one pull request is needed; a list of example cases.
- Labels open the door: nothing is touched without `factory`. `needs-choice` (today's `decision`, renamed): the options are clear, the owner picks one, then the factory goes on. `needs-steering`: it is tied to the owner's vision and experience, they guide it all the way and the factory never takes it. Owner: "to know if it needs my steering, and experience". Rejected: `needs-answer` and `needs-discuss`; `vision` and `architecture`; a label for each reason.
- Agents suggest, the owner gives the go: only on their word does an issue get `factory`, and that is a yes to what it says. The agent that files an issue shows it in the chat in bold and in a small table: the issue, what it is, its labels with the suggested ones, and why. Owner: "i may skip it through the chat". Rejected: agents add `factory` themselves.
- The goal of large work is measurable and agreed with the owner before it starts, not written by the agent alone; the same for the discuss of Apex. Owner: "this should be discussed with the user in discussion (a change for our general setup aswell)". Rejected: the agent sets the measure; it stops when it finds nothing more.
- A daemon in TypeScript stays on and controls every step: it decides which step comes next, and the agent decides how to do it. A command such as `apex wave run` only asks the daemon, so no run opens a terminal tab in a workspace. Normal Apex moves to it in the next phase, right after the factory works. Owner: "apex wave run is just a command that triggers a command that is runned by that daemon", "Q34. a." Rejected: a small program with a lead agent that drives each thread; Orca's automations; moving normal Apex in this phase.
- One build loop for everything, written in TypeScript inside the daemon: it takes a plan from a temporary folder (a thread) or from a phase folder. The rules Python already learned about Orca and Windows are carried over with their tests; the small commands that answer one question (tags, plan, review record) stay in Python for now. Normal Apex keeps the Python loop until it moves, and then that loop is deleted. Owner: "having a unified build loop would be better right?", "we will rewrite to typescript in the future 90% sure". Rejected: the daemon runs `apex wave run` as it is, which needs a phase folder and would be thrown away.
- Each thread has one chat and one workspace of its own in Orca, like a phase or a heal, and the owner can open it. Writing in the chat, or to the bot that looks after the factory, steers the thread; taking `factory` off stops it with its work kept; one switch stops everything at once. The plan is checked by a second agent, as Apex's post-mortem does, by size. Owner: "shouldnt it be the same way our agents work in apex?" Rejected: a container for each. A web page like Marshal's comes later and must stay easy to add: "dont discard that i build c in the future".
- It must also run on servers (rented or the owner's own) with nobody at the screen. An Orca bot may take care of it there: the factory gives what a bot needs to follow it. Owner: "its important that we treat this like that". Rejected: a GitHub account of its own; a chat app.
- It starts soon after the label: it looks every few minutes and waits about 10 minutes after the last label, to group. Two threads at once, as a setting, never two on the same code; one that waits for the owner gives its place away. A switch turns it on, and it comes back with the machine. A reserve of the Claude limits stays for the owner: with less than 30% left of the week or of the 5 hours no new thread starts, and the running ones finish their pull request and wait; a setting. Owner: "Q14. a. Q15. b.", "Q17. c." Rejected: a set time; as many as it needs; a number a day.
- Merging follows the review gate, but the automatic merge starts switched off: the owner merges the first pull requests and turns it on with one setting. It never changes what judges its own work (the checks, the gate, the tags). Owner: "Q13. b.", "Q23. a." Rejected: automatic from the first day; nothing critical at all.
- What one sees: it repairs what is clearly broken, with pictures of before and after in the pull request; taste is `needs-steering`. Owner: "Q25. a." Rejected: everything visible stays with the owner.
- Plasma first, other projects with a setting. Its 24 open issues are left as they are for now. Owner: "not now, lets leave them like this". Rejected: Plasma and Apex; one pass over the open issues.
- One factory for each project, on one machine, however many people work on it. Owner: "there should only be 1 factory per project". Rejected: one for each person or machine.
- An update never touches the version that is running: the new one is installed beside it, a thread ends with the version it began with, and a version nobody uses is removed. Owner: "when it finishes it automatically switches and cleans everything". Rejected: the update waits for the threads.
- A later part of this phase, after the first version works: pictures of before and after, the factory on a server with the bot, and several open pull requests in one thread. Until then a large thread opens the next one when the last is merged. Owner: "a future subphase of this phase should take care of those, they are important". Rejected: all in the first version.
- Orca runs the agents first, but the daemon is not tied to it: every call to Orca is in one place, so that T3 Code or another can be added later. How possible T3 Code is, is a study of its own (danitrrga/apex issue 138). Owner: "maybe we want to give support to T3code workers", "lets keep t3code in the issue". Rejected: support for more than Orca in this phase; LangGraph.

## Assumptions
- Its code is in the repository of Apex (`danitrrga/apex`, checked out at `plugins/apex`), in a folder of its own, and lands there by pull request; the documents of this phase stay here. It runs on Node, which is already on the owner's PC and has the longest support, and avoids what only Node has, so that another runtime stays possible.
- For technical choices the decision above holds: what weighs on performance, growth, quality or how the parts fit together is the owner's, and what would be worth a decision record always is. The rest the factory decides, and says so in the pull request.
- The factory judges the issue again once it has read the code and planned, and stops with a question if it finds an open choice.
- An issue with none of the three labels, judged by an agent, waits for the owner's go.
- It is proven on the owner's PC first; nothing in it may need Windows or a screen, and its tests run on Linux too.
- A bot tells the owner what waits and passes on their answer; it does not answer a `needs-choice` or add `factory` by itself.
- Each thread keeps a list of what happened, in order and outside the project's folders, in the form Marshal Factory uses, so that a page can be built on it later.
- A thread that gets stuck stops after Apex's usual fix rounds, keeps its work, says on the issue what it tried, and changes `factory` for `needs-choice`: try again or drop it. A pull request closed without a merge takes `factory` off too. So nothing starts again by itself.
- In a group, an issue that turns out to need the owner leaves the group, and the others go on.
- Other agents write with the owner's account too, so a comment never counts as the owner's yes. A `needs-choice` is answered in the thread's chat, or by an agent that writes the owner's choice on the issue and puts `factory` back on their word: the same rule as for the first `factory`. A comment on the thread's pull request is a remark to work on, and cannot widen the work or change what the owner chose. What the factory writes itself carries a hidden mark, so that it does not wake itself.
- An issue edited after it got `factory` is not started or stops before the next step, and the owner is asked again: GitHub gives the time of both (tried on 2026-12-31).
- That only the owner's word adds `factory` is a rule for the agents, not something the factory can prove.
- Two threads are compared once both have a plan and before they change code; the second waits only when they touch the same files, as waiting is avoided wherever it can be.
- The agents run outside the daemon (in Orca first) and the state of each thread is on disk, so the daemon can start again between two steps, on a new version too, without touching a running agent. Apex, and the factory with it, already keeps each version in a folder of its own. Plasma has one folder, so the rule cannot hold for it in full: its update refuses while a step runs, as today (ADR 0030), and can go in between two steps, so a thread may end with a newer Plasma. For that the factory tells Plasma, by the same key as Apex's runs, that a step is running.
- A thread may still meet the owner's own open work; that risk is accepted, and `catch-up` is there for it. Owner: "thats a risk we have to assume".
- A pull request that no longer fits the default branch is brought up to date by its thread. The owner's comments there are taken together, some minutes after the last one.
- What judges its own work, and so what it never changes, is every path of `area:gate` in the project's tag catalogue, the catalogue itself, `.claude/apex.json` and `githooks/`. An issue that needs one of them goes back to the owner. Everything else critical gives a pull request that the owner merges.
- A question of a worker reaches the owner at once, not when its time is over.
- One program outside the workspaces can lead several runs in Orca at once, with their questions and answers: tried on 2026-12-31 on the owner's PC with two runs and one terminal in the home folder. Not tried: after a restart of Orca, and on a server without a screen.
- What is left of the Claude limits is read from Orca: `orca account list --json` gives the used share of the 5 hours and of the week (seen on 2026-12-30).
- The first version has no pictures, so until the later part comes a visible repair stays with the owner.
- The later part is planned after the first version works, with what the five threads taught. It covers the proof on a server.
- The build loop is written for threads, with one place where a plan comes in; reading a phase folder there comes with the next phase (danitrrga/apex issue 137), and the measure of success in every discuss is danitrrga/apex issue 136. Neither is built here.
- The first version is also checked on what the five threads may not show: it comes back after the machine restarts, starts nothing under the reserve, stops everything with one switch, and an update during a thread breaks nothing. The five threads run without anybody starting a step by hand.
- The five threads come from new issues, or from open ones the owner sends; none is taken without their word.
- The rules that say today that only a yes in the orchestrator's own session starts work, that an issue gets no label, and that Apex's work ends at the pull request get a written exception for the factory, in the same change that needs it. The old switches of an earlier factory that nothing reads (`factory_branch`, the `factory` settings) are removed.
- The tests of the TypeScript code run in Apex's checks and CI from the first change, on Windows and Linux, and its folder gets a tag at least as strict as Apex's Python engine.
- The order is severity first, then the oldest issue.
- The strongest model leads and plans, a faster one builds, and the reviews follow the tags, as in Apex.
- A comment of the owner on the pull request, or a message in the thread's chat, wakes it. A merge closes its issues and removes its workspace and temporary files.

## Surfaces
- `security`: it runs with nobody watching, with the owner's GitHub account, on issues of a public repository.

## Approved UI
none: no screen in the first version: "a for now but dont discard that i build c in the future". The table that shows a filed issue was approved in the chat (its columns are in the Decisions).

## Research
The files of `research/`. `how-developers-group-pull-requests.md`: what belongs in one pull request, and how big it may be.
