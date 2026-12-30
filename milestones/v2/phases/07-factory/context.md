# Context: 07-factory

**Status: the discuss is open since 2026-12-30.** Prepared for it: `research/start-here.md`.

## Intent
The owner's words, in short:
- It runs without anybody watching.
- Strongly inspired by Marshal Factory v2.
- Built fresh.
- Modular and reusable (general components, commands as thin layers): a direction, not a strict rule.
- In TypeScript.
- Smooth and fast.
- Simple, no over-engineering.

## What success means

## Decisions
- Several similar issues go in one pull request. Owner: "I think a PR should be bigger. Maybe we can put similar issues in a single PR". Rejected: one issue for one pull request.
- The factory plans its own work. Owner: "they should actually do the planning for these factory sessions." Rejected: a person writes every plan.
- The factory does not work on phases. It takes loose work the owner raises as an issue, small or large (an optimisation of the whole setup, "the time compiling code is way too big"). Work that needs documents and much planning stays a phase. Owner: "Not with phases though", "Doesn't need to be small". Rejected: the factory also builds planned phases; only small jobs.
- The factory sizes the work itself: how many agents, how big each pull request, and how the work is split. Owner: "see how many agents are necessary, get the size of the PR, and just partition the work as it needs to be". Rejected: the person who raises the issue splits it.
- A factory job leaves no document in the project: its record is the pull request, the commits and the issues. What the agents write while they plan goes in a temporary folder that is not kept. Owner: "the actual information lies inside [the] PR", "they can just use a temp directory". Rejected: a `factory/` folder in the milestone with a page for each job; a part of a heal; a database of its own.
- The factory is an extension of Apex: the same tags, review gate and way of deciding as when the owner is present. Owner: "It's kind of like an extension of this", "enforce the same ideology between the factory and the normal mode". Rejected: rules of its own for the factory.
- When the owner decides first: the factory builds alone what has one right result. The owner chooses where there is a choice that people who use the app would notice, or a choice of architecture or code that weighs on performance, growth, quality or how the parts fit together; and where something else gets worse, the goal is not agreed or it cannot be undone. Neither the size nor the files decide this. A hint for judging: would two good developers, each alone, end with the same thing? Owner: "not only what they see (users) but also architectural and code decisions". Rejected: ask when a job needs more than one pull request; a list of example cases; only what users see.
- Labels open the door: the factory touches no issue without `factory`. `needs-choice` (today's `decision`, renamed): the options are clear and the owner picks one, then the factory goes on. `needs-steering`: it is tied to the owner's vision and experience, they guide it all the way, and the factory never takes it. Owner: "to know if it needs my steering, and experience". Rejected: `needs-answer` and `needs-discuss`; `vision` and `architecture`; a label for each reason.
- Agents suggest, the owner gives the go: only on the owner's word does an issue get `factory`, and that is a yes to what it says. The agent that files an issue shows its suggestion in the chat, in bold and in a small table about the issue, with a column for the suggested labels. Owner: "we have to make it clear when the agent is suggesting this, bc i may skip it through the chat". Rejected: agents add `factory` themselves.
- Issues go in one pull request when they share a cause or the same part of the code: it can be described in one sentence without "and also". One commit for each issue. A soft limit of about 500 changed lines or 20 files, and above it the work is split. Owner: "Q11. a." Rejected: group by the `area:` label.
- Merging follows Apex's review gate (low, medium and high by themselves, critical by the owner), but the automatic merge starts switched off: the owner merges the factory's first pull requests and turns it on with one setting. Owner: "Q13. b." Rejected: automatic from the first day.
- It starts soon after the label: it looks every few minutes and waits about 10 minutes after the last label, so issues sent together can be grouped. Owner: "Q14. a." Rejected: at a set time; only on "start".
- Two jobs at the same time, as a number in the settings, and never two that touch the same code. Owner: "Q15. b." Rejected: one; as many as it needs.
- Each job is one chat in Orca with a workspace of its own, which the owner can open and steer; its questions also go on the issue. A web page like Marshal's comes later and must stay easy to add. Owner: "a for now but dont discard that i build c in the future". Rejected for now: the page; only GitHub.
- It keeps a reserve of the owner's Claude limits: below it, no new job starts. Owner: "Q17. c." Rejected: stop while 5 of its pull requests wait; a number of jobs a day.
- It works on Plasma first; other projects are added with a setting. Owner: "Q18. a." Rejected: Plasma and Apex; any project turned on.
- Its code is a part of Apex, in a folder of its own, and it uses Apex through its commands. Owner: "its part of apex". Rejected: a repository of its own.

## Assumptions
- Each job keeps a list of what happened, in order and outside the project's folders, in the form Marshal Factory uses, so that a page can be built on it later.
- A job that gets stuck stops after Apex's usual fix rounds, keeps its work and says on the issue what it tried.
- It runs on the owner's PC first, so it stops when the PC sleeps.
- A technical choice is the owner's when it would be worth a decision record (hard to turn back, surprising, a real trade-off); smaller ones the factory decides, and says so in the pull request.
- The factory judges the issue again once it has read the code and planned, and stops with a question if it finds an open choice.
- An issue with none of the three labels, judged by an agent, waits for the owner's go.
- What is left of the Claude limits is read from Orca: `orca account list --json` gives the used share of the 5 hours and of the week (seen on 2026-12-30).
- The order is severity first, then the oldest issue. A large job may have several pull requests open at once when they do not touch the same code.
- The strongest model leads and plans, a faster one builds, and the reviews follow the tags, as in Apex.
- A comment of the owner on the pull request, or a message in the job's chat, wakes the job. A merge closes its issues and removes its workspace and temporary files. A pull request closed without a merge ends the job, and its issues stay open.

## Surfaces

## Approved UI

## Research
The files of `research/`. `how-developers-group-pull-requests.md`: what belongs in one pull request, and how big it may be.
