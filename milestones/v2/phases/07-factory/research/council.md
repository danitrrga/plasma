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

Not taken: `faults/` and `live/` outside `src/` (one folder, one check, one tag), and a lower stop for the week. Left open for the owner: whether Gemini reviews inside a thread.

## The council on 07.2

One seat of Gemini 4 Neon on 2026-12-31, with one answer of the lead and one reply. Verdict: the approach is right, with these changes. It agreed at the end.

- **Smaller and safer.** The removal of old versions leaves this critical pull request and goes to 07.5, in one of its own: it is the only step that cannot be taken back, and nothing answers `in_use` before. The key is accepted now and does nothing.
- **One key `node`** with the lowest version, in place of a table of programs: no name of a program comes from a manifest.
- **A missing Node never sends the update back.** The seat found the case that would have: the new row of the doctor goes from SKIP to FAIL, and the update takes any new FAIL for a broken version. It joins the rows that do not count for that.
- **Asked before it is linked.** The manifest is read from the unpacked folder. A pinned version that is not linked is a FAIL of the doctor, not a SKIP.
- **The update is run twice in a row** in a toy world, the second time with the new code: the update itself never tries that.

## The council on 07.3

Two seats of Gemini 4 Neon on 2026-12-31, blind to each other: one on the approach, one on what happens when something dies halfway. One answer of the lead and one reply of each. Verdict of both: the shape holds, build it with these changes. Both agreed at the end.

- **A cut in the middle of a judging step.** `wave fix` spends its round before it writes its file, a merge can stay unfinished, and the briefs of a review refuse to be written twice. The loop now puts each of these right before it asks again. No change in Python was needed.
- **A lost answer from Orca.** The start of an agent and a follow-up carry a number, and Orca gives the first result again. Tried on the real one (`trials.md`, 11). The seat's own way, a look at the list of workers, stays for the case that Orca does not know the number.
- **Two drivers for one thread.** The lock was asked too late and with no limit. A driver now ends at once when it is held.
- **`stop` cuts no step.** The lead wanted to cut the two long ones. On Windows their checks would have gone on writing beside the next driver.
- **A thread that waits looked dead** to today's commands, and `wave remove` could have taken it apart. It now has the state `needs-owner`, which exists.
- **Smaller.** The reading of checks and gate goes from this part: the merge step waits for them already.
- **The order.** The worker's life comes after the worktrees that it needs. The search for secrets and the live script are tasks of their own. No builder makes a repository on GitHub: the lead records the answers before.
- **Tests that could not fail** in two places have another failure now that can.
- Not taken: a process group for each call to Orca (a driver has no terminal), and safer writing of the step files in Python (one that cannot be read is asked again).

The second seat also read the last three repairs of 07.1: right on every system. It would have kept a test of the wording of the checks for macOS. That test was taken out on purpose, because it read a text and not a behaviour.

Three corrections came after the council, from the study of T3 Code (danitrrga/apex issue 138), and hold: the words for finishing and asking come from the host, the names of Orca are one field that only the host reads, and `apex daemon start` asks the host whether it is there. No other host is built in this phase.

## The council on 07.4

One seat of Gemini 4 Neon on 2026-12-31, while 07.2 was in its checks. Verdict: build it with these changes. The lead checked them in the plan and the code.

- **What was approved is what is built.** The text and the title of every issue of a thread are looked at before each step, not only at the start.
- **One issue of a group that the owner takes back** leaves alone, with its own merge reverted, and the rest goes on. The seat wanted to ask the owner. The lead did not: taking the label off is already their answer.
- **An answer is an answer only when it is newer than the question** and not one of the factory's own texts, which stand under the same account.
- **A thread says for what it waits**, so that a red default branch or a text that failed its check is not taken for an unanswered question.
- **Remarks come back into the loop** as findings to repair. 07.3 gets the entry for it.
- **The live script** is a task of its own, and running the prompts on real issues is the lead's work.
- Not taken: the next pull request of a large thread comes later. The owner decided that it opens when the last one is merged. A way to open a pull request in a repository without checks: `apex factory on` refuses such a repository.

## The last check of 07.4

One seat of Gemini 4 Neon and a post-mortem by Claude Opus on 2027-01-01, each alone, against the code of 07.3 as it is built. Both: build it with changes. The lead checked the points in the code, and both named the same four gaps: no place for the lead, a thread that cannot be tried again, files that no task names, tasks that are too large. The findings are in `07.4-issue-to-pull-request/postmortem.md`.

- **Three tasks open what 07.3 built** (T10 the driver, T11 the seat, T12 the loop), in the first wave. Three more come from cutting large ones (T13 to T15).
- **Left out:** an answer to a worker's question before its wave has ended, and notices in the thread's chat.
- **Not taken from the seat:** to leave out writing to a thread at work and the next pull request of a large thread, since the owner decided both; to stop the thread when one issue of a group loses its label, since taking it off is the answer already; a dry-run for `apex tags arm`, since the status of the gate says it.
- **Both looked once more at the changed plan.** One blocker was left, and it is repaired in the plan: a new run on a head that GitHub never checked lets the old run do its last checks first. The smaller points of both are in too: the files of git, the lead's workspace is kept, its chat stays open, an early answer is kept, a build can end after its wave. There was no third round.
