# The council before the plan

Four Gemini 4 Neon seats, blind to each other, on 2026-12-31, at the owner's word: the purpose, the approach, the references, the tests. The lead checked the claims that the design now rests on. What each seat wrote about Marshal Factory stays on the owner's PC.

## Why the factory
What runs out is the owner's attention, not the agents. A small fix costs almost as much starting and following as a large one, so small work piles up. The factory turns one yes into finished work.

It is not worth it if repairing, rescuing or undoing its work takes longer than doing it with one agent.

## What it must do best, in order
1. **Be right without the owner.** What was approved and nothing else, ready to merge.
2. **Ask well.** A question only when the choice is the owner's, answered in a minute. Never a guess.
3. **Never stall in silence.** Each thread is moving, waits for the owner, or says what is wrong.

One seat puts the asking first. The lead kept this order, because a question is a means to a right result. Speed comes after the three.

## What changed in the design
| From | What |
|---|---|
| References | The rule for when an agent is blocked, with one real example: the main inspiration first let its agents guess, and repaired it with exactly that. Who gets a free place, how a short answer is read, how a message in the middle of work is framed, how foreign text is fenced: taken word for word where it fits (MIT) |
| References | Everything written outside has a key, so a retry never writes twice. A pull request whose checks have not all reported is not green |
| References | While the automatic merge is off, each thread says whether it would have merged. That is what the owner needs to switch it on |
| Approach | The first real thread comes one subphase earlier, with the owner watching |
| Approach | A limit on how many agents one thread may start, and on how often remarks may wake it. The search for secrets before a push is code, not an instruction |
| Tests | Eight rules for a test. The planted faults are written down before anything moves, by an agent that does not write the code |
| Purpose | Measures of whether it saves the owner's time, not only of whether it works |

## Where the seats disagree with a decision of the owner
Nothing was changed for these. They are in front of the owner.

- **Two of four: not all of Apex in this phase.** It adds nothing to the factory, does not make commands faster, and makes the phase hard to close.
- **Three of four: one commit for each issue does not fit how Apex merges.** Kept in this form: the work of an issue comes in as one merge, which can be taken out alone.
- **Two of four: no version beside the running one.** Kept, as folders for each version exist already.
- **One of four: no grouping of issues at first.** Kept.

## What was not taken
A number of 1,107 toy repositories in the tests: the lead finds 183 places that make one. A lock file as such: replaced by the lock in `trials.md`.
