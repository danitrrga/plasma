# The factory: start here

Facts for the discuss; the design is the owner's. Read on 30 December 2026 at Apex `37f874bf` and Marshal Factory v2 `641b310a`.

## What a factory is here

A factory takes work nobody is watching, has agents build it, and ends each job in a pull request or in a question for you. It is the part
around Apex: what starts a job, how many run, what happens when one stops, what it spent. Planning, building and review exist in Apex today.

## What Apex does already

- **Runs.** `apex wave run` takes one part of a planned phase to its gate: parallel workers, merge, checks, review, fix rounds. It ends
  `done`, `failed` or `needs-owner`. It limits workers, fix rounds and time, not money.
- **Review gate.** Low, medium and high pull requests merge by themselves once reviewed and green; critical ones wait for you. The review
  record is the agent's own word.
- **Waiting and resuming.** `--resume` carries on a paused or cut run without redoing work. A worker's question goes to the Claude chat that
  started the run. `apex pr wait` waits on a pull request.
- **One reader of the runs.** One function reads them for the list, the sidebar and the cost; others see them by `apex wave list --json`.

**Missing:** a run needs a finished discuss and plan, and you start `discuss`, `premortem` and `execute`. Nothing turns an issue into a
phase. The unattended switches are gone. Every worker needs Orca.

## The research in this folder

13 files. All but the last are older than the clean-up: they say `fwx` and `forge`, assume Python and Linear (issues are on GitHub now) and
name switches that are gone.

| File | What it says | Still good? |
|---|---|---|
| [marshal-factory](marshal-factory.md) | Marshal v1: a ticket's path; a person writes every ticket. | Ideas; it is v1 |
| [marshal-code-review](marshal-code-review.md) | All v1 code: copy, adapt or drop. | Little: v1, ported to Python |
| [zazencodes-factory](zazencodes-factory.md) | A script, not the model, moves the states. No job of 4 in the video merged unaided. | Yes |
| [sandcastle](sandcastle.md) | A TypeScript library running agents in containers. | Partly |
| [docker-consent](docker-consent.md) | Hooks can work in a container; safety is having no road to production. | The safety rule |
| [auto-mode-classifier-denials](auto-mode-classifier-denials.md) | What Claude Code's auto mode refused. | Old version and model |
| [inspiration-sources](inspiration-sources.md) | Where ideas came from, and licences. | Sources yes |
| [5.1](plan-5.1-autonomous-intake.md), [5.2a](plan-5.2a-container.md), [5.2b](plan-5.2b-tick-pr.md), [5.3](plan-5.3-factory-entry.md) | Plans: issue to plan unaided; a container per job; a tick that watches pull requests and never merges; what feeds it. | Ideas; switches gone |
| [plans-vs-master](plans-vs-master.md) | What of those plans existed then. | No |
| [what Apex had for it](what-apex-had-for-it.md) | What was removed, and how planning unaided worked. | Yes |

Also: the later [verdicts on Marshal v2's ideas](../../../heal/02-marshal-v2-adoptions/research/verdicts.md) for Apex, and
[what an issue must say](../../../heal/02-marshal-v2-adoptions/research/issues-a-factory-can-build.md) to be built unaided.

## Marshal Factory v2 today

[ski043/marshal-factory-v2](https://github.com/ski043/marshal-factory-v2), MIT. 23 November to 17 December (last change), 1,676 commits,
about 70,000 lines of code and 48,000 of tests, nearly all TypeScript. Read, not run.

**Parts:** web dashboard (31,000 lines), background tasks, a database of events, a driver in each job's cloud sandbox, four agents, tickets
from the page, GitHub, Linear and Slack. **Stack:** Bun, Next.js, Postgres, the host Render. **Last changes:** agents ask before guessing,
get a browser and more skills.

- **Take as it is** (small, pure, needs `zod`; keep the MIT notice): who gets the next free slot (`slots.ts`), reading an answer from a
  comment (`questions.ts`), the table of allowed state changes (`stages.ts`). Names would be adapted.
- **Only as an idea:** an id on every outside write, so a retry never repeats it; a cheap minute tick that works only when something is due;
  off, trial (records what it would merge) and auto; take over a running job; a spend page.
- **Not needed for one person on own machines** (your call): Render, the database, the driver (Orca runs agents), sign-in and members,
  Slack, Linear. Its merge rules overlap the Review gate; revert after merge was turned down before (ADR 0004).

## The border to Apex

The factory calls `apex` and reads what it prints.

- **Read:** `phase list`, `session`, `wave list`, `wave --run R`, `wave cost`, `tags check` (all `--json`).
- **Do:** `phase new --issue`, `heal new`, `plan brief|status`, `wave run|--resume`, `wave close`, `tags arm`, `pr status|wait`.
- **Files:** phase folders (`context.md`, plan, `audit.tsv`) and `.claude/apex.json` (`schema: 1`). Run files are internal.

To settle first: the run JSON has no version number; `pr status` and the end of `wave run` are text with an exit code; a program has no
supported way to get and answer a run's questions; and on Windows `apex` is a shell script plus `apex.cmd`, which Node can start only through
`cmd.exe`, so text from an issue should go in files, or Node should start the Python file itself.

## Runtime for a program that stays running

| | Node | Bun | Deno |
|---|---|---|---|
| On this PC | 26.14 | not installed | not installed |
| Long support | [to April 2029](https://nodejs.org/en/blog/announcements/evolving-the-nodejs-release-schedule) | none found | [to January 2027](https://docs.deno.com/runtime/fundamentals/stability_and_releases/) |
| Runs `.ts` | yes, unchecked | yes | yes |
| Tiny check: start, memory | 85 ms, 74 MB | 26 ms, 18 MB | not measured |

Measured in the TypeScript study on this Windows PC only; Linux, Mac and Deno were not tested. A program that stays running starts once, so
start time hardly matters, and a tiny check says little about a server's memory. A compiled single program is 100 to 160 MB per system and
unsigned (Windows can block it). None keeps itself alive: a system scheduler or service does. Marshal v2 uses Bun.

**Leaning, not a decision: Node**, already here with the longest support. Keep to plain Node calls, so Bun stays possible.

## Questions for the discuss

1. **Smallest useful first version?** (a) One repository: you label an issue, you get a pull request or a question. (b) It only continues
   phases you planned: less to build, you still plan. (c) It only looks after open pull requests and red checks: safest, builds nothing new.
2. **What may it do alone?** (a) Open pull requests, never merge. (b) Merge what the Review gate passes: you see only critical ones.
   (c) Trial first: it records what it would merge, you switch later.
3. **What may start work?** (a) Only you (a label, a message): no surprises. (b) Also GitHub events: needs rules for what gets in. (c) Also a
   schedule that finds work: it spends without being asked.
4. **Where does it run?** (a) This PC: all is here, stops when it sleeps. (b) A server with headless Orca (`orca serve`): always on, logins
   move there, Apex untried on it. (c) A container or cloud sandbox per job: most contained, most to build.
5. **Own program or built on Orca?** (a) Orca automations already start agents on a schedule or GitHub event: little code, Orca's limits.
   (b) A TypeScript program with its own queue: more code, all yours. (c) Start with (a), add (b) where it falls short.
6. **What may it cost in a day?** (a) A money limit at list price: it must stop jobs, which Apex cannot. (b) A limit on jobs at once: simple,
   cost varies. (c) Both.
7. **How do you see it?** (a) Orca sidebar: exists, only when you are there. (b) A page: all at a glance, to build and serve. (c) Messages for
   questions and results, with (a) or (b).
8. **Where does its code live?** (a) Own repository: a clean border. (b) In Apex: they change together, two languages. (c) In Plasma:
   installed with it, tied to it.
