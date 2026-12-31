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

## The council on 07.1

Two seats of Gemini 4 Neon on 2026-12-31, before the first wave, each with one answer of the lead and one reply. Verdict of both: build it, with these changes. Both agreed at the end.

- **Smaller.** Only the lock on the branch of a run moves to SQLite now, as it is the only one that both languages need before 07.7; the numbers of folders and the checks of a project follow there. The ending of a program with all it started, and Git's bash, move to 07.7, since the Python steps run the checks until then. `gitleaks` is installed by the task of 07.3 that uses it. `APEX_IMPL` comes with the first command that moves.
- **The lock.** `sqlite3.Error` is no `OSError`, which today's callers catch: `hold` turns every error but "busy" into one, and a lock that cannot be read counts as held.
- **Private files on Windows.** Node's `0o600` does nothing there. Tried: a file made in a folder that `icacls` made private has one entry from its creation. It is made beside its target, cut loose from its folder (`/inheritance:d`) and renamed.
- **The proof on three systems** belongs to the end of the part, not to its tasks, which run on Windows only.
- **The door** looks at the version of Node before it loads any TypeScript, and the tests of the lock and the door say `NOT RUN` on a machine without it.
- **The table of the source check** holds only places that exist; the task that makes a new place adds its row.
- **The cost.** Councils, closes, live scripts and real threads are named as not included. No new wave above 85% of the week or 80% of the 5 hours, and no close either.

Not taken: `faults/` and `live/` outside `src/` (one folder, one check, one tag), and a lower stop for the week. Left open for the owner: whether Gemini reviews inside a thread, since the login cannot be kept from it as from a Claude agent.

## The council on 07.2

One seat of Gemini 4 Neon on 2026-12-31, with one answer of the lead and one reply. Verdict: the approach is right, with these changes. It agreed at the end.

- **Smaller and safer.** The removal of old versions leaves this critical pull request and goes to 07.5, in one of its own: it is the only step that cannot be taken back, and nothing answers `in_use` before. The key is accepted now and does nothing.
- **One key `node`** with the lowest version, in place of a table of programs: no name of a program comes from a manifest.
- **A missing Node never sends the update back.** The seat found the case that would have: the new row of the doctor goes from SKIP to FAIL, and the update takes any new FAIL for a broken version. It joins the rows that do not count for that.
- **Asked before it is linked.** The manifest is read from the unpacked folder. A pinned version that is not linked is a FAIL of the doctor, not a SKIP.
- **The update is run twice in a row** in a toy world, the second time with the new code: the update itself never tries that.
